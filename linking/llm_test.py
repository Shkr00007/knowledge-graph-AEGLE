from llm.ollama_client import ollama

prompt = """
You are a biomedical expert.

Do these refer to the SAME disease?

Clinical term:
"Hypertension"

Biomedical concept:
"hypertension" (type: disease)

Examples:
- "Hypertension" vs "hypertension" → MATCH
- "Diabetes" vs "Hypertension" → NO_MATCH

Answer ONLY one word:
MATCH or NO_MATCH
"""

print(ollama(prompt))
