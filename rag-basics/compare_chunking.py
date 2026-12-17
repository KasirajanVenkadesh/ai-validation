import json
from pathlib import Path
from ollama import embed

HERE = Path(__file__).parent


def get_embedding(text):
    return embed(model="nomic-embed-text", input=text).embeddings[0]


def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    size_a = sum(x * x for x in a) ** 0.5
    size_b = sum(x * x for x in b) ** 0.5
    return dot / (size_a * size_b)


def chunk_fixed(text, size=300, overlap=50):
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks


def chunk_by_paragraph(text):
    return [part.strip() for part in text.split("\n\n") if part.strip()]


def evaluate(name, chunks, tests):
    vectors = [get_embedding(c) for c in chunks]
    passed = 0
    answerable = 0
    print(f"\n===== {name} ({len(chunks)} chunks) =====")
    for test in tests:
        q_vector = get_embedding(test["question"])
        scores = [similarity(q_vector, v) for v in vectors]
        best = scores.index(max(scores))
        keyword = test["keyword"]
        if keyword is None:
            result = "(no answer)"
        else:
            answerable += 1
            if keyword in chunks[best]:
                passed += 1
                result = "PASS"
            else:
                result = "FAIL"
        print(f"{result:12} {max(scores):.2f}  {test['question']}")
    print(f"Retrieval: {passed}/{answerable} = {passed / answerable:.0%}")


text = (HERE / "docs" / "test_environment.txt").read_text(encoding="utf-8")
tests = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))

evaluate("Fixed size 300, overlap 50", chunk_fixed(text), tests)
evaluate("By paragraph", chunk_by_paragraph(text), tests)