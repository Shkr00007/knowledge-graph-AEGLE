import csv, uuid
from arangodb.arango_client import get_db

db = get_db()
nodes = db.collection("nodes")
edges = db.collection("edges")

with open("data/medical_csv.xlsx", "r") as f:
    reader = csv.DictReader(f)
    for i, row in enumerate(reader):
        if i > 50:
            break

        x = str(uuid.uuid4())
        y = str(uuid.uuid4())

        nodes.insert({
            "_key": x,
            "entity_type": row["x_type"],
            "source_file": "medical_csv",
            "raw": row
        })

        nodes.insert({
            "_key": y,
            "entity_type": row["y_type"],
            "source_file": "medical_csv",
            "raw": row
        })

        edges.insert({
            "_from": f"nodes/{x}",
            "_to": f"nodes/{y}",
            "relation": row["relation"],
            "derived_by": "csv"
        })

print("CSV sample ingested")
