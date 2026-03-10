# import requests

# OLLAMA_URL = "http://ollama-sales.mobiusdtaas.ai/api/generate"
# MODEL = "llama3.2:latest"

# def ollama(prompt):
#     r = requests.post(
#         OLLAMA_URL,
#         json={"model": MODEL, "prompt": prompt, "stream": False},
#         timeout=300
#     )
#     return r.json()["response"]


import requests
import time
from typing import Optional

OLLAMA_URL = "http://ollama-mobius-sales.mobiusdtaas.ai/api/generate"
MODEL = "llama3.2:latest"


# -------------------------------
# Simple deterministic tokenizer
# (upgrade later if needed)
# -------------------------------
def count_tokens(text: str) -> int:
    if not text:
        return 0
    return len(text.split())


def ollama(prompt: str, xai: Optional[object] = None) -> str:
    """
    Ollama LLM call with optional XAI instrumentation.
    - Backward compatible
    - Returns ONLY the LLM response string
    """

    start = time.time()

    # ---- Token accounting (input) ----
    tokens_input = count_tokens(prompt)

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=300
    )

    response.raise_for_status()

    answer = response.json().get("response", "")

    # ---- Token accounting (output) ----
    tokens_output = count_tokens(answer)

    latency_ms = (time.time() - start) * 1000

    # ---- XAI instrumentation (if provided) ----
    if xai is not None:
        xai.set_inference(
            model=MODEL,
            provider="ollama",
            latency_ms=round(latency_ms, 2),
            tokens_input=tokens_input,
            tokens_output=tokens_output,
            raw_response=answer
        )

    return answer
