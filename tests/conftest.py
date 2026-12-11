import io
import os

import psycopg
import pytest
from fpdf import FPDF

from rag_assistant.config import Settings
from rag_assistant.service import Assistant

DATABASE_URL = os.environ.get("TEST_DATABASE_URL", "postgresql://rag:rag@localhost:5435/rag")


@pytest.fixture
def settings() -> Settings:
    """Fake models, a separate schema, and no .env file: fully offline and repeatable."""
    return Settings(
        _env_file=None,
        database_url=DATABASE_URL,
        db_schema="rag_test",
        llm_provider="fake",
        embedding_provider="fake",
        chunk_size=800,
        chunk_overlap=120,
        top_k=5,
        min_similarity=0.0,
        max_upload_mb=1,
    )


@pytest.fixture
def assistant(settings: Settings) -> Assistant:
    try:
        psycopg.connect(settings.database_url, connect_timeout=3).close()
    except psycopg.OperationalError:
        if os.environ.get("REQUIRE_DB"):
            raise
        pytest.skip("Postgres not running: docker compose up -d db")
    assistant = Assistant(settings)
    assistant.store.reset()
    assistant.setup()
    return assistant


def make_pdf(*pages: str) -> bytes:
    pdf = FPDF()
    pdf.set_font("helvetica", size=12)
    for text in pages:
        pdf.add_page()
        pdf.multi_cell(0, 8, text)
    buffer = io.BytesIO()
    pdf.output(buffer)
    return buffer.getvalue()
