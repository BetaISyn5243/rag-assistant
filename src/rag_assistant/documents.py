"""Turn an uploaded file into chunks that remember where they came from."""

import io
import re
from dataclasses import dataclass
from pathlib import PurePath

from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

SUPPORTED = {".pdf", ".md", ".markdown"}


class DocumentError(ValueError):
    """The file cannot be ingested."""


class UnsupportedType(DocumentError):
    pass


@dataclass(frozen=True)
class Section:
    text: str
    page: int | None = None
    heading: str | None = None


@dataclass(frozen=True)
class Chunk:
    content: str
    page: int | None
    heading: str | None


def load_sections(filename: str, data: bytes) -> list[Section]:
    suffix = PurePath(filename).suffix.lower()
    if suffix not in SUPPORTED:
        raise UnsupportedType(f"Unsupported file type '{suffix}'. Use PDF or Markdown.")
    sections = _pdf_sections(data) if suffix == ".pdf" else _markdown_sections(data)
    if not sections:
        raise DocumentError("No text found in the file (scanned PDFs need OCR first).")
    return sections


def _pdf_sections(data: bytes) -> list[Section]:
    try:
        pages = [page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages]
    except Exception as exc:  # pypdf raises many types on damaged or encrypted files
        raise DocumentError(f"Could not read the PDF: {exc}") from exc
    return [Section(_clean(text), page=n) for n, text in enumerate(pages, 1) if _clean(text)]


def _markdown_sections(data: bytes) -> list[Section]:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise DocumentError("Markdown files must be UTF-8.") from exc
    return _split_by_heading(_clean(text))


def _split_by_heading(text: str) -> list[Section]:
    """Split at #, ## and ### lines outside code fences, leaving the body untouched.

    LangChain's MarkdownHeaderTextSplitter strips indentation, which breaks code and YAML.
    """
    sections: list[Section] = []
    path: dict[int, str] = {}
    body: list[str] = []
    fence = None

    def flush() -> None:
        content = "\n".join(body).strip("\n")
        if content.strip():
            heading = " > ".join(path[level] for level in sorted(path))
            sections.append(Section(content, heading=heading or None))
        body.clear()

    for line in text.splitlines():
        marker = re.match(r"\s*(```|~~~)", line)
        if marker:
            fence = None if fence == marker[1] else fence or marker[1]
        title = None if fence else re.match(r"(#{1,3})\s+(.+)", line)
        if not title:
            body.append(line)
            continue
        flush()
        level = len(title[1])
        path = {k: v for k, v in path.items() if k < level}
        path[level] = title[2].strip()
    flush()
    return sections


def _clean(text: str) -> str:
    # Postgres text columns reject NUL bytes.
    return re.sub(r"[ \t]+\n", "\n", text.replace("\x00", "")).strip("\n ")


def chunk_sections(sections: list[Section], size: int, overlap: int) -> list[Chunk]:
    """Split inside each section, so a chunk never spans two pages or headings."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=overlap)
    return [
        Chunk(piece, section.page, section.heading)
        for section in sections
        for piece in splitter.split_text(section.text)
    ]
