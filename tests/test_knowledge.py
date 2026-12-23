import pytest

from knowledge.library import KnowledgeLibrary


def test_document_ingestion_and_search(tmp_path):
    library = KnowledgeLibrary(tmp_path / "knowledge.db")
    created = library.add_document(
        title="Introduction to Plate Tectonics",
        content="Earth's lithosphere is divided into tectonic plates. These plates move slowly over the mantle.",
        subject="Science",
        topic="Earth Science",
        author="Test Author",
        publisher="Test Publisher",
        url="https://example.org/plate-tectonics",
        published_year=2025,
    )
    assert created["chunks_created"] == 1
    assert library.document_count() == 1
    results = library.search("tectonic plates mantle")
    assert results
    assert results[0]["title"] == "Introduction to Plate Tectonics"
    assert results[0]["url"] == "https://example.org/plate-tectonics"


def test_empty_document_is_rejected(tmp_path):
    library = KnowledgeLibrary(tmp_path / "knowledge.db")
    with pytest.raises(ValueError):
        library.add_document(title="Empty", content="  ")


def test_catalog_has_structured_subjects():
    catalog = KnowledgeLibrary.catalog()
    assert catalog["subjects"]
    assert any(subject["name"] == "Mathematics" for subject in catalog["subjects"])


def test_lesson_is_structured_and_searchable(tmp_path):
    library = KnowledgeLibrary(tmp_path / "lessons.db")
    lesson = library.add_lesson(
        title="The Water Cycle",
        content="The water cycle includes evaporation, condensation, and precipitation.",
        subject="Science",
        topic="Earth Science",
        summary="An introduction to the movement of water through Earth's systems.",
        learning_objectives=["Name the main stages", "Explain evaporation"],
    )
    assert lesson["subject"] == "Science"
    assert lesson["topic"] == "Earth Science"
    listed = library.list_lessons(subject="Science")
    assert listed[0]["learning_objectives"] == ["Name the main stages", "Explain evaporation"]
    assert library.search("condensation precipitation")[0]["title"] == "The Water Cycle"
