"""
Ingest CLI — run the full ingestion pipeline:
    python -m src.ingestion.ingest
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

# Ensure project root is on path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from src.config import DOCUMENTS_DIR, CHUNK_SIZE, CHUNK_OVERLAP
from src.ingestion import load_documents
from src.ingestion.chunker import chunk_documents
from src.ingestion.embedder import store_chunks


def run_ingestion() -> None:
    """Execute the full pipeline: load → chunk → embed → store."""
    print("=" * 60)
    print("🚀 Starting document ingestion pipeline")
    print("=" * 60)
    start = time.time()

    # Step 1: Load
    print("\n📂 Step 1/3 — Loading documents...")
    docs = load_documents(DOCUMENTS_DIR)
    if not docs:
        print("❌ No documents found. Add files to documents/ and try again.")
        sys.exit(1)

    # Step 2: Chunk
    print(f"\n✂️  Step 2/3 — Chunking (max_size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})...")
    chunks = chunk_documents(docs, max_chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)

    # Step 3: Embed & Store
    print("\n💾 Step 3/3 — Embedding & storing in ChromaDB...")
    count = store_chunks(chunks, clear_existing=True)

    elapsed = time.time() - start
    print("\n" + "=" * 60)
    print(f"✅ Ingestion complete!")
    print(f"   Documents loaded : {len(docs)}")
    print(f"   Chunks created   : {len(chunks)}")
    print(f"   Chunks stored    : {count}")
    print(f"   Time elapsed     : {elapsed:.1f}s")
    print("=" * 60)


if __name__ == "__main__":
    run_ingestion()
