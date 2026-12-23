"""FastAPI server for SERYEN AI.

This prototype is intended for local/private use. Add authentication and
rate limiting before exposing it to the public internet.
"""
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from api.schemas import ChatRequest, ChatResponse, HealthResponse
from config.settings import settings
from core.conversation import conversation_store
from core.identity import SERYEN_NAME, SERYEN_VERSION
from core.response_engine import respond
from models.model_loader import _model

app = FastAPI(title=SERYEN_NAME, version=SERYEN_VERSION)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8000", "http://localhost:8000"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health", response_model=HealthResponse)
def health():
    from models import model_loader
    return HealthResponse(
        status="ok",
        assistant=SERYEN_NAME,
        version=SERYEN_VERSION,
        model=settings.model_name,
        model_loaded=model_loader._model is not None,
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
        # Keep implementation details out of the client response.
        raise HTTPException(
            status_code=503,
            detail="SERYEN could not load or run its language model. Check the server logs.",
        ) from exc

    conversation_store.add_exchange(conversation_id, message, reply)
    return ChatResponse(
        conversation_id=conversation_id,
        reply=reply,
        model=settings.model_name,
    )


@app.delete("/conversations/{conversation_id}")
def clear_conversation(conversation_id: str):
    conversation_store.clear(conversation_id)
    return {"status": "cleared", "conversation_id": conversation_id}


@app.get("/")
def root():
    return {
        "name": SERYEN_NAME,
        "motto": "Beyond Answers. Towards Understanding.",
        "version": SERYEN_VERSION,
        "docs": "/docs",
        "health": "/health",
    }
