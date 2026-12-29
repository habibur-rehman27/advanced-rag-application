from io import BytesIO
import os
from pathlib import Path

from docx import Document
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from google import genai
from pydantic import BaseModel
from pypdf import PdfReader

from vector_db.vector_store import add_document, search

load_dotenv(override=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
MAX_HISTORY_TURNS = 5
NOT_FOUND_MESSAGE = "I could not find this in the uploaded documents."


class HistoryTurn(BaseModel):
    question: str
    answer: str


class AskRequest(BaseModel):
    question: str
    top_k: int = 3
    history: list[HistoryTurn] | None = None


def rewrite_question(question: str, history: list[HistoryTurn]) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or not history:
        return question

    model_name = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
    recent_turns = history[-MAX_HISTORY_TURNS:]
    formatted_history = "\n".join(
        f"User: {turn.question}\nAssistant: {turn.answer}"
        for turn in recent_turns
    )
    prompt = (
        "Rewrite the user's follow-up question into a complete, standalone question "
        "using the conversation history below.\n"
        "Return only the rewritten question, nothing else.\n\n"
        f"Conversation History:\n{formatted_history}\n\n"
        f"Current Question: {question}\n"
        "Rewritten Question:"
    )

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
        rewritten = (response.text or "").strip()
        return rewritten or question
    except Exception:
        return question


def generate_answer(question: str, chunks: list[str]) -> tuple[str | None, str | None]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None, "GEMINI_API_KEY is missing. Add it to your .env file."

    model_name = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
    context = "\n\n".join(
        f"[Chunk {i}]\n{chunk}" for i, chunk in enumerate(chunks, start=1)
    )
    prompt = (
        "You are a helpful document question-answering assistant.\n"
        "Answer ONLY using the provided document chunks below.\n"
        f'If the answer is not in the chunks, reply exactly with: "{NOT_FOUND_MESSAGE}"\n'
        "Do not use outside knowledge.\n"
        "Keep the answer short and clear.\n\n"
        f"Document Chunks:\n{context}\n\n"
        f"Question: {question}\n"
        "Answer:"
    )

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
        answer_text = (response.text or "").strip()
        if not answer_text:
            return None, "Gemini returned an empty answer."
        return answer_text, None
    except Exception as exc:
        safe_error = str(exc).replace(api_key, "[REDACTED]")
        return None, f"Failed to generate answer with Gemini: {safe_error}"

app = FastAPI(title="Advanced RAG Application")


@app.get("/")
def read_root():
    return {"message": "Advanced RAG Application backend is running"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    filename = file.filename or ""
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Unsupported file type '{extension or 'unknown'}'. "
                "Only .pdf, .docx, and .txt files are allowed."
            ),
        )

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    total_pages = None

    try:
        if extension == ".txt":
            text = content.decode("utf-8")
        elif extension == ".pdf":
            reader = PdfReader(BytesIO(content))
            total_pages = len(reader.pages)
            pages_text = [page.extract_text() or "" for page in reader.pages]
            text = "\n".join(pages_text)
        else:  # .docx
            document = Document(BytesIO(content))
            text = "\n".join(paragraph.text for paragraph in document.paragraphs)
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=400,
            detail="Could not decode .txt file as UTF-8 text.",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Could not read uploaded {extension} file: {exc}",
        ) from exc

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="No text could be extracted from the uploaded file.",
        )

    total_chunks = add_document(text, filename)

    return {
        "filename": filename,
        "file_type": extension.lstrip("."),
        "total_characters": len(text),
        "total_pages": total_pages,
        "total_chunks": total_chunks,
        "text_preview": text[:300],
        "indexed": True,
    }


@app.post("/ask")
def ask_question(request: AskRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty.",
        )

    if request.history:
        rewritten_question = rewrite_question(question, request.history)
    else:
        rewritten_question = question

    matches = search(rewritten_question, request.top_k)

    results = [
        {
            "text": match["text"],
            "source_name": match["source_name"],
            "distance": match["distance"],
            "match_percent": round(max(0, (1 - match["distance"]) * 100), 1),
        }
        for match in matches
    ]

    if not results:
        return {
            "question": request.question,
            "rewritten_question": rewritten_question,
            "answer": NOT_FOUND_MESSAGE,
            "source_name": None,
            "match_percent": None,
            "results": [],
        }

    top_source_name = results[0]["source_name"]
    top_match_percent = results[0]["match_percent"]
    chunk_texts = [item["text"] for item in results]
    answer, llm_error = generate_answer(rewritten_question, chunk_texts)

    payload = {
        "question": request.question,
        "rewritten_question": rewritten_question,
        "answer": answer,
        "source_name": top_source_name,
        "match_percent": top_match_percent,
        "results": results,
    }
    if llm_error:
        payload["llm_error"] = llm_error

    return payload
