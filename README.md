# Advanced RAG Application — Agentic Document Question-Answering System

6th-semester Artificial Intelligence project, Superior University Lahore.

Documents upload karo, sawal poochho, jawab source aur match ke saath milega.
Agent decide karega ke jawab document se lena hai, web search se, ya seedha LLM se.

## Team aur roles
1. Habib-ur-Rehman (Leader) — SU92-BSCSM-S24-002 — RAG Architect + Backend Developer
2. Hamza Haider — SU92-BSCSM-S24-007 — Vector Database Manager
3. Ahsan Javed — SU92-BSCSM-S24-064 — Frontend Development
4. Umair Aftab — SU92-BSCSM-S24-240 — QA / Testing & Evaluation

## Folders
- `backend/` — FastAPI backend aur RAG pipeline (Habib-ur-Rehman)
- `vector_db/` — chunking, embeddings, ChromaDB (Hamza Haider)
- `frontend/` — Streamlit chat UI (Ahsan Javed)
- `evaluation/` — 30 sawalon ka test set aur results (Umair Aftab)

## Development plan
- Phase 1: Core — document upload, chunking, embeddings, ChromaDB, basic question answering
- Phase 2: Advanced — agentic routing, query rewriting, re-ranking, source citations, similarity %, hallucination check
- Phase 3: Evaluation — 30 test questions, basic RAG vs agentic RAG comparison
