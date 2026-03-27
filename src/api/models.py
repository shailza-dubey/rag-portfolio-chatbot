"""
Pydantic models for API request / response schemas.
"""

from __future__ import annotations

from pydantic import BaseModel, Field
from typing import List, Optional


class ChatMessage(BaseModel):
    """A single message in the conversation."""
    role: str = Field(..., description="'user' or 'assistant'")
    content: str


class ChatRequest(BaseModel):
    """Incoming chat question."""
    question: str = Field(..., min_length=1, max_length=2000, description="The user's question")
    top_k: Optional[int] = Field(None, ge=1, le=20, description="Number of chunks to retrieve")
    chat_history: List[ChatMessage] = Field(default_factory=list, description="Recent conversation history for context")


class SourceInfo(BaseModel):
    """A cited source document."""
    source: str
    title: str
    category: str


class ChatResponse(BaseModel):
    """Outgoing chat answer with citations."""
    answer: str
    sources: List[SourceInfo]
    model: str
    latency_ms: float
    chunks_retrieved: int


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "ok"
    app_name: str
    version: str = "1.0.0"
