
"""
SERYEN AI — API Server

Provides endpoints for external applications
to communicate with SERYEN.
"""

from contextlib import asynccontextmanager
from threading import Lock

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from core.identity import AI_NAME, MOTTO
from core.response_engine import (
    get_system_prompt,
    prepare_user_message,
)

from models.model_loader import (
    load_model,
    generate_response,
)

from models.model_config import GENERATION_SETTINGS


# =====================================================
# MODEL STATE
# =====================================================

tokenizer = None
model = None
model_ready = False

model_lock = Lock()


# =====================================================
# APPLICATION LIFECYCLE
# =====================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    global tokenizer, model, model_ready

    print(f"Starting {AI_NAME}...")

    try:
        tokenizer, model = load_model()
        model_ready = True
        print(f"{AI_NAME} is ready.")

    except Exception as error:
        print(f"Model loading failed: {error}")
        model_ready = False

    yield

    model_ready = False
    tokenizer = None
    model = None

    print(f"{AI_NAME} has stopped.")


# =====================================================
# FASTAPI APPLICATION
# =====================================================

app = FastAPI(
    title="SERYEN AI API",
    description="API for the independent SERYEN AI system.",
    version="0.1.0",
    lifespan=lifespan,
)


# =====================================================
# REQUEST AND RESPONSE MODELS
# =====================================================

class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=4000
    )


class ChatResponse(BaseModel):
    ai_name: str
    response: str


# =====================================================
# HEALTH CHECK
# =====================================================

@app.get("/")
def home():
    return {
        "name": AI_NAME,
        "motto": MOTTO,
        "status": "online",
        "model_ready": model_ready,
    }


@app.get("/health")
def health():
    return {
        "status": "healthy" if model_ready else "not_ready",
        "model_ready": model_ready,
    }


# =====================================================
# CHAT ENDPOINT
# =====================================================

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    if not model_ready:
        raise HTTPException(
            status_code=503,
            detail="SERYEN's model is not ready."
        )

    try:
        message = prepare_user_message(request.message)

    except (ValueError, TypeError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    conversation = [
        {
            "role": "system",
            "content": get_system_prompt(),
        },
        {
            "role": "user",
            "content": message,
        },
    ]

    prompt = tokenizer.apply_chat_template(
        conversation,
        tokenize=False,
        add_generation_prompt=True,
    )

    try:
        with model_lock:
            response = generate_response(
                tokenizer,
                model,
                prompt,
                GENERATION_SETTINGS,
            )

        return ChatResponse(
            ai_name=AI_NAME,
            response=response,
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="SERYEN encountered an internal error."
        )
