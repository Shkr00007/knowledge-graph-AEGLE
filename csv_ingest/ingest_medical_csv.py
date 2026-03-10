import csv
import hashlib
from arangodb.arango_client import get_db

db = get_db()
nodes = db.collection("nodes")
edges = db.collection("edges")

CSV_PATH = "data/medical_csv.csv"   # <-- your real CSV file

def make_key(*parts):
    return hashlib.md5("|".join(parts).encode()).hexdigest()

def make_search_text(*values):
    return " ".join(v for v in values if v).lower()

with open(CSV_PATH, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for i, row in enumerate(reader):
        # ---- X entity ----
        x_key = make_key(row["x_type"], row["x_id"], row["x_name"])
        y_key = make_key(row["y_type"], row["y_id"], row["y_name"])

        x_node = {
            "_key": x_key,
            "entity_type": row["x_type"].lower(),
            "source_file": "medical_csv",
            "raw": {
                "id": row["x_id"],
                "name": row["x_name"],
                "type": row["x_type"],
                "source": row.get("x_source")
            },
            "search_text": make_search_text(
                row["x_id"], row["x_name"], row["x_type"]
            )
        }

        y_node = {
            "_key": y_key,
            "entity_type": row["y_type"].lower(),
            "source_file": "medical_csv",
            "raw": {
                "id": row["y_id"],
                "name": row["y_name"],
                "type": row["y_type"],
                "source": row.get("y_source")
            },
            "search_text": make_search_text(
                row["y_id"], row["y_name"], row["y_type"]
            )
        }

        # Insert nodes safely
        if not nodes.has(x_key):
            nodes.insert(x_node)

        if not nodes.has(y_key):
            nodes.insert(y_node)

        # Insert relationship edge
        edges.insert({
            "_from": f"nodes/{x_key}",
            "_to": f"nodes/{y_key}",
            "relation": row["relation"],
            "display_relation": row.get("display_relation"),
            "derived_by": "csv"
        })

        if i % 100000 == 0 and i > 0:
            print(f"Ingested {i} CSV rows")

print("CSV biomedical KG ingestion complete")
