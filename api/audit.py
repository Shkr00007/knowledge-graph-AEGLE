# # from arangodb.arango_client import get_db
# # from collections import defaultdict

# # db = get_db()

# # def audit_entity(entity_type: str):
# #     aql = """
# #     FOR n IN nodes
# #         FILTER n.entity_type == @t
# #         RETURN ATTRIBUTES(n.raw)
# #     """

# #     attrs = defaultdict(int)

# #     for keys in db.aql.execute(aql, bind_vars={"t": entity_type}):
# #         for k in keys:
# #             attrs[k] += 1

# #     return dict(attrs)
# from fastapi import APIRouter
# from arangodb.arango_client import get_db

# router = APIRouter()
# db = get_db()


# @router.get("/audit/{node_id}")
# def audit_node(node_id: str):
#     aql = """
#     FOR v,e IN 1..2 ANY @start edges
#       RETURN {
#         node: v,
#         relation: e.relation,
#         derived_by: e.derived_by
#       }
#     """
#     return list(
#         db.aql.execute(
#             aql,
#             bind_vars={"start": f"nodes/{node_id}"}
#         )
#     )

from fastapi import APIRouter
from audit_store.trace_store import get_trace_by_id

router = APIRouter(prefix="/audit", tags=["Audit"])

@router.get("/trace/{trace_id}")
def get_trace(trace_id: str):
    trace = get_trace_by_id(trace_id)

    if not trace:
        return {
            "found": False,
            "trace_id": trace_id
        }

    return {
        "found": True,
        "trace": trace
    }
