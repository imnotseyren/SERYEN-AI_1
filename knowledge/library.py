"""Persistent SQLite document library with source-attributed text retrieval."""
from __future__ import annotations
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "data" / "seryen_knowledge.db"
CATALOG_PATH = Path(__file__).with_name("catalog.json")


def _connect(db_path=None):
    path = Path(db_path) if db_path else DEFAULT_DB
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(path))
    db.row_factory = sqlite3.Row
    return db


def _chunks(text: str, size: int = 900, overlap: int = 120) -> list[str]:
    clean = re.sub(r"\s+", " ", text).strip()
    result, start = [], 0
    while start < len(clean):
        end = min(len(clean), start + size)
        if end < len(clean):
            boundary = clean.rfind(" ", start + size // 2, end)
            if boundary > start:
                end = boundary
        result.append(clean[start:end].strip())
        if end >= len(clean):
            break
        start = max(start + 1, end - overlap)
    return result


class KnowledgeLibrary:
    def __init__(self, db_path=None):
        self.db_path = Path(db_path) if db_path else DEFAULT_DB
        self._initialize()

    def _initialize(self):
        with _connect(self.db_path) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
                subject TEXT NOT NULL DEFAULT '', topic TEXT NOT NULL DEFAULT '',
                author TEXT NOT NULL DEFAULT '', publisher TEXT NOT NULL DEFAULT '',
                url TEXT NOT NULL DEFAULT '', published_year INTEGER,
                description TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
            db.execute("""CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                chunk_index INTEGER NOT NULL, content TEXT NOT NULL)""")
            db.execute("CREATE INDEX IF NOT EXISTS idx_chunks_document ON chunks(document_id)")
            db.execute("""CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER NOT NULL REFERENCES documents(id),
                subject TEXT NOT NULL, topic TEXT NOT NULL, title TEXT NOT NULL,
                summary TEXT NOT NULL DEFAULT '', learning_objectives TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
            try:
                db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(content, content='chunks', content_rowid='id')")
                db.execute("""CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN
                    INSERT INTO chunks_fts(rowid, content) VALUES (new.id, new.content); END""")
                db.execute("""CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN
                    INSERT INTO chunks_fts(chunks_fts, rowid, content) VALUES ('delete', old.id, old.content); END""")
                self._fts_available = True
            except sqlite3.OperationalError:
                self._fts_available = False

    def add_document(self, *, title, content, subject="", topic="", author="",
                     publisher="", url="", published_year=None, description=""):
        title, content = title.strip(), content.strip()
        if not title or not content:
            raise ValueError("A document title and non-empty content are required.")
        parts = _chunks(content)
        with _connect(self.db_path) as db:
            cursor = db.execute("""INSERT INTO documents
                (title, subject, topic, author, publisher, url, published_year, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (title, subject.strip(), topic.strip(), author.strip(), publisher.strip(),
                 url.strip(), published_year, description.strip()))
            doc_id = int(cursor.lastrowid)
            db.executemany("INSERT INTO chunks(document_id, chunk_index, content) VALUES (?, ?, ?)",
                           [(doc_id, i, part) for i, part in enumerate(parts)])
        return {"document_id": doc_id, "title": title, "chunks_created": len(parts)}

    def search(self, query: str, limit: int = 5) -> list[dict[str, Any]]:
        terms = re.findall(r"[A-Za-z0-9_]{2,}", query.lower())[:12]
        if not terms:
            return []
        limit = max(1, min(int(limit), 10))
        with _connect(self.db_path) as db:
            rows = []
            if self._fts_available:
                expression = " OR ".join('"' + term.replace('"', '""') + '"' for term in terms)
                try:
                    rows = db.execute("""SELECT c.content, d.id AS document_id, d.title,
                        d.subject, d.topic, d.author, d.publisher, d.url, d.published_year,
                        bm25(chunks_fts) AS score
                        FROM chunks_fts JOIN chunks c ON c.id = chunks_fts.rowid
                        JOIN documents d ON d.id = c.document_id
                        WHERE chunks_fts MATCH ? ORDER BY score LIMIT ?""",
                        (expression, limit)).fetchall()
                except sqlite3.OperationalError:
                    rows = []
            if not rows:
                clauses = " OR ".join("lower(c.content) LIKE ?" for _ in terms)
                params = [f"%{term}%" for term in terms] + [limit]
                rows = db.execute(f"""SELECT c.content, d.id AS document_id, d.title,
                    d.subject, d.topic, d.author, d.publisher, d.url, d.published_year, 0 AS score
                    FROM chunks c JOIN documents d ON d.id = c.document_id
                    WHERE {clauses} LIMIT ?""", params).fetchall()
        return [dict(row) for row in rows]

    def add_lesson(self, *, title, content, subject, topic, summary="", learning_objectives=None):
        if not subject.strip() or not topic.strip():
            raise ValueError("A lesson must belong to a subject and topic.")
        document = self.add_document(
            title=title, content=content, subject=subject, topic=topic,
            author="SERYEN AI", publisher="ORION",
            description=summary or "Structured lesson authored for the SERYEN knowledge library."
        )
        objectives = json.dumps(learning_objectives or [], ensure_ascii=False)
        with _connect(self.db_path) as db:
            cursor = db.execute("""INSERT INTO lessons
                (document_id, subject, topic, title, summary, learning_objectives)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (document["document_id"], subject.strip(), topic.strip(),
                 title.strip(), summary.strip(), objectives))
            lesson_id = int(cursor.lastrowid)
        return {"lesson_id": lesson_id, "document_id": document["document_id"],
                "title": title.strip(), "subject": subject.strip(), "topic": topic.strip()}

    def list_lessons(self, subject: str = "", topic: str = "") -> list[dict[str, Any]]:
        clauses, params = [], []
        if subject.strip():
            clauses.append("subject = ?")
            params.append(subject.strip())
        if topic.strip():
            clauses.append("topic = ?")
            params.append(topic.strip())
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        with _connect(self.db_path) as db:
            rows = db.execute("SELECT * FROM lessons" + where + " ORDER BY subject, topic, title", params).fetchall()
        results = []
        for row in rows:
            item = dict(row)
            item["learning_objectives"] = json.loads(item["learning_objectives"])
            results.append(item)
        return results

    def document_count(self):
        with _connect(self.db_path) as db:
            return int(db.execute("SELECT COUNT(*) FROM documents").fetchone()[0])

    @staticmethod
    def catalog():
        return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


knowledge_library = KnowledgeLibrary()
