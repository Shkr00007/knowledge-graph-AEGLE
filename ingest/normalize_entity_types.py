from arangodb.arango_client import get_db

db = get_db()
nodes = db.collection("nodes")

NORMALIZATION_MAP = {
    "cardiology": "department",
    "orthopedics": "department",
    "sepsis_episode": "diagnosis",
    'entity_type: patient': "patient",
    'entity_type: "patient"': "patient"
}

updated = 0

for n in nodes:
    et = n.get("entity_type", "").strip().lower()
    if et in NORMALIZATION_MAP:
        nodes.update({
            "_key": n["_key"],
            "entity_type": NORMALIZATION_MAP[et]
        })
        updated += 1

print(f"Normalized {updated} nodes")
