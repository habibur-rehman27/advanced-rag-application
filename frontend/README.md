
# Advanced RAG Application - Frontend

Developed by Ahsan Javed.

## Features

- Multiple PDF, DOCX and TXT document uploads.
- Document processing and indexing status.
- FastAPI backend integration.
- AI-powered document question answering.
- Separate chat sessions and conversation history.
- Source filename and similarity percentage.
- Backend connection and error handling.

## Installation

Install the project dependencies from the root directory:

    pip install -r requirements.txt

## Running the Application

Start the FastAPI backend first:

    uvicorn backend.main:app --reload

Open a second terminal and run the frontend:

    streamlit run frontend/app.py

Frontend URL: http://localhost:8501

Backend URL: http://127.0.0.1:8000

## Usage

1. Upload PDF, DOCX or TXT documents.
2. Click Process Documents.
3. Enter a question in the chat box.
4. View the answer, source and similarity percentage.
5. Ask follow-up questions in the same conversation.
6. Use New Chat to start a separate conversation.

## Notes

- The backend must be running before using the frontend.
- Gemini configuration is managed by the backend.
- No API key is required in the frontend.
- Chat history is maintained within the current Streamlit session.
