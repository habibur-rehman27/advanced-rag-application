
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

try:
    from vector_db.chunking import chunk_text
except ImportError:
    from chunking import chunk_text


DB_PATH = Path(__file__).with_name("chroma_db")
MODEL_NAME = "all-MiniLM-L6-v2"

client = chromadb.PersistentClient(path=str(DB_PATH))

collection = client.get_or_create_collection(
    name="documents",
    metadata={"hnsw:space": "cosine"}
)

model = None


def get_model():
    global model

    if model is None:
        model = SentenceTransformer(MODEL_NAME)

    return model


def add_document(text, source_name, chunk_size=1000, overlap=200):
    chunks = chunk_text(text, chunk_size=chunk_size, overlap=overlap)

    if not chunks:
        return 0

    collection.delete(where={"source_name": source_name})

    embeddings = get_model().encode(chunks).tolist()

    ids = [
        f"{source_name}_{i}"
        for i in range(len(chunks))
    ]

    metadatas = [
        {"source_name": source_name}
        for chunk in chunks
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)


def search(query, top_k=3):
    if top_k <= 0 or collection.count() == 0:
        return []

    query_embedding = get_model().encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    matches = []

    for i in range(len(results["documents"][0])):
        matches.append({
            "text": results["documents"][0][i],
            "source_name": results["metadatas"][0][i]["source_name"],
            "distance": results["distances"][0][i]
        })

    return matches


if __name__ == "__main__":
    file_path = Path(__file__).with_name("sample_policy.txt")

    with open(file_path, "r", encoding="utf-8") as file:
        text = file.read()

    total_chunks = add_document(
        text,
        "sample_policy.txt",
        chunk_size=300,
        overlap=50
    )

    results = search("What is the refund policy?", top_k=3)

    print("Total chunks added:", total_chunks)

    for i, result in enumerate(results, start=1):
        print(f"\nResult {i}:")
        print("Source:", result["source_name"])
        print("Distance:", result["distance"])
        print("Text:", result["text"])

    refund_line = "Refunds are accepted within 14 days with a valid receipt."

    found = len(results) > 0 and refund_line in results[0]["text"]

    print("\nRefund line found in first result:", found)
