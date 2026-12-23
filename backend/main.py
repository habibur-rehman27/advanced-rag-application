from fastapi import FastAPI

app = FastAPI(title="Advanced RAG Application")


@app.get("/")
def read_root():
    return {"message": "Advanced RAG Application backend is running"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
