import csv, uuid
from arangodb.arango_client import get_db
from llm.ollama_client import ollama

db = get_db()
nodes = db.collection("nodes")
edges = db.collection("edges")

def ingest_csv(path):
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            key_x = str(uuid.uuid4())
            key_y = str(uuid.uuid4())

            nodes.insert({
                "_key": key_x,
                "entity_type": row["x_type"],
                "source_file": path,
                "raw": row
            })

            nodes.insert({
                "_key": key_y,
                "entity_type": row["y_type"],
                "source_file": path,
                "raw": row
            })

            edges.insert({
                "_from": f"nodes/{key_x}",
                "_to": f"nodes/{key_y}",
                "relation": row["relation"],
                "confidence": 1.0,
                "derived_by": "csv"
            })
