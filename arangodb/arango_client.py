from arango import ArangoClient

def get_db():
    client = ArangoClient(hosts="http://localhost:8529",request_timeout=600)
    sys_db = client.db("_system", username="root", password="test")

    if not sys_db.has_database("healthcare"):
        sys_db.create_database("healthcare")

    db = client.db("healthcare", username="root", password="test")
    return db
