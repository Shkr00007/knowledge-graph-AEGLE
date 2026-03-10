from llm.ollama_client import ollama

def classify_entity(raw_json):
    prompt = f"""
You are classifying a healthcare record.

JSON:
{raw_json}

Choose ONE entity type from:
patient, encounter, claim, provider, staff, facility, medication, diagnosis, procedure, governance, operational, utility, unknown

Return ONLY the entity type.
"""
    return ollama(prompt).strip().lower()
