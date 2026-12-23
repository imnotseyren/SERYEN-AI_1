"""Validated request and response models."""
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    conversation_id: str | None = Field(default=None, max_length=80)


class Citation(BaseModel):
    document_id: int
    title: str
    subject: str = ""
    topic: str = ""
    author: str = ""
    publisher: str = ""
    url: str = ""
    published_year: int | None = None


class ChatResponse(BaseModel):
    conversation_id: str
    reply: str
    model: str
    assistant: str = "SERYEN"
    citations: list[Citation] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: str
    assistant: str
    version: str
    model: str
    model_loaded: bool


class KnowledgeDocumentRequest(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    content: str = Field(min_length=1, max_length=1000000)
    subject: str = Field(default="", max_length=120)
    topic: str = Field(default="", max_length=160)
    author: str = Field(default="", max_length=200)
    publisher: str = Field(default="", max_length=200)
    url: str = Field(default="", max_length=2048)
    published_year: int | None = Field(default=None, ge=1000, le=2200)
    description: str = Field(default="", max_length=1000)


class KnowledgeSearchResponse(BaseModel):
    query: str
    results: list[dict]
    total_documents: int


class KnowledgeLessonRequest(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    content: str = Field(min_length=1, max_length=100000)
    subject: str = Field(min_length=1, max_length=120)
    topic: str = Field(min_length=1, max_length=160)
    summary: str = Field(default="", max_length=1000)
    learning_objectives: list[str] = Field(default_factory=list, max_length=12)
