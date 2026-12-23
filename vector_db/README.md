# Vector Database

## Document Chunking

Chunking is the process of dividing a large document into smaller pieces called chunks.

These chunks will later be converted into embeddings and stored in ChromaDB. This helps the system find relevant information when answering user questions.

## Default Chunk Size

The default chunk size is 1000 characters.

This size keeps chunks manageable while preserving useful information from the document.

## Overlap

The default overlap is 200 characters.

Overlap means repeating some characters from the previous chunk in the next chunk.

It helps maintain context between chunks and prevents important information from being lost when a document is divided.

## Testing

A sample policy document is provided in sample_policy.txt.

Run this command from the project root directory:

python vector_db/chunking.py

The test displays:
- Total number of chunks.
- Each chunk's number.
- First 80 characters of each chunk.
- Whether the refund policy line was found.