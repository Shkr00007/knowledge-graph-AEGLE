# from arangodb.arango_client import get_db

# db = get_db()
# nodes = db.collection("nodes")

# def build_search_text(raw):
#     values = []
#     for k, v in raw.items():
#         if isinstance(v, str):
#             values.append(v)
#     return " ".join(values).lower()

# count = 0

# for n in nodes:
#     search_text = build_search_text(n["raw"])
#     nodes.update({
#         "_key": n["_key"],
#         "search_text": search_text
#     })
#     count += 1

# print(f"Updated search_text for {count} nodes")


from arangodb.arango_client import get_db

db = get_db()
nodes = db.collection("nodes")

def extract_strings(obj, collected):
    if isinstance(obj, dict):
        for v in obj.values():
            extract_strings(v, collected)
    elif isinstance(obj, list):
        for i in obj:
            extract_strings(i, collected)
    elif isinstance(obj, str):
        collected.append(obj)

count = 0

for n in nodes:
    collected = []
    extract_strings(n["raw"], collected)

    search_text = " ".join(collected).lower()

    nodes.update({
        "_key": n["_key"],
        "search_text": search_text
    })
    count += 1

print(f"Rebuilt search_text for {count} nodes")
