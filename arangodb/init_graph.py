from arango_client import get_db

db = get_db()

if not db.has_collection("nodes"):
    db.create_collection("nodes")

if not db.has_collection("edges"):
    db.create_collection("edges", edge=True)
