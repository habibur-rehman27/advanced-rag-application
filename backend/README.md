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
Searches indexed chunks in ChromaDB using `search(question, top_k)` from `vector_db.vector_store`. Returns retrieved chunks only (no LLM answer yet).

- **Request JSON:**
  ```json
  {
    "question": "What is the refund policy?",
    "top_k": 3
  }
  ```
  (`top_k` is optional and defaults to `3`.)
- **Validation:** Returns HTTP `400` if `question` is empty or contains only spaces. If no document has been indexed yet, returns `results` as an empty list `[]`.
- **Example Response JSON:**
  ```json
  {
    "question": "What is the refund policy?",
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
- **`match_percent`:** Similarity score derived from cosine distance using `max(0, (1 - distance) * 100)`, rounded to 1 decimal place. Higher means a closer match to the question.

> **Note:** LLM answer generation comes in the next feature.
