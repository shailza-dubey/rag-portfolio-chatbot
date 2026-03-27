"""
Streamlit Chat UI — Sia (Virtual Shailza)
A talking portfolio chatbot inspired by clean, dark-themed portfolio bots.

Features:
    - Dark-first design with light mode toggle
    - "Chat with Sia" branding
    - Horizontal pill starter questions
    - Typewriter streaming effect
    - "Let me think…" animated indicator
    - Conversation memory (last 10 messages)
    - New Chat button
    - Contextual project cards

Run with:
    streamlit run src/frontend/app.py --server.headless true
"""

import os
import sys
import time
from pathlib import Path

# Ensure project root is on the Python path (needed for Streamlit Cloud & direct runs)
_PROJECT_ROOT = str(Path(__file__).resolve().parent.parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import streamlit as st

from src.rag.engine import ask as rag_ask

# ── Auto-ingest on first run (needed for Streamlit Cloud) ──
@st.cache_resource(show_spinner="🔧 Building knowledge base — one-time setup…")
def _ensure_vector_store():
    """Create ChromaDB if it doesn't exist yet (first deploy)."""
    from src.config import CHROMA_PERSIST_DIR
    db_path = Path(CHROMA_PERSIST_DIR)
    if not db_path.exists() or not any(db_path.iterdir()):
        from src.ingestion.ingest import run_ingestion
        run_ingestion()

_ensure_vector_store()

# ── Page config ────────────────────────────────────────────
st.set_page_config(
    page_title="Chat with Sia — Shailza's AI Assistant",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Configuration ──────────────────────────────────────────
GREETING = (
    "Hey there, Human! \U0001f44b I'm <strong>Sia</strong>, Shailza's digital twin. "
    "Ask me about her projects, skills, experience, and more. "
    "Curious about something? Just ask! \U0001f609"
)

# ── Session state ──────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "greeted" not in st.session_state:
    st.session_state.greeted = False

# Dark mode (default: dark, like the reference)
if "dark" not in st.session_state:
    st.session_state.dark = st.query_params.get("theme", "dark") == "dark"

dark = st.session_state.dark

# ── Theme palette ──────────────────────────────────────────
T = {
    # Backgrounds
    "bg":             "#0f172a" if dark else "#fafbff",
    "card_bg":        "#1e293b" if dark else "#ffffff",
    "input_bg":       "#1e293b" if dark else "#ffffff",
    # Text
    "text":           "#e2e8f0" if dark else "#1e293b",
    "text_secondary": "#94a3b8" if dark else "#475569",
    "text_muted":     "#64748b" if dark else "#94a3b8",
    # Borders
    "border":         "#334155" if dark else "#e2e8f0",
    # Title
    "title":          "#f1f5f9" if dark else "#0f172a",
    # Accent (orange like Lucy reference)
    "accent":         "#f97316",
    "accent_hover":   "#fb923c",
    # Pill buttons
    "pill_bg":        "#1e293b" if dark else "#f1f5f9",
    "pill_border":    "#475569" if dark else "#d1d5db",
    "pill_text":      "#e2e8f0" if dark else "#1e293b",
    "pill_hover_bg":  "#334155" if dark else "#e2e8f0",
    # Assistant
    "assistant_text": "#e2e8f0" if dark else "#1e293b",
    # Footer
    "footer_text":    "#475569" if dark else "#94a3b8",
}

# ── CSS ────────────────────────────────────────────────────
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@300;400;500;600;700;800;900&display=swap');

    /* ── GLOBAL ── */
    .stApp {{
        background: {T['bg']} !important;
        font-family: 'Source Sans 3', sans-serif !important;
    }}
    .stApp, .stApp p, .stApp span, .stApp div, .stApp li,
    .stApp label, .stApp h1, .stApp h2, .stApp h3 {{
        color: {T['text']} !important;
        font-family: 'Source Sans 3', sans-serif !important;
    }}
    .stMarkdown, .stMarkdown p {{
        color: {T['text_secondary']} !important;
        font-size: 0.95rem !important;
        line-height: 1.7 !important;
    }}
    section[data-testid="stMain"] > div {{
        max-width: 860px;
        margin: 0 auto;
        padding-top: 0 !important;
    }}

    /* ── HIDE STREAMLIT CHROME ── */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header {{visibility: hidden;}}
    [data-testid="stToolbar"] {{visibility: hidden;}}
    [data-testid="stSidebar"] {{display: none !important;}}
    [data-testid="stSidebarCollapsedControl"] {{display: none !important;}}
    button[kind="header"] {{display: none !important;}}

    /* ── PAGE TITLE ── */
    .page-title {{
        font-size: 2.4rem !important;
        font-weight: 900 !important;
        color: {T['title']} !important;
        margin: 0 0 0.2rem 0;
        letter-spacing: -0.02em;
        line-height: 1.2;
    }}
    .page-title .bot-emoji {{
        font-size: 2rem;
        vertical-align: middle;
        margin-left: 8px;
    }}

    /* ── GREETING ROW ── */
    .greeting-row {{
        display: flex;
        align-items: flex-start;
        gap: 12px;
        margin: 1.2rem 0 1.5rem 0;
        padding: 0;
    }}
    .greeting-avatar {{
        width: 36px;
        height: 36px;
        border-radius: 50%;
        background: {T['accent']};
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.1rem;
        flex-shrink: 0;
        margin-top: 2px;
    }}
    .greeting-text {{
        font-size: 1rem !important;
        color: {T['text']} !important;
        line-height: 1.6;
        margin: 0;
    }}
    .greeting-text strong {{
        color: {T['text']} !important;
    }}

    /* ── STARTER PILLS ── */
    .stButton > button {{
        background: {T['pill_bg']} !important;
        color: {T['pill_text']} !important;
        border: 1px solid {T['pill_border']} !important;
        border-radius: 20px !important;
        padding: 0.5rem 1.2rem !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
        text-align: center !important;
        transition: all 0.2s ease !important;
        line-height: 1.4 !important;
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        box-shadow: none !important;
    }}
    .stButton > button:hover {{
        background: {T['pill_hover_bg']} !important;
        border-color: {T['accent']} !important;
        color: {T['accent']} !important;
        transform: translateY(-1px);
    }}
    .stButton > button:active,
    .stButton > button:focus {{
        background: {T['pill_hover_bg']} !important;
        border-color: {T['accent']} !important;
        color: {T['accent']} !important;
    }}

    /* ── BACK / NEW CHAT (override pill style) ── */
    .back-home-container .stButton > button {{
        background: transparent !important;
        border: 1px solid {T['border']} !important;
        color: {T['text_muted']} !important;
        border-radius: 20px !important;
        padding: 0.35rem 1rem !important;
        font-size: 0.8rem !important;
    }}
    .back-home-container .stButton > button:hover {{
        border-color: {T['accent']} !important;
        color: {T['accent']} !important;
    }}

    /* ── CHAT MESSAGES ── */
    [data-testid="stChatMessage"] {{
        border-radius: 12px !important;
        margin-bottom: 8px !important;
        padding: 0.8rem 1rem !important;
        animation: fadeSlideUp 0.3s ease-out;
        border: none !important;
        background: transparent !important;
    }}
    @keyframes fadeSlideUp {{
        from {{ opacity: 0; transform: translateY(6px); }}
        to   {{ opacity: 1; transform: translateY(0); }}
    }}

    /* Assistant messages */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {{
        background: transparent !important;
    }}
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) p,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) span,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) li,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) div,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) strong,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) em {{
        color: {T['assistant_text']} !important;
    }}

    /* User messages — accent-tinted */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {{
        background: {'rgba(249,115,22,0.1)' if dark else 'rgba(249,115,22,0.08)'} !important;
        border: 1px solid {'rgba(249,115,22,0.2)' if dark else 'rgba(249,115,22,0.15)'} !important;
    }}
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) p,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) span,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) div {{
        color: {T['text']} !important;
    }}

    /* ── THINKING INDICATOR ── */
    .thinking-indicator {{
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 0.5rem 0;
        color: {T['text_muted']} !important;
        font-size: 0.9rem;
        font-style: italic;
    }}
    .thinking-dots {{
        display: inline-flex;
        gap: 4px;
    }}
    .thinking-dots span {{
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: {T['accent']};
        animation: thinking-bounce 1.4s ease-in-out infinite;
    }}
    .thinking-dots span:nth-child(2) {{ animation-delay: 0.2s; }}
    .thinking-dots span:nth-child(3) {{ animation-delay: 0.4s; }}
    @keyframes thinking-bounce {{
        0%, 80%, 100% {{ transform: scale(0.6); opacity: 0.4; }}
        40% {{ transform: scale(1); opacity: 1; }}
    }}

    /* ── CHAT INPUT ── */
    /* Bottom bar background */
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottom"] > div > div {{
        background-color: {T['bg']} !important;
        background: {T['bg']} !important;
        border: none !important;
        box-shadow: none !important;
    }}

    /* NUKE every single element inside the chat input to dark bg */
    [data-testid="stChatInput"],
    [data-testid="stChatInput"] div,
    [data-testid="stChatInput"] form,
    [data-testid="stChatInput"] fieldset,
    [data-testid="stChatInput"] label,
    [data-testid="stChatInput"] span {{
        background: {T['input_bg']} !important;
        background-color: {T['input_bg']} !important;
        border-color: transparent !important;
        box-shadow: none !important;
        outline: none !important;
    }}

    /* The outer visible bar — single clean border */
    [data-testid="stChatInput"] {{
        border: 1px solid {T['border']} !important;
        border-radius: 24px !important;
        overflow: hidden !important;
    }}

    /* Textarea */
    [data-testid="stChatInput"] textarea {{
        color: {T['text']} !important;
        background: {T['input_bg']} !important;
        background-color: {T['input_bg']} !important;
        -webkit-text-fill-color: {T['text']} !important;
        caret-color: {T['text']} !important;
        font-family: 'Source Sans 3', sans-serif !important;
        border: none !important;
    }}
    [data-testid="stChatInput"] textarea::placeholder {{
        color: {T['text_muted']} !important;
        -webkit-text-fill-color: {T['text_muted']} !important;
        opacity: 1 !important;
    }}

    /* Send button — filled orange rounded square, white icon */
    [data-testid="stChatInput"] button {{
        background: {T['accent']} !important;
        background-color: {T['accent']} !important;
        border: none !important;
        border-color: transparent !important;
        border-radius: 10px !important;
        width: 36px !important;
        height: 36px !important;
        min-width: 36px !important;
        min-height: 36px !important;
        max-width: 36px !important;
        max-height: 36px !important;
        padding: 0 !important;
        margin: 4px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        flex-shrink: 0 !important;
        cursor: pointer !important;
    }}
    [data-testid="stChatInput"] button:hover {{
        background: {T['accent_hover']} !important;
        background-color: {T['accent_hover']} !important;
    }}
    /* White icon inside send button */
    [data-testid="stChatInput"] button svg,
    [data-testid="stChatInput"] button svg path,
    [data-testid="stChatInput"] button svg line,
    [data-testid="stChatInput"] button svg polyline,
    [data-testid="stChatInput"] button svg circle {{
        fill: #ffffff !important;
        stroke: #ffffff !important;
        color: #ffffff !important;
    }}
    [data-testid="stChatInput"] button svg {{
        width: 18px !important;
        height: 18px !important;
    }}
    [data-testid="stChatInput"] button * {{
        color: #ffffff !important;
        background: transparent !important;
        background-color: transparent !important;
    }}

    /* ── FOOTER ── */
    .sia-footer {{
        text-align: center;
        padding: 1.5rem 1rem 1rem;
        font-size: 0.72rem;
        color: {T['footer_text']} !important;
    }}
    .sia-footer a {{
        color: {T['accent']} !important;
        text-decoration: none;
        font-weight: 600;
    }}
    .sia-footer a:hover {{
        text-decoration: underline;
    }}
    .sia-footer .tech-stack {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        margin-top: 4px;
    }}
    .sia-footer .tech-stack span.t {{
        color: {T['accent']} !important;
        font-weight: 600;
    }}

    /* ── PROJECT CARDS LABEL ── */
    .project-cards-label {{
        font-size: 0.78rem;
        font-weight: 600;
        color: {T['text_muted']} !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        text-align: center;
        margin: 1rem 0 0.5rem;
    }}

    /* ── RESPONSIVE ── */
    @media (max-width: 640px) {{
        .page-title {{ font-size: 1.6rem !important; }}
        .greeting-text {{ font-size: 0.9rem !important; }}
        .stButton > button {{ font-size: 0.78rem !important; padding: 0.4rem 0.8rem !important; }}
    }}
