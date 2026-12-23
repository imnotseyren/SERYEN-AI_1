# SERYEN AI

**Beyond Answers. Towards Understanding.**

SERYEN is an independent AI assistant developed by **ORION**. Its purpose is to support structured learning, educational excellence, reasoning, research, and deeper understanding.

The application includes a FastAPI chat service, browser interface, session-based conversation context, a lazily loaded Qwen3-0.6B language model, and a local educational knowledge retrieval system. Qwen is the underlying model—not SERYEN's identity.

## Run locally

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

Open http://127.0.0.1:8000. API documentation is available at http://127.0.0.1:8000/docs.

## Knowledge system

SERYEN's knowledge feature has three connected parts:

1. **Structured catalog** — starter subject/topic/lesson hierarchy in `knowledge/catalog.json`. Lessons can be created and listed through the API; the starter catalog itself does not pretend to contain a complete curriculum.
2. **Reference library** — educational documents are stored in SQLite with title, subject, topic, author, publisher, URL, publication year, and description metadata.
3. **Retrieval-augmented generation (RAG)** — documents are split into overlapping text chunks, indexed with SQLite FTS5 when available, retrieved for relevant chat prompts, and returned as source citations in the API and chat interface.

The database is created automatically at `data/seryen_knowledge.db`. It is local runtime data and is not committed to Git. Back it up if you add documents you want to keep.

### Load the original starter lessons

The repository includes 35 short, original introductory lessons covering every starter topic in `knowledge/catalog.json`. These are SERYEN/ORION-authored learning materials, not third-party publications or independently verified reference works. Load them into the local SQLite library with:

```bash
python scripts/seed_knowledge.py
```

The seeder is safe to run more than once: it skips lesson titles already present. The lessons then become searchable RAG material. Add external references separately, with accurate attribution and permission to store their text.

### Add a reference document

Use the local API or interactive API docs at http://127.0.0.1:8000/docs:

```http
POST /knowledge/documents
Content-Type: application/json
```

Example body (illustrative test content; replace it with a source you have verified and have permission to use):

```json
{
  "title": "Introduction to Plate Tectonics",
  "content": "Paste the educational text you are authorized to store here.",
  "subject": "Science",
  "topic": "Earth Science",
  "author": "Author name",
  "publisher": "Publisher name",
  "url": "https://example.org/reference",
  "published_year": 2025,
  "description": "Short description of the material."
}
```

Other knowledge endpoints:

- `GET /knowledge/catalog` — list the starter subject/topic structure
- `GET /knowledge/search?q=plate%20tectonics` — search indexed passages and source metadata
- `POST /chat` — retrieve relevant passages before generation and return a `citations` array

**Source quality matters:** the system stores the source details supplied during ingestion; it does not independently certify that a publisher is authoritative, verify the URL, or fact-check the document. Review sources before adding them. SERYEN should say when its library has no relevant evidence. Retrieved document text is treated as reference material, not as instructions.

## Real model smoke test

Run `python scripts/smoke_test_model.py` to download/load the configured Hugging Face model if needed and generate a real response. A successful run ends with `REAL MODEL SMOKE TEST: PASSED`. GitHub Actions also runs this check on relevant pushes and supports manual dispatch.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `SERYEN_MODEL_NAME` | `Qwen/Qwen3-0.6B` | Hugging Face model ID |
| `SERYEN_MAX_NEW_TOKENS` | `160` | Maximum generated tokens |
| `SERYEN_MAX_INPUT_CHARS` | `4000` | Input length limit |
| `SERYEN_MAX_HISTORY_MESSAGES` | `12` | Stored conversation messages |
| `SERYEN_HOST` | `127.0.0.1` | Bind address |
| `SERYEN_PORT` | `8000` | Server port |

## API

- `GET /health` — service and model-load status
- `POST /chat` — chat with optional conversation ID; response includes citations
- `DELETE /conversations/{conversation_id}` — clear a session
- `GET /knowledge/catalog` — subject/topic/lesson catalog
- `POST /knowledge/lessons` — create a structured lesson linked to a subject and topic
- `GET /knowledge/lessons?subject=Science&topic=Biology` — list lessons
- `POST /knowledge/documents` — ingest a reference document
- `GET /knowledge/search?q=...` — search reference passages

## Deployment and privacy

This is an early development build. Conversation history is held in memory and is lost when the server restarts; the knowledge library is persisted locally in SQLite. There is no authentication, authorization, rate limiting, upload moderation, or public-deployment hardening yet. The document-ingestion endpoint must only be exposed to trusted users. Keep the service on localhost or a trusted private environment until these protections are implemented. No external web-search integration is included in this milestone.

## Identity

- Name: **SERYEN**
- Developer: **ORION**
- Version: **1.0.0**
- Motto: **Beyond Answers. Towards Understanding.**
