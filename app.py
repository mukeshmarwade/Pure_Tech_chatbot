import os
import streamlit as st
from src.rag import answer

LOGO = os.path.join(os.path.dirname(__file__), "assets", "logo.png")
HAS_LOGO = os.path.isfile(LOGO)

st.set_page_config(
    page_title="Pure Technology Assistant",
    page_icon=LOGO if HAS_LOGO else "🤖",
)

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #e0f7ff 0%, #f8fbff 52%, #f2eaff 100%);
        color: #16324f !important;
    }
    [data-testid="stHeader"] {
        background: transparent;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #dff4ff 0%, #ecfff8 100%);
    }
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stCaptionContainer"],
    h1, h2, h3 {
        color: #16324f !important;
    }
    [data-testid="stCaptionContainer"] {
        opacity: 1;
    }
    [data-testid="stChatMessage"] {
        background: rgba(255, 255, 255, 0.82);
        border: 1px solid rgba(14, 165, 233, 0.18);
        border-radius: 18px;
        box-shadow: 0 8px 24px rgba(30, 64, 175, 0.06);
        padding: 0.85rem 1rem;
    }
    [data-testid="stBottom"],
    [data-testid="stBottomBlockContainer"] {
        background: rgba(240, 249, 255, 0.96) !important;
    }
    [data-testid="stChatInput"] {
        background: #ffffff !important;
        border: 2px solid #7dd3fc;
        border-radius: 16px;
        box-shadow: 0 8px 22px rgba(14, 165, 233, 0.12);
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: #06b6d4;
    }
    [data-testid="stChatInput"] textarea {
        background: #ffffff !important;
        color: #16324f !important;
        -webkit-text-fill-color: #16324f !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #64748b !important;
        opacity: 1;
    }
    a {
        color: #0369a1 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if HAS_LOGO:
    # Logo in the sidebar/top-left corner (Streamlit >= 1.35)
    st.logo(LOGO)

    logo_column, title_column = st.columns([1, 6], gap="small")
    with logo_column:
        st.image(LOGO, width=88)
    with title_column:
        st.title("Pure Technology Assistant")
        st.caption("Answers are based only on puretechnology.in")
else:
    st.title("Pure Technology Assistant")
    st.caption("Answers are based only on puretechnology.in")

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if q := st.chat_input("Ask about Pure Technology..."):
    st.session_state.messages.append({"role": "user", "content": q})
    with st.chat_message("user"):
        st.markdown(q)
    with st.chat_message("assistant", avatar=LOGO if HAS_LOGO else "🤖"):
        with st.spinner("Searching the website..."):
            res = answer(q)
        text = res["answer"]
        if res["sources"]:
            text += "\n\n**Read more:**\n" + "\n".join(f"- {u}" for u in res["sources"])
        st.markdown(text)
    st.session_state.messages.append({"role": "assistant", "content": text})
