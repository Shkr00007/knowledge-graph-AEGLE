from llm.ollama_client import ollama
def extract_relations(node_a, node_b):
    prompt = f"""
Do these two healthcare records refer to the same or related entity?

Record A:
{node_a}

Record B:
{node_b}

If related, return:
{{
  "related": true,
  "relation": "...",
  "confidence": 0.0-1.0
}}
Else return related=false.
"""
    return ollama(prompt)