</style>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
# THEME TOGGLE — top right, subtle
# ════════════════════════════════════════════════════════════
toggle_cols = st.columns([9, 1])
with toggle_cols[1]:
    new_dark = st.toggle(
        "\u2600\ufe0f" if dark else "\U0001f319",
        value=dark,
        key="_theme_toggle",
    )
    if new_dark != dark:
        st.session_state.dark = new_dark
        st.query_params["theme"] = "dark" if new_dark else "light"
        st.rerun()


# ── Helpers ────────────────────────────────────────────────
def call_rag(question: str) -> dict | None:
    """Call the RAG engine directly (no HTTP hop)."""
    history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[-10:]
    ]
    try:
        result = rag_ask(question, chat_history=history)
        return {"answer": result.answer}
    except Exception as e:
        st.error(f"\u26a0\ufe0f Something went wrong: {e}")
        return None


def typewriter_stream(text: str):
    """Generator that yields words one-by-one for st.write_stream."""
    words = text.split(" ")
    for i, word in enumerate(words):
        yield word + (" " if i < len(words) - 1 else "")
        time.sleep(0.03)


def process_question(question: str):
    """Send question to API, display answer, update session."""
    st.session_state.messages.append({"role": "user", "content": question})
    result = call_rag(question)
    if result:
        st.session_state.messages.append({
            "role": "assistant",
            "content": result["answer"],
        })
    else:
        st.session_state.messages.append({
            "role": "assistant",
            "content": "Hmm, I couldn't fetch that right now. Could you try again?",
        })


