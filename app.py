# app.py
# ─────────────────────────────────────────────────────────────────────────────
# Vineet Yadav — HealthKart Future AI Founders Application Chatbot
# Built with: Streamlit + Groq API (llama-3.3-70b-versatile)
#
# Architecture:
#   - profile.py   → all personal data + system prompt (no logic here)
#   - app.py       → UI layout, session state, API calls (this file)
#
# How it works:
#   1. On first load, an opening message is injected into chat history
#   2. User types a message → appended to st.session_state.messages
#   3. Full conversation history is sent to Groq API with Vineet's system prompt
#   4. LLM responds as Vineet → response appended to history and displayed
#
# Why Groq?
#   - Extremely fast inference (low-latency responses feel more natural in chat)
#   - Free tier is generous for demo/portfolio use
#   - Already used in DocuMind and AI Career Coach projects — familiar API
#   - OpenAI-compatible SDK makes the code clean and transferable
# ─────────────────────────────────────────────────────────────────────────────

import streamlit as st
from groq import Groq
from profile import (
    NAME, COLLEGE, DEGREE, YEAR,
    SKILLS, EXPERIENCE, PROJECTS, PUBLICATIONS,
    SYSTEM_PROMPT
)

# ─── Page config (must be first Streamlit call) ───────────────────────────────
st.set_page_config(
    page_title=f"{NAME} — AI/ML Engineer",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ─── Groq client ──────────────────────────────────────────────────────────────
# Reads GROQ_API_KEY from .streamlit/secrets.toml (local) or Streamlit Cloud secrets
# Groq uses an OpenAI-compatible interface — client.chat.completions.create()
client = Groq(api_key=st.secrets["GROQ_API_KEY"])

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', 'Segoe UI', sans-serif;
}

/* Hide Streamlit default hamburger & footer */
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: #0f0f0e;
    color: #f0f0ee;
}
section[data-testid="stSidebar"] * {
    color: #f0f0ee !important;
}
section[data-testid="stSidebar"] hr {
    border-color: #2a2a28;
}

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    border-radius: 12px;
    padding: 4px 0;
}

/* ── Quick-prompt buttons ── */
.stButton > button {
    border-radius: 20px !important;
    border: 1px solid #e0ddd8 !important;
    background: #f9f9f8 !important;
    color: #1a1a18 !important;
    font-size: 13px !important;
    padding: 6px 14px !important;
    transition: all 0.15s !important;
}
.stButton > button:hover {
    border-color: #2563eb !important;
    color: #2563eb !important;
    background: #eff4ff !important;
}

/* ── Chat input ── */
[data-testid="stChatInputTextArea"] {
    border-radius: 24px !important;
}
</style>
""", unsafe_allow_html=True)


# ─── Session state ────────────────────────────────────────────────────────────
# st.session_state persists data across Streamlit reruns (user interactions).
# We store the full conversation history here so Claude has context for follow-ups.

if "messages" not in st.session_state:
    # Seed the chat with an opening message from Vineet
    opening = (
        "Hey! I'm Vineet — an AI/ML engineer finishing my B.Tech at GGSIPU this year. "
        "I've done 6 research internships (including work at Virginia Tech, IIT BHU, IIT Delhi, and a Dubai-based AI startup) "
        "and I've published two peer-reviewed papers. "
        "Ask me anything — about my projects, skills, why I want to join HealthKart, or what I'd actually build here."
    )
    st.session_state.messages = [
        {"role": "assistant", "content": opening}
    ]

if "quick_prompt" not in st.session_state:
    st.session_state.quick_prompt = None


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"## 👤 {NAME}")
    st.markdown(f"**{DEGREE}**  \n{COLLEGE}  \n_{YEAR}_")
    st.markdown("---")

    # Skills
    st.markdown("### 🛠 Skills")
    for category, items in SKILLS.items():
        st.markdown(f"**{category}**")
        st.markdown(", ".join(items))
        st.markdown("")

    st.markdown("---")

    # Experience summary
    st.markdown("### 💼 Experience")
    for exp in EXPERIENCE:
        st.markdown(f"**{exp['role']}**  \n{exp['org']}  \n_{exp['period']}_")
        st.markdown("")

    st.markdown("---")

    # Projects
    st.markdown("### 🚀 Projects")
    for proj in PROJECTS:
        tech_str = " · ".join(proj["tech"])
        st.markdown(f"**{proj['name']}**  \n`{tech_str}`")
        st.markdown("")

    st.markdown("---")

    # Publications
    st.markdown("### 📄 Publications")
    for pub in PUBLICATIONS:
        st.markdown(f"- {pub['title']}  \n  *{pub['venue']}*")

    st.markdown("---")
    st.markdown("*HealthKart Future AI Founders Application*")


# ─── Main chat area ───────────────────────────────────────────────────────────
st.markdown("### Ask me anything")
st.caption("This chatbot speaks as Vineet. Ask about his projects, research, skills, or why he's applying.")

# Quick-prompt buttons (shown above the chat)
QUICK_PROMPTS = [
    "Tell me about yourself",
    "What projects have you built?",
    "Why HealthKart specifically?",
    "What do you want to build?",
    "Walk me through your research experience",
    "What are your strongest technical skills?",
    "How does this chatbot work technically?",
]

cols = st.columns(3)
for i, prompt in enumerate(QUICK_PROMPTS):
    if cols[i % 3].button(prompt, key=f"qp_{i}"):
        st.session_state.quick_prompt = prompt

st.markdown("---")

# ─── Render conversation history ──────────────────────────────────────────────
for msg in st.session_state.messages:
    avatar = "🤖" if msg["role"] == "assistant" else "🧑"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])


# ─── Core function: call Groq API ─────────────────────────────────────────────
def get_groq_response(user_message: str) -> str:
    """
    Sends the full conversation history + system prompt to Groq.
    Returns the LLM's response as a string.

    Groq API is OpenAI-compatible:
      - client.chat.completions.create() works the same way
      - System prompt goes in messages[] as {"role": "system", ...}
      - Response is at choices[0].message.content

    Why send full history every time?
    LLMs are stateless — each API call is independent.
    We manually pass st.session_state.messages so the model
    remembers what was said earlier in the conversation.
    """
    # Add the new user message to history
    st.session_state.messages.append({"role": "user", "content": user_message})

    # Build the messages list: system prompt first, then full conversation history
    # Groq (unlike Anthropic) accepts the system prompt inside messages[]
    messages_with_system = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ] + st.session_state.messages

    # Call the Groq API
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",  # Fast, high-quality open-source model
        max_tokens=1024,
        temperature=0.7,                  # Slight creativity — sounds more human
        messages=messages_with_system
    )

    # Extract the text response (OpenAI-compatible format)
    assistant_message = response.choices[0].message.content

    # Save assistant reply to history for future turns
    st.session_state.messages.append({"role": "assistant", "content": assistant_message})

    return assistant_message


# ─── Handle quick-prompt button clicks ────────────────────────────────────────
if st.session_state.quick_prompt:
    user_input = st.session_state.quick_prompt
    st.session_state.quick_prompt = None  # Reset so it doesn't re-trigger

    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_input)

    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Thinking..."):
            reply = get_groq_response(user_input)
        st.markdown(reply)

    st.rerun()  # Refresh to show updated history cleanly


# ─── Handle typed input ───────────────────────────────────────────────────────
if user_input := st.chat_input("Ask me anything about Vineet…"):
    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_input)

    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Thinking..."):
            reply = get_groq_response(user_input)
        st.markdown(reply)