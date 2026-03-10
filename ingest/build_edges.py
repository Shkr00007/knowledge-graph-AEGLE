# from arangodb.arango_client import get_db
# from llm.ollama_client import ollama

# db = get_db()
# nodes = list(db.collection("nodes"))
# edges = db.collection("edges")

# def related(a, b):
#     prompt = f"""
# Are these two healthcare records related?

# Record A:
# {a}

# Record B:
# {b}

# If related, return JSON:
# {{"related": true, "relation": "HAS_ENCOUNTER | HAS_CLAIM | TREATED_BY | RELATED_TO"}}

# Else:
# {{"related": false}}
# """
#     return ollama(prompt)

# for i in range(len(nodes)):
#     for j in range(i+1, len(nodes)):
#         a, b = nodes[i], nodes[j]

#         try:
#             res = related(a["raw"], b["raw"])
#             if '"related": true' in res:
#                 edges.insert({
#                     "_from": f"nodes/{a['_key']}",
#                     "_to": f"nodes/{b['_key']}",
#                     "relation": "LLM_RELATED",
#                     "derived_by": "llm"
#                 })
#         except:
#             pass

# print("Edge building complete")


from arangodb.arango_client import get_db
from llm.ollama_client import ollama

db = get_db()
nodes = list(db.collection("nodes"))
edges = db.collection("edges")

def extract_ids(raw):
    ids = set()
    for k, v in raw.items():
        if isinstance(v, str) and (
            k.endswith("_id") or k in ["patient_id", "encounter_id", "claim_id", "provider_id"]
        ):
            ids.add(v)
    return ids

def llm_relation(a, b):
    prompt = f"""
These two healthcare records share IDs.

Record A:
{a}

Record B:
{b}

What is their relationship?
Return ONE word (HAS_ENCOUNTER, HAS_CLAIM, TREATED_BY, RELATED_TO).
"""
    return ollama(prompt).strip()

pairs_checked = 0
edges_created = 0

for i in range(len(nodes)):
    a = nodes[i]
    a_ids = extract_ids(a["raw"])

    if not a_ids:
        continue

    for j in range(i+1, len(nodes)):
        b = nodes[j]
        b_ids = extract_ids(b["raw"])

        if not b_ids:
            continue

        # 🔑 FAST FILTER
        if a_ids.isdisjoint(b_ids):
            continue

        pairs_checked += 1

        try:
            relation = llm_relation(a["raw"], b["raw"])
            edges.insert({
                "_from": f"nodes/{a['_key']}",
                "_to": f"nodes/{b['_key']}",
                "relation": relation,
                "derived_by": "llm"
            })
            edges_created += 1
        except:
            pass

print(f"Pairs checked: {pairs_checked}")
print(f"Edges created: {edges_created}")
