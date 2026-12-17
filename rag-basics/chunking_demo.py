from pathlib import Path


def chunk_text(text, size=300, overlap=50):
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks

def chunk_by_paragraph(text):
    return [part.strip() for part in text.split("\n\n") if part.strip()]

path = Path(__file__).parent / "docs" / "test_environment.txt"
text = path.read_text(encoding="utf-8")

chunks = chunk_text(text, size=300, overlap=50)
print("Characters:", len(text))
print("Chunks:", len(chunks))
for i, chunk in enumerate(chunks, 1):
    print(f"\n--- Chunk {i} ---")
    print(chunk)
    
print("\n\n===== BY PARAGRAPH =====")
paragraphs = chunk_by_paragraph(text)
print("Chunks:", len(paragraphs))
for i, chunk in enumerate(paragraphs, 1):
    print(f"\n--- Chunk {i} ---")
    print(chunk)