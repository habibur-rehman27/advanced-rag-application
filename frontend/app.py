
import html
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Advanced RAG Application",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# THEME AND STYLING
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background: #F5F6F8;
    color: #30343B;
}

[data-testid="stHeader"] {
    background: #F5F6F8;
}

[data-testid="stSidebar"] {
    background: #E9EBEE;
    border-right: 1px solid #D9DDE2;
}

.block-container {
    max-width: 1100px;
    padding-top: 2.5rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4, p, label {
    color: #30343B;
}

[data-testid="stCaptionContainer"] p {
    color: #717780;
}

.app-header {
    padding: 12px 0 24px;
    border-bottom: 1px solid #DDE1E6;
    margin-bottom: 25px;
}

.app-header h1 {
    font-size: 29px;
    font-weight: 650;
    letter-spacing: -0.8px;
    margin: 0;
}

.app-header p {
    color: #747B85;
    font-size: 14px;
    margin: 8px 0 0;
}

.sidebar-brand {
    padding: 12px 0 20px;
}

.sidebar-brand h2 {
    font-size: 22px;
    margin: 0;
}

.sidebar-brand p {
    font-size: 13px;
    color: #747B85;
    margin-top: 5px;
}

.stButton > button {
    width: 100%;
    min-height: 42px;
    border-radius: 10px;
    border: 1px solid #D4D8DE;
    background: #FFFFFF;
    color: #343942;
    font-weight: 500;
    transition: background 0.15s ease;
}

.stButton > button:hover {
    background: #E9ECF0;
    color: #252A32;
    border-color: #A6AFBA;
}

.stButton > button[kind="primary"] {
    background: #343942;
    color: white;
    border-color: #343942;
}

.stButton > button[kind="primary"] p {
    color: white;
}

.stButton > button[kind="primary"]:hover {
    background: #4B525D;
}

.welcome-area {
    text-align: center;
    padding: 35px 10px 30px;
}

.welcome-icon {
    background: #E2E5E9;
    border: 1px solid #D2D7DE;
    border-radius: 16px;
    width: 60px;
    height: 60px;
    margin: 0 auto 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 27px;
}

.welcome-area h2 {
    font-size: 32px;
    letter-spacing: -0.8px;
    margin-bottom: 12px;
}

.welcome-area p {
    color: #747B85;
    font-size: 15px;
}

.step-card {
    background: white;
    border: 1px solid #DDE1E6;
    border-radius: 13px;
    min-height: 155px;
    padding: 20px;
}

.step-icon {
    background: #EEF0F3;
    color: #343942;
    width: 36px;
    height: 36px;
    border-radius: 9px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    margin-bottom: 12px;
}

.step-card h4 {
    margin: 0 0 7px;
    font-size: 15px;
    font-weight: 600;
}

.step-card p {
    font-size: 13px;
    color: #747B85;
    line-height: 1.6;
    margin: 0;
}

[data-testid="stChatMessage"] {
    background: #FFFFFF;
    border: 1px solid #DFE3E8;
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 12px;
}

[data-testid="stChatInput"] {
    background: #FFFFFF;
    border: 1px solid #CED3DA;
    border-radius: 16px;
    padding: 7px;
    box-shadow: 0 4px 18px rgba(30, 40, 50, 0.05);
}

[data-testid="stBottomBlockContainer"] {
    background: #F5F6F8;
}

[data-testid="stChatInput"] textarea {
    background: #FFFFFF !important;
    color: #30343B !important;
}

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #DDE1E6;
    border-radius: 10px;
}

.answer-label {
    font-size: 12px;
    font-weight: 650;
    color: #717780;
    letter-spacing: 0.5px;
    margin-bottom: 10px;
}

.source-card {
    background: #F5F6F8;
    border: 1px solid #E1E4E8;
    border-radius: 10px;
    padding: 14px;
    margin: 14px 0;
    font-size: 13px;
}

.status-strip {
    display: flex;
    align-items: center;
    gap: 8px;
    background: #F8F9FA;
    border: 1px solid #D9DDE2;
    border-radius: 9px;
    padding: 10px 12px;
    font-size: 13px;
    color: #343942;
}

.status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "uploaded_documents" not in st.session_state:
    st.session_state.uploaded_documents = []

if "chats" not in st.session_state:
    st.session_state.chats = {
        1: {"title": "New Chat", "turns": []}
    }

if "active_chat" not in st.session_state:
    st.session_state.active_chat = 1

if "composer_revision" not in st.session_state:
    st.session_state.composer_revision = 0

if "upload_notices" not in st.session_state:
    st.session_state.upload_notices = []


# --------------------------------------------------
# BACKEND CONNECTION
# --------------------------------------------------

def check_backend():
    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=5
        )

        return (
            response.status_code == 200
            and response.json().get("status") == "ok"
        )

    except (requests.RequestException, ValueError):
        return False


def backend_error(response):
    try:
        data = response.json()

        if isinstance(data, dict):
            detail = (
                data.get("detail")
                or data.get("llm_error")
                or data.get("message")
                or data
            )
        else:
            detail = data

    except ValueError:
        detail = response.text or response.reason

    return f"HTTP {response.status_code}: {detail}"


backend_connected = check_backend()


# --------------------------------------------------
# CHAT MANAGEMENT
# --------------------------------------------------

def new_chat():
    chat_id = max(st.session_state.chats.keys()) + 1

    st.session_state.chats[chat_id] = {
        "title": f"New Chat {chat_id}",
        "turns": []
    }

    st.session_state.active_chat = chat_id
    st.session_state.upload_notices = []


def clear_chat():
    chat_id = st.session_state.active_chat

    st.session_state.chats[chat_id] = {
        "title": "New Chat",
        "turns": []
    }

    st.session_state.composer_revision += 1
    st.session_state.upload_notices = []


def short_title(text, limit=32):
    if len(text) > limit:
        return text[:limit - 3] + "..."

    return text


# --------------------------------------------------
# DOCUMENT PROCESSING
# --------------------------------------------------

def save_document(data):
    documents = st.session_state.uploaded_documents

    # Update an existing record instead of adding a duplicate.
    for index, document in enumerate(documents):

        if document.get("filename") == data.get("filename"):
            documents[index] = data
            return

    documents.append(data)


def process_files(files):
    notices = []
    successful = True

    progress = st.progress(0)

    for index, file in enumerate(files):

        with st.spinner(f"Processing {file.name}..."):

            try:
                response = requests.post(
                    f"{API_URL}/upload",
                    files={
                        "file": (
                            file.name,
                            file.getvalue(),
                            file.type or "application/octet-stream"
                        )
                    },
                    timeout=300
                )

                if response.status_code == 200:
                    data = response.json()

                    if data.get("indexed"):
                        save_document(data)

                        notices.append((
                            "success",
                            f"{file.name} indexed successfully."
                        ))

                    else:
                        successful = False

                        notices.append((
                            "error",
                            f"{file.name} was not indexed."
                        ))

                else:
                    successful = False

                    notices.append((
                        "error",
                        f"{file.name}: {backend_error(response)}"
                    ))

            except (requests.RequestException, ValueError) as error:
                successful = False

                notices.append((
                    "error",
                    f"Upload failed for {file.name}: {error}"
                ))

        progress.progress((index + 1) / len(files))

    progress.empty()

    st.session_state.upload_notices = notices

    return successful


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("""
    <div class="sidebar-brand">
        <h2>Knowledge Base</h2>
        <p>Document workspace</p>
    </div>
    """, unsafe_allow_html=True)

    st.button(
        "＋ New Chat",
        type="primary",
        use_container_width=True,
        on_click=new_chat
    )

    st.divider()

    st.subheader("Conversations")

    selected_chat = st.selectbox(
        "Select conversation",
        options=list(st.session_state.chats.keys()),
        format_func=lambda chat_id: short_title(
            st.session_state.chats[chat_id]["title"]
        ),
        key="active_chat",
        label_visibility="collapsed"
    )

    st.button(
        "Clear Chat",
        use_container_width=True,
        on_click=clear_chat
    )

    st.divider()

    st.subheader("Documents")

    st.caption(
        "Attach PDF, DOCX or TXT files using the chat box."
    )

    documents = st.session_state.uploaded_documents

    if documents:

        st.caption(f"{len(documents)} indexed document(s)")

        for document in documents:

            with st.expander(
                short_title(document.get("filename", "Document"), 35)
            ):

                st.write(
                    "Filename:",
                    document.get("filename", "Unknown")
                )

                st.write(
                    "Type:",
                    document.get("file_type", "Unknown")
                )

                st.write(
                    "Characters:",
                    document.get("total_characters", 0)
                )

                st.write(
                    "Chunks:",
                    document.get("total_chunks", 0)
                )

                st.caption("● Indexed")

    else:
        st.caption("No documents indexed yet.")

    st.divider()

    status_color = "#38805D" if backend_connected else "#C44D4D"

    status_text = (
        "Backend connected"
        if backend_connected
        else "Backend disconnected"
    )

    st.markdown(f"""
    <div class="status-strip">
        <span class="status-dot"
              style="background:{status_color}">
        </span>
        {status_text}
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# SIMILARITY SCORE
# --------------------------------------------------

def show_similarity(value):

    try:
        score = max(0, min(float(value), 100))

    except (ValueError, TypeError):
        return

    if score >= 70:
        color = "#38805D"
        label = "High match"

    elif score >= 40:
        color = "#B58A25"
        label = "Moderate match"

    else:
        color = "#C44D4D"
        label = "Low match"

    st.markdown(f"""
    <div style="
        display:flex;
        justify-content:space-between;
        margin:10px 0 7px;
        font-size:13px;
        color:{color};
        font-weight:600;
    ">
        <span>{label}</span>
        <span>{score:.1f}%</span>
    </div>

    <div style="
        background:#E3E6EA;
        height:7px;
        border-radius:6px;
        overflow:hidden;
    ">
        <div style="
            background:{color};
            width:{score}%;
            height:7px;
            border-radius:6px;
        "></div>
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# ANSWER DISPLAY
# --------------------------------------------------

def answer_not_found(answer):

    normalized = str(answer or "").strip().lower()

    return (
        "i could not find this in the uploaded documents"
        in normalized
    )


def display_answer(turn):

    with st.chat_message("assistant"):

        if turn.get("error"):
            st.error(turn["error"])
            return

        answer = turn.get("answer")

        if not answer:
            st.warning("No answer was returned by the backend.")
            return

        st.markdown(
            '<div class="answer-label">ANSWER</div>',
            unsafe_allow_html=True
        )

        st.markdown(answer)

        rewritten = turn.get("rewritten_question")

        if (
            rewritten
            and rewritten.strip().lower()
            != turn["question"].strip().lower()
        ):
            st.caption("System interpreted your question as:")
            st.text(rewritten)

        # Do not show misleading scores or sources
        # when the requested information was not found.
        if answer_not_found(answer):
            return

        source = turn.get("source_name")

        if source:

            safe_source = html.escape(str(source))

            st.markdown(f"""
            <div class="source-card">
                <strong>Source document</strong><br>
                {safe_source}
            </div>
            """, unsafe_allow_html=True)

            if turn.get("match_percent") is not None:
                show_similarity(turn["match_percent"])

        results = turn.get("results") or []

        if results:

            with st.expander(
                f"View retrieved sources ({len(results)})"
            ):

                for index, result in enumerate(results):

                    st.markdown(f"**Retrieved passage {index + 1}**")

                    st.caption(
                        result.get("source_name", "Unknown source")
                    )

                    st.text(
                        result.get("text", "No text returned.")
                    )

                    if result.get("match_percent") is not None:
                        show_similarity(result["match_percent"])

                    if index < len(results) - 1:
                        st.divider()


# --------------------------------------------------
# MAIN WORKSPACE
# --------------------------------------------------

st.markdown("""
<div class="app-header">
    <h1>Advanced RAG Application</h1>
    <p>Intelligent Document Question-Answering System</p>
</div>
""", unsafe_allow_html=True)

current_chat = st.session_state.chats[selected_chat]
turns = current_chat["turns"]

composer_key = (
    f"composer_{selected_chat}_"
    f"{st.session_state.composer_revision}"
)


# Show document processing messages.
for notice_type, message in st.session_state.upload_notices:

    if notice_type == "success":
        st.success(message)

    else:
        st.error(message)


if not backend_connected:
    st.warning(
        "Backend is unavailable. Please start the FastAPI server."
    )


# --------------------------------------------------
# WELCOME SCREEN
# --------------------------------------------------

if not turns:

    st.markdown("""
    <div class="welcome-area">
        <div class="welcome-icon">▤</div>
        <h2>How can I help with your documents?</h2>
        <p>
            Upload your files, ask questions and explore
            answers supported by your documents.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown("""
        <div class="step-card">
            <div class="step-icon">＋</div>
            <h4>Upload documents</h4>
            <p>Attach PDF, DOCX or TXT files to your workspace.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
        <div class="step-card">
            <div class="step-icon">?</div>
            <h4>Ask a question</h4>
            <p>Ask about the information in your documents.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:

        st.markdown("""
        <div class="step-card">
            <div class="step-icon">✓</div>
            <h4>Explore answers</h4>
            <p>Review the answer, source passages and similarity.</p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.caption("Suggested questions")

    suggestions = [
        "Summarize this document.",
        "What are the key points?",
        "Explain the main topic."
    ]

    suggestion_columns = st.columns(3)

    for index, suggestion in enumerate(suggestions):

        with suggestion_columns[index]:

            if st.button(
                suggestion,
                key=f"suggestion_{index}",
                disabled=not backend_connected,
                use_container_width=True
            ):
                st.session_state[composer_key] = suggestion


# --------------------------------------------------
# EXISTING CONVERSATION
# --------------------------------------------------

for turn in turns:

    with st.chat_message("user"):
        st.write(turn["question"])

    display_answer(turn)


st.caption(
    "Attach files using the attachment button "
    "or drag them into the message input."
)


# --------------------------------------------------
# CHAT INPUT WITH FILE ATTACHMENTS
# --------------------------------------------------

submission = st.chat_input(
    "Ask anything about your documents...",
    key=composer_key,
    accept_file="multiple",
    file_type=["pdf", "docx", "txt"],
    disabled=not backend_connected
)


# --------------------------------------------------
# PROCESS SUBMISSION
# --------------------------------------------------

if submission:

    question = (submission.text or "").strip()
    files = submission.files or []

    st.session_state.upload_notices = []

    if question:

        # Display the question immediately before loading.
        with st.chat_message("user"):
            st.write(question)

    # Index attached documents before requesting an answer.
    if files:

        upload_success = process_files(files)

        if not upload_success:

            if question:
                turns.append({
                    "question": question,
                    "answer": None,
                    "error": (
                        "One or more attachments could not be indexed. "
                        "Please check the upload messages and try again."
                    )
                })

            st.rerun()

    if not question:
        st.rerun()

    history = [
        {
            "question": turn["question"],
            "answer": turn["answer"]
        }
        for turn in turns
        if turn.get("answer") is not None
        and not turn.get("error")
    ]

    if not turns or current_chat["title"].startswith("New Chat"):
        current_chat["title"] = short_title(question)

    result = {
        "question": question,
        "answer": None,
        "rewritten_question": None,
        "source_name": None,
        "match_percent": None,
        "results": [],
        "error": None
    }

    with st.chat_message("assistant"):

        with st.spinner(
            "Searching documents and generating answer..."
        ):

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

                    result["rewritten_question"] = data.get(
                        "rewritten_question"
                    )

                    result["source_name"] = data.get("source_name")

                    result["match_percent"] = data.get(
                        "match_percent"
                    )

                    result["results"] = data.get("results") or []

                    if result["answer"] is None:

                        result["error"] = (
                            data.get("llm_error")
                            or "The backend could not generate an answer."
                        )

                else:
                    result["error"] = backend_error(response)

            except (requests.RequestException, ValueError) as error:

                result["error"] = (
                    f"Unable to get a backend response: {error}"
                )

    turns.append(result)

    st.rerun()
