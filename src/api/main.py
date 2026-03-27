"""
FastAPI backend — exposes the RAG engine via REST endpoints.

Run with:
    uvicorn src.api.main:app --reload --port 8000
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from src.config import APP_NAME, APP_DESCRIPTION
from src.api.models import (
    ChatRequest,
    ChatResponse as ChatResponseModel,
    HealthResponse,
    SourceInfo,
)
from src.rag.engine import ask


app = FastAPI(
    title=APP_NAME,
    description=APP_DESCRIPTION,
    version="1.0.0",
)

# Allow Streamlit (or any frontend) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(status="ok", app_name=APP_NAME)


@app.post("/chat", response_model=ChatResponseModel)
async def chat(request: ChatRequest):
    """
    Ask Virtual Shailza a question.

    The RAG engine retrieves relevant portfolio documents and generates
    a grounded answer using Claude Haiku with citations.
    """
    try:
        # Convert chat history to dicts for the engine
        history = [{"role": m.role, "content": m.content} for m in request.chat_history]
        result = ask(request.question, top_k=request.top_k, chat_history=history)
        return ChatResponseModel(
            answer=result.answer,
            sources=[
                SourceInfo(**s) for s in result.sources
            ],
            model=result.model,
            latency_ms=result.latency_ms,
            chunks_retrieved=result.chunks_retrieved,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


STARTER_QUESTIONS = [
    "What is your professional background?",
    "Tell me about your experience as a Product Manager at UKG.",
    "What AI/ML skills do you have?",
    "Describe a time you influenced stakeholders without authority.",
    "What was your most impactful project?",
    "What tools and technologies are you proficient in?",
]


@app.get("/starter-questions")
async def get_starter_questions():
    """Return suggested starter questions for the chat UI."""
    return {"questions": STARTER_QUESTIONS}
