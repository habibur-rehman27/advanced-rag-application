from pathlib import Path


def chunk_text(text, chunk_size=1000, overlap=200):
    if not text:
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return chunks


if __name__ == "__main__":
    file_path = Path(__file__).with_name("sample_policy.txt")

    with open(file_path, "r", encoding="utf-8") as file:
        text = file.read()

    chunks = chunk_text(text, chunk_size=300, overlap=50)

    print("Total chunks:", len(chunks))

    for i, chunk in enumerate(chunks, start=1):
        print(f"\nChunk {i}:")
        print(chunk[:80])

    refund_line = "Refunds are accepted within 14 days with a valid receipt."

    found = any(refund_line in chunk for chunk in chunks)

    print("\nRefund line found:", found)