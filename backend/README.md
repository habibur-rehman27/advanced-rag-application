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
