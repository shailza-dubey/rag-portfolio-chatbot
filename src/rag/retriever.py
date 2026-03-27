"""
Retriever — queries ChromaDB for the most relevant chunks given a user question.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from src.config import (
    CHROMA_PERSIST_DIR,
    CHROMA_COLLECTION_NAME,
    RETRIEVAL_TOP_K,
)
from src.ingestion.embedder import get_embedding_function, get_chroma_client


@dataclass
class RetrievedChunk:
    """A single retrieved chunk with its content, metadata, and relevance score."""
    content: str
    source: str
    title: str
    category: str
    section_heading: str
    score: float  # lower = more similar for cosine distance


def retrieve(query: str, top_k: int | None = None) -> List[RetrievedChunk]:
    """
    Embed the *query* and return the top-k most relevant chunks from ChromaDB.
    """
    top_k = top_k or RETRIEVAL_TOP_K
    client = get_chroma_client()
    embed_fn = get_embedding_function()

    collection = client.get_collection(name=CHROMA_COLLECTION_NAME)

    query_embedding = embed_fn.embed_query(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    chunks: List[RetrievedChunk] = []
    if results and results["documents"]:
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            chunks.append(
                RetrievedChunk(
                    content=doc,
                    source=meta.get("source", "unknown"),
                    title=meta.get("title", ""),
                    category=meta.get("category", ""),
                    section_heading=meta.get("section_heading", ""),
                    score=dist,
                )
            )

    return chunks
