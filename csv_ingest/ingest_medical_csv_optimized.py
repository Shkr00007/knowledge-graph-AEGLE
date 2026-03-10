# import csv
# import hashlib
# import time
# from arangodb.arango_client import get_db

# CSV_PATH = "data/medical_csv.csv"   # adjust if needed
# BATCH_SIZE = 1000

# db = get_db()
# nodes = db.collection("nodes")
# edges = db.collection("edges")


# def make_key(*parts):
#     return hashlib.md5("|".join(parts).encode()).hexdigest()


# def make_search_text(*values):
#     return " ".join(v for v in values if v).lower()


# node_buffer = {}
# edge_buffer = []

# start_time = time.time()
# row_count = 0


# with open(CSV_PATH, newline="", encoding="utf-8") as f:
#     reader = csv.DictReader(f)

#     for row in reader:
#         row_count += 1

#         # ---- X entity ----
#         x_key = make_key(row["x_type"], row["x_id"], row["x_name"])
#         y_key = make_key(row["y_type"], row["y_id"], row["y_name"])

#         node_buffer[x_key] = {
#             "_key": x_key,
#             "entity_type": row["x_type"].lower(),
#             "source_file": "medical_csv",
#             "raw": {
#                 "id": row["x_id"],
#                 "name": row["x_name"],
#                 "type": row["x_type"],
#                 "source": row.get("x_source")
#             },
#             "search_text": make_search_text(
#                 row["x_id"], row["x_name"], row["x_type"]
#             )
#         }

#         node_buffer[y_key] = {
#             "_key": y_key,
#             "entity_type": row["y_type"].lower(),
#             "source_file": "medical_csv",
#             "raw": {
#                 "id": row["y_id"],
#                 "name": row["y_name"],
#                 "type": row["y_type"],
#                 "source": row.get("y_source")
#             },
#             "search_text": make_search_text(
#                 row["y_id"], row["y_name"], row["y_type"]
#             )
#         }

#         edge_buffer.append({
#             "_from": f"nodes/{x_key}",
#             "_to": f"nodes/{y_key}",
#             "relation": row["relation"],
#             "display_relation": row.get("display_relation"),
#             "derived_by": "csv"
#         })

#         # ---- Flush batch ----
#         if len(edge_buffer) >= BATCH_SIZE:
#             nodes.insert_many(
#                 list(node_buffer.values()),
#                 overwrite=True,
#                 silent=True
#             )
#             edges.insert_many(edge_buffer, silent=True)

#             node_buffer.clear()
#             edge_buffer.clear()

#             if row_count % 100000 == 0:
#                 elapsed = time.time() - start_time
#                 rate = row_count / elapsed
#                 print(
#                     f"Ingested {row_count:,} rows | "
#                     f"{rate:,.0f} rows/sec"
#                 )

# # Flush remainder
# if node_buffer:
#     nodes.insert_many(
#         list(node_buffer.values()),
#         overwrite=True,
#         silent=True
#     )
# if edge_buffer:
#     edges.insert_many(edge_buffer, silent=True)

# elapsed = time.time() - start_time
# print(
#     f"\nDONE: {row_count:,} rows ingested "
#     f"in {elapsed/60:.1f} minutes"
# )
import csv
import hashlib
import time
import os
from arangodb.arango_client import get_db

# ---------------- CONFIG ----------------
CSV_PATH = "data/medical_csv.csv"          # your big CSV
BATCH_SIZE = 500
PROGRESS_FILE = "csv_ingest/progress.txt"
# ----------------------------------------

db = get_db()
nodes = db.collection("nodes")
edges = db.collection("edges")


def make_key(*parts):
    return hashlib.md5("|".join(parts).encode()).hexdigest()


def make_search_text(*values):
    return " ".join(v for v in values if v).lower()


# -------- Load progress (resume support) --------
if os.path.exists(PROGRESS_FILE):
    with open(PROGRESS_FILE, "r") as f:
        start_row = int(f.read().strip() or 0)
else:
    start_row = 0

print(f"Resuming ingestion from row {start_row:,}")

# -------- Buffers --------
node_buffer = {}
edge_buffer = []

row_count = 0
start_time = time.time()

# -------- CSV Read --------
with open(CSV_PATH, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for i, row in enumerate(reader):
        # Skip already-processed rows
        if i < start_row:
            continue

        row_count = i + 1

        # ---- X entity ----
        x_key = make_key(row["x_type"], row["x_id"], row["x_name"])
        y_key = make_key(row["y_type"], row["y_id"], row["y_name"])

        node_buffer[x_key] = {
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

        node_buffer[y_key] = {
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

        edge_buffer.append({
            "_from": f"nodes/{x_key}",
            "_to": f"nodes/{y_key}",
            "relation": row["relation"],
            "display_relation": row.get("display_relation"),
            "derived_by": "csv"
        })

        # -------- Flush batch --------
        if len(edge_buffer) >= BATCH_SIZE:
            nodes.insert_many(
                list(node_buffer.values()),
                overwrite=True,
                silent=True
            )
            edges.insert_many(edge_buffer, silent=True)

            node_buffer.clear()
            edge_buffer.clear()

            # Save progress
            with open(PROGRESS_FILE, "w") as pf:
                pf.write(str(row_count))

            elapsed = time.time() - start_time
            rate = row_count / elapsed if elapsed > 0 else 0

            print(
                f"Ingested {row_count:,} rows | "
                f"{rate:,.0f} rows/sec"
            )

# -------- Final flush --------
if node_buffer:
    nodes.insert_many(
        list(node_buffer.values()),
        overwrite=True,
        silent=True
    )
if edge_buffer:
    edges.insert_many(edge_buffer, silent=True)

with open(PROGRESS_FILE, "w") as pf:
    pf.write(str(row_count))

elapsed = time.time() - start_time
print(
    f"\nDONE: {row_count:,} rows ingested "
    f"in {elapsed/60:.1f} minutes"
)
