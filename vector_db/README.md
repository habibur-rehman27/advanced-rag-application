
# Vector Database

This folder handles document chunking, embeddings, and vector search.

## 1. Document Chunking

The `chunking.py` file splits large text into smaller chunks.

- Default chunk size: 1000 characters
- Default overlap: 200 characters
- Overlap helps preserve context between chunks.

## 2. Embeddings

The `vector_store.py` file uses the `all-MiniLM-L6-v2` model to convert text chunks and search queries into numerical embeddings.

This model is lightweight and suitable for semantic similarity search.

## 3. ChromaDB

ChromaDB stores the document embeddings, text chunks, and source metadata.

The database is stored locally in the `chroma_db` folder.

## 4. Functions

### add_document(text, source_name)

- Splits the document into chunks.
- Generates embeddings for each chunk.
- Stores chunks and embeddings in ChromaDB.
- Saves the source name as metadata.
- Replaces existing chunks when the same source is added again.
- Returns the total number of chunks.

### search(query, top_k=3)

- Converts the query into an embedding.
- Finds the nearest matching chunks.
- Returns text, source name, and distance.
- Lower distance means a closer match.

## 5. Testing

Install the required packages:

    pip install chromadb sentence-transformers

Run chunking:

    python vector_db/chunking.py

Run vector search:

    python vector_db/vector_store.py

The first run downloads the all-MiniLM-L6-v2 model. Internet is required.

ChromaDB data and downloaded model files should not be committed to Git.
