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
Accepts a single uploaded document (multipart form field `file`) and extracts its text in memory without saving it to disk.

- **Supported file types:** `.pdf`, `.docx`, `.txt`
- **Validation:** Returns HTTP `400` for unsupported extensions, empty files, unreadable files, or files where no text can be extracted.
- **Chunking:** Uses `chunk_text` from `vector_db.chunking` with default chunk size (`1000`) and overlap (`200`).
- **Response JSON:**
  - `filename`: Uploaded file name
  - `file_type`: `pdf`, `docx`, or `txt`
  - `total_characters`: Total number of extracted characters
  - `total_pages`: Number of pages for PDF files, `null` for `.docx` and `.txt`
  - `total_chunks`: Number of chunks produced by `chunk_text`
  - `text_preview`: First 300 characters of the extracted text

> **Note:** Document storage, embeddings, ChromaDB indexing, and question answering will be added in later features.
