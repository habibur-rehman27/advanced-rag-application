# Backend — Habib-ur-Rehman (RAG Architect + Backend Developer)
- FastAPI app yahan banegi: document upload endpoint, sawal-jawab endpoint.
- RAG pipeline: sawal -> top chunks -> LLM jawab, source aur match % ke saath.
- API keys `.env` mein rakho, Git par kabhi commit mat karo.

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the server:
   ```bash
   uvicorn backend.main:app --reload
   ```
3. Open the health check in your browser:
   ```
   http://127.0.0.1:8000/health
   ```

## Endpoints

### `GET /`
Returns a basic status message confirming the backend is running.

### `GET /health`
Returns `{"status": "ok"}`.

### `POST /upload`
Accepts a single uploaded document (multipart form field `file`), extracts its text in memory without saving the original file to disk, and indexes its chunks in ChromaDB using `add_document(text, filename)` from `vector_db.vector_store`.

- **Supported file types:** `.pdf`, `.docx`, `.txt`
- **Validation:** Returns HTTP `400` for unsupported extensions, empty files, unreadable files, or files where no text can be extracted.
- **Chunking & Indexing:** Uses `add_document` from `vector_db.vector_store`, which splits text via `vector_db.chunking`, generates embeddings with `all-MiniLM-L6-v2`, and stores chunks in ChromaDB.
- **Response JSON:**
  - `filename`: Uploaded file name
  - `file_type`: `pdf`, `docx`, or `txt`
  - `total_characters`: Total number of extracted characters
  - `total_pages`: Number of pages for PDF files, `null` for `.docx` and `.txt`
  - `total_chunks`: Number of chunks indexed (returned by `add_document`)
  - `text_preview`: First 300 characters of the extracted text
  - `indexed`: `true` when the document has been indexed in ChromaDB

### `POST /ask`
Searches indexed chunks in ChromaDB using `search(rewritten_question, top_k)` from `vector_db.vector_store`, then sends the question and retrieved chunks to Gemini (`google-genai`) to generate a short answer grounded **only** in those chunks.

- **Request JSON:**
  ```json
  {
    "question": "And how many days do I have for that?",
    "top_k": 3,
    "history": [
      {
        "question": "What is the refund policy?",
        "answer": "Refunds are accepted within 14 days with a valid receipt."
      }
    ]
  }
  ```
  - `top_k` is optional and defaults to `3`.
  - `history` is optional (list of previous `{"question": "...", "answer": "..."}` turns). It is sent by the frontend with each request and is not stored in a database.
- **Query Rewriting (Chat Memory):**
  - If `history` is missing or empty, no extra Gemini call is made and `rewritten_question` is the original question.
  - If `history` is provided, the backend uses at most the **last 5 turns** and asks Gemini to rewrite the follow-up into a standalone question before searching ChromaDB.
  - If rewriting fails, the backend falls back to the original question and continues without crashing.
- **Validation & Fallbacks:**
  - Returns HTTP `400` if `question` is empty or contains only spaces.
  - If no document chunks are found, returns `"answer": "I could not find this in the uploaded documents."` and `"results": []`.
  - If `GEMINI_API_KEY` is missing or the Gemini call fails, it still returns the retrieved `results` with `"answer": null` and a clear `llm_error` message.
- **Example Response JSON:**
  ```json
  {
    "question": "And how many days do I have for that?",
    "rewritten_question": "How many days do I have to get a refund?",
    "answer": "You have 14 days with a valid receipt to get a refund.",
    "source_name": "policy.txt",
    "match_percent": 75.0,
    "results": [
      {
        "text": "Refunds are accepted within 14 days with a valid receipt.",
        "source_name": "policy.txt",
        "distance": 0.25,
        "match_percent": 75.0
      }
    ]
  }
  ```
- **Top-level fields:** `question`, `rewritten_question`, `answer` (short grounded answer from Gemini, or `null` if generation fails), plus `source_name` and `match_percent` copied from the first result for easy display.
- **`match_percent`:** Similarity score derived from cosine distance using `max(0, (1 - distance) * 100)`, rounded to 1 decimal place. Higher means a closer match to the question.

## Environment Variables (`.env`)

Create a `.env` file in the project root (never commit it to Git):

```env
GEMINI_API_KEY=your_gemini_api_key_here
# Optional override (default: gemini-3.5-flash-lite)
GEMINI_MODEL=gemini-3.5-flash-lite
```

> **Security:** Keep your real `GEMINI_API_KEY` only in `.env`. Never hardcode it in code, print it in logs, or commit `.env` to Git.
