from llm.ollama_client import ollama
def analyze_schema(json_obj, filename):
    prompt = f"""
You are analyzing a healthcare JSON.

File: {filename}
JSON:
{json_obj}

1. Identify main entity (patient, encounter, claim, provider, etc)
2. Identify IDs and foreign keys
3. Suggest relationships

Return JSON only.
"""
    return ollama(prompt)
