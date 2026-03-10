from arangodb.arango_client import get_db

db = get_db()

def search(entity_value, depth=5):
    aql = f"""
    FOR n IN nodes
        FILTER CONTAINS(TO_STRING(n.raw), "{entity_value}")
        FOR v,e,p IN 1..{depth} ANY n edges
            RETURN DISTINCT v
    """
    return list(db.aql.execute(aql))
