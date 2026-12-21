
"""
SERYEN AI — API Server
"""

from contextlib import asynccontextmanager
from threading import Lock

from fastapi import FastAPI, HTTPException

from core.identity import AI_NAME
from core.response_engine import (
    get_system_prompt,
    prepare_user_message,
)

from models.model_loader import (
    load_model,
    generate_response,
)

from models.model_config import GENERATION_SETTINGS

from api.schemas import (
    ChatRequest,
    ChatResponse,
    HealthResponse,
)

from config.settings import (
    APP_VERSION,
    MOTTO,
    MAX_MESSAGE_LENGTH,
)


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
        print(f"{AI_NAME} is ready!")

    except Exception as error:
        print(f"Model loading failed: {error}")
        model_ready = False

    yield

    model_ready = False
    tokenizer = None
    model = None


# =====================================================
# APPLICATION
# =====================================================

app = FastAPI(
    title=f"{AI_NAME} API",
    description=MOTTO,
    version=APP_VERSION,
    lifespan=lifespan,
)


# =====================================================
# HOME
# =====================================================

@app.get("/")
def home():
    return {
        "name": AI_NAME,
        "version": APP_VERSION,
        "motto": MOTTO,
        "status": "online",
        "model_ready": model_ready,
    }


# =====================================================
# HEALTH
# =====================================================

@app.get("/health", response_model=HealthResponse)
def health():

    return HealthResponse(
        status="healthy" if model_ready else "not_ready",
        model_ready=model_ready,
    )


# =====================================================
# CHAT
# =====================================================

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    if not model_ready:
        raise HTTPException(
            status_code=503,
            detail="SERYEN's model is not ready."
        )

    if len(request.message) > MAX_MESSAGE_LENGTH:
        raise HTTPException(
            status_code=413,
            detail="Message is too long."
        )

    try:
        message = prepare_user_message(
            request.message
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

    except (ValueError, TypeError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="SERYEN encountered an internal error."
        )
