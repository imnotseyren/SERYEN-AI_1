"""FastAPI server and same-origin web interface for SERYEN AI."""
import logging
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.schemas import ChatRequest, ChatResponse, HealthResponse
from config.settings import settings
from core.conversation import conversation_store
from core.identity import SERYEN_NAME, SERYEN_VERSION
from core.response_engine import is_model_loaded, respond

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"

app = FastAPI(title=SERYEN_NAME, version=SERYEN_VERSION)
app.mount("/assets", StaticFiles(directory=str(FRONTEND)), name="assets")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(FRONTEND / "index.html")


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(
        status="ok",
        assistant=SERYEN_NAME,
        version=SERYEN_VERSION,
        model=settings.model_name,
        model_loaded=is_model_loaded(),
    )


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest):
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="Message cannot be blank.")
    if len(message) > settings.max_input_chars:
        raise HTTPException(status_code=413, detail="Message is too long.")

    conversation_id = payload.conversation_id or str(uuid4())
    messages = conversation_store.get_messages(conversation_id)
    messages.append({"role": "user", "content": message})

    try:
        reply = respond(messages)
    except Exception as exc:
        logger.exception("SERYEN response generation failed")
        raise HTTPException(
            status_code=503,
            detail="SERYEN could not load or run its language model. Check the server logs.",
        ) from exc

    conversation_store.add_exchange(conversation_id, message, reply)
    return ChatResponse(conversation_id=conversation_id, reply=reply, model=settings.model_name)


@app.delete("/conversations/{conversation_id}")
def clear_conversation(conversation_id: str):
    conversation_store.clear(conversation_id)
    return {"status": "cleared", "conversation_id": conversation_id}
