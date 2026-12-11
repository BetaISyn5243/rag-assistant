import pytest
from conftest import make_pdf

from rag_assistant.documents import (
    DocumentError,
    Section,
    UnsupportedType,
    chunk_sections,
    load_sections,
)


def test_markdown_sections_keep_heading_path():
    sections = load_sections("a.md", b"# Manual\nIntro.\n## Battery\nLasts two years.\n")
    assert [(s.heading, s.text) for s in sections] == [
        ("Manual", "Intro."),
        ("Manual > Battery", "Lasts two years."),
    ]


def test_markdown_keeps_indentation_and_ignores_headings_in_code():
    code = "```python\n# not a heading\ndef f():\n    return 1\n```"
    sections = load_sections("a.md", f"# T\n{code}\n".encode())
    assert [(s.heading, s.text) for s in sections] == [("T", code)]


def test_pdf_sections_keep_page_numbers():
    sections = load_sections("a.PDF", make_pdf("first page", "second page"))
    assert [(s.page, s.text) for s in sections] == [(1, "first page"), (2, "second page")]


@pytest.mark.parametrize(
    ("name", "data"),
    [("a.pdf", b"not a pdf"), ("a.md", b""), ("a.md", b"\xff\xfe\x00bad"), ("a.pdf", make_pdf(""))],
)
def test_unreadable_or_empty_files_are_rejected(name, data):
    with pytest.raises(DocumentError):
        load_sections(name, data)


def test_unsupported_type():
    with pytest.raises(UnsupportedType):
        load_sections("a.docx", b"x")


def test_chunks_respect_size_and_never_cross_sections():
    sections = [Section("alpha " * 100, page=1), Section("beta " * 10, page=2)]
    chunks = chunk_sections(sections, size=100, overlap=20)
    assert all(len(c.content) <= 100 for c in chunks)
    assert all(("beta" in c.content) == (c.page == 2) for c in chunks)