# ════════════════════════════════════════════════════════════
# LANDING — "Chat with Sia" + greeting + starter pills
# ════════════════════════════════════════════════════════════
if len(st.session_state.messages) <= 1:
    # Page title
    st.markdown(
        '<h1 class="page-title">Chat with Sia <span class="bot-emoji">\U0001f916</span></h1>',
        unsafe_allow_html=True,
    )

    # Bot greeting
    st.markdown(f"""
    <div class="greeting-row">
        <div class="greeting-avatar">\U0001f916</div>
        <p class="greeting-text">{GREETING}</p>
    </div>
    """, unsafe_allow_html=True)

    # Starter pills — short labels, 4 per row
    STARTERS = [
        "Who is Shailza?",
        "Where does she work?",
        "Top skills?",
        "Latest projects?",
        "Education?",
        "Certifications?",
        "Contact Shailza",
        "Industry experience?",
    ]

    row1 = st.columns(4)
    row2 = st.columns(4)
    rows = [row1, row2]
    for i, q in enumerate(STARTERS):
        col = rows[i // 4][i % 4]
        if col.button(q, key=f"starter_{i}"):
            process_question(q)
            st.rerun()


# ════════════════════════════════════════════════════════════
# IN-CONVERSATION HEADER — title + New Chat
# ════════════════════════════════════════════════════════════
if len(st.session_state.messages) > 1:
    title_col, back_col = st.columns([6, 2])
    with title_col:
        st.markdown(
            '<h1 class="page-title" style="font-size:1.6rem !important; margin:0;">'
            'Chat with Sia \U0001f916</h1>',
            unsafe_allow_html=True,
        )
    with back_col:
        st.markdown('<div class="back-home-container">', unsafe_allow_html=True)
        if st.button("\u2190 New Chat", key="back_home"):
            st.session_state.messages = []
            st.session_state.greeted = False
            st.session_state.project_picked = False
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
# CHAT HISTORY
# ════════════════════════════════════════════════════════════
for msg in st.session_state.messages:
    avatar = "\U0001f916" if msg["role"] == "assistant" else "\U0001f4ac"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])


# ════════════════════════════════════════════════════════════
# PROJECT CARDS — appear after a project-related question
# ════════════════════════════════════════════════════════════
PROJECT_KEYWORDS = [
    "project", "case stud", "portfolio", "what have you built",
    "what did you work on", "work on", "worked on", "latest project",
]


def _last_user_asked_about_projects() -> bool:
    for msg in reversed(st.session_state.messages):
        if msg["role"] == "user":
            q = msg["content"].lower()
            return any(kw in q for kw in PROJECT_KEYWORDS)
    return False


if _last_user_asked_about_projects() and not st.session_state.get("project_picked"):
    st.markdown(
        '<p class="project-cards-label">Want to dive deeper? Pick a project</p>',
        unsafe_allow_html=True,
    )

    PROJECT_CARDS = [
        {"icon": "\u2708\ufe0f", "title": "Flight Data Platform",
         "question": "Tell me about the CGI Flight Data Platform project. What was the problem, your role, and the outcome?"},
        {"icon": "\U0001f9e0", "title": "AI Skills Recommender",
         "question": "Tell me about the IBM SkillsBuild AI recommendation project. What did you build and what were the results?"},
        {"icon": "\U0001f517", "title": "NetSuite Integration",
         "question": "Tell me about the UKG NetSuite integration project. What was your role and the business impact?"},
        {"icon": "\u26a1", "title": "GenAI Performance Reviews",
         "question": "Tell me about the GenAI performance review project at UKG. How did you use AI and what were the results?"},
        {"icon": "\u267f", "title": "Accessibility Redesign",
         "question": "Tell me about the UKG accessibility redesign project. What changes did you make and what was the impact?"},
        {"icon": "\U0001f4b0", "title": "Wallet & Financial Wellness",
         "question": "Tell me about the UKG Wallet and financial wellness project. What was the vision and your approach?"},
    ]

    p_cols = st.columns(3)
    for i, proj in enumerate(PROJECT_CARDS):
        col = p_cols[i % 3]
        if col.button(f"{proj['icon']}  {proj['title']}", key=f"project_{i}", use_container_width=True):
            st.session_state.project_picked = True
            process_question(proj["question"])
            st.rerun()
