import json
from pathlib import Path

import chromadb
from ollama import embed

HERE = Path(__file__).parent


def get_embedding(text):
    return embed(model="nomic-embed-text", input=text).embeddings[0]


def chunk_by_paragraph(text):
    return [part.strip() for part in text.split("\n\n") if part.strip()]


text = (HERE / "docs" / "test_environment.txt").read_text(encoding="utf-8")
chunks = chunk_by_paragraph(text)
tests = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))

# Create (or open) a database stored in the chroma_db folder
client = chromadb.PersistentClient(path=str(HERE / "chroma_db"))
collection = client.get_or_create_collection("test_environment")

# Store each chunk with its embedding and some metadata
collection.upsert(
    ids=[f"chunk-{i}" for i in range(len(chunks))],
    documents=chunks,
    embeddings=[get_embedding(c) for c in chunks],
    metadatas=[{"source": "test_environment.txt", "chunk": i} for i in range(len(chunks))],
)
print("Chunks stored:", collection.count())
print()

passed = 0
answerable = 0
for test in tests:
    result = collection.query(
        query_embeddings=[get_embedding(test["question"])],
        n_results=1,
    )
    top_chunk = result["documents"][0][0]
    distance = result["distances"][0][0]

    keyword = test["keyword"]
    if keyword is None:
        outcome = "(no answer)"
    else:
        answerable += 1
        if keyword in top_chunk:
            passed += 1
            outcome = "PASS"
        else:
            outcome = "FAIL"
    print(f"{outcome:12} distance {distance:.2f}  {test['question']}")

print()
print(f"Retrieval: {passed}/{answerable} = {passed / answerable:.0%}")