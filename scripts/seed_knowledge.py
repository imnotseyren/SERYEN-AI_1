"""Load the original SERYEN starter pack into the local knowledge database."""
from __future__ import annotations
import json
from pathlib import Path

from knowledge.library import KnowledgeLibrary

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "knowledge" / "starter_pack.json"


def seed(library: KnowledgeLibrary | None = None) -> dict[str, int]:
    library = library or KnowledgeLibrary()
    pack = json.loads(PACK.read_text(encoding="utf-8"))
    existing = {item["title"] for item in library.list_lessons()}
    added = skipped = 0
    for item in pack["lessons"]:
        if item["title"] in existing:
            skipped += 1
            continue
        library.add_lesson(
            title=item["title"],
            content=item["content"],
            subject=item["subject"],
            topic=item["topic"],
            summary=item["summary"],
            learning_objectives=item["learning_objectives"],
        )
        existing.add(item["title"])
        added += 1
    return {"added": added, "skipped": skipped, "pack_lessons": len(pack["lessons"])}


if __name__ == "__main__":
    result = seed()
    print("SERYEN starter pack:", result)
