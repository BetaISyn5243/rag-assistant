"""Command line interface: ingest, ask, search, list, reset, serve."""

import argparse
import sys
from collections import Counter
from pathlib import Path

from .config import Settings
from .documents import SUPPORTED, DocumentError
from .service import Assistant
from .store import EmbeddingMismatch


def _files(paths: list[str]) -> list[Path]:
    found: list[Path] = []
    for path in map(Path, paths):
        if path.is_dir():
            found += sorted(p for p in path.rglob("*") if p.suffix.lower() in SUPPORTED)
        else:
            found.append(path)
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rag", description="RAG document assistant")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("ingest", help="add files or folders").add_argument("paths", nargs="+")
    for name in ("ask", "search"):
        sub = commands.add_parser(name)
        sub.add_argument("question")
        sub.add_argument("--mode", choices=["vector", "keyword", "hybrid"], default="hybrid")
    commands.add_parser("list", help="show indexed documents")
    commands.add_parser("reset", help="delete the whole index")
    serve = commands.add_parser("serve", help="run the API and web UI")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)

    if args.command == "serve":
        import uvicorn

        uvicorn.run("rag_assistant.api:create_app", factory=True, host=args.host, port=args.port)
        return 0

    try:
        return _run(args)
    except _backend_errors() as exc:
        # Database down, Ollama not running, model not pulled, wrong embedding model.
        lines = str(exc).strip().splitlines() or [type(exc).__name__]
        print(f"error: {lines[0]}", file=sys.stderr)
        return 1


def _backend_errors() -> tuple[type[Exception], ...]:
    import httpx
    import ollama
    import openai
    import psycopg

    return (
        psycopg.OperationalError,
        httpx.HTTPError,
        ConnectionError,
        ollama.ResponseError,
        openai.OpenAIError,
        EmbeddingMismatch,
    )


def _run(args: argparse.Namespace) -> int:
    assistant = Assistant(Settings())
    if args.command == "reset":
        assistant.store.reset()
        print("Index deleted.")
    elif args.command == "ingest":
        failed = 0
        files = _files(args.paths)
        # Documents are identified by file name, so the second would replace the first.
        repeated = [name for name, count in Counter(p.name for p in files).items() if count > 1]
        if repeated:
            print(f"Duplicate file names, nothing ingested: {', '.join(repeated)}", file=sys.stderr)
            return 1
        for path in files:
            try:
                result = assistant.ingest(path.name, path.read_bytes())
            except (DocumentError, OSError) as exc:
                print(f"FAILED {path}: {exc}", file=sys.stderr)
                failed += 1
                continue
            state = "unchanged" if result.skipped else "indexed"
            print(f"{state:9} {result.filename} ({result.chunks} chunks)")
        if not files:
            print("No PDF or Markdown files found.", file=sys.stderr)
        return 1 if failed or not files else 0
    elif args.command == "list":
        assistant.setup()
        for doc in assistant.store.list_documents():
            print(f"{doc['id']:4}  {doc['filename']}  ({doc['chunks']} chunks)")
    elif args.command == "search":
        for rank, hit in enumerate(assistant.search(args.question, args.mode).hits, 1):
            where = f"p.{hit.page}" if hit.page else hit.heading or ""
            print(f"{rank}. {hit.score:.4f}  {hit.filename}  {where}")
            print(f"   {' '.join(hit.content.split())[:150]}")
    else:
        answer = assistant.ask(args.question, args.mode)
        print(answer.text)
        for c in answer.citations:
            where = f", page {c.page}" if c.page else f", {c.heading}" if c.heading else ""
            print(f"  [{c.number}] {c.filename}{where}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
