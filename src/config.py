"""
Centralized configuration loaded from environment variables.
Works with both:
  - Local dev  →  .env file (via python-dotenv)
  - Streamlit Cloud  →  st.secrets (injected from dashboard)
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


def _secret(key: str, default: str = "") -> str:
    """Read a config value: try Streamlit secrets first, then env vars."""
    try:
        import streamlit as st
        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass
    return os.getenv(key, default)

# ── Paths ──────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCUMENTS_DIR = PROJECT_ROOT / "documents"
DATA_DIR = PROJECT_ROOT / "data"

# ── Anthropic (LLM) ────────────────────────────────────────
ANTHROPIC_API_KEY = _secret("ANTHROPIC_API_KEY")
ANTHROPIC_MODEL = _secret("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")

# ── OpenAI (Embeddings only) ───────────────────────────────
OPENAI_API_KEY = _secret("OPENAI_API_KEY")
OPENAI_EMBEDDING_MODEL = _secret("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")

# ── ChromaDB ───────────────────────────────────────────────
CHROMA_PERSIST_DIR = _secret("CHROMA_PERSIST_DIR", str(DATA_DIR / "chroma_db"))
CHROMA_COLLECTION_NAME = _secret("CHROMA_COLLECTION_NAME", "portfolio")

# ── Retrieval ──────────────────────────────────────────────
RETRIEVAL_TOP_K = int(os.getenv("RETRIEVAL_TOP_K", "5"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))

# ── App ────────────────────────────────────────────────────
APP_NAME = os.getenv("APP_NAME", "Virtual Shailza")
APP_DESCRIPTION = os.getenv(
    "APP_DESCRIPTION",
    "Ask me anything about Shailza's professional experience, skills, and projects.",
)
