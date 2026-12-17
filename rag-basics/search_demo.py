from pathlib import Path
from ollama import embed


def get_embedding(text):
    return embed(model="nomic-embed-text", input=text).embeddings[0]


def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    size_a = sum(x * x for x in a) ** 0.5
    size_b = sum(x * x for x in b) ** 0.5
    return dot / (size_a * size_b)


def chunk_by_paragraph(text):
    return [part.strip() for part in text.split("\n\n") if part.strip()]


path = Path(__file__).parent / "docs" / "test_environment.txt"
chunks = chunk_by_paragraph(path.read_text(encoding="utf-8"))
vectors = [get_embedding(c) for c in chunks]

# (question, a word that must appear in the correct chunk; None = no answer exists)
tests = [
    ("How often is staging refreshed?", "Monday"),
    ("How do I get a new test account?", "ticket"),
    ("Why can't I log in to staging?", "expired password"),
    ("Can I use my real credit card in the payment sandbox?", "blocked"),
    ("When can I run load tests?", "Friday"),
    ("What is the office wifi password?", None),
]

passed = 0
answerable = 0
for question, keyword in tests:
    q_vector = get_embedding(question)
    scores = [similarity(q_vector, v) for v in vectors]
    best = scores.index(max(scores))
    top_chunk = chunks[best]

    if keyword is None:
        result = "(no answer expected)"
    else:
        answerable += 1
        if keyword in top_chunk:
            passed += 1
            result = "PASS"
        else:
            result = "FAIL"

    print(f"{result:22} {max(scores):.2f}  {question}")
    print(f"{'':22}       -> {top_chunk[:70]}...")

print()
print(f"Retrieval: {passed}/{answerable} answerable questions found the right chunk")