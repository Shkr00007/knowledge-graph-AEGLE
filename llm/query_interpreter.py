from llm.ollama_client import ollama
def interpret(question):
    prompt = f"""
Interpret this healthcare question.

Question: {question}

Return:
{{
  "start_entity": "...",
  "filters": [],
  "depth": 1-5
}}
"""
    return ollama(prompt)
