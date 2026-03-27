"""
Generator — sends retrieved context + user question to Claude Haiku
and returns a grounded answer.
"""

from __future__ import annotations

from anthropic import Anthropic

from src.config import ANTHROPIC_API_KEY, ANTHROPIC_MODEL
from src.rag.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from src.rag.retriever import RetrievedChunk


def _build_context_block(chunks: list[RetrievedChunk]) -> str:
    """Format retrieved chunks into a numbered context block for the prompt."""
    if not chunks:
        return "(No relevant documents found.)"

    parts: list[str] = []
    for i, chunk in enumerate(chunks, 1):
        header = (
            f"[Source {i}] {chunk.source}\n"
            f"Category: {chunk.category} | Section: {chunk.section_heading}"
        )
        parts.append(f"{header}\n{chunk.content}")

    return "\n\n---\n\n".join(parts)


def generate_answer(
    question: str,
    chunks: list[RetrievedChunk],
    *,
    chat_history: list[dict] | None = None,
    model: str | None = None,
    max_tokens: int = 1024,
) -> dict:
    """
    Generate a grounded answer using Claude Haiku.

    Args:
        chat_history: list of {"role": ..., "content": ...} from the conversation
                      so Claude can maintain conversational context.

    Returns:
        {
            "answer": str,
            "sources": [{"source": ..., "title": ..., "category": ...}, ...],
            "model": str,
        }
    """
    model = model or ANTHROPIC_MODEL
    client = Anthropic(api_key=ANTHROPIC_API_KEY)

    context_block = _build_context_block(chunks)
    system_message = SYSTEM_PROMPT.format(context=context_block)
    user_message = USER_PROMPT_TEMPLATE.format(question=question)

    # Build messages: include recent chat history for conversational memory
    messages: list[dict] = []
    if chat_history:
        # Keep only the last 10 messages (5 turns) to stay within token limits
        recent = chat_history[-10:]
        for msg in recent:
            messages.append({"role": msg["role"], "content": msg["content"]})
    # Append the current question
    messages.append({"role": "user", "content": user_message})

    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system_message,
        messages=messages,
    )

    answer_text = response.content[0].text

    # Deduplicate sources
    seen = set()
    sources = []
    for chunk in chunks:
        if chunk.source not in seen:
            seen.add(chunk.source)
            sources.append({
                "source": chunk.source,
                "title": chunk.title,
                "category": chunk.category,
            })

    return {
        "answer": answer_text,
        "sources": sources,
        "model": model,
    }
