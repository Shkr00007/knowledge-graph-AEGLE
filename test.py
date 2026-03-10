# # # from arangodb.arango_client import get_db

# # # db = get_db()

# # # def fetch_everything_related(search_value, depth=5):
# # #     aql = f"""
# # #     FOR n IN nodes
# # #         FILTER CONTAINS(TO_STRING(n.raw), @value)
# # #         LET start = n
# # #         FOR v, e, p IN 0..@depth ANY start edges
# # #             RETURN DISTINCT {{
# # #                 node_key: v._key,
# # #                 entity_type: v.entity_type,
# # #                 source_file: v.source_file,
# # #                 raw: v.raw
# # #             }}
# # #     """
# # #     cursor = db.aql.execute(
# # #         aql,
# # #         bind_vars={
# # #             "value": search_value,
# # #             "depth": depth
# # #         }
# # #     )
# # #     return list(cursor)


# # # if __name__ == "__main__":
# # #     # CHANGE THIS TO ANY patient_id / claim_id / encounter_id
# # #     SEARCH_ID = "P08001912"

# # #     results = fetch_everything_related(SEARCH_ID)

# # #     print(f"\nFound {len(results)} related records\n")

# # #     for r in results:
# # #         print("=" * 80)
# # #         print("ENTITY TYPE :", r["entity_type"])
# # #         print("SOURCE FILE:", r["source_file"])
# # #         print("RAW JSON:")
# # #         print(r["raw"])


# # from arangodb.arango_client import get_db

# # db = get_db()

# # def fetch_related(search_value, depth=5):
# #     aql = """
# #     FOR n IN nodes
# #         FILTER CONTAINS(n.search_text, @value)
# #         FOR v, e, p IN 0..@depth ANY n edges
# #             RETURN DISTINCT {
# #                 key: v._key,
# #                 entity_type: v.entity_type,
# #                 source_file: v.source_file,
# #                 raw: v.raw
# #             }
# #     """
# #     return list(db.aql.execute(aql, bind_vars={
# #         "value": search_value,
# #         "depth": depth
# #     }))


# # if __name__ == "__main__":
# #     SEARCH_ID = "P08001912"   # change this freely

# #     results = fetch_related(SEARCH_ID)

# #     print(f"\nFound {len(results)} related records\n")

# #     for r in results:
# #         print("=" * 80)
# #         print("ENTITY TYPE :", r["entity_type"])
# #         print("SOURCE FILE:", r["source_file"])
# #         print("RAW JSON KEYS:", list(r["raw"].keys()))


# from arangodb.arango_client import get_db

# db = get_db()

# def fetch_related(search_value, depth=3):
#     aql = """
#     FOR n IN nodes
#         FILTER CONTAINS(n.search_text, @value)
#         FOR v, e, p IN 0..@depth ANY n edges
#             RETURN DISTINCT {
#                 entity_type: v.entity_type,
#                 source_file: v.source_file,
#                 raw_keys: ATTRIBUTES(v.raw)
#             }
#     """
#     return list(db.aql.execute(
#         aql,
#         bind_vars={
#             "value": search_value.lower(),
#             "depth": depth
#         }
#     ))

# if __name__ == "__main__":
#     SEARCH_ID = input("Enter patient / encounter / claim ID: ").strip()

#     results = fetch_related(SEARCH_ID)

#     print(f"\nFound {len(results)} related records\n")

#     for r in results:
#         print(
#             r["entity_type"],
#             "|",
#             r["source_file"],
#             "| keys:",
#             len(r["raw_keys"])
#         )


from collections import defaultdict
from arangodb.arango_client import get_db

db = get_db()

def search(value, depth=3):
    aql = """
    FOR n IN nodes
        FILTER CONTAINS(n.search_text, @v)
        FOR v,e,p IN 0..@d ANY n edges
            RETURN DISTINCT {
                entity_type: v.entity_type,
                source: v.source_file,
                raw: v.raw
            }
    """
    return list(db.aql.execute(aql, bind_vars={"v": value.lower(), "d": depth}))

q = input("Enter patient / encounter / claim ID: ").strip()
results = search(q)

grouped = defaultdict(list)
for r in results:
    grouped[r["entity_type"]].append(r)

print(f"\nEntities related to {q}:\n")

for etype, items in grouped.items():
    print(f"--- {etype.upper()} ({len(items)}) ---")
    for i in items[:3]:
        print("source:", i["source"])
