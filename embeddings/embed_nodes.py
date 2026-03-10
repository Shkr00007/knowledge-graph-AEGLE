from arangodb.arango_client import get_db
from llm.ollama_client import ollama

db = get_db()
nodes = db.collection("nodes")

def embed(text):
    prompt = f"""
Return a dense embedding vector for the following biomedical concept.
Text:
{text}
"""
    return ollama(prompt, embedding=True)  # assumes your ollama client supports embeddings

count = 0

for n in nodes:
    if n.get("embedding"):
        continue

    text = f"""
Entity Type: {n.get("entity_type")}
Name: {n["raw"].get("name", "")}
ID: {n["raw"].get("id", "")}
"""

    vector = embed(text)

    nodes.update({
        "_key": n["_key"],
        "embedding": vector
    })

    count += 1
    if count % 1000 == 0:
        print(f"Embedded {count} nodes")

print("Node embedding complete")
