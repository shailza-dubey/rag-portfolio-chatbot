"""
Streamlit Chat UI — Virtual Shailza
A talking portfolio: an interactive, conversational way to explore
Shailza Dubey's professional experience, projects, and skills.

Features:
    - Light / Dark mode toggle (via Settings gear)
    - Typewriter (word-by-word) streaming effect
    - "Let me think…" animated indicator
    - Conversation memory (last 10 messages sent to Claude)
    - Back to Home button

Run with:
    streamlit run src/frontend/app.py --server.headless true
"""

import time
import streamlit as st
import requests

# ── Page config ────────────────────────────────────────────
st.set_page_config(
    page_title="Shailza Dubey — Talking Portfolio",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Configuration ──────────────────────────────────────────
API_URL = "http://localhost:8000"

GREETING = (
    "Hey there! \U0001f44b I'm Shailza \u2014 well, a virtual version of me!\n\n"
    "I'm a Product Manager who loves building AI-powered products. "
    "I've spent 4+ years shipping enterprise SaaS at UKG, and completed "
    "my MBA at Warwick Business School.\n\n"
    "Here are a few things people usually ask me about \u2014 "
    "or just type your own question!"
)

# ── Session state ──────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "greeted" not in st.session_state:
    st.session_state.greeted = False

# Dark mode from query params (survives reruns cleanly)
if "dark" not in st.session_state:
    st.session_state.dark = st.query_params.get("theme", "light") == "dark"

# ── Theme variables ────────────────────────────────────────
dark = st.session_state.dark

T = {
    "bg":              "#0f172a" if dark else "#fafbff",
    "text":            "#e2e8f0" if dark else "#1e293b",
    "text_secondary":  "#94a3b8" if dark else "#334155",
    "text_muted":      "#64748b" if dark else "#64748b",
    "card_bg":         "#1e293b" if dark else "#ffffff",
    "card_border":     "#334155" if dark else "#e2e8f0",
    "input_bg":        "#1e293b" if dark else "#ffffff",
    "input_border":    "#475569" if dark else "#e2e8f0",
    "hero_name":       "#f1f5f9" if dark else "#0f172a",
    "tagline":         "#94a3b8" if dark else "#64748b",
    "social_bg":       "#1e293b" if dark else "#ffffff",
    "social_border":   "#334155" if dark else "#e2e8f0",
    "social_text":     "#94a3b8" if dark else "#475569",
    "footer_bg":       "#1e293b" if dark else "#ffffff",
    "footer_border":   "#334155" if dark else "#e2e8f0",
    "footer_text":     "#64748b" if dark else "#94a3b8",
    "badge_text":      "#64748b" if dark else "#94a3b8",
    "assistant_text":  "#e2e8f0" if dark else "#1e293b",
    "back_hover_bg":   "#1e293b" if dark else "#f5f3ff",
    "starter_bg":      "#1e293b" if dark else "#ffffff",
    "starter_hover":   "linear-gradient(135deg, #312e81 0%, #3730a3 100%)" if dark else "linear-gradient(135deg, #f5f3ff 0%, #ede9fe 100%)",
    "starter_active":  "linear-gradient(135deg, #3730a3 0%, #4338ca 100%)" if dark else "linear-gradient(135deg, #ede9fe 0%, #ddd6fe 100%)",
}

# ── Massive CSS with theme variables ───────────────────────
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@300;400;500;600;700&display=swap');

    /* ══════════════════════════════════════════════
       GLOBAL RESET & THEME
       ══════════════════════════════════════════════ */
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
        max-width: 800px;
        margin: 0 auto;
        padding-top: 0 !important;
    }}

    /* ══════════════════════════════════════════════
       THEME TOGGLE
       ══════════════════════════════════════════════ */
    .theme-toggle-row {{
        display: flex;
        justify-content: flex-end;
        padding: 8px 12px 0 0;
    }}

    /* ══════════════════════════════════════════════
       HERO SECTION
       ══════════════════════════════════════════════ */
    .hero-section {{
        text-align: center;
        padding: 2.5rem 1.5rem 1rem;
        position: relative;
    }}
    .hero-avatar {{
        width: 90px;
        height: 90px;
        border-radius: 50%;
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a78bfa 100%);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 2.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 8px 32px rgba(99, 102, 241, 0.35);
        animation: pulse-glow 3s ease-in-out infinite;
    }}
    @keyframes pulse-glow {{
        0%, 100% {{ box-shadow: 0 8px 32px rgba(99, 102, 241, 0.35); }}
        50% {{ box-shadow: 0 8px 48px rgba(99, 102, 241, 0.55); }}
    }}
    .hero-name {{
        font-size: 2rem !important;
        font-weight: 800 !important;
        color: {T['hero_name']} !important;
        margin: 0 0 0.25rem 0 !important;
        letter-spacing: -0.03em;
    }}
    .hero-tagline {{
        font-size: 1.05rem !important;
        color: {T['tagline']} !important;
        margin: 0 0 1rem 0 !important;
        font-weight: 400;
    }}

    /* Social links row */
    .social-links {{
        display: flex;
        gap: 10px;
        justify-content: center;
        margin-bottom: 0.5rem;
    }}
    .social-links a {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 500;
        text-decoration: none !important;
        transition: all 0.2s ease;
        border: 1px solid {T['social_border']};
        background: {T['social_bg']};
        color: {T['social_text']} !important;
    }}
    .social-links a:hover {{
        border-color: #6366f1;
        color: #6366f1 !important;
        box-shadow: 0 2px 12px rgba(99, 102, 241, 0.15);
        transform: translateY(-1px);
    }}

    /* ══════════════════════════════════════════════
       DIVIDER
       ══════════════════════════════════════════════ */
    .section-divider {{
        width: 48px;
        height: 3px;
        background: linear-gradient(90deg, #6366f1, #a78bfa);
        border-radius: 2px;
        margin: 1.5rem auto;
    }}

    /* ══════════════════════════════════════════════
       STARTER CARDS
       ══════════════════════════════════════════════ */
    .stButton > button {{
        background: {T['starter_bg']} !important;
        color: {T['text']} !important;
        border: 1px solid {T['card_border']} !important;
        border-radius: 14px !important;
        padding: 1rem 1.1rem !important;
        font-size: 0.88rem !important;
        font-weight: 500 !important;
        text-align: left !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        line-height: 1.4 !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04) !important;
    }}
    .stButton > button:hover {{
        border-color: #6366f1 !important;
        background: {T['starter_hover']} !important;
        color: {T['text']} !important;
        box-shadow: 0 4px 20px rgba(99, 102, 241, 0.15) !important;
        transform: translateY(-2px);
    }}
    .stButton > button:active,
    .stButton > button:focus {{
        background: {T['starter_active']} !important;
        color: {T['text']} !important;
        border-color: #6366f1 !important;
    }}

    /* ══════════════════════════════════════════════
       CHAT MESSAGES
       ══════════════════════════════════════════════ */
    [data-testid="stChatMessage"] {{
        border-radius: 16px !important;
        margin-bottom: 10px !important;
        padding: 1rem 1.2rem !important;
        animation: fadeSlideUp 0.35s ease-out;
        border: none !important;
    }}
    @keyframes fadeSlideUp {{
        from {{ opacity: 0; transform: translateY(8px); }}
        to   {{ opacity: 1; transform: translateY(0); }}
    }}

    /* Assistant messages */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {{
        background: {T['card_bg']} !important;
        border: 1px solid {T['card_border']} !important;
        box-shadow: 0 1px 4px rgba(0,0,0,0.04) !important;
    }}

    /* User messages */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {{
        background: linear-gradient(135deg, #6366f1, #818cf8) !important;
        border: none !important;
    }}
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) p,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) span,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) div {{
        color: #ffffff !important;
    }}

    /* Force correct text on assistant messages */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) p,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) span,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) li,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) div,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) strong {{
        color: {T['assistant_text']} !important;
    }}

    /* ══════════════════════════════════════════════
       THINKING INDICATOR
       ══════════════════════════════════════════════ */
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
        background: #6366f1;
        animation: thinking-bounce 1.4s ease-in-out infinite;
    }}
    .thinking-dots span:nth-child(2) {{ animation-delay: 0.2s; }}
    .thinking-dots span:nth-child(3) {{ animation-delay: 0.4s; }}
    @keyframes thinking-bounce {{
        0%, 80%, 100% {{ transform: scale(0.6); opacity: 0.4; }}
        40% {{ transform: scale(1); opacity: 1; }}
    }}

    /* ══════════════════════════════════════════════
       CHAT INPUT
       ══════════════════════════════════════════════ */
    [data-testid="stChatInput"] {{
        border-radius: 16px !important;
        border: 1.5px solid {T['input_border']} !important;
        box-shadow: 0 4px 24px rgba(0,0,0,0.06) !important;
        background: {T['input_bg']} !important;
    }}
    [data-testid="stChatInput"] textarea {{
        color: {T['text']} !important;
        background-color: {T['input_bg']} !important;
        font-family: 'Source Sans 3', sans-serif !important;
    }}
    [data-testid="stChatInput"] button {{
        color: #6366f1 !important;
    }}

    /* ══════════════════════════════════════════════
       FOOTER
       ══════════════════════════════════════════════ */
    .built-with {{
        text-align: center;
        padding: 1.2rem 1rem;
        margin-top: 1rem;
    }}
    .built-with-inner {{
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: {T['footer_bg']};
        border: 1px solid {T['footer_border']};
        border-radius: 24px;
        padding: 8px 20px;
        font-size: 0.75rem;
        color: {T['footer_text']} !important;
    }}
    .built-with-inner span {{
        color: {T['footer_text']} !important;
    }}
    .built-with-inner .tech {{
        color: #6366f1 !important;
        font-weight: 600;
    }}

    /* ══════════════════════════════════════════════
       SPINNER
       ══════════════════════════════════════════════ */
    .stSpinner > div {{
        border-top-color: #6366f1 !important;
    }}

    /* ══════════════════════════════════════════════
       HIDE STREAMLIT CHROME
       ══════════════════════════════════════════════ */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header {{visibility: hidden;}}
    [data-testid="stToolbar"] {{visibility: hidden;}}
    [data-testid="stSidebar"] {{display: none !important;}}
    [data-testid="stSidebarCollapsedControl"] {{display: none !important;}}
    button[kind="header"] {{display: none !important;}}


    /* ══════════════════════════════════════════════
       BACK TO HOME BUTTON
       ══════════════════════════════════════════════ */
    .back-home-container {{
        text-align: center;
        margin: 0.5rem 0 0.5rem;
    }}
    .back-home-container .stButton > button {{
        background: transparent !important;
        border: 1px solid {T['card_border']} !important;
        border-radius: 24px !important;
        padding: 0.4rem 1.2rem !important;
        font-size: 0.8rem !important;
        font-weight: 500 !important;
        color: #6366f1 !important;
        cursor: pointer;
        transition: all 0.2s ease !important;
    }}
    .back-home-container .stButton > button:hover {{
        background: {T['back_hover_bg']} !important;
        border-color: #6366f1 !important;
        transform: translateY(-1px);
    }}

    /* ══════════════════════════════════════════════
       RAG BADGE
       ══════════════════════════════════════════════ */
    .rag-badge {{
        text-align: center;
        padding: 0.5rem;
        font-size: 0.7rem;
        color: {T['badge_text']} !important;
    }}
    .rag-badge a {{
        color: #6366f1 !important;
        text-decoration: none;
        font-weight: 500;
    }}
    .rag-badge a:hover {{
        text-decoration: underline;
    }}

    /* ══════════════════════════════════════════════
       RESPONSIVE
       ══════════════════════════════════════════════ */
    @media (max-width: 640px) {{
        .hero-name {{ font-size: 1.5rem !important; }}
        .hero-tagline {{ font-size: 0.9rem !important; }}
        .social-links a {{ font-size: 0.72rem; padding: 4px 10px; }}
        .settings-container {{ top: 8px; right: 8px; }}
    }}
