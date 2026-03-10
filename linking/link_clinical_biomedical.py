from arangodb.arango_client import get_db
import re

db = get_db()
nodes = db.collection("nodes")
edges = db.collection("edges")

def normalize(text):
    if not text:
        return None
    return re.sub(r"[^a-z0-9 ]", "", text.lower()).strip()

# -------------------------
# Load biomedical entities
# -------------------------
biomedical_diseases = {}
biomedical_drugs = {}

for n in nodes:
    if n["source_file"] != "medical_csv":
        continue

    name = normalize(n["raw"].get("name"))
    if not name:
        continue

    if n["entity_type"] == "disease":
        biomedical_diseases[name] = n["_id"]

    if n["entity_type"] == "drug":
        biomedical_drugs[name] = n["_id"]

print(
    f"Loaded {len(biomedical_diseases)} diseases, "
    f"{len(biomedical_drugs)} drugs from CSV KG"
)

# -------------------------
# Link clinical → biomedical
# -------------------------
linked = 0

for n in nodes:
    if n["source_file"] != "clinical_master.json":
        continue

    raw = n["raw"]

    # ---- Diagnoses / comorbidities ----
    texts = []
    texts += raw.get("comorbidities", []) if isinstance(raw.get("comorbidities"), list) else []
    texts.append(raw.get("diagnosis_description"))
    texts.append(raw.get("primary_diagnosis_icd10"))

    for t in texts:
        key = normalize(t)
        if key in biomedical_diseases:
            edges.insert({
                "_from": n["_id"],
                "_to": biomedical_diseases[key],
                "relation": "MATCHES_DISEASE",
                "derived_by": "string_match"
            })
            linked += 1

    # ---- Medications ----
    med = normalize(raw.get("medication_instruction"))
    if med and med in biomedical_drugs:
        edges.insert({
            "_from": n["_id"],
            "_to": biomedical_drugs[med],
            "relation": "MATCHES_DRUG",
            "derived_by": "string_match"
        })
        linked += 1

print(f"Created {linked} clinical ↔ biomedical links")
