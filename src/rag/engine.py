"""
RAG Engine — the top-level orchestrator that ties retrieval + generation together.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import List

from src.rag.retriever import retrieve, RetrievedChunk
from src.rag.generator import generate_answer


@dataclass
class ChatResponse:
    """Complete response object returned to the API / frontend."""
    answer: str
    sources: List[dict]
    model: str
    latency_ms: float
    chunks_retrieved: int


def ask(question: str, *, top_k: int | None = None, chat_history: list[dict] | None = None) -> ChatResponse:
    """
    End-to-end RAG pipeline:
        1. Retrieve relevant chunks
        2. Generate grounded answer via Claude Haiku (with conversation memory)
        3. Return structured response with citations + latency
    """
    start = time.time()

    # Step 1: Retrieve
    chunks = retrieve(question, top_k=top_k)

    # Step 2: Generate (pass conversation history for memory)
    result = generate_answer(question, chunks, chat_history=chat_history)

    elapsed_ms = (time.time() - start) * 1000

    return ChatResponse(
        answer=result["answer"],
        sources=result["sources"],
        model=result["model"],
        latency_ms=round(elapsed_ms, 1),
        chunks_retrieved=len(chunks),
    )
