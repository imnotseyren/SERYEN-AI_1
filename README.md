# SERYEN AI

**Beyond Answers. Towards Understanding.**

SERYEN is an independent AI assistant developed by **ORION**. Its purpose is to support structured learning, educational excellence, reasoning, research, and deeper understanding.

The current application milestone provides a Python/FastAPI chat service, a browser interface, session-based conversation context, and a lazily loaded Qwen3-0.6B language model. Qwen is the underlying model—not SERYEN's identity.

## Requirements

- Python 3.10+
- Internet access for the first model download
- RAM and storage sufficient for the selected language model
- CPU is supported; a compatible CUDA GPU can accelerate inference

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

Open http://127.0.0.1:8000. The first chat request downloads and loads the model. API documentation is available at http://127.0.0.1:8000/docs.

## Configuration

Environment variables:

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
- `POST /chat` — send a message; optionally include a `conversation_id`
- `DELETE /conversations/{conversation_id}` — clear a session

## Important deployment note

This is an early development build. Conversation history is held in memory and is lost when the server restarts. The prototype does not yet include authentication, persistent storage, rate limiting, or public-deployment hardening. Keep it on localhost or a trusted private environment until those protections are implemented.

## Identity

- Name: **SERYEN**
- Developer: **ORION**
- Version: **1.0.0**
- Motto: **Beyond Answers. Towards Understanding.**