</style>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
# THEME TOGGLE — simple Streamlit toggle, top-right
# ════════════════════════════════════════════════════════════
toggle_cols = st.columns([8, 1])
with toggle_cols[1]:
    new_dark = st.toggle("🌙" if not dark else "☀️", value=dark, key="_theme_toggle")
    if new_dark != dark:
        st.session_state.dark = new_dark
        st.query_params["theme"] = "dark" if new_dark else "light"
        st.rerun()


# ── Helpers ────────────────────────────────────────────────
def call_chat_api(question: str) -> dict | None:
    """Call the FastAPI /chat endpoint with conversation history."""
    history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[-10:]
    ]
    try:
        resp = requests.post(
            f"{API_URL}/chat",
            json={"question": question, "chat_history": history},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        st.error("⚠️ Can't reach the backend. Make sure the API server is running.")
        return None
    except Exception as e:
        st.error(f"⚠️ Something went wrong: {e}")
        return None


def typewriter_stream(text: str):
    """Generator that yields words one-by-one for st.write_stream (typewriter effect)."""
    words = text.split(" ")
    for i, word in enumerate(words):
        yield word + (" " if i < len(words) - 1 else "")
        time.sleep(0.03)


def process_question(question: str):
    """Send question to API, display answer, update session."""
    st.session_state.messages.append({"role": "user", "content": question})
    result = call_chat_api(question)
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
# HERO + STARTER CARDS — shown when conversation hasn't started
# ════════════════════════════════════════════════════════════
if len(st.session_state.messages) <= 1:
    st.markdown("""
    <div class="hero-section">
        <div class="hero-avatar">👩‍💼</div>
        <h1 class="hero-name">Shailza Dubey</h1>
        <p class="hero-tagline">
            Product Manager · B2B SaaS · HRTech · Fintech
        </p>
        <div class="social-links">
            <a href="https://www.linkedin.com/in/shailzadubey/" target="_blank">
                🔗 LinkedIn
            </a>
            <a href="mailto:shailza13@gmail.com">
                ✉️ Email
            </a>
        </div>
        <div class="section-divider"></div>
    </div>
    """, unsafe_allow_html=True)

    STARTERS = [
        "What's your professional background?",
        "What kind of projects have you worked on?",
        "What are your key skills?",
        "Tell me about your experience at UKG",
        "What's your educational background?",
        "Why should we hire you?",
    ]

    s_cols = st.columns(2)
    for i, q in enumerate(STARTERS):
        col = s_cols[i % 2]
        if col.button(q, key=f"starter_{i}", use_container_width=True):
            process_question(q)
            st.rerun()


# ════════════════════════════════════════════════════════════
# BACK TO HOME — shown when user has started chatting
# ════════════════════════════════════════════════════════════
if len(st.session_state.messages) > 1:
    with st.container():
        st.markdown('<div class="back-home-container">', unsafe_allow_html=True)
        if st.button("← Back to Home", key="back_home"):
            st.session_state.messages = []
            st.session_state.greeted = False
            st.session_state.project_picked = False
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
# CHAT HISTORY
# ════════════════════════════════════════════════════════════
for msg in st.session_state.messages:
    avatar = "👩‍💼" if msg["role"] == "assistant" else "💬"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])


