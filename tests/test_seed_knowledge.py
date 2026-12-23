import json
from pathlib import Path

from knowledge.library import KnowledgeLibrary
from scripts.seed_knowledge import seed


def test_starter_pack_seeds_all_catalog_topics_idempotently(tmp_path):
    library = KnowledgeLibrary(tmp_path / "seed.db")
    first = seed(library)
    second = seed(library)
    pack = json.loads((Path(__file__).resolve().parents[1] / "knowledge" / "starter_pack.json").read_text())
    assert first["added"] == len(pack["lessons"])
    assert second["added"] == 0
    assert second["skipped"] == len(pack["lessons"])
    assert len(library.list_lessons()) == len(pack["lessons"])
    assert library.document_count() == len(pack["lessons"])
