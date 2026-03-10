def build_reasoning(steps: list, why: str):
    return {
        "type": "structured_rag",
        "steps": steps,
        "why_this_answer": why
    }
