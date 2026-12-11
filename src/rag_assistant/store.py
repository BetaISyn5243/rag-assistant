"""All SQL lives here: schema, writes, vector search and full-text search."""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector
from psycopg import sql
from psycopg.rows import dict_row

from .documents import Chunk


@dataclass(frozen=True)
class Hit:
    chunk_id: int
    filename: str
    page: int | None
    heading: str | None
    content: str
    score: float


class EmbeddingMismatch(RuntimeError):
    pass


_SELECT = "SELECT c.id AS chunk_id, d.filename, c.page, c.heading, c.content"


class Store:
    def __init__(self, url: str, schema: str = "public"):
        self.url = url
        self.schema = schema

    def _sql(self, query: str, **parts) -> sql.Composed:
        """Fill in {s}, the schema. Every table name is qualified with it, so a missing
        table raises an error instead of silently resolving to one in another schema."""
        return sql.SQL(query).format(s=sql.Identifier(self.schema), **parts)

    @contextmanager
    def _connect(self, vectors: bool = True) -> Iterator[psycopg.Connection]:
        """One connection and one transaction per operation; enough for a demo."""
        with psycopg.connect(self.url, row_factory=dict_row, connect_timeout=15) as conn:
            if vectors:
                register_vector(conn)
            yield conn

    def init(self, embedding_id: str, dim: int) -> None:
        """Create tables. The vector column size comes from the embedding model."""
        with self._connect(vectors=False) as conn:
            # Serialise concurrent start-ups (API and CLI at the same time).
            conn.execute("SELECT pg_advisory_xact_lock(727274)")
            conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
            conn.execute(self._sql("CREATE SCHEMA IF NOT EXISTS {s}"))
            conn.execute(
                self._sql(
                    "CREATE TABLE IF NOT EXISTS {s}.meta "
                    "(key text PRIMARY KEY, value text NOT NULL)"
                )
            )
            conn.execute(
                self._sql("INSERT INTO {s}.meta VALUES ('embedding', %s) ON CONFLICT DO NOTHING"),
                (f"{embedding_id}:{dim}",),
            )
            stored = conn.execute(
                self._sql("SELECT value FROM {s}.meta WHERE key = 'embedding'")
            ).fetchone()
            if stored["value"] != f"{embedding_id}:{dim}":
                raise EmbeddingMismatch(
                    f"The database was built with '{stored['value']}' but the settings say "
                    f"'{embedding_id}:{dim}'. Run `rag reset` and ingest the documents again."
                )
            conn.execute(
                self._sql(
                    """CREATE TABLE IF NOT EXISTS {s}.documents (
                        id bigserial PRIMARY KEY,
                        filename text NOT NULL UNIQUE,
                        fingerprint text NOT NULL,
                        created_at timestamptz NOT NULL DEFAULT now())"""
                )
            )
            conn.execute(
                self._sql(
                    """CREATE TABLE IF NOT EXISTS {s}.chunks (
                        id bigserial PRIMARY KEY,
                        document_id bigint NOT NULL
                            REFERENCES {s}.documents ON DELETE CASCADE,
                        page int,
                        heading text,
                        content text NOT NULL,
                        embedding vector({dim}) NOT NULL,
                        tsv tsvector GENERATED ALWAYS AS (to_tsvector(
                            'english', coalesce(heading, '') || ' ' || content)) STORED)""",
                    dim=sql.Literal(dim),
                )
            )
            conn.execute(
                self._sql(
                    "CREATE INDEX IF NOT EXISTS chunks_embedding_idx ON {s}.chunks "
                    "USING hnsw (embedding vector_cosine_ops)"
                )
            )
            conn.execute(
                self._sql("CREATE INDEX IF NOT EXISTS chunks_tsv_idx ON {s}.chunks USING gin (tsv)")
            )

    def reset(self) -> None:
        with self._connect(vectors=False) as conn:
            conn.execute(self._sql("DROP TABLE IF EXISTS {s}.chunks, {s}.documents, {s}.meta"))

    def chunk_texts(self) -> list[tuple[str, str]]:
        """(filename, content) of every chunk, for evaluation and tests."""
        with self._connect() as conn:
            rows = conn.execute(
                self._sql(
                    "SELECT d.filename, c.content FROM {s}.chunks c "
                    "LEFT JOIN {s}.documents d ON d.id = c.document_id"
                )
            ).fetchall()
        return [(row["filename"], row["content"]) for row in rows]

    def fingerprint(self, filename: str) -> str | None:
        with self._connect() as conn:
            row = conn.execute(
                self._sql("SELECT fingerprint FROM {s}.documents WHERE filename = %s"),
                (filename,),
            ).fetchone()
        return row["fingerprint"] if row else None

    def save_document(
        self,
        filename: str,
        fingerprint: str,
        chunks: list[Chunk],
        embeddings: list[list[float]],
    ) -> int:
        """Insert or replace a document and its chunks atomically."""
        with self._connect() as conn:
            document_id = conn.execute(
                self._sql(
                    """INSERT INTO {s}.documents (filename, fingerprint) VALUES (%s, %s)
                       ON CONFLICT (filename) DO UPDATE
                       SET fingerprint = excluded.fingerprint, created_at = now()
                       RETURNING id"""
                ),
                (filename, fingerprint),
            ).fetchone()["id"]
            conn.execute(self._sql("DELETE FROM {s}.chunks WHERE document_id = %s"), (document_id,))
            with conn.cursor() as cur:
                cur.executemany(
                    self._sql(
                        "INSERT INTO {s}.chunks (document_id, page, heading, content, embedding) "
                        "VALUES (%s, %s, %s, %s, %s)"
                    ),
                    [
                        (document_id, c.page, c.heading, c.content, Vector(e))
                        for c, e in zip(chunks, embeddings, strict=True)
                    ],
                )
        return document_id

    def list_documents(self) -> list[dict]:
        with self._connect() as conn:
            return conn.execute(
                self._sql(
                    """SELECT d.id, d.filename, count(c.id) AS chunks
                       FROM {s}.documents d LEFT JOIN {s}.chunks c ON c.document_id = d.id
                       GROUP BY d.id ORDER BY d.filename"""
                )
            ).fetchall()

    def delete_document(self, document_id: int) -> bool:
        with self._connect() as conn:
            query = self._sql("DELETE FROM {s}.documents WHERE id = %s")
            return conn.execute(query, (document_id,)).rowcount > 0

    def vector_search(self, embedding: list[float], limit: int) -> list[Hit]:
        """Nearest chunks by cosine distance; score is cosine similarity."""
        vector = Vector(embedding)
        with self._connect() as conn:
            rows = conn.execute(
                self._sql(
                    _SELECT
                    + """, 1 - (c.embedding <=> %s) AS score
                    FROM {s}.chunks c JOIN {s}.documents d ON d.id = c.document_id
                    ORDER BY c.embedding <=> %s LIMIT %s"""
                ),
                (vector, vector, limit),
            ).fetchall()
        return [Hit(**row) for row in rows]

    def keyword_search(self, query: str, limit: int) -> list[Hit]:
        """Full-text search that matches ANY query term.

        plainto_tsquery joins terms with AND, which almost never matches a whole
        natural-language question, so the operators are rewritten to OR.
        """
        with self._connect() as conn:
            rows = conn.execute(
                self._sql(
                    """WITH q AS (
                        SELECT nullif(replace(
                            plainto_tsquery('english', %s)::text, '&', '|'), '')::tsquery AS query)
                    """
                    + _SELECT
                    + """, ts_rank_cd(c.tsv, q.query) AS score
                    FROM q, {s}.chunks c JOIN {s}.documents d ON d.id = c.document_id
                    WHERE c.tsv @@ q.query
                    ORDER BY score DESC, c.id LIMIT %s"""
                ),
                (query.replace("\x00", ""), limit),
            ).fetchall()
        return [Hit(**row) for row in rows]
