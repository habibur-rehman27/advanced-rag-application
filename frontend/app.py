
import streamlit as st

st.set_page_config(
    page_title="Advanced Agentic RAG",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar
with st.sidebar:
    st.title("Knowledge Base")
    st.subheader("Documents")
    st.info("Document upload will be available soon.")

    st.divider()

    st.subheader("System Status")
    st.success("Frontend initialized")
    st.warning("Backend not connected")

# Main interface
st.title("Advanced Agentic RAG")
st.caption("Intelligent Document Question-Answering System")

st.divider()

st.subheader("AI Assistant")

st.info(
    "Welcome! This application will allow you to "
    "ask questions about your uploaded documents."
)

st.chat_input(
    "Ask a question about your documents...",
    disabled=True
)
