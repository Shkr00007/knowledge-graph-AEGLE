from fastapi import APIRouter
from arangodb.arango_client import get_db

router = APIRouter()
db = get_db()


# =========================================================
# Helper: format nodes & edges for UI
# =========================================================
def format_node(n):
    return {
        "id": n["_id"],
        "type": n.get("entity_type"),
        "label": n.get("raw", {}).get("name")
                 or n.get("raw", {}).get("patient_id")
                 or n["_key"],
        "data": n.get("raw", {})
    }


def format_edge(e):
    return {
        "source": e["_from"],
        "target": e["_to"],
        "relation": e.get("relation"),
        "derived_by": e.get("derived_by")
    }


# =========================================================
# KG–1: PATIENT + CSV BIOMEDICAL KG
# =========================================================
# @router.get("/kg/patient-context/{patient_id}")
# def patient_clinical_kg(patient_id: str, depth: int = 2):

#     # 1️⃣ Lock EXACTLY ONE patient node
#     root_aql = """
#     FOR p IN nodes
#       FILTER p.source_file == "data/clinical_master.json"
#       FILTER p.raw.patient_id == @pid
#       LIMIT 1
#       RETURN p
#     """

#     root = list(db.aql.execute(root_aql, bind_vars={"pid": patient_id}))
#     if not root:
#         return {"error": "Patient not found"}

#     patient = root[0]

#     # 2️⃣ Traverse ONLY from this patient
#     kg_aql = """
#     FOR v,e IN 1..@depth ANY @start edges
#       FILTER v.source_file != "medical_csv"
#       FILTER v.raw.patient_id == @pid OR v.entity_type != "patient"
#       RETURN {v,e}
#     """

#     rows = list(
#         db.aql.execute(
#             kg_aql,
#             bind_vars={
#                 "start": patient["_id"],
#                 "pid": patient_id,
#                 "depth": depth
#             }
#         )
#     )

#     nodes_map = {patient["_id"]: format_node(patient)}
#     edges_list = []

#     for r in rows:
#         v, e = r["v"], r["e"]
#         nodes_map[v["_id"]] = format_node(v)
#         if e:
#             edges_list.append(format_edge(e))

#     return {
#         "root_patient_id": patient_id,
#         "nodes": list(nodes_map.values()),
#         "edges": edges_list
#     }
@router.get("/kg/patient-context/{patient_id}")
def patient_clinical_kg(patient_id: str, depth: int = 2):

    # 1️⃣ Fetch EXACT root patient
    root_aql = """
    FOR p IN nodes
      FILTER p.source_file == "data/clinical_master.json"
      FILTER p.raw.patient_id == @pid
      LIMIT 1
      RETURN p
    """

    root = list(db.aql.execute(root_aql, bind_vars={"pid": patient_id}))
    if not root:
        return {"error": "Patient not found"}

    patient = root[0]

    # 2️⃣ Traverse but BLOCK other patients
    kg_aql = """
    FOR v, e IN 1..@depth ANY @start edges
      FILTER v.source_file != "medical_csv"
      FILTER v.entity_type != "patient"
      RETURN {v, e}
    """

    rows = list(
        db.aql.execute(
            kg_aql,
            bind_vars={
                "start": patient["_id"],
                "depth": depth
            }
        )
    )

    nodes_map = {
        patient["_id"]: format_node(patient)  # ONLY root patient
    }
    edges_list = []

    for r in rows:
        v, e = r["v"], r["e"]
        nodes_map[v["_id"]] = format_node(v)
        if e:
            edges_list.append(format_edge(e))

    return {
        "patient_id": patient_id,
        "nodes": list(nodes_map.values()),
        "edges": edges_list
    }

# =========================================================
# KG–2: CSV-ONLY BIOMEDICAL KG
# =========================================================
@router.get("/kg/biomedical/{entity_name}")
def biomedical_kg(entity_name: str):
    aql = """
    FOR n IN nodes
      FILTER n.source_file == "medical_csv"
      FILTER LOWER(n.raw.name) == LOWER(@name)

      FOR v,e IN 1..2 ANY n edges
        FILTER v.source_file == "medical_csv"
        RETURN {v,e}
    """

    rows = list(db.aql.execute(aql, bind_vars={"name": entity_name}))
    if not rows:
        return {"error": "Entity not found in CSV KG"}

    nodes_map = {}
    edges_list = []

    for r in rows:
        v, e = r["v"], r["e"]
        nodes_map[v["_id"]] = format_node(v)
        if e:
            edges_list.append(format_edge(e))

    return {
        "nodes": list(nodes_map.values()),
        "edges": edges_list
    }


# =========================================================
# KG–3: PATIENT-ONLY CLINICAL KG (NO CSV)
# =========================================================patient-context
@router.get("/kg/patient-context/{patient_id}")
def patient_clinical_kg(patient_id: str):
    aql = """
    FOR p IN nodes
      FILTER p.source_file == "data/clinical_master.json"
      FILTER p.raw.patient_id == @pid

      FOR v,e IN 1..2 ANY p edges
        FILTER v.source_file != "medical_csv"
        RETURN {v,e}
    """

    rows = list(db.aql.execute(aql, bind_vars={"pid": patient_id}))
    if not rows:
        return {"error": "Patient not found"}

    nodes_map = {}
    edges_list = []

    for r in rows:
        v, e = r["v"], r["e"]
        nodes_map[v["_id"]] = format_node(v)
        if e:
            edges_list.append(format_edge(e))

    return {
        "nodes": list(nodes_map.values()),
        "edges": edges_list
    }
