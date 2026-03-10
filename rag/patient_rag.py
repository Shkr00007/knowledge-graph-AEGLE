# from arangodb.arango_client import get_db

# db = get_db()
# nodes = db.collection("nodes")
# edges = db.collection("edges")


# def get_patient_node(patient_id: str):
#     aql = """
#     FOR n IN nodes
#       FILTER n.source_file == "data/clinical_master.json"
#       FILTER n.raw.patient_id == @pid
#       RETURN n
#     """
#     res = list(db.aql.execute(aql, bind_vars={"pid": patient_id}))
#     return res[0] if res else None


# def expand_patient_graph(patient_node, depth=3):
#     aql = """
#     FOR v,e,p IN 1..@depth ANY @start edges
#       RETURN {
#         node: v,
#         edge: e
#       }
#     """
#     return list(
#         db.aql.execute(
#             aql,
#             bind_vars={
#                 "start": patient_node["_id"],
#                 "depth": depth
#             }
#         )
#     )


# def build_patient_context(patient_id: str):
#     patient = get_patient_node(patient_id)
#     if not patient:
#         return None

#     graph = expand_patient_graph(patient)

#     context = {
#         "patient": patient["raw"],
#         "encounters": [],
#         "claims": [],
#         "providers": [],
#         "diagnoses": [],
#         "medications": [],
#         "biomedical": {
#             "diseases": [],
#             "drugs": [],
#             "genes": []
#         }
#     }

#     seen = set()

#     for item in graph:
#         node = item["node"]
#         nid = node["_id"]
#         if nid in seen:
#             continue
#         seen.add(nid)

#         et = node.get("entity_type")

#         # ---- Clinical ----
#         if et == "encounter":
#             context["encounters"].append(node.get("raw", {}))

#         elif et == "claim":
#             context["claims"].append(node.get("raw", {}))

#         elif et in ("provider", "staff"):
#             context["providers"].append(node.get("raw", {}))

#         elif et == "diagnosis":
#             context["diagnoses"].append(node.get("raw", {}))

#         elif et == "medication":
#             context["medications"].append(node.get("raw", {}))

#         # ---- Biomedical (CSV KG) ----
#         elif node.get("source_file") == "medical_csv":
#             if et == "disease":
#                 context["biomedical"]["diseases"].append(node["raw"])

#             elif et == "drug":
#                 context["biomedical"]["drugs"].append(node["raw"])

#             elif et in ("gene", "protein"):
#                 context["biomedical"]["genes"].append(node["raw"])

#     return context


from arangodb.arango_client import get_db

db = get_db()


# def build_patient_context(patient_id: str, depth: int = 3):
#     aql = """
#     FOR p IN nodes
#       FILTER p.source_file == "data/clinical_master.json"
#       FILTER p.raw.patient_id == @pid

#       LET graph = (
#         FOR v,e IN 1..@depth ANY p edges
#           RETURN { node: v, edge: e }
#       )

#       RETURN {
#         patient: p,
#         graph: graph
#       }
#     """

#     res = list(
#         db.aql.execute(
#             aql,
#             bind_vars={"pid": patient_id, "depth": depth}
#         )
#     )

#     if not res:
#         return None

#     patient = res[0]["patient"]
#     graph = res[0]["graph"]

#     context = {
#         "patient": patient["raw"],
#         "clinical": {
#             "encounters": [],
#             "diagnoses": [],
#             "medications": [],
#             "providers": [],
#             "claims": []
#         },
#         "biomedical": {
#             "diseases": [],
#             "drugs": [],
#             "genes": []
#         }
#     }

#     seen = set()

#     for item in graph:
#         n = item["node"]
#         nid = n["_id"]
#         if nid in seen:
#             continue
#         seen.add(nid)

#         et = n.get("entity_type")
#         sf = n.get("source_file")

#         if sf == "data/clinical_master.json":
#             if et == "encounter":
#                 context["clinical"]["encounters"].append(n["raw"])
#             elif et == "diagnosis":
#                 context["clinical"]["diagnoses"].append(n["raw"])
#             elif et == "medication":
#                 context["clinical"]["medications"].append(n["raw"])
#             elif et in ("provider", "staff"):
#                 context["clinical"]["providers"].append(n["raw"])
#             elif et == "claim":
#                 context["clinical"]["claims"].append(n["raw"])

#         elif sf == "medical_csv":
#             if et == "disease":
#                 context["biomedical"]["diseases"].append(n["raw"])
#             elif et == "drug":
#                 context["biomedical"]["drugs"].append(n["raw"])
#             elif et in ("gene", "protein"):
#                 context["biomedical"]["genes"].append(n["raw"])

#     return context


from observability.xai_context import XAIContext
from arangodb.arango_client import get_db

db = get_db()

def build_patient_context(
    patient_id: str,
    depth: int = 3,
    xai: XAIContext | None = None
):
    xai = xai or XAIContext(endpoint="internal")

    with xai.tool_span(
        name="arangodb",
        tool_type="graph_db",
        operation="patient_graph_traversal"
    ):
        with xai.span(
            component="retrieval",
            inputs={"patient_id": patient_id, "depth": depth}
        ):
            aql = """
            FOR p IN nodes
              FILTER p.source_file == "data/clinical_master.json"
              FILTER p.raw.patient_id == @pid

              LET graph = (
                FOR v,e IN 1..@depth ANY p edges
                  RETURN { node: v, edge: e }
              )

              RETURN {
                patient: p,
                graph: graph
              }
            """

            res = list(
                db.aql.execute(
                    aql,
                    bind_vars={"pid": patient_id, "depth": depth}
                )
            )

    if not res:
        return None, xai

    with xai.span(component="grounding"):
        patient = res[0]["patient"]
        graph = res[0]["graph"]

        context = {
            "patient": patient["raw"],
            "clinical": {
                "encounters": [],
                "diagnoses": [],
                "medications": [],
                "providers": [],
                "claims": []
            },
            "biomedical": {
                "diseases": [],
                "drugs": [],
                "genes": []
            }
        }

        seen = set()

        for item in graph:
            n = item["node"]
            nid = n["_id"]
            if nid in seen:
                continue
            seen.add(nid)

            et = n.get("entity_type")
            sf = n.get("source_file")

            if sf == "data/clinical_master.json":
                if et == "encounter":
                    context["clinical"]["encounters"].append(n["raw"])
                elif et == "diagnosis":
                    context["clinical"]["diagnoses"].append(n["raw"])
                elif et == "medication":
                    context["clinical"]["medications"].append(n["raw"])
                elif et in ("provider", "staff"):
                    context["clinical"]["providers"].append(n["raw"])
                elif et == "claim":
                    context["clinical"]["claims"].append(n["raw"])

            elif sf == "medical_csv":
                if et == "disease":
                    context["biomedical"]["diseases"].append(n["raw"])
                elif et == "drug":
                    context["biomedical"]["drugs"].append(n["raw"])
                elif et in ("gene", "protein"):
                    context["biomedical"]["genes"].append(n["raw"])

    return context, xai
