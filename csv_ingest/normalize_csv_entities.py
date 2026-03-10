from arangodb.arango_client import get_db

db = get_db()
nodes = db.collection("nodes")

NORMALIZE = {
    "gene/protein": "gene",
    "protein": "gene",
    "disease": "disease",
    "drug": "drug"
}

count = 0

for n in nodes:
    if n["source_file"] != "medical_csv":
        continue

    et = n["entity_type"]
    if et in NORMALIZE:
        nodes.update({
            "_key": n["_key"],
            "entity_type": NORMALIZE[et]
        })
        count += 1

print(f"Normalized {count} CSV nodes")
