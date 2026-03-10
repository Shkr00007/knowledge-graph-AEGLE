from arangodb.arango_client import get_db
from llm.entity_classifier import classify_entity

db = get_db()
nodes = db.collection("nodes")

count = 0

for n in nodes:
    if n.get("entity_type") == "unknown":
        etype = classify_entity(n["raw"])
        nodes.update({
            "_key": n["_key"],
            "entity_type": etype
        })
        count += 1
        print(f"Updated {n['_key']} → {etype}")

print(f"\nClassified {count} nodes")
