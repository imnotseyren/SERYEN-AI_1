"""Validated request and response models."""
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    conversation_id: str | None = Field(default=None, max_length=80)


class ChatResponse(BaseModel):
    conversation_id: str
    reply: str
    model: str
    assistant: str = "SERYEN"


class HealthResponse(BaseModel):
    status: str
    assistant: str
    version: str
    model: str
    model_loaded: bool
