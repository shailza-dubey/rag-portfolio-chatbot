# 💬 Virtual Shailza — RAG Portfolio Chatbot

> **Chat with my portfolio instead of reading it.**

An AI-powered conversational twin that lets recruiters, hiring managers, and curious visitors ask questions about Shailza Dubey's professional experience, skills, and projects — grounded entirely in real portfolio documents with zero hallucination.

---

## 🎯 What It Does

- **Natural conversation** about professional experience, skills, projects, and achievements
- **Grounded answers only** — every response is backed by real portfolio documents with citations
- **Adaptive format** — bullet points for screening questions, STAR narratives for behavioral questions, paragraphs for overviews
- **"I don't know" honesty** — politely refuses when information isn't in the corpus
- **Source citations** — every answer shows which documents it drew from

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                 STREAMLIT FRONTEND                   │
│  Chat UI · Starter Qs · Citations · Clear History   │
└────────────────────────┬────────────────────────────┘
                         │ HTTP POST /chat
┌────────────────────────▼────────────────────────────┐
│                  FASTAPI BACKEND                     │
│         /chat  ·  /health  ·  /starter-questions     │
└──────┬──────────────────────────────┬───────────────┘
       │                              │
┌──────▼──────┐              ┌────────▼────────┐
│  RAG ENGINE │              │ INGESTION PIPE  │
│             │              │                 │
│ 1. Embed Q  │              │ 1. Load docs    │
│ 2. Retrieve │◄── Chroma ◄──│ 2. Smart chunk  │
│ 3. Prompt   │              │ 3. Embed        │
│ 4. Claude   │              │ 4. Store        │
│    Haiku    │              │                 │
│ 5. Cite     │              └─────────────────┘
└─────────────┘
```

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **LLM** | Claude 3.5 Haiku (Anthropic) |
| **Embeddings** | OpenAI `text-embedding-3-small` |
| **Vector Store** | ChromaDB (local, persistent) |
| **Backend** | FastAPI |
| **Frontend** | Streamlit |
| **Language** | Python 3.10+ |

## 🚀 Quick Start

### 1. Clone & install

```bash
cd rag-portfolio-chatbot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Set up API keys

```bash
cp .env.example .env
# Edit .env and add your keys:
#   ANTHROPIC_API_KEY=sk-ant-...
#   OPENAI_API_KEY=sk-...
```

### 3. Add your documents

Place your markdown/PDF/DOCX files in the `documents/` subfolders.
See `documents/README.md` for templates and guidelines.

### 4. Run ingestion

```bash
python -m src.ingestion.ingest
```

### 5. Start the API server

```bash
uvicorn src.api.main:app --reload --port 8000
```

### 6. Launch the chat UI (in a new terminal)

```bash
streamlit run src/frontend/app.py
```

Visit **http://localhost:8501** and start chatting! 🎉

## 📊 Evaluation

Run the 30-question evaluation harness:

```bash
python -m eval.run_eval
```

Results are saved to `eval/eval_results.json`.

## 📁 Project Structure

```
rag-portfolio-chatbot/
├── documents/           ← Your portfolio content
│   ├── CVs/
│   ├── portfolio/
│   ├── star_stories/
│   ├── linkedin/
│   └── skills/
├── src/
│   ├── config.py        ← Centralized configuration
│   ├── ingestion/       ← Load → Chunk → Embed → Store
│   ├── rag/             ← Retrieve → Prompt → Generate → Cite
│   ├── api/             ← FastAPI backend
│   └── frontend/        ← Streamlit chat UI
├── eval/                ← Test questions + eval runner
├── docs/                ← PRD, case study, architecture
└── data/                ← ChromaDB vector store (auto-generated)
```

## 📝 Key Product Decisions

| Decision | Why |
|---|---|
| Claude Haiku + OpenAI Embeddings | Mixed-vendor: best embedding quality + fast/cheap LLM |
| Heading-aware chunking | Preserves document structure for better retrieval |
| Strict no-hallucination prompt | Trust > helpfulness for a portfolio chatbot |
| Source citations on every answer | Builds credibility with recruiters and hiring managers |
| Adaptive response format | Bullet points, STAR narratives, or paragraphs based on question type |

## 🔮 Future Roadmap

- Multi-turn conversation memory
- Voice input/output
- Admin dashboard (question analytics)
- Auto-sync from Notion API
- Deployment to Streamlit Cloud / Railway

---

*Built by Shailza Dubey as a portfolio project demonstrating AI PM skills — product thinking, RAG architecture, evaluation methodology, and user-centric design.*
