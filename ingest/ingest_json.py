# import json, uuid
# from arangodb.arango_client import get_db
# from llm.schema_analyzer import analyze_schema

# db = get_db()
# nodes = db.collection("nodes")
# edges = db.collection("edges")

# def ingest_file(path):
#     data = json.load(open(path))

#     for record in data:
#         node_key = str(uuid.uuid4())

#         analysis = analyze_schema(record, path)

#         nodes.insert({
#             "_key": node_key,
#             "entity_type": analysis.get("entity", "unknown"),
#             "source_file": path,
#             "raw": record
#         })
import json
import sys
import uuid
from arangodb.arango_client import get_db
from llm.schema_analyzer import analyze_schema

if len(sys.argv) < 2:
    print("Usage: python ingest_json.py <json_file_path>")
    sys.exit(1)

json_path = sys.argv[1]

db = get_db()
nodes = db.collection("nodes")

with open(json_path, "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"Ingesting {len(data)} records from {json_path}")

for record in data:
    node_key = str(uuid.uuid4())

    try:
        analysis = analyze_schema(record, json_path)
        entity_type = analysis.get("entity", "unknown")
    except Exception:
        entity_type = "unknown"

    nodes.insert({
        "_key": node_key,
        "entity_type": entity_type,
        "source_file": json_path,
        "raw": record
    })

print("Ingestion completed.")
