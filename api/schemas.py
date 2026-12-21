"""
SERYEN AI — API Schemas

Defines the structure and validation
of incoming and outgoing API data.
"""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Message received from an application."""

    message: str = Field(
        min_length=1,
        max_length=4000,
        description="The user's message."
    )


class ChatResponse(BaseModel):
    """Response returned by SERYEN."""

    ai_name: str
    response: str


class HealthResponse(BaseModel):
    """SERYEN server health information."""

    status: str
    model_ready: bool