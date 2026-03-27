# 🧠 Virtual Shailza — RAG Portfolio Chatbot
## Product Requirements Document (PRD)

---

## 1. Product Vision

> Build an AI-powered conversational twin — "Virtual Shailza" — that lets anyone
> (recruiters, hiring managers, industry peers, or curious visitors) have a
> natural-language conversation about Shailza's professional experience, skills,
> projects, and capabilities, grounded entirely in real documents with zero
> hallucination.

**One-liner:** _"Chat with my portfolio instead of reading it."_

---

## 2. Problem Statement

| Pain Point | Who Feels It |
|---|---|
| Recruiters skim CVs in ≤ 6 seconds; depth is lost | Recruiters |
| Hiring managers can't quickly cross-reference skills to projects | Hiring Managers |
| Static portfolios don't let people ask *their* questions | All visitors |
| STAR stories sit in a Google Doc nobody reads proactively | Shailza |
| No way to demonstrate AI PM skills *through* the portfolio itself | Shailza |

---

## 3. Target Users & Personas

### Persona 1 — "Rina the Recruiter"
- **Goal:** Quickly validate if Shailza fits a role (AI PM, Product Manager, etc.)
- **Behavior:** Asks screening questions: _"Does she have experience with LLMs?"_
- **Expectation:** Crisp, bullet-point answers with evidence.

### Persona 2 — "Harish the Hiring Manager"
- **Goal:** Understand depth of product thinking, leadership, and AI fluency.
- **Behavior:** Asks probing questions: _"Tell me about a time you influenced without authority."_
- **Expectation:** Detailed STAR-format narrative paragraphs.

### Persona 3 — "Priya the Peer / Curious Visitor"
- **Goal:** Explore skills, interests, side projects.
- **Behavior:** Open-ended browsing: _"What does Shailza do?"_, _"What tech does she know?"_
- **Expectation:** Friendly, conversational overview.

---

## 4. User Stories

| # | As a… | I want to… | So that… | Priority |
|---|---|---|---|---|
| US-1 | Recruiter | Ask about specific skills or roles | I can screen-match in seconds | P0 |
| US-2 | Hiring Manager | Ask behavioral/STAR questions | I can assess depth before an interview | P0 |
| US-3 | Visitor | Have a casual conversation about Shailza | I learn about her without reading walls of text | P0 |
| US-4 | Any user | See where an answer came from (citations) | I trust the response is real, not hallucinated | P0 |
| US-5 | Any user | Get bullet points OR paragraphs depending on my question | The format matches my intent | P1 |
| US-6 | Any user | See suggested questions to start | I know what to ask without a blank-page problem | P1 |
| US-7 | Shailza | Update my documents and re-index easily | The chatbot stays current as I grow | P1 |
| US-8 | Shailza | See what questions people ask most | I learn what visitors care about | P2 |

---

## 5. Success Metrics

| Metric | Target | How We Measure |
|---|---|---|
| **Answer Grounding Rate** | ≥ 95% of answers cite real sources | Manual eval on test set of 30 questions |
| **Hallucination Rate** | ≤ 5% | Eval harness flags unsupported claims |
| **Retrieval Relevance (Top-5)** | ≥ 80% of retrieved chunks are relevant | Human-labeled relevance per question |
| **Response Latency** | ≤ 4 seconds p95 | Logging in API layer |
| **"I Don't Know" Accuracy** | Correctly refuses ≥ 90% of out-of-scope Qs | Test with 10 off-topic questions |
| **User Engagement** | Avg ≥ 3 messages per session | Analytics on session length |

---

## 6. Technical Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    STREAMLIT FRONTEND                    │
│   Chat UI · Suggested Qs · Citations Panel · Feedback   │
└──────────────────────────┬──────────────────────────────┘
                           │ HTTP / REST
┌──────────────────────────▼──────────────────────────────┐
│                     FASTAPI BACKEND                      │
│   /chat  ·  /health  ·  /feedback  ·  /ingest           │
└──────┬───────────────────────────────────┬──────────────┘
       │                                   │
