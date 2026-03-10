# # from arangodb.arango_client import get_db
# # from llm.ollama_client import ollama
# # import re

# # db = get_db()

# # # --- Helper: extract IDs from user message ---
# # def extract_ids(message: str):
# #     return re.findall(r"[A-Z][0-9]{5,}", message)

# # # --- Graph retrieval ---
# # def retrieve_context(entity_id, depth=3):
# #     aql = """
# #     FOR n IN nodes
# #         FILTER CONTAINS(n.search_text, @v)
# #         FOR v,e,p IN 0..@d ANY n edges
# #             RETURN DISTINCT {
# #                 entity_type: v.entity_type,
# #                 source: v.source_file,
# #                 raw: v.raw
# #             }
# #     """
# #     return list(db.aql.execute(aql, bind_vars={
# #         "v": entity_id.lower(),
# #         "d": depth
# #     }))

# # # --- LLM reasoning ---
# # def answer_question(question, context):
# #     prompt = f"""
# # You are a healthcare data assistant.

# # Rules:
# # - Answer ONLY from the provided data
# # - If information is missing, say so
# # - Do not hallucinate

# # Question:
# # {question}

# # Data:
# # {context}

# # Answer clearly and concisely.
# # """
# #     return ollama(prompt)

# # # --- Main chat handler ---
# # def chat(message):
# #     ids = extract_ids(message)

# #     if not ids:
# #         return "Please include a patient, encounter, or claim ID in your question."

# #     all_context = []
# #     for eid in ids:
# #         all_context.extend(retrieve_context(eid))

# #     if not all_context:
# #         return "No data found for the provided ID(s)."

# #     return answer_question(message, all_context)


# import re
# from collections import defaultdict
# from arangodb.arango_client import get_db
# from llm.ollama_client import ollama

# db = get_db()

# # -------------------------------
# # Extract IDs like P08001912, E12345, C98765
# # -------------------------------
# def extract_ids(message: str):
#     return re.findall(r"[A-Z][0-9]{5,}", message)


# # -------------------------------
# # Retrieve graph context
# # -------------------------------
# def retrieve_context(entity_id, depth=3):
#     aql = """
#     FOR n IN nodes
#         FILTER CONTAINS(n.search_text, @v)
#         FOR v,e,p IN 0..@d ANY n edges
#             RETURN DISTINCT {
#                 entity_type: v.entity_type,
#                 source_file: v.source_file,
#                 raw: v.raw
#             }
#     """
#     return list(
#         db.aql.execute(
#             aql,
#             bind_vars={
#                 "v": entity_id.lower(),
#                 "d": depth
#             }
#         )
#     )


# # -------------------------------
# # Build structured context for LLM
# # -------------------------------
# def build_structured_context(records):
#     grouped = defaultdict(list)

#     for r in records:
#         grouped[r["entity_type"]].append({
#             "source": r["source_file"],
#             "data": r["raw"]
#         })

#     return dict(grouped)


# # -------------------------------
# # LLM reasoning (STRICTLY GROUNDED)
# # -------------------------------
# def answer_question(question, structured_context):
#     prompt = f"""
# You are a healthcare data assistant.

# You are given healthcare data grouped by entity type.
# Each group contains raw JSON records from hospital systems.

# STRICT RULES:
# - Answer ONLY using the data provided
# - Be specific (IDs, dates, counts, names)
# - Do NOT describe the dataset generically
# - Do NOT hallucinate
# - If the answer is missing, say: "Not found in data"

# Question:
# {question}

# Structured Data:
# {structured_context}

# Provide a clear, factual answer.
# """
#     return ollama(prompt)


# # -------------------------------
# # Main chat entry point
# # -------------------------------
# def chat(message: str):
#     ids = extract_ids(message)

#     if not ids:
#         return "Please include a patient, encounter, or claim ID in your question."

#     all_records = []
#     for eid in ids:
#         all_records.extend(retrieve_context(eid))

#     if not all_records:
#         return "No data found for the provided ID(s)."

#     structured_context = build_structured_context(all_records)

#     return answer_question(message, structured_context)


import re
from collections import defaultdict
from arangodb.arango_client import get_db
from llm.ollama_client import ollama

db = get_db()

INTENT_ENTITY_MAP = {
    "encounter": ["encounter"],
    "claim": ["claim"],
    "claims": ["claim"],
    "provider": ["provider", "staff"],
    "providers": ["provider", "staff"],
    "diagnosis": ["diagnosis"],
    "diagnoses": ["diagnosis"],
    "procedure": ["procedure"],
    "procedures": ["procedure"],
    "medication": ["medication"],
    "medications": ["medication"],
}


# -----------------------------
# Extract IDs
# -----------------------------
def extract_ids(text):
    return re.findall(r"[A-Z][0-9]{5,}", text)


# -----------------------------
# Detect intent
# -----------------------------
def detect_intent(question: str):
    q = question.lower()
    for keyword, entities in INTENT_ENTITY_MAP.items():
        if keyword in q:
            return entities
    return None  # means "everything"


# -----------------------------
# Graph retrieval
# -----------------------------
def retrieve_context(entity_id, depth=3):
    aql = """
    FOR n IN nodes
        FILTER CONTAINS(n.search_text, @v)
        FOR v,e,p IN 0..@d ANY n edges
            RETURN DISTINCT {
                entity_type: v.entity_type,
                source: v.source_file,
                raw: v.raw
            }
    """
    return list(
        db.aql.execute(
            aql,
            bind_vars={"v": entity_id.lower(), "d": depth}
        )
    )


# -----------------------------
# Filter by intent
# -----------------------------
def filter_by_intent(records, allowed_types):
    if allowed_types is None:
        return records

    return [
        r for r in records
        if r["entity_type"] in allowed_types
    ]


# -----------------------------
# LLM explanation (NOT discovery)
# -----------------------------
def explain(question, filtered_records):
    if not filtered_records:
        return "Not found in data."

    prompt = f"""
You are a healthcare data assistant.

You are given already-extracted records.
DO NOT summarize the dataset.
DO NOT explain unrelated entities.

Question:
{question}

Extracted Records:
{filtered_records}

Answer ONLY the question using these records.
If IDs or names are present, list them.
"""
    return ollama(prompt)


# -----------------------------
# Chat entry
# -----------------------------
def chat(message: str):
    ids = extract_ids(message)
    if not ids:
        return "Please include a patient, encounter, or claim ID."

    intent_entities = detect_intent(message)

    all_records = []
    for eid in ids:
        all_records.extend(retrieve_context(eid))

    filtered = filter_by_intent(all_records, intent_entities)

    return explain(message, filtered)
