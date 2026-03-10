from arangodb.arango_client import get_db

db = get_db()
nodes = list(db.collection("nodes"))
edges = db.collection("edges")

patient_index = {}

for n in nodes:
    raw = n["raw"]
    pid = raw.get("patient_id") or raw.get("mrn")
    if pid:
        patient_index.setdefault(pid, []).append(n)

for pid, group in patient_index.items():
    if len(group) > 1:
        root = group[0]
        for other in group[1:]:
            edges.insert({
                "_from": f"nodes/{root['_key']}",
                "_to": f"nodes/{other['_key']}",
                "relation": "SAME_PATIENT"
            })

print("Patient merging edges created")
