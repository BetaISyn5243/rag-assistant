from rag_assistant.cli import main


def test_duplicate_file_names_are_refused(tmp_path, capsys, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "fake")
    monkeypatch.setenv("EMBEDDING_PROVIDER", "fake")
    for folder in ("a", "b"):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "readme.md").write_text("text")
    # Returns before touching the database.
    assert main(["ingest", str(tmp_path)]) == 1
    assert "Duplicate file names" in capsys.readouterr().err
