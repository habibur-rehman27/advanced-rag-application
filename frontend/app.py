
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Advanced Agentic RAG",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Check backend connection
try:
    response = requests.get(
        f"{API_URL}/health",
        timeout=5
    )
    backend_connected = (
        response.status_code == 200
        and response.json().get("status") == "ok"
    )
except (requests.RequestException, ValueError):
    backend_connected = False

# Store successful uploads for the current session
if "uploaded_documents" not in st.session_state:
    st.session_state.uploaded_documents = []

# Sidebar
with st.sidebar:
    st.title("Knowledge Base")
    st.subheader("Documents")

    uploaded_files = st.file_uploader(
        "Upload your documents",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    if st.button(
        "Process Documents",
        disabled=not backend_connected or not uploaded_files
    ):
        progress = st.progress(0)

        for index, file in enumerate(uploaded_files):
            with st.spinner(f"Processing {file.name}..."):
                try:
                    response = requests.post(
                        f"{API_URL}/upload",
                        files={
                            "file": (
                                file.name,
                                file.getvalue(),
                                file.type
                            )
                        },
                        timeout=300
                    )

                    if response.status_code == 200:
                        data = response.json()

                        if data.get("indexed"):
                            st.session_state.uploaded_documents.append(data)
                            st.success(f"{file.name} indexed successfully.")
                        else:
                            st.error(f"{file.name} was not indexed.")

                    else:
                        st.error(
                            f"Upload failed: {file.name} "
                            f"(HTTP {response.status_code})"
                        )

                except requests.RequestException:
                    st.error(f"Connection failed for {file.name}.")

                progress.progress(
                    (index + 1) / len(uploaded_files)
                )

    st.divider()

    st.subheader("Processed Documents")

    if st.session_state.uploaded_documents:
        for document in st.session_state.uploaded_documents:
            with st.expander(document["filename"]):
                st.write("File type:", document["file_type"])
                st.write("Characters:", document["total_characters"])
                st.write("Chunks:", document["total_chunks"])
                st.write("Status: Indexed")
    else:
        st.caption("No documents processed yet.")

    st.divider()

    st.subheader("System Status")
    st.success("Frontend initialized")

    if backend_connected:
        st.success("Backend connected")
    else:
        st.error("Backend disconnected")

# Main interface
st.title("Advanced Agentic RAG")
st.caption("Intelligent Document Question-Answering System")

st.divider()

st.subheader("AI Assistant")

st.info(
    "Upload and process your documents using the sidebar."
)

st.chat_input(
    "Ask a question about your documents...",
    disabled=True
)
