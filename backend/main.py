from io import BytesIO
from pathlib import Path

from docx import Document
from fastapi import FastAPI, File, HTTPException, UploadFile
from pypdf import PdfReader

from vector_db.chunking import chunk_text

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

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

    chunks = chunk_text(text)

    return {
        "filename": filename,
        "file_type": extension.lstrip("."),
        "total_characters": len(text),
        "total_pages": total_pages,
        "total_chunks": len(chunks),
        "text_preview": text[:300],
    }
