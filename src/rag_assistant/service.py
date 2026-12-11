"""The use cases shared by the API, the CLI and the evaluation script."""

import hashlib
from dataclasses import dataclass
from pathlib import PurePath

from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel

from .answering import Answer, generate_answer, not_found
from .config import Settings
from .documents import DocumentError, chunk_sections, load_sections
from .providers import get_chat_model, get_embeddings
from .retrieval import Mode, Retrieval, retrieve
from .store import Store


@dataclass(frozen=True)
class IngestResult:
    filename: str
    chunks: int
    skipped: bool = False


class Assistant:
    def __init__(
        self,
        settings: Settings,
        embeddings: Embeddings | None = None,
        llm: BaseChatModel | None = None,
    ):
        self.settings = settings
        self.embeddings = embeddings or get_embeddings(settings)
        self.llm = llm or get_chat_model(settings)
        self.store = Store(settings.database_url, settings.db_schema)
        self._ready = False

    def setup(self) -> None:
        """Create the schema once; the probe call tells us the vector size."""
        if self._ready:
            return
        s = self.settings
        dim = len(self.embeddings.embed_query("dimension probe"))
        model = "hash" if s.embedding_provider == "fake" else s.embedding_model
        self.store.init(f"{s.embedding_provider}:{model}", dim)
        self._ready = True

    def invalidate(self) -> None:
        """Recreate the schema on the next call, e.g. after `rag reset`."""
        self._ready = False

    def ingest(self, filename: str, data: bytes) -> IngestResult:
        self.setup()
        filename = PurePath(filename.replace("\\", "/")).name.replace("\x00", "")
        if len(filename) > 255:
            raise DocumentError("File name is longer than 255 characters.")
        s = self.settings
        sections = load_sections(filename, data)
        chunks = chunk_sections(sections, s.chunk_size, s.chunk_overlap)
        # Chunk settings are part of the fingerprint, so changing them re-indexes.
        fingerprint = f"{hashlib.sha256(data).hexdigest()}:{s.chunk_size}:{s.chunk_overlap}"
        if self.store.fingerprint(filename) == fingerprint:
            return IngestResult(filename, len(chunks), skipped=True)
        # The heading (or file name) gives a short chunk its context when embedded.
        vectors = self.embeddings.embed_documents(
            [f"{c.heading or filename}\n{c.content}" for c in chunks]
        )
        self.store.save_document(filename, fingerprint, chunks, vectors)
        return IngestResult(filename, len(chunks))

    def search(self, query: str, mode: Mode = "hybrid", top_k: int | None = None) -> Retrieval:
        self.setup()
        s = self.settings
        return retrieve(
            self.store,
            self.embeddings,
            query,
            mode=mode,
            top_k=top_k or s.top_k,
            candidate_k=s.candidate_k,
            rrf_k=s.rrf_k,
            keyword_weight=s.keyword_weight,
        )

    def ask(self, question: str, mode: Mode = "hybrid") -> Answer:
        found = self.search(question, mode)
        if not found.hits or found.best_similarity < self.settings.min_similarity:
            return not_found("no_relevant_chunks")
        return generate_answer(self.llm, question, found.hits)
