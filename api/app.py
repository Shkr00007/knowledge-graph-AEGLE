# from fastapi import FastAPI
# from chat.chat_engine import retrieve_context, filter_by_intent
# from api.schemas import QueryRequest
# from arangodb.arango_client import get_db

# app = FastAPI(title="Healthcare Knowledge API")

# db = get_db()


# @app.get("/")
# def health():
#     return {"status": "ok"}


# # ------------------------
# # QUERY ENDPOINT
# # ------------------------
# @app.post("/query")
# def query(req: QueryRequest):
#     records = retrieve_context(req.id, depth=req.depth)

#     if req.entity_types:
#         records = [
#             r for r in records
#             if r["entity_type"] in req.entity_types
#         ]

#     return {
#         "id": req.id,
#         "count": len(records),
#         "results": records
#     }


# # ------------------------
# # CHAT ENDPOINT
# # ------------------------
# from chat.chat_engine import chat

# @app.post("/chat")
# def chat_api(payload: dict):
#     question = payload.get("question")
#     if not question:
#         return {"error": "question required"}
#     return {"answer": chat(question)}
# from api.audit import audit_entity

# @app.get("/audit/{entity_type}")
# def audit(entity_type: str):
#     return {
#         "entity_type": entity_type,
#         "attributes": audit_entity(entity_type)
#     }
# from kg.subgraph_builder import build_subgraph

# @app.get("/kg/{entity_id}")
# def get_kg(entity_id: str, depth: int = 3):
#     return build_subgraph(entity_id, depth)
# @app.get("/kg/expand/{node_id}")
# def expand_node(node_id: str, depth: int = 1):
#     aql = """
#     FOR v, e IN 1..@d ANY @node edges
#         RETURN {
#             node: v,
#             edge: e
#         }
#     """

#     cursor = db.aql.execute(
#         aql,
#         bind_vars={
#             "node": f"nodes/{node_id}",
#             "d": depth
#         }
#     )

#     nodes = {}
#     edges = []

#     for row in cursor:
#         n = row["node"]
#         e = row["edge"]

#         nodes[n["_id"]] = {
#             "id": n["_id"],
#             "label": n.get("entity_type"),
#             "data": n.get("raw")
#         }

#         edges.append({
#             "source": e["_from"],
#             "target": e["_to"],
#             "label": e.get("relation")
#         })

#     return {
#         "nodes": list(nodes.values()),
#         "edges": edges
#     }

from fastapi import FastAPI, Request
from observability.xai_context import XAIContext

from api.patient import router as patient_router
from api.graph import router as graph_router
from api.audit import router as audit_router
from api.llm_chat import router as llm_router
from api.biomedical import router as biomedical_router
from api.kg_views import router as kg_views_router

app = FastAPI(title="Healthcare Knowledge Graph API")

# =========================================================
# 🌐 GLOBAL XAI MIDDLEWARE
# =========================================================
@app.middleware("http")
async def xai_middleware(request: Request, call_next):
    # Create ONE trace per request
    xai = XAIContext(endpoint=request.url.path)

    # Attach to request state
    request.state.xai = xai

    response = await call_next(request)

    return response


# =========================================================
# Routers
# =========================================================
app.include_router(patient_router)
app.include_router(graph_router)
app.include_router(audit_router)
app.include_router(llm_router)
app.include_router(biomedical_router)
app.include_router(kg_views_router)
