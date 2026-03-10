# from arangodb.arango_client import get_db

# db = get_db()

# def build_subgraph(entity_id: str, depth: int = 3):
#     aql = """
#     LET startNodes = (
#         FOR n IN nodes
#             FILTER CONTAINS(n.search_text, @v)
#             RETURN n
#     )

#     LET traversed = (
#         FOR s IN startNodes
#             FOR v, e, p IN 0..@d ANY s edges
#                 RETURN {
#                     node: v,
#                     edge: e
#                 }
#     )

#     RETURN traversed
#     """

#     results = list(db.aql.execute(
#         aql,
#         bind_vars={
#             "v": entity_id.lower(),
#             "d": depth
#         }
#     ))

#     nodes = {}
#     edges = []

#     for row in results:
#         node = row["node"]
#         edge = row.get("edge")

#         nodes[node["_id"]] = {
#             "node_id": node["_id"],
#             "entity_type": node.get("entity_type"),
#             "values": node.get("raw"),
#             "source": node.get("source_file")
#         }

#         if edge:
#             edges.append({
#                 "from": edge["_from"],
#                 "to": edge["_to"],
#                 "relationship": edge.get("relation"),
#                 "derived_by": edge.get("derived_by", "system")
#             })

#     return {
#         "root_id": entity_id,
#         "nodes": list(nodes.values()),
#         "edges": edges
#     }


from arangodb.arango_client import get_db

db = get_db()

def build_subgraph(entity_id: str, depth: int = 3):
    aql = """
    FOR n IN nodes
        FILTER CONTAINS(n.search_text, @v)
        FOR v, e, p IN 0..@d ANY n edges
            RETURN {
                node: v,
                edge: e
            }
    """

    cursor = db.aql.execute(
        aql,
        bind_vars={
            "v": entity_id.lower(),
            "d": depth
        }
    )

    nodes = {}
    edges = []

    for row in cursor:
        node = row["node"]
        edge = row["edge"]

        # Collect nodes
        nodes[node["_id"]] = {
            "node_id": node["_id"],
            "entity_type": node.get("entity_type"),
            "values": node.get("raw"),
            "source": node.get("source_file")
        }

        # Collect edges
        if edge:
            edges.append({
                "from": edge["_from"],
                "to": edge["_to"],
                "relationship": edge.get("relation"),
                "derived_by": edge.get("derived_by", "system")
            })

    return {
        "root_id": entity_id,
        "node_count": len(nodes),
        "edge_count": len(edges),
        "nodes": list(nodes.values()),
        "edges": edges
    }
