
"""
SERYEN AI — API Schemas

Defines incoming requests and outgoing responses.
"""

from typing import Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Message received from an application."""

    message: str = Field(
        min_length=1,
        max_length=4000,
        description="The user's message."
    )

    conversation_id: Optional[str] = Field(
        default=None,
        max_length=100,
        description="Existing conversation ID, if available."
    )


class ChatResponse(BaseModel):
    """Response returned by SERYEN."""

    ai_name: str
    response: str
    conversation_id: str


class HealthResponse(BaseModel):
    """SERYEN server health information."""

    status: str
    model_ready: bool
