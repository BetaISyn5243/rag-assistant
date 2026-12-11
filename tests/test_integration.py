"""Against a real Postgres + pgvector, with fake models."""

import psycopg
import pytest
from conftest import make_pdf
from langchain_core.language_models import FakeListChatModel
from psycopg.conninfo import make_conninfo

from rag_assistant.service import Assistant
from rag_assistant.store import EmbeddingMismatch, Store

BATTERY = (
    b"# Sensor TX-1\n## Battery\nThe TX-1 battery lasts 18 months. Error E-4471 means low cell.\n"
)
LEAVE = b"# Leave policy\n## Holidays\nEmployees receive 27 days of paid holiday every year.\n"


@pytest.fixture
def loaded(assistant: Assistant) -> Assistant:
    assistant.ingest("battery.md", BATTERY)
    assistant.ingest("leave.md", LEAVE)
    return assistant


@pytest.mark.parametrize("mode", ["vector", "keyword", "hybrid"])
def test_each_mode_finds_the_right_document(loaded: Assistant, mode: str):
    hits = loaded.search("What does error E-4471 mean?", mode).hits
    assert hits[0].filename == "battery.md"


def test_keyword_search_matches_any_term(loaded: Assistant):
    # AND semantics would return nothing: "please" and "tell" are in no document.
    assert loaded.store.keyword_search("please tell me about holiday", 5)[0].filename == "leave.md"


def test_keyword_search_survives_stopwords_and_operators(loaded: Assistant):
    assert loaded.store.keyword_search("the of and", 5) == []
    assert loaded.store.keyword_search("holiday & | ! ( ) : * ' \\", 5)


def test_reingest_skips_unchanged_and_replaces_changed(loaded: Assistant):
    assert loaded.ingest("leave.md", LEAVE).skipped
    assert not loaded.ingest("leave.md", LEAVE.replace(b"27", b"30")).skipped
    documents = loaded.store.list_documents()
    assert [d["filename"] for d in documents] == ["battery.md", "leave.md"]
    contents = [h.content for h in loaded.store.keyword_search("holiday", 5)]
    assert len(contents) == 1 and "30 days" in contents[0]


def test_path_is_stripped_from_filename(assistant: Assistant):
    assert assistant.ingest("../../etc/leave.md", LEAVE).filename == "leave.md"


def test_ask_cites_the_source_and_pdf_page(assistant: Assistant):
    assistant.ingest("terms.pdf", make_pdf("Cover page", "Warranty lasts 24 months."))
    answer = assistant.ask("How long is the warranty?")
    assert answer.found
    assert (answer.citations[0].filename, answer.citations[0].page) == ("terms.pdf", 2)


def test_empty_index_and_similarity_gate_skip_the_llm(assistant: Assistant):
    assistant.llm = FakeListChatModel(responses=["should not be used [1]"])
    assert assistant.ask("anything?").reason == "no_relevant_chunks"
    assistant.ingest("leave.md", LEAVE)
    assistant.settings.min_similarity = 0.99
    assert assistant.ask("quantum chromodynamics").reason == "no_relevant_chunks"


def test_switching_embedding_model_is_refused(loaded: Assistant):
    other = loaded.settings.model_copy(
        update={"embedding_provider": "openai", "embedding_model": "other"}
    )
    with pytest.raises(EmbeddingMismatch):
        Assistant(other, embeddings=loaded.embeddings, llm=loaded.llm).setup()


def test_deleting_a_document_removes_its_chunks(loaded: Assistant):
    first = loaded.store.list_documents()[0]
    assert loaded.store.delete_document(first["id"])
    assert not loaded.store.delete_document(first["id"])
    # A LEFT JOIN, so orphaned chunks would still show up.
    assert len(loaded.store.chunk_texts()) == 1


def test_reset_of_an_empty_schema_leaves_public_alone(assistant: Assistant):
    """Runs in a throwaway database, so a regression cannot destroy real data."""
    url = assistant.settings.database_url
    scratch = make_conninfo(url, dbname="rag_reset_test")
    with psycopg.connect(url, autocommit=True) as admin:
        admin.execute("DROP DATABASE IF EXISTS rag_reset_test")
        admin.execute("CREATE DATABASE rag_reset_test")
        try:
            public = Store(scratch)
            public.init("fake:hash", 4)
            Store(scratch, "not_created_yet").reset()
            assert public.list_documents() == []  # raises if the tables were dropped
        finally:
            admin.execute("DROP DATABASE rag_reset_test WITH (FORCE)")
