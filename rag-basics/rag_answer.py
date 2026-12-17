import json
from pathlib import Path

import chromadb
from ollama import chat, embed

HERE = Path(__file__).parent

SYSTEM_PROMPT = (
    "You answer questions about a test environment using only the context provided. "
    "If the context does not contain the answer, reply exactly: I don't know."
)


def get_embedding(text):
    return embed(model="nomic-embed-text", input=text).embeddings[0]


def answer(collection, question):
    result = collection.query(query_embeddings=[get_embedding(question)], n_results=2)
    context = "\n\n".join(result["documents"][0])
    response = chat(
        model="llama3.2",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
        options={"temperature": 0},
    )
    return response.message.content.strip()


client = chromadb.PersistentClient(path=str(HERE / "chroma_db"))
collection = client.get_collection("test_environment")
tests = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))

for test in tests:
    reply = answer(collection, test["question"])
    refused = "don't know" in reply.lower() or "do not know" in reply.lower()
    kind = "NO ANSWER EXPECTED" if test["keyword"] is None else "answerable"
    print(f"[{kind}] {test['question']}")
    print(f"  -> {reply}")
    if test["keyword"] is None:
        print("  refused correctly" if refused else "  >>> DID NOT REFUSE (possible hallucination)")
    print()