import streamlit as st
import requests
import os
from dotenv import load_dotenv

load_dotenv()

BACKEND = os.getenv("BACKEND_URL", "http://localhost:8080")

st.set_page_config(page_title="Banking Assistant", page_icon="🏦", layout="centered")

# -- minimal css overrides --
st.markdown("""
<style>
    .main-title { font-size: 2.2rem; color: #1E3A8A; text-align: center; }
    .subtitle  { color: #6B7280; text-align: center; margin-bottom: 1.5rem; }
    .src-tag   { background: #E5E7EB; padding: 3px 8px; border-radius: 4px;
                 margin-right: 6px; font-size: 0.85rem; display: inline-block; }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-title">Banking Query Assistant</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Powered by Google Gemini AI</p>', unsafe_allow_html=True)

# sidebar: list what the bot knows about
with st.sidebar:
    st.header("Available Topics")
    st.markdown("""
    - Home Loans
    - Credit Cards
    - Personal Loans
    - Fixed Deposits & Investments
    - Net Banking & UPI
    - Account Policies
    - Complaints & Support
    """)
    st.divider()
    st.caption("Tip: ask specific questions for the best answers.")

# quick-start buttons
st.markdown("#### Try asking:")
left, right = st.columns(2)
with left:
    if st.button("Home loan eligibility?", use_container_width=True):
        st.session_state.query = "What is the eligibility criteria for home loan?"
    if st.button("Credit card types?", use_container_width=True):
        st.session_state.query = "What types of credit cards do you offer?"
with right:
    if st.button("How to reset UPI PIN?", use_container_width=True):
        st.session_state.query = "How do I reset my UPI PIN?"
    if st.button("FD interest rates?", use_container_width=True):
        st.session_state.query = "What are the current fixed deposit interest rates?"

st.divider()

query = st.text_input(
    "Ask your banking question:",
    value=st.session_state.get("query", ""),
    placeholder="e.g. What documents are needed for a personal loan?",
)

if "query" in st.session_state:
    del st.session_state.query

if st.button("Get Answer", type="primary", use_container_width=True):
    if not query or len(query.strip()) < 3:
        st.warning("Please type a question (at least 3 characters).")
    else:
        with st.spinner("Searching knowledge base..."):
            try:
                resp = requests.post(
                    f"{BACKEND}/api/chat",
                    json={"query": query, "num_sources": 3},
                    timeout=30,
                )

                if resp.ok:
                    data = resp.json()
                    st.markdown("### Answer")
                    st.success(data["answer"])

                    st.markdown("### Sources")
                    tags = "".join(
                        f'<span class="src-tag">{s}</span>' for s in data["sources"]
                    )
                    st.markdown(tags, unsafe_allow_html=True)
                else:
                    detail = resp.json().get("detail", "Unknown error")
                    st.error(f"Error: {detail}")

            except requests.exceptions.ConnectionError:
                st.error("Cannot reach the backend. Is the server running?")
            except requests.exceptions.Timeout:
                st.error("Request timed out. Please try again.")
            except Exception as exc:
                st.error(f"Something went wrong: {exc}")

st.divider()
st.caption("Your queries are processed securely. Need help? Call 1800-XXX-XXXX")
