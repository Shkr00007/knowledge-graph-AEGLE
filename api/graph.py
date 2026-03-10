from fastapi import APIRouter
from arangodb.arango_client import get_db

router = APIRouter()
db = get_db()


@router.get("/graph/{node_id}")
def get_subgraph(node_id: str, depth: int = 2):
    aql = """
    FOR v,e IN 1..@depth ANY @start edges
      RETURN {
        node: v,
        edge: e
      }
    """
    data = list(
        db.aql.execute(
            aql,
            bind_vars={
                "start": f"nodes/{node_id}",
                "depth": depth
            }
        )
    )

    return {
        "nodes": [d["node"] for d in data],
        "edges": [d["edge"] for d in data if d["edge"]]
    }
