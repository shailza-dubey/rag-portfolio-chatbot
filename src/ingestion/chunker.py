"""
Smart Chunker — splits documents into semantically meaningful chunks
that preserve headings, metadata, and enough context for standalone answers.
"""

from __future__ import annotations

import re
from typing import List

from langchain_core.documents import Document


def _heading_level(line: str) -> int | None:
    """Return heading level (1-6) or None if the line isn't a heading."""
    m = re.match(r"^(#{1,6})\s", line)
    return len(m.group(1)) if m else None


def chunk_document(
    doc: Document,
    max_chunk_size: int = 800,
    chunk_overlap: int = 200,
) -> List[Document]:
    """
    Split a document into chunks using a **heading-aware** strategy:

    1. First, split on markdown headings (##, ###, etc.) so that each section
       stays together.
    2. If a section is still longer than *max_chunk_size* characters, split it
       further using a sliding window with overlap.
    3. Every chunk inherits the parent document's metadata plus:
       - chunk_index: position within the document
       - section_heading: the heading this chunk belongs to
    """
    text = doc.page_content
    lines = text.split("\n")

    # ── Step 1: split by headings ──────────────────────────
    sections: list[tuple[str, str]] = []  # (heading, body)
    current_heading = doc.metadata.get("title", "")
    current_lines: list[str] = []

    for line in lines:
        level = _heading_level(line)
        if level is not None and level <= 3:  # split on h1-h3
            # flush previous section
            if current_lines:
                sections.append((current_heading, "\n".join(current_lines).strip()))
                current_lines = []
            current_heading = line.lstrip("#").strip()
        current_lines.append(line)

    # flush last section
    if current_lines:
        sections.append((current_heading, "\n".join(current_lines).strip()))

    # ── Step 2: sub-split large sections ───────────────────
    chunks: List[Document] = []
    chunk_idx = 0

    for heading, body in sections:
        if not body.strip():
            continue

        if len(body) <= max_chunk_size:
            meta = {
                **doc.metadata,
                "chunk_index": chunk_idx,
                "section_heading": heading,
            }
            chunks.append(Document(page_content=body, metadata=meta))
            chunk_idx += 1
        else:
            # sliding window over paragraphs
            paragraphs = re.split(r"\n{2,}", body)
            buffer = ""
            for para in paragraphs:
                if len(buffer) + len(para) + 2 > max_chunk_size and buffer:
                    meta = {
                        **doc.metadata,
                        "chunk_index": chunk_idx,
                        "section_heading": heading,
                    }
                    chunks.append(Document(page_content=buffer.strip(), metadata=meta))
                    chunk_idx += 1
                    # keep overlap: last N chars
                    buffer = buffer[-chunk_overlap:] + "\n\n" + para
                else:
                    buffer = (buffer + "\n\n" + para) if buffer else para

            if buffer.strip():
                meta = {
                    **doc.metadata,
                    "chunk_index": chunk_idx,
                    "section_heading": heading,
                }
                chunks.append(Document(page_content=buffer.strip(), metadata=meta))
                chunk_idx += 1

    return chunks


def chunk_documents(
    docs: List[Document],
    max_chunk_size: int = 800,
    chunk_overlap: int = 200,
) -> List[Document]:
    """Chunk a list of documents and report stats."""
    all_chunks: List[Document] = []
    for doc in docs:
        doc_chunks = chunk_document(doc, max_chunk_size, chunk_overlap)
        all_chunks.extend(doc_chunks)

    print(f"✂️  Total chunks created: {len(all_chunks)}")
    avg = sum(len(c.page_content) for c in all_chunks) / max(len(all_chunks), 1)
    print(f"   Avg chunk size: {avg:.0f} chars")
    return all_chunks