# ════════════════════════════════════════════════════════════
# PROJECT CARDS — appear after a project-related question
# ════════════════════════════════════════════════════════════
PROJECT_KEYWORDS = ["project", "case stud", "portfolio", "what have you built",
                    "what did you work on", "work on", "worked on"]

def _last_user_asked_about_projects() -> bool:
    """Check if the most recent user message was about projects."""
    for msg in reversed(st.session_state.messages):
        if msg["role"] == "user":
            q = msg["content"].lower()
            return any(kw in q for kw in PROJECT_KEYWORDS)
    return False

if _last_user_asked_about_projects() and not st.session_state.get("project_picked"):
    st.markdown(
        f'<p style="font-size:0.82rem; font-weight:600; color:{T["text_muted"]} !important; '
        'text-transform:uppercase; letter-spacing:0.08em; text-align:center; margin:1rem 0 0.5rem;">'
        'Want to dive deeper? Pick a project</p>',
        unsafe_allow_html=True,
    )

    PROJECT_CARDS = [
        {"icon": "✈️", "title": "Flight Data Platform", "question": "Tell me about the CGI Flight Data Platform project. What was the problem, your role, and the outcome?"},
        {"icon": "🧠", "title": "AI Skills Recommender", "question": "Tell me about the IBM SkillsBuild AI recommendation project. What did you build and what were the results?"},
        {"icon": "🔗", "title": "NetSuite Integration", "question": "Tell me about the UKG NetSuite integration project. What was your role and the business impact?"},
        {"icon": "⚡", "title": "GenAI Performance Reviews", "question": "Tell me about the GenAI performance review project at UKG. How did you use AI and what were the results?"},
        {"icon": "♿", "title": "Accessibility Redesign", "question": "Tell me about the UKG accessibility redesign project. What changes did you make and what was the impact?"},
        {"icon": "💰", "title": "Wallet & Financial Wellness", "question": "Tell me about the UKG Wallet and financial wellness project. What was the vision and your approach?"},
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
# CHAT INPUT — with "Let me think…" + typewriter streaming
# ════════════════════════════════════════════════════════════
if prompt := st.chat_input("Ask me anything about my experience…"):
    # 1. Show user message
    with st.chat_message("user", avatar="💬"):
        st.markdown(prompt)

    # 2. Show "Let me think…" + animated dots, then stream the answer
    with st.chat_message("assistant", avatar="👩‍💼"):
        # Animated thinking indicator
        thinking_placeholder = st.empty()
        thinking_placeholder.markdown(
            '<div class="thinking-indicator">'
            'Let me think'
            '<span class="thinking-dots"><span></span><span></span><span></span></span>'
            '</div>',
            unsafe_allow_html=True,
        )

        # Call the API
        st.session_state.messages.append({"role": "user", "content": prompt})
        result = call_chat_api(prompt)

        # Clear the thinking indicator
        thinking_placeholder.empty()

        if result:
            # Typewriter streaming — word by word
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
<div class="built-with">
    <div class="built-with-inner">
        <span>Built with</span>
        <span class="tech">RAG</span>
        <span>·</span>
        <span class="tech">Claude</span>
        <span>·</span>
        <span class="tech">ChromaDB</span>
        <span>·</span>
        <span class="tech">Python</span>
    </div>
</div>
<div class="rag-badge">
    This is an AI-powered talking portfolio — responses are grounded in real documents, never hallucinated.
    <br>
    <a href="https://www.linkedin.com/in/shailzadubey/" target="_blank">Connect with Shailza →</a>
</div>
""", unsafe_allow_html=True)
