import numpy as np
from arangodb.arango_client import get_db
from llm.ollama_client import ollama

db = get_db()
nodes = list(db.collection("nodes"))

def cosine(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def embed_query(text):
    return ollama(text, embedding=True)

query = input("Enter disease / drug / gene name: ")
qvec = embed_query(query)

scored = []

for n in nodes:
    if "embedding" not in n:
        continue
    score = cosine(qvec, n["embedding"])
    scored.append((score, n))

scored.sort(reverse=True, key=lambda x: x[0])

for score, n in scored[:10]:
    print(
        f"{n['entity_type']} | {n['raw'].get('name')} | score={score:.3f}"
    )
