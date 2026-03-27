"""
Document Loader — loads markdown, text, PDF, and DOCX files from the
documents/ directory tree, extracting content and metadata.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import List

from langchain_core.documents import Document


# ── Metadata helpers ───────────────────────────────────────

def _category_from_path(path: Path) -> str:
    """Derive a human-readable category from the subfolder name."""
    parts = path.relative_to(path.parents[1]).parts  # e.g. ('portfolio', 'file.md')
    if len(parts) >= 2:
        return parts[0].replace("_", " ").title()
    return "General"


def _extract_title(text: str, filename: str) -> str:
    """Pull the first markdown heading or fall back to filename."""
    match = re.search(r"^#\s+(.+)", text, re.MULTILINE)
    if match:
        return match.group(1).strip()
    return filename.replace("_", " ").replace("-", " ").rsplit(".", 1)[0].title()


# ── Loaders per file type ──────────────────────────────────

def _load_markdown(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _load_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)
    except ImportError:
        print(f"⚠️  pypdf not installed — skipping {path.name}")
        return ""


def _load_docx(path: Path) -> str:
    try:
        from docx import Document as DocxDocument
        doc = DocxDocument(str(path))
        return "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())
    except ImportError:
        print(f"⚠️  python-docx not installed — skipping {path.name}")
        return ""


LOADERS = {
    ".md": _load_markdown,
    ".markdown": _load_markdown,
    ".txt": _load_text,
    ".pdf": _load_pdf,
    ".docx": _load_docx,
}

SUPPORTED_EXTENSIONS = set(LOADERS.keys())


# ── Main loader ────────────────────────────────────────────

def load_documents(documents_dir: str | Path) -> List[Document]:
    """
    Recursively load all supported documents from *documents_dir*.

    Returns a list of LangChain Document objects with metadata:
        - source: relative file path
        - category: subfolder name (CVs, portfolio, star_stories, …)
        - title: first markdown heading or cleaned filename
        - file_type: extension
    """
    documents_dir = Path(documents_dir)
    if not documents_dir.exists():
        raise FileNotFoundError(f"Documents directory not found: {documents_dir}")

    docs: List[Document] = []

    for path in sorted(documents_dir.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        if path.name.startswith(".") or path.name == "README.md":
            continue  # skip hidden files and the guide

        loader_fn = LOADERS[path.suffix.lower()]
        text = loader_fn(path)

        if not text.strip():
            print(f"⚠️  Empty content — skipping {path.name}")
            continue

        relative = path.relative_to(documents_dir)
        metadata = {
            "source": str(relative),
            "category": _category_from_path(path),
            "title": _extract_title(text, path.name),
            "file_type": path.suffix.lower(),
        }

        docs.append(Document(page_content=text, metadata=metadata))
        print(f"  ✅ Loaded: {relative}  ({len(text):,} chars)")

    print(f"\n📄 Total documents loaded: {len(docs)}")
    return docs
