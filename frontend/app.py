
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Advanced RAG Application",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "uploaded_documents" not in st.session_state:
    st.session_state.uploaded_documents = []

if "chats" not in st.session_state:
    st.session_state.chats = {
        1: {"title": "New Chat", "turns": []}
    }
    st.session_state.active_chat = 1


# Check backend connection
def check_backend():
    try:
        response = requests.get(
            f"{API_URL}/health", timeout=5
        )
        return (
            response.status_code == 200
            and response.json().get("status") == "ok"
        )
    except (requests.RequestException, ValueError):
        return False


backend_connected = check_backend()


# Sidebar
with st.sidebar:
    st.title("Knowledge Base")

    # Chat management
    if st.button("New Chat", use_container_width=True):
        chat_id = max(st.session_state.chats.keys()) + 1

        st.session_state.chats[chat_id] = {
            "title": f"New Chat {chat_id}",
            "turns": []
        }

        st.session_state.active_chat = chat_id

    st.subheader("Chat History")

    selected_chat = st.selectbox(
        "Select conversation",
        options=list(st.session_state.chats.keys()),
        format_func=lambda chat_id:
            st.session_state.chats[chat_id]["title"],
        key="active_chat"
    )

    st.divider()

    # Document upload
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
                            st.success(
                                f"{file.name} indexed successfully."
                            )
                        else:
                            st.error(f"{file.name} was not indexed.")

                    else:
                        st.error(
                            f"Upload failed: {file.name} "
                            f"(HTTP {response.status_code})"
                        )

                except (requests.RequestException, ValueError):
                    st.error(f"Upload failed for {file.name}.")

                progress.progress(
                    (index + 1) / len(uploaded_files)
                )

    st.divider()

    # Processed documents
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

    # System status
    st.subheader("System Status")
    st.success("Frontend initialized")

    if backend_connected:
        st.success("Backend connected")
    else:
        st.error("Backend disconnected")


# Main interface
st.title("Advanced RAG Application")
st.caption("Intelligent Document Question-Answering System")
st.divider()

st.subheader("AI Assistant")

current_chat = st.session_state.chats[selected_chat]
turns = current_chat["turns"]


# Display existing conversation
for turn in turns:

    with st.chat_message("user"):
        st.write(turn["question"])

    with st.chat_message("assistant"):

        if turn.get("answer") is not None:
            st.write(turn["answer"])

        if turn.get("error"):
            st.error(turn["error"])

        if turn.get("source_name"):
            st.caption(f"Source: {turn['source_name']}")

        if turn.get("match_percent") is not None:
            score = turn["match_percent"]
            st.write(f"Similarity Match: {score:.1f}%")
            st.progress(max(0.0, min(float(score) / 100, 1.0)))


if not turns:
    st.info("Upload a document and ask a question to get started.")

if not backend_connected:
    st.warning(
        "Backend is unavailable. Please start the FastAPI server."
    )


# Accept user questions
question = st.chat_input(
    "Ask a question about your documents...",
    disabled=not backend_connected
)

if question and question.strip():

    question = question.strip()

    # Send history of the selected chat only
    history = [
        {
            "question": turn["question"],
            "answer": turn["answer"]
        }
        for turn in turns
        if turn.get("answer") is not None
    ]

    if not turns:
        current_chat["title"] = question[:40]

    result = {
        "question": question,
        "answer": None,
        "source_name": None,
        "match_percent": None,
        "error": None
    }

    with st.spinner("Searching documents and generating answer..."):
        try:
            response = requests.post(
                f"{API_URL}/ask",
                json={
                    "question": question,
                    "top_k": 3,
                    "history": history[-5:]
                },
                timeout=120
            )

            if response.status_code == 200:
                data = response.json()

                result["answer"] = data.get("answer")
                result["source_name"] = data.get("source_name")
                result["match_percent"] = data.get("match_percent")

                if result["answer"] is None:
                    result["error"] = data.get(
                        "llm_error",
                        "The backend could not generate an answer."
                    )

            else:
                result["error"] = (
                    f"Backend request failed "
                    f"(HTTP {response.status_code})."
                )

        except (requests.RequestException, ValueError):
            result["error"] = (
                "Unable to get a response from the backend. "
                "Please check the connection and try again."
            )

    turns.append(result)

    st.rerun()
