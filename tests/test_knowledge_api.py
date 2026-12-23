from fastapi.testclient import TestClient

from api import server
from knowledge.library import KnowledgeLibrary

client = TestClient(server.app)


def test_knowledge_ingestion_search_and_chat_citations(tmp_path, monkeypatch):
    library = KnowledgeLibrary(tmp_path / "api-knowledge.db")
    monkeypatch.setattr(server, "knowledge_library", library)
    response = client.post("/knowledge/documents", json={
        "title": "Water Cycle Basics",
        "content": "Evaporation changes liquid water into water vapor. Condensation forms clouds.",
        "subject": "Science",
        "topic": "Earth Science",
        "author": "Test Author",
        "publisher": "Test Publisher",
        "url": "https://example.org/water-cycle",
        "published_year": 2025,
    })
    assert response.status_code == 200
    assert response.json()["chunks_created"] == 1

    search = client.get("/knowledge/search", params={"q": "evaporation water vapor"})
    assert search.status_code == 200
    assert search.json()["total_documents"] == 1
    assert search.json()["results"][0]["title"] == "Water Cycle Basics"

    seen = {}
    def fake_respond(messages):
        seen["last"] = messages[-1]["content"]
        return "Evaporation changes liquid water into vapor [1]."
    monkeypatch.setattr(server, "respond", fake_respond)

    chat = client.post("/chat", json={"message": "Explain evaporation"})
    assert chat.status_code == 200
    assert chat.json()["citations"][0]["title"] == "Water Cycle Basics"
    assert "[1]" in seen["last"]
    assert "Evaporation changes liquid water" in seen["last"]


def test_knowledge_catalog_endpoint():
    response = client.get("/knowledge/catalog")
    assert response.status_code == 200
    assert response.json()["subjects"]


def test_lesson_api_creates_and_lists_structured_lesson(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "knowledge_library", KnowledgeLibrary(tmp_path / "lesson-api.db"))
    created = client.post("/knowledge/lessons", json={
        "title": "Introduction to Fractions",
        "content": "A fraction represents part of a whole.",
        "subject": "Mathematics",
        "topic": "Number and Operations",
        "summary": "Learn what fractions represent.",
        "learning_objectives": ["Identify numerator and denominator"],
    })
    assert created.status_code == 200
    assert created.json()["title"] == "Introduction to Fractions"
    listed = client.get("/knowledge/lessons", params={"subject": "Mathematics"})
    assert listed.status_code == 200
    assert listed.json()["lessons"][0]["learning_objectives"] == [
        "Identify numerator and denominator"
    ]