else:
    if st.session_state.get("project_picked") and not _last_user_asked_about_projects():
        st.session_state.project_picked = False


# ════════════════════════════════════════════════════════════
# CHAT INPUT — "Let me think…" + typewriter streaming
# ════════════════════════════════════════════════════════════
if prompt := st.chat_input("Ask my twin anything..."):
    with st.chat_message("user", avatar="\U0001f4ac"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="\U0001f916"):
        thinking_placeholder = st.empty()
        thinking_placeholder.markdown(
            '<div class="thinking-indicator">'
            "Let me think"
            '<span class="thinking-dots"><span></span><span></span><span></span></span>'
            "</div>",
            unsafe_allow_html=True,
        )

        st.session_state.messages.append({"role": "user", "content": prompt})
        result = call_rag(prompt)

        thinking_placeholder.empty()

        if result:
            full_answer = result["answer"]
            st.write_stream(typewriter_stream(full_answer))
            st.session_state.messages.append({
                "role": "assistant",
                "content": full_answer,
            })
        else:
            fallback = "Hmm, I couldn't process that. Could you try again?"
            st.write_stream(typewriter_stream(fallback))
            st.session_state.messages.append({
                "role": "assistant",
                "content": fallback,
            })


# ════════════════════════════════════════════════════════════
# FOOTER
# ════════════════════════════════════════════════════════════
st.markdown(f"""
<div class="sia-footer">
    Sia is an AI-powered portfolio assistant for
    <a href="https://www.linkedin.com/in/shailzadubey/" target="_blank">Shailza Dubey</a>
    \u2014 responses are grounded in real documents, never hallucinated.
    <br>
    <div class="tech-stack">
        Built with
        <span class="t">RAG</span> \u00b7
        <span class="t">Claude</span> \u00b7
        <span class="t">ChromaDB</span> \u00b7
        <span class="t">Python</span>
    </div>
</div>
""", unsafe_allow_html=True)