┌──────▼──────┐                   ┌────────▼────────┐
│  RAG ENGINE │                   │ INGESTION PIPE  │
│             │                   │                 │
│ 1. Embed Q  │                   │ 1. Load docs    │
│ 2. Retrieve │◄──── ChromaDB ◄───│ 2. Clean text   │
│ 3. Prompt   │                   │ 3. Chunk        │
│ 4. Claude   │                   │ 4. Embed        │
│    Haiku    │                   │ 5. Store        │
│ 5. Cite     │                   │                 │
└─────────────┘                   └─────────────────┘
```

### Tech Stack

| Layer | Technology | Why |
|---|---|---|
| **LLM** | Claude Haiku (Anthropic) | Fast, cheap, great instruction-following; shows breadth beyond OpenAI |
| **Embeddings** | OpenAI `text-embedding-3-small` | Best quality-per-dollar for embeddings; embedding provider ≠ LLM provider is a valid architecture choice |
| **Vector Store** | ChromaDB (local) | Zero-infra MVP; easy to swap to Pinecone later |
| **Backend** | FastAPI (Python) | Async, fast, auto-docs, production-grade |
| **Frontend** | Streamlit | Rapid prototyping, Python-native, easy deploy |
| **Deployment** | Streamlit Cloud / Railway / Render | Free tier friendly for portfolio projects |

---

## 7. Document Corpus Strategy

### Source Documents (your real content)

| Category | Examples | Format |
|---|---|---|
| **CVs / Resumes** | Role-specific CVs (AI PM, Product Manager, etc.) | PDF / DOCX / Markdown |
| **Portfolio Projects** | Notion case studies, project writeups | Markdown |
| **STAR Stories** | Behavioral interview answers | Markdown |
| **LinkedIn** | About section, experience, recommendations | Markdown export |
| **Skills & Interests** | Technical skills, tools, certifications, interests | Markdown |
| **Product Artifacts** | PRDs, launch plans, experiment designs (sanitized) | Markdown |

### Content Guidelines
- Each document should have a clear **title/heading** and **metadata** (category, date, role).
- Use structured markdown: headings, bullet points, bold for key terms.
- STAR stories should be labeled: **Situation**, **Task**, **Action**, **Result**.
- Remove any confidential company data; use anonymized versions.

---

## 8. Phased Execution Plan

### Phase 0 — Foundation (Day 1-2) ✅ IN PROGRESS
> **Goal:** Project scaffold, config, dependencies, folder structure.

| Task | Deliverable | Status |
|---|---|---|
| Define PRD & project plan | `docs/PROJECT_PLAN.md` | ✅ Done |
| Set up repo structure | Folder tree, config, requirements | ✅ Done |
| Configure environment | `.env.example`, `config.py` | ✅ Done |

---

### Phase 1 — Content Preparation (Day 2-4)
> **Goal:** Prepare high-quality source documents for ingestion.

| Task | Deliverable | Done When |
|---|---|---|
| Gather all CVs (pick top 5-10 role variants) | `documents/cvs/` | Files in folder |
| Export Notion portfolio to markdown | `documents/portfolio/` | Clean markdown files |
| Write/organize STAR stories (10-15) | `documents/star_stories/` | Labeled S/T/A/R sections |
| Export LinkedIn profile to markdown | `documents/linkedin/` | Single clean file |
| Create skills & interests doc | `documents/skills/` | Structured markdown |
| Add metadata headers to every doc | All files have title, category, date | Spot-check 5 files |

**PM Checkpoint:** Review corpus for completeness. Ask: _"Can this corpus answer the top 20 questions a recruiter would ask?"_

---

### Phase 2 — Ingestion Pipeline (Day 4-6)
> **Goal:** Load, chunk, embed, and store all documents in ChromaDB.

| Task | Deliverable | Done When |
|---|---|---|
| Build document loader (MD, PDF, DOCX, TXT) | `src/ingestion/loader.py` | Loads all doc types |
| Build smart chunker (semantic, metadata-aware) | `src/ingestion/chunker.py` | Chunks preserve headings + metadata |
| Build embedding + storage pipeline | `src/ingestion/embedder.py` | Documents stored in ChromaDB |
| Build CLI ingest command | `src/ingestion/ingest.py` | `python -m src.ingestion.ingest` works |
| Write ingestion tests | `tests/test_ingestion.py` | Tests pass |

**PM Checkpoint:** Manually inspect 10 chunks. Ask: _"Does each chunk have enough context to answer a question standalone?"_

---

### Phase 3 — RAG Query Engine (Day 6-9)
> **Goal:** Given a question, retrieve relevant chunks and generate a grounded answer using Claude Haiku.

| Task | Deliverable | Done When |
|---|---|---|
| Build retriever (query → top-k chunks) | `src/rag/retriever.py` | Returns relevant chunks for 10 test queries |
| Design system prompt (persona, grounding, format) | `src/rag/prompts.py` | Prompt reviewed and tested |
| Build answer generator (chunks + prompt → Claude) | `src/rag/generator.py` | Generates grounded answers |
| Build RAG orchestrator (ties it together) | `src/rag/engine.py` | End-to-end Q&A works |
| Implement "I don't know" behavior | Engine code | Correctly refuses off-topic questions |
| Add citation extraction | Engine code | Answers include source references |
| Write RAG tests | `tests/test_rag.py` | Tests pass |

**PM Checkpoint:** Test with 15 real questions. Score: grounding, relevance, tone, format.

---

### Phase 4 — API + Frontend (Day 9-12)
> **Goal:** Expose RAG engine via API; build a polished chat interface.

| Task | Deliverable | Done When |
|---|---|---|
| Build FastAPI `/chat` endpoint | `src/api/main.py` | Returns answers via POST |
| Build `/health` endpoint | `src/api/main.py` | Returns 200 OK |
| Build Streamlit chat UI | `src/frontend/app.py` | Chat interface works |
| Add suggested starter questions | Frontend | 4-6 starter pills shown |
| Add citation display (expandable sources) | Frontend | Sources visible per answer |
| Add loading states & error handling | Frontend | No blank screens or crashes |
| Responsive design & branding | Frontend | Looks portfolio-worthy |

**PM Checkpoint:** Do a "recruiter walkthrough" — pretend you're Rina and have a 2-minute conversation.

---

### Phase 5 — Evaluation & Quality (Day 12-14)
> **Goal:** Measure quality systematically; fix failure modes.

| Task | Deliverable | Done When |
|---|---|---|
| Create test question set (30 Qs) | `eval/test_questions.json` | Covers all personas |
| Build eval runner | `eval/run_eval.py` | Runs all Qs, scores, outputs report |
| Score retrieval relevance | Eval report | ≥ 80% relevant top-5 |
| Score answer grounding | Eval report | ≥ 95% grounded |
| Score hallucination rate | Eval report | ≤ 5% |
| Test off-topic rejection | Eval report | ≥ 90% correctly refused |
| Fix top failure modes | Code changes | Re-run eval shows improvement |

**PM Checkpoint:** Write a 1-paragraph "Eval Summary" for your portfolio.

---

### Phase 6 — Polish & Portfolio Packaging (Day 14-16)
> **Goal:** Make it portfolio-ready with narrative, visuals, and deployment.

| Task | Deliverable | Done When |
|---|---|---|
| Write comprehensive README | `README.md` | Includes problem, solution, architecture, demo |
| Add architecture diagram | `docs/architecture.png` | Visual in README |
| Record demo GIF / video | `docs/demo.gif` | Shows a real conversation |
| Deploy to cloud (Streamlit Cloud / Railway) | Live URL | Publicly accessible |
| Write portfolio case study | `docs/CASE_STUDY.md` | PM-lens narrative |
| Add "What I'd improve" section | README / case study | Shows growth mindset |
| Add analytics / logging | `src/api/` | Question logs captured |

**PM Checkpoint:** Share with 2-3 people. Collect feedback. Iterate.

---

## 9. Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Corpus too thin → vague answers | Medium | High | Write 15-20 rich docs before building |
| Chunking too aggressive → lost context | Medium | Medium | Use semantic chunking; preserve headings |
| Claude hallucinates despite grounding | Low | High | Strict system prompt + eval harness |
| Embeddings miss semantic nuance | Low | Medium | Test retrieval manually; tune chunk size |
| Streamlit looks too "prototype-y" | Medium | Low | Custom CSS + clean layout |
| API costs spike | Low | Low | Haiku is cheap; add rate limiting |

---

## 10. Key Product Decisions & Tradeoffs

| Decision | Alternative Considered | Why This Choice |
|---|---|---|
| Claude Haiku over GPT-4o | GPT-4o-mini, Llama 3 | Shows multi-vendor fluency; Haiku is fast + cheap |
| OpenAI embeddings with Anthropic LLM | All-Anthropic stack | Best embedding quality; mixed-vendor is realistic |
| ChromaDB over Pinecone | Pinecone, Weaviate, pgvector | Zero-infra for MVP; swap later |
| Streamlit over React | Next.js, plain HTML | Fastest to ship; Python-native |
| Strict "no hallucination" over "helpful but creative" | Allow some inference | Trust > helpfulness for a portfolio chatbot |
| Single-turn over multi-turn memory | Conversational memory | Simpler MVP; add memory in v2 |

---

## 11. Future Roadmap (Post-MVP)

| Feature | Value | Effort |
|---|---|---|
| Multi-turn conversation memory | More natural dialogue | Medium |
| Voice input/output | Accessibility + wow factor | Medium |
| Admin dashboard (question analytics) | See what visitors ask | Low |
| Auto-update from Notion API | Always-fresh content | Medium |
| A/B test different system prompts | Optimize answer quality | Low |
| Multi-language support | Broader reach | High |
| Feedback thumbs up/down with learning | Continuous improvement | Medium |

---

## 12. Folder Structure

```
rag-portfolio-chatbot/
├── README.md
├── requirements.txt
├── pyproject.toml
├── .env.example
├── .gitignore
│
├── docs/
│   ├── PROJECT_PLAN.md          ← This file
│   ├── CASE_STUDY.md            ← Portfolio narrative
│   └── architecture.png         ← System diagram
│
├── documents/                    ← YOUR content goes here
│   ├── cvs/
│   ├── portfolio/
│   ├── star_stories/
│   ├── linkedin/
│   ├── skills/
│   └── README.md                ← Guide for adding docs
│
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── loader.py            ← Document loading
│   │   ├── chunker.py           ← Smart text chunking
│   │   ├── embedder.py          ← Embedding + ChromaDB storage
│   │   └── ingest.py            ← CLI entry point
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── retriever.py         ← Vector search
│   │   ├── prompts.py           ← System prompts
│   │   ├── generator.py         ← Claude Haiku answer gen
│   │   └── engine.py            ← RAG orchestrator
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py              ← FastAPI app
│   │   └── models.py            ← Request/response schemas
│   └── frontend/
│       └── app.py               ← Streamlit chat UI
│
├── eval/
│   ├── test_questions.json      ← 30 evaluation questions
│   └── run_eval.py              ← Evaluation runner
│
├── tests/
│   ├── test_ingestion.py
│   └── test_rag.py
│
└── data/
    └── chroma_db/               ← Auto-generated vector store
```

---

## 13. Definition of Done

The project is **portfolio-ready** when:

- [ ] A recruiter can ask 5 different questions and get accurate, cited answers
- [ ] A hiring manager can ask a STAR question and get a structured narrative
- [ ] Off-topic questions are politely refused
- [ ] Eval harness shows ≥ 95% grounding, ≤ 5% hallucination
- [ ] README tells the full story (problem → solution → architecture → results)
- [ ] Live demo URL works
- [ ] Case study written with PM lens

---

*Document version: 1.0 | Created: 2026-03-23 | Author: Shailza Dubey*
