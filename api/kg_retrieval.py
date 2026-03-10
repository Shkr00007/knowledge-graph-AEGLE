from arangodb.arango_client import get_db

db = get_db()

# -------------------------------------------------
# PATIENT CONTEXT (clinical KG only)
# -------------------------------------------------
def get_patient_context(question: str):
    """
    Extract patient_id from question and return
    ALL clinical + operational + financial context
    """
    import re

    match = re.search(r"P\d+", question)
    if not match:
        return {}

    patient_id = match.group(0)

    aql = """
    FOR p IN nodes
      FILTER p.raw.patient_id == @pid

      LET related = (
        FOR v,e IN 1..2 ANY p edges
          FILTER v.source_file != "medical_csv"
          RETURN {
            entity_type: v.entity_type,
            data: v.raw
          }
      )

      RETURN {
        patient_id: @pid,
        patient: p.raw,
        related: related
      }
    """

    res = list(db.aql.execute(aql, bind_vars={"pid": patient_id}))
    return res[0] if res else {}
# -------------------------------------------------
# BIOMEDICAL CONTEXT (CSV KG)
# -------------------------------------------------
def get_biomedical_context(question: str):
    """
    Retrieve disease / drug / gene / protein context
    from CSV-only KG
    """
    tokens = question.lower().split()

    aql = """
    FOR n IN nodes
      FILTER n.source_file == "medical_csv"
      FILTER LOWER(n.raw.name) IN @tokens

      FOR v,e IN 1..1 ANY n edges
        FILTER v.source_file == "medical_csv"
        RETURN {
          focus: n.raw.name,
          related_type: v.entity_type,
          related_name: v.raw.name,
          relation: e.relation
        }
    """

    res = list(
        db.aql.execute(
            aql,
            bind_vars={"tokens": tokens}
        )
    )

    return res
