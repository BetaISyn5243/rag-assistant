"""HTTP API and the single-page demo UI."""

import logging
from dataclasses import asdict
from pathlib import Path
from urllib.parse import urlsplit

import httpx
import openai
import psycopg
from fastapi import FastAPI, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from .config import Settings
from .documents import DocumentError, UnsupportedType
from .retrieval import Mode
from .service import Assistant
from .store import EmbeddingMismatch

INDEX = Path(__file__).parent / "static" / "index.html"
log = logging.getLogger(__name__)


class Query(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    mode: Mode = "hybrid"


def create_app(assistant: Assistant | None = None) -> FastAPI:
    app = FastAPI(title="rag-assistant")
    assistant = assistant or Assistant(Settings())

    @app.middleware("http")
    async def same_origin_writes(request: Request, call_next):
        # A multipart POST needs no CORS preflight, so any web page could upload here.
        origin = request.headers.get("origin")
        if (
            request.method not in ("GET", "HEAD", "OPTIONS")
            and origin
            and urlsplit(origin).netloc != request.headers.get("host")
        ):
            return JSONResponse({"detail": "Cross-origin request refused."}, status_code=403)
        return await call_next(request)

    app.add_middleware(TrustedHostMiddleware, allowed_hosts=assistant.settings.allowed_hosts)

    @app.exception_handler(RequestValidationError)
    def invalid(request: Request, exc: RequestValidationError) -> JSONResponse:
        # The default handler echoes the input, which crashes on a lone surrogate.
        errors = [{"loc": e["loc"], "msg": e["msg"]} for e in exc.errors()]
        return JSONResponse({"detail": errors}, status_code=422)

    @app.exception_handler(psycopg.errors.UndefinedTable)
    def reset_underneath(request: Request, exc: Exception) -> JSONResponse:
        assistant.invalidate()
        return JSONResponse({"detail": "The index was reset. Try again."}, status_code=503)

    def unavailable(request: Request, exc: Exception) -> JSONResponse:
        log.error("Backend unavailable: %r", exc)
        return JSONResponse(
            {"detail": f"A backend is unavailable ({type(exc).__name__}). Check the server log."},
            status_code=503,
        )

    # Database down, Ollama not running, model not pulled, bad API key.
    from ollama import ResponseError

    for error in (
        psycopg.OperationalError,
        httpx.HTTPError,
        ConnectionError,
        ResponseError,
        openai.OpenAIError,
    ):
        app.add_exception_handler(error, unavailable)

    @app.exception_handler(EmbeddingMismatch)
    def mismatch(request: Request, exc: EmbeddingMismatch) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=409)

    @app.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(INDEX)

    @app.get("/health")
    def health() -> dict:
        assistant.setup()
        return {"status": "ok", "documents": len(assistant.store.list_documents())}

    @app.get("/documents")
    def documents() -> list[dict]:
        assistant.setup()
        return assistant.store.list_documents()

    @app.post("/documents", status_code=201)
    def upload(file: UploadFile) -> dict:
        limit = assistant.settings.max_upload_mb * 1024 * 1024
        data = file.file.read(limit + 1)
        if len(data) > limit:
            raise HTTPException(413, f"File is larger than {assistant.settings.max_upload_mb} MB.")
        try:
            return asdict(assistant.ingest(file.filename or "", data))
        except UnsupportedType as exc:
            raise HTTPException(415, str(exc)) from exc
        except DocumentError as exc:
            raise HTTPException(422, str(exc)) from exc

    @app.delete("/documents/{document_id}", status_code=204)
    def delete(document_id: int) -> None:
        assistant.setup()
        if not assistant.store.delete_document(document_id):
            raise HTTPException(404, "No such document.")

    @app.post("/search")
    def search(query: Query) -> dict:
        return asdict(assistant.search(query.question, query.mode))

    @app.post("/ask")
    def ask(query: Query) -> dict:
        return asdict(assistant.ask(query.question, query.mode))

    return app
