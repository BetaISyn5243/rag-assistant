import pytest
from fastapi.testclient import TestClient

from rag_assistant.api import create_app
from rag_assistant.service import Assistant


@pytest.fixture
def client(assistant: Assistant) -> TestClient:
    return TestClient(create_app(assistant), base_url="http://localhost")


def upload(client: TestClient, name: str, data: bytes):
    return client.post("/documents", files={"file": (name, data)})


def test_upload_ask_delete(client: TestClient):
    response = upload(client, "leave.md", b"# Leave\nEmployees get 27 days of holiday.")
    assert response.status_code == 201
    assert response.json() == {"filename": "leave.md", "chunks": 1, "skipped": False}

    body = client.post("/ask", json={"question": "How many days of holiday?"}).json()
    assert body["found"] and body["citations"][0]["filename"] == "leave.md"

    document_id = client.get("/documents").json()[0]["id"]
    assert client.delete(f"/documents/{document_id}").status_code == 204
    assert client.delete(f"/documents/{document_id}").status_code == 404
    assert client.post("/ask", json={"question": "holiday?"}).json()["found"] is False


@pytest.mark.parametrize(
    ("name", "data", "status"),
    [("a.exe", b"x", 415), ("a.md", b"   ", 422), ("a.md", b"x" * (1024 * 1024 + 1), 413)],
)
def test_bad_uploads(client: TestClient, name: str, data: bytes, status: int):
    assert upload(client, name, data).status_code == status


def test_empty_question_is_rejected(client: TestClient):
    assert client.post("/ask", json={"question": ""}).status_code == 422


def test_database_down_gives_503(settings):
    settings.database_url = "postgresql://rag:rag@127.0.0.1:1/rag"
    response = TestClient(create_app(Assistant(settings)), base_url="http://localhost").get(
        "/documents"
    )
    assert response.status_code == 503
    assert "rag:rag" not in response.text


def test_index_page_is_served(settings):
    response = TestClient(create_app(Assistant(settings)), base_url="http://localhost").get("/")
    assert "<title>rag-assistant</title>" in response.text


def test_cross_origin_and_foreign_host_are_refused(client: TestClient):
    files = {"file": ("a.md", b"text")}
    foreign = client.post("/documents", files=files, headers={"Origin": "http://evil.example"})
    assert foreign.status_code == 403
    assert client.get("/documents", headers={"Host": "evil.example"}).status_code == 400
    own = client.post("/documents", files=files, headers={"Origin": "http://localhost"})
    assert own.status_code == 201


def test_server_recovers_after_reset(client: TestClient, assistant: Assistant):
    assistant.store.reset()
    assert client.get("/documents").status_code == 503
    assert client.get("/documents").json() == []


def test_awkward_input_is_not_a_server_error(client: TestClient):
    body = b'{"question": "\\ud800"}'
    response = client.post("/ask", content=body, headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    assert upload(client, "n" * 300 + ".md", b"text").status_code == 422
