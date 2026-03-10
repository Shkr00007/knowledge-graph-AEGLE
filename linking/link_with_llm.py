# # # # # from arangodb.arango_client import get_db
# # # # # from llm.ollama_client import ollama
# # # # # import re

# # # # # db = get_db()
# # # # # nodes = db.collection("nodes")
# # # # # edges = db.collection("edges")

# # # # # def normalize(text):
# # # # #     if not text:
# # # # #         return ""
# # # # #     return re.sub(r"[^a-z0-9 ]", " ", text.lower()).strip()

# # # # # # -----------------------------
# # # # # # Load biomedical names
# # # # # # -----------------------------
# # # # # biomedical = []

# # # # # for n in nodes:
# # # # #     if n["source_file"] != "medical_csv":
# # # # #         continue
# # # # #     name = normalize(n["raw"].get("name"))
# # # # #     if not name:
# # # # #         continue

# # # # #     biomedical.append({
# # # # #         "id": n["_id"],
# # # # #         "type": n["entity_type"],
# # # # #         "name": name
# # # # #     })
# # # # # def find_candidates(text, limit=5):
# # # # #     tokens = set(normalize(text).split())
# # # # #     if not tokens:
# # # # #         return []

# # # # #     scored = []
# # # # #     for b in biomedical:
# # # # #         btokens = set(b["name"].split())
# # # # #         overlap = len(tokens & btokens)
# # # # #         if overlap > 0:
# # # # #             scored.append((overlap, b))

# # # # #     scored.sort(reverse=True, key=lambda x: x[0])
# # # # #     return [b for _, b in scored[:limit]]

# # # # # print(f"Loaded {len(biomedical)} biomedical entities")

# # # # import re
# # # # from arangodb.arango_client import get_db
# # # # from llm.ollama_client import ollama

# # # # # -------------------------------------------------
# # # # # Setup
# # # # # -------------------------------------------------
# # # # db = get_db()
# # # # nodes = db.collection("nodes")
# # # # edges = db.collection("edges")

# # # # # -------------------------------------------------
# # # # # Helpers
# # # # # -------------------------------------------------
# # # # def normalize(text: str) -> str:
# # # #     if not text:
# # # #         return ""
# # # #     return re.sub(r"[^a-z0-9 ]", " ", text.lower()).strip()


# # # # # -------------------------------------------------
# # # # # Load biomedical KG (from CSV)
# # # # # -------------------------------------------------
# # # # biomedical_entities = []

# # # # for n in nodes:
# # # #     if n.get("source_file") != "medical_csv":
# # # #         continue

# # # #     name = normalize(n.get("raw", {}).get("name"))
# # # #     if not name:
# # # #         continue

# # # #     biomedical_entities.append({
# # # #         "id": n["_id"],
# # # #         "type": n["entity_type"],   # disease / drug / gene
# # # #         "name": name
# # # #     })

# # # # print(f"[INFO] Loaded {len(biomedical_entities)} biomedical entities")


# # # # # -------------------------------------------------
# # # # # Candidate narrowing (cheap)
# # # # # -------------------------------------------------
# # # # def find_candidates(clinical_text: str, limit: int = 5):
# # # #     tokens = set(normalize(clinical_text).split())
# # # #     if not tokens:
# # # #         return []

# # # #     scored = []

# # # #     for b in biomedical_entities:
# # # #         btokens = set(b["name"].split())
# # # #         overlap = len(tokens & btokens)
# # # #         if overlap > 0:
# # # #             scored.append((overlap, b))

# # # #     scored.sort(reverse=True, key=lambda x: x[0])
# # # #     return [b for _, b in scored[:limit]]


# # # # # -------------------------------------------------
# # # # # LLM confirmation (strict)
# # # # # -------------------------------------------------
# # # # def llm_confirm(clinical_text: str, candidate: dict) -> bool:
# # # #     prompt = f"""
# # # # You are a biomedical expert.

# # # # Decide if the clinical term and biomedical concept refer to the SAME disease or drug.

# # # # Clinical term:
# # # # "{clinical_text}"

# # # # Biomedical concept:
# # # # "{candidate['name']}" (type: {candidate['type']})

# # # # Answer ONLY one word:
# # # # MATCH or NO_MATCH
# # # # """
# # # #     response = ollama(prompt).strip().upper()
# # # #     return response == "MATCH"


# # # # # -------------------------------------------------
# # # # # Main linking logic
# # # # # -------------------------------------------------
# # # # linked = 0
# # # # checked = 0

# # # # for n in nodes:
# # # #     if n.get("source_file") != "clinical_master.json":
# # # #         continue

# # # #     raw = n.get("raw", {})

# # # #     clinical_texts = []

# # # #     # comorbidities (list)
# # # #     if isinstance(raw.get("comorbidities"), list):
# # # #         clinical_texts.extend(raw["comorbidities"])

# # # #     # diagnosis text
# # # #     if raw.get("diagnosis_description"):
# # # #         clinical_texts.append(raw["diagnosis_description"])

# # # #     # medication text
# # # #     if raw.get("medication_instruction"):
# # # #         clinical_texts.append(raw["medication_instruction"])

# # # #     for text in clinical_texts:
# # # #         candidates = find_candidates(text)

# # # #         for c in candidates:
# # # #             checked += 1

# # # #             if llm_confirm(text, c):
# # # #                 edges.insert({
# # # #                     "_from": n["_id"],
# # # #                     "_to": c["id"],
# # # #                     "relation": f"MATCHES_{c['type'].upper()}",
# # # #                     "derived_by": "llm"
# # # #                 })
# # # #                 linked += 1
# # # #                 break  # stop after first confident match

# # # # print(
# # # #     f"\n[RESULT] Created {linked} clinical ↔ biomedical links "
# # # #     f"(checked {checked} candidates)"
# # # # )


# # # import re
# # # from arangodb.arango_client import get_db
# # # from llm.ollama_client import ollama

# # # # -------------------------------------------------
# # # # Setup
# # # # -------------------------------------------------
# # # db = get_db()
# # # nodes = db.collection("nodes")
# # # edges = db.collection("edges")

# # # # -------------------------------------------------
# # # # Helpers
# # # # -------------------------------------------------
# # # def normalize(text):
# # #     if not text:
# # #         return ""
# # #     return re.sub(r"[^a-z0-9 ]", " ", str(text).lower()).strip()


# # # # -------------------------------------------------
# # # # Load biomedical KG (CSV nodes)
# # # # -------------------------------------------------
# # # biomedical_entities = []

# # # for n in nodes:
# # #     if n.get("source_file") != "medical_csv":
# # #         continue

# # #     name = normalize(n.get("name") or n.get("raw", {}).get("name"))
# # #     if not name:
# # #         continue

# # #     biomedical_entities.append({
# # #         "id": n["_id"],
# # #         "type": n["entity_type"],   # disease / drug / gene
# # #         "name": name
# # #     })

# # # print(f"[INFO] Loaded {len(biomedical_entities)} biomedical entities")


# # # # -------------------------------------------------
# # # # Candidate narrowing (token + substring)
# # # # -------------------------------------------------
# # # def find_candidates(clinical_text, limit=5):
# # #     text = normalize(clinical_text)
# # #     if not text:
# # #         return []

# # #     tokens = set(text.split())
# # #     scored = []

# # #     for b in biomedical_entities:
# # #         bname = b["name"]

# # #         # strong signal: substring
# # #         if bname in text or text in bname:
# # #             scored.append((100, b))
# # #             continue

# # #         # weaker: token overlap
# # #         btokens = set(bname.split())
# # #         overlap = len(tokens & btokens)
# # #         if overlap > 0:
# # #             scored.append((overlap, b))

# # #     scored.sort(reverse=True, key=lambda x: x[0])
# # #     return [b for _, b in scored[:limit]]


# # # # -------------------------------------------------
# # # # LLM confirmation (strict)
# # # # -------------------------------------------------
# # # def llm_confirm(clinical_text, candidate):
# # #     prompt = f"""
# # # You are a biomedical expert.

# # # Do these refer to the SAME disease or drug?

# # # Clinical term:
# # # "{clinical_text}"

# # # Biomedical concept:
# # # "{candidate['name']}" (type: {candidate['type']})

# # # Answer ONLY:
# # # MATCH or NO_MATCH
# # # """
# # #     return ollama(prompt).strip().upper() == "MATCH"


# # # # -------------------------------------------------
# # # # Main linking logic
# # # # -------------------------------------------------
# # # linked = 0
# # # checked = 0
# # # clinical_nodes_seen = 0

# # # for n in nodes:
# # #     if n.get("source_file") != "data/clinical_master.json":
# # #         continue

# # #     clinical_nodes_seen += 1

# # #     clinical_texts = []

# # #     # comorbidities
# # #     if isinstance(n.get("comorbidities"), list):
# # #         clinical_texts.extend(n["comorbidities"])

# # #     # diagnosis fields
# # #     if n.get("diagnosis_description"):
# # #         clinical_texts.append(n["diagnosis_description"])

# # #     if n.get("primary_diagnosis_icd10"):
# # #         clinical_texts.append(n["primary_diagnosis_icd10"])

# # #     # medication
# # #     if n.get("medication_instruction"):
# # #         clinical_texts.append(n["medication_instruction"])

# # #     for text in clinical_texts:
# # #         candidates = find_candidates(text)

# # #         if not candidates:
# # #             continue

# # #         for c in candidates:
# # #             checked += 1

# # #             if llm_confirm(text, c):
# # #                 edges.insert({
# # #                     "_from": n["_id"],
# # #                     "_to": c["id"],
# # #                     "relation": f"MATCHES_{c['type'].upper()}",
# # #                     "derived_by": "llm"
# # #                 })
# # #                 linked += 1
# # #                 break

# # # print(f"[INFO] Clinical nodes scanned: {clinical_nodes_seen}")
# # # print(f"[RESULT] Created {linked} links (checked {checked} candidates)")

# # import re
# # from arangodb.arango_client import get_db
# # from llm.ollama_client import ollama

# # db = get_db()
# # nodes = db.collection("nodes")
# # edges = db.collection("edges")


# # # -------------------------------------------------
# # # Helpers
# # # -------------------------------------------------
# # def normalize(text):
# #     if not text:
# #         return ""
# #     return re.sub(r"[^a-z0-9 ]", " ", str(text).lower()).strip()


# # # -------------------------------------------------
# # # Load biomedical KG (CSV)
# # # -------------------------------------------------
# # biomedical = []

# # for n in nodes:
# #     if n.get("source_file") != "medical_csv":
# #         continue

# #     name = normalize(n.get("raw", {}).get("name"))
# #     if not name:
# #         continue

# #     biomedical.append({
# #         "id": n["_id"],
# #         "type": n["entity_type"],   # disease / drug / gene
# #         "name": name
# #     })

# # print(f"[INFO] Loaded {len(biomedical)} biomedical entities")


# # # -------------------------------------------------
# # # Candidate narrowing
# # # -------------------------------------------------
# # def find_candidates(text, limit=5):
# #     text = normalize(text)
# #     if not text:
# #         return []

# #     tokens = set(text.split())
# #     scored = []

# #     for b in biomedical:
# #         bname = b["name"]

# #         # strong signal
# #         if bname in text or text in bname:
# #             scored.append((100, b))
# #             continue

# #         # token overlap
# #         overlap = len(tokens & set(bname.split()))
# #         if overlap > 0:
# #             scored.append((overlap, b))

# #     scored.sort(reverse=True, key=lambda x: x[0])
# #     return [b for _, b in scored[:limit]]


# # # -------------------------------------------------
# # # LLM confirmation
# # # -------------------------------------------------
# # def llm_confirm(clinical_text, candidate):
# #     prompt = f"""
# # You are a biomedical expert.

# # Do these refer to the SAME disease or drug?

# # Clinical term:
# # "{clinical_text}"

# # Biomedical concept:
# # "{candidate['name']}" (type: {candidate['type']})

# # Answer ONLY:
# # MATCH or NO_MATCH
# # """
# #     return ollama(prompt).strip().upper() == "MATCH"


# # # -------------------------------------------------
# # # Main linking loop
# # # -------------------------------------------------
# # linked = 0
# # checked = 0
# # scanned = 0

# # for n in nodes:
# #     if n.get("source_file") != "data/clinical_master.json":
# #         continue

# #     scanned += 1
# #     raw = n.get("raw", {})
# #     clinical_texts = []

# #     # ---- diseases ----
# #     if raw.get("diagnosis_description"):
# #         clinical_texts.append(raw["diagnosis_description"])

# #     if raw.get("primary_diagnosis_icd10"):
# #         clinical_texts.append(raw["primary_diagnosis_icd10"])

# #     if raw.get("comorbidities"):
# #         clinical_texts.append(raw["comorbidities"])

# #     # ---- drugs ----
# #     meds = raw.get("medication_instruction", [])
# #     if isinstance(meds, list):
# #         for m in meds:
# #             if m.get("drug_name"):
# #                 clinical_texts.append(m["drug_name"])

# #     # ---- fallback: search_text ----
# #     if not clinical_texts and n.get("search_text"):
# #         clinical_texts.append(n["search_text"])

# #     for text in clinical_texts:
# #         candidates = find_candidates(text)
# #         if not candidates:
# #             continue

# #         for c in candidates:
# #             checked += 1
# #             if llm_confirm(text, c):
# #                 edges.insert({
# #                     "_from": n["_id"],
# #                     "_to": c["id"],
# #                     "relation": f"MATCHES_{c['type'].upper()}",
# #                     "derived_by": "llm"
# #                 })
# #                 linked += 1
# #                 break

# # print(f"[INFO] Clinical nodes scanned: {scanned}")
# # print(f"[RESULT] Created {linked} links (checked {checked} candidates)")


# import re
# from arangodb.arango_client import get_db
# from llm.ollama_client import ollama

# # =================================================
# # DB SETUP
# # =================================================
# db = get_db()
# nodes = db.collection("nodes")
# edges = db.collection("edges")


# # =================================================
# # HELPERS
# # =================================================
# def normalize(text):
#     if not text:
#         return ""
#     return re.sub(r"[^a-z0-9 ]", " ", str(text).lower()).strip()


# # =================================================
# # LOAD BIOMEDICAL ENTITIES (CSV KG)
# # =================================================
# biomedical = []

# bio_cursor = db.aql.execute("""
# FOR n IN nodes
#   FILTER n.source_file == "medical_csv"
#   RETURN {
#     id: n._id,
#     type: n.entity_type,
#     name: LOWER(n.raw.name)
#   }
# """)

# for b in bio_cursor:
#     if b["name"]:
#         biomedical.append(b)

# print(f"[INFO] Loaded {len(biomedical)} biomedical entities")


# # =================================================
# # LOAD CLINICAL NODE IDS (SAFE)
# # =================================================
# clinical_ids = list(db.aql.execute("""
# FOR n IN nodes
#   FILTER n.source_file == "data/clinical_master.json"
#   RETURN n._id
# """))

# print(f"[INFO] Clinical nodes to scan: {len(clinical_ids)}")


# # =================================================
# # CANDIDATE FINDER
# # =================================================
# def find_candidates(text, limit=5):
#     text = normalize(text)
#     if not text:
#         return []

#     tokens = set(text.split())
#     scored = []

#     for b in biomedical:
#         bname = b["name"]

#         # Strong signal: substring
#         if bname in text or text in bname:
#             scored.append((100, b))
#             continue

#         # Token overlap
#         overlap = len(tokens & set(bname.split()))
#         if overlap > 0:
#             scored.append((overlap, b))

#     scored.sort(reverse=True, key=lambda x: x[0])
#     return [b for _, b in scored[:limit]]


# # =================================================
# # LLM CONFIRMATION
# # =================================================
# def llm_confirm(clinical_text, candidate):
#     prompt = f"""
# You are a biomedical expert.

# Do these refer to the SAME disease or drug?

# Clinical term:
# "{clinical_text}"

# Biomedical concept:
# "{candidate['name']}" (type: {candidate['type']})

# Answer ONLY one word:
# MATCH or NO_MATCH
# """
#     return ollama(prompt).strip().upper() == "MATCH"


# # =================================================
# # MAIN LINKING LOOP
# # =================================================
# linked = 0
# checked = 0

# for cid in clinical_ids:
#     node = nodes.get(cid)
#     if not node:
#         continue

#     raw = node.get("raw", {})
#     clinical_texts = []

#     # ---- DISEASE TEXT ----
#     if raw.get("diagnosis_description"):
#         clinical_texts.append(raw["diagnosis_description"])

#     if raw.get("primary_diagnosis_icd10"):
#         clinical_texts.append(raw["primary_diagnosis_icd10"])

#     if raw.get("comorbidities"):
#         clinical_texts.append(raw["comorbidities"])

#     # ---- DRUG TEXT ----
#     meds = raw.get("medication_instruction", [])
#     if isinstance(meds, list):
#         for m in meds:
#             if m.get("drug_name"):
#                 clinical_texts.append(m["drug_name"])

#     # ---- FALLBACK ----
#     if not clinical_texts and node.get("search_text"):
#         clinical_texts.append(node["search_text"])

#     for text in clinical_texts:
#         candidates = find_candidates(text)
#         for c in candidates:
#             checked += 1
#             if llm_confirm(text, c):
#                 edges.insert({
#                     "_from": node["_id"],
#                     "_to": c["id"],
#                     "relation": f"MATCHES_{c['type'].upper()}",
#                     "derived_by": "llm"
#                 })
#                 linked += 1
#                 break

