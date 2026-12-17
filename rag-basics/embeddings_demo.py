from ollama import embed


def get_embedding(text):
    return embed(model="nomic-embed-text", input=text).embeddings[0]


def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    size_a = sum(x * x for x in a) ** 0.5
    size_b = sum(x * x for x in b) ** 0.5
    return dot / (size_a * size_b)


base = "The checkout page is broken"
others = [
    "Users cannot pay at checkout",
    "Payment fails with an error",
    "The footer has a typo",
    "How do I bake bread?",
]

base_vector = get_embedding(base)
print("Vector length:", len(base_vector))
print()
for text in others:
    score = similarity(base_vector, get_embedding(text))
    print(f"{score:.2f}  {text}")