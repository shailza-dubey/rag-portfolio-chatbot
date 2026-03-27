"""
Embedder — embeds document chunks using OpenAI and stores them in ChromaDB.
"""

from __future__ import annotations

from typing import List

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
import chromadb
from chromadb.config import Settings as ChromaSettings

from src.config import (
    OPENAI_API_KEY,
    OPENAI_EMBEDDING_MODEL,
    CHROMA_PERSIST_DIR,
    CHROMA_COLLECTION_NAME,
)


def get_embedding_function() -> OpenAIEmbeddings:
    """Return the OpenAI embedding function used across the app."""
    return OpenAIEmbeddings(
        model=OPENAI_EMBEDDING_MODEL,
        openai_api_key=OPENAI_API_KEY,
    )


def get_chroma_client() -> chromadb.ClientAPI:
    """Return a persistent ChromaDB client."""
    return chromadb.PersistentClient(
        path=CHROMA_PERSIST_DIR,
        settings=ChromaSettings(anonymized_telemetry=False),
    )


def store_chunks(chunks: List[Document], *, clear_existing: bool = True) -> int:
    """
    Embed *chunks* and upsert them into ChromaDB.

    Returns the number of chunks stored.
    """
    if not chunks:
        print("⚠️  No chunks to store.")
        return 0

    client = get_chroma_client()
    embed_fn = get_embedding_function()

    # Get or create collection
    if clear_existing:
        try:
            client.delete_collection(CHROMA_COLLECTION_NAME)
            print("🗑️  Cleared existing collection.")
        except Exception:
            pass  # collection didn't exist yet

    collection = client.get_or_create_collection(
        name=CHROMA_COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    # Prepare data
    ids: list[str] = []
    documents: list[str] = []
    metadatas: list[dict] = []

    for i, chunk in enumerate(chunks):
        chunk_id = f"{chunk.metadata.get('source', 'unknown')}::chunk-{i}"
        ids.append(chunk_id)
        documents.append(chunk.page_content)
        # ChromaDB metadata must be str/int/float/bool
        meta = {}
        for k, v in chunk.metadata.items():
            if isinstance(v, (str, int, float, bool)):
                meta[k] = v
            else:
                meta[k] = str(v)
        metadatas.append(meta)

    # Embed in batches (OpenAI has a limit per request)
    BATCH_SIZE = 100
    total_stored = 0

    for start in range(0, len(documents), BATCH_SIZE):
        end = min(start + BATCH_SIZE, len(documents))
        batch_docs = documents[start:end]
        batch_ids = ids[start:end]
        batch_meta = metadatas[start:end]

        print(f"  🔄 Embedding batch {start+1}–{end} of {len(documents)}...")
        embeddings = embed_fn.embed_documents(batch_docs)

        collection.upsert(
            ids=batch_ids,
            documents=batch_docs,
            embeddings=embeddings,
            metadatas=batch_meta,
        )
        total_stored += len(batch_docs)

    print(f"✅ Stored {total_stored} chunks in ChromaDB (collection: {CHROMA_COLLECTION_NAME})")
    return total_stored