# print(f"[RESULT] Created {linked} links (checked {checked} candidates)")


import re
from arangodb.arango_client import get_db
from llm.ollama_client import ollama

db = get_db()
nodes = db.collection("nodes")
edges = db.collection("edges")


def normalize(text):
    if not text:
        return ""
    return re.sub(r"[^a-z0-9 ]", " ", str(text).lower()).strip()


# =================================================
# LOAD BIOMEDICAL ENTITIES (ONLY DISEASE + DRUG)
# =================================================
biomedical = []

cursor = db.aql.execute("""
FOR n IN nodes
  FILTER n.source_file == "medical_csv"
  FILTER n.entity_type IN ["disease", "drug"]
  RETURN {
    id: n._id,
    type: n.entity_type,
    name: LOWER(n.raw.name)
  }
""")

for b in cursor:
    if b["name"]:
        biomedical.append(b)

print(f"[INFO] Loaded {len(biomedical)} biomedical disease/drug entities")


# =================================================
# LOAD CLINICAL IDS
# =================================================
clinical_ids = list(db.aql.execute("""
FOR n IN nodes
  FILTER n.source_file == "data/clinical_master.json"
  RETURN n._id
"""))

print(f"[INFO] Clinical nodes to scan: {len(clinical_ids)}")


# =================================================
# CANDIDATE FINDER
# =================================================
def find_candidates(text, target_type, limit=5):
    text = normalize(text)
    if not text:
        return []

    tokens = set(text.split())
    scored = []

    for b in biomedical:
        if b["type"] != target_type:
            continue

        bname = b["name"]

        if bname in text or text in bname:
            scored.append((100, b))
            continue

        overlap = len(tokens & set(bname.split()))
        if overlap > 0:
            scored.append((overlap, b))

    scored.sort(reverse=True, key=lambda x: x[0])
    return [b for _, b in scored[:limit]]


# =================================================
# LLM CONFIRMATION (STRONG PROMPT)
# =================================================
def llm_confirm(clinical_text, candidate):
    prompt = f"""
You are a biomedical expert.

Determine if the clinical term and biomedical concept refer to the SAME entity.

Rules:
- Ignore dosage, frequency, route
- Ignore case differences
- Focus on core disease or drug name
- If they refer to the same concept, answer MATCH

Examples:
- "Hypertension" vs "hypertension" → MATCH
- "High blood pressure" vs "hypertension" → MATCH
- "Ibuprofen 400mg" vs "ibuprofen" → MATCH
- "Diabetes" vs "hypertension" → NO_MATCH

Clinical term:
"{clinical_text}"

Biomedical concept:
"{candidate['name']}" (type: {candidate['type']})

Answer ONLY one word:
MATCH or NO_MATCH
"""
    return ollama(prompt).strip().upper() == "MATCH"


# =================================================
# MAIN LOOP
# =================================================
linked = 0
checked = 0

for cid in clinical_ids:
    node = nodes.get(cid)
    if not node:
        continue

    raw = node.get("raw", {})

    # -------- DISEASE TEXT --------
    disease_texts = []

    if raw.get("diagnosis_description"):
        disease_texts.append(raw["diagnosis_description"])

    if raw.get("comorbidities"):
        disease_texts.append(raw["comorbidities"])

    # -------- DRUG TEXT --------
    drug_texts = []

    meds = raw.get("medication_instruction", [])
    if isinstance(meds, list):
        for m in meds:
            if m.get("drug_name"):
                drug_texts.append(m["drug_name"])

    # -------- MATCH DISEASES --------
    for text in disease_texts:
        for c in find_candidates(text, "disease"):
            checked += 1
            if llm_confirm(text, c):
                edges.insert({
                    "_from": node["_id"],
                    "_to": c["id"],
                    "relation": "MATCHES_DISEASE",
                    "derived_by": "llm"
                })
                linked += 1
                break

    # -------- MATCH DRUGS --------
    for text in drug_texts:
        for c in find_candidates(text, "drug"):
            checked += 1
            if llm_confirm(text, c):
                edges.insert({
                    "_from": node["_id"],
                    "_to": c["id"],
                    "relation": "MATCHES_DRUG",
                    "derived_by": "llm"
                })
                linked += 1
                break

print(f"[RESULT] Created {linked} links (checked {checked} candidates)")
