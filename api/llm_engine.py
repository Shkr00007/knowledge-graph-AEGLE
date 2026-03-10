import requests
import json

OLLAMA_URL = "http://ollama-sales.mobiusdtaas.ai/api/generate"
OLLAMA_MODEL = "llama3.2:latest"   # change to any model you want

# def run_llm(question: str, context: dict) -> str:
#     prompt = f"""
# You are a clinical and biomedical AI assistant.

# Use the knowledge graph context below to answer the question.
# If data is missing, say so clearly.

# Question:
# {question}

# Knowledge Graph Context (JSON):
# {json.dumps(context, indent=2)}

# Answer in clear, professional natural language.
# """

#     payload = {
#         "model": OLLAMA_MODEL,
#         "prompt": prompt,
#         "stream": False
#     }

#     resp = requests.post(OLLAMA_URL, json=payload, timeout=120)
#     resp.raise_for_status()

#     return resp.json().get("response", "").strip()

def run_llm(question: str, context: dict) -> str:
    # 🔥 TEMP: limit context size
    safe_context = {
        k: v if isinstance(v, (str, int, float)) else str(v)[:2000]
        for k, v in context.items()
    }

    prompt = f"""
You are a clinical and biomedical AI assistant.

Question:
{question}

Context:
{json.dumps(safe_context, indent=2)}
"""

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False
    }

    resp = requests.post(OLLAMA_URL, json=payload, timeout=120)
    resp.raise_for_status()

    return resp.json().get("response", "").strip()