from fastapi.testclient import TestClient

from api import server
from core.conversation import conversation_store


client = TestClient(server.app)


def setup_function():
    conversation_store.clear("api-test-session")


def test_homepage_is_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "SERYEN" in response.text


def test_health_endpoint_reports_assistant():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["assistant"] == "SERYEN"
    assert "model_loaded" in data


def test_chat_returns_reply_and_reuses_conversation(monkeypatch):
    seen_messages = []

    def fake_respond(messages):
        seen_messages.append(messages)
        return "Test response"

    monkeypatch.setattr(server, "respond", fake_respond)
    first = client.post("/chat", json={
        "message": "Hello",
        "conversation_id": "api-test-session",
    })
    second = client.post("/chat", json={
        "message": "Continue",
        "conversation_id": "api-test-session",
    })

    assert first.status_code == 200
    assert first.json()["reply"] == "Test response"
    assert first.json()["assistant"] == "SERYEN"
    assert second.status_code == 200
    assert len(seen_messages) == 2
    assert seen_messages[1][-2]["content"] == "Hello"


def test_blank_chat_message_is_rejected():
    response = client.post("/chat", json={"message": "   "})
    assert response.status_code == 422


def test_oversized_chat_message_returns_413():
    response = client.post("/chat", json={"message": "x" * 4001})
    assert response.status_code == 413


def test_model_failure_returns_safe_service_error(monkeypatch):
    def fail(_messages):
        raise RuntimeError("private internal detail")

    monkeypatch.setattr(server, "respond", fail)
    response = client.post("/chat", json={"message": "Hello"})
    assert response.status_code == 503
    assert "private internal detail" not in response.text


def test_conversation_delete_endpoint():
    conversation_store.add_exchange("api-test-session", "Hello", "Hi")
    response = client.delete("/conversations/api-test-session")
    assert response.status_code == 200
    assert response.json()["status"] == "cleared"
    assert len(conversation_store.get_messages("api-test-session")) == 1
