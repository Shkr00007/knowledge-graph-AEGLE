from datetime import datetime

def empty_trace(endpoint: str, trace_id: str):
    return {
        "trace_id": trace_id,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "endpoint": endpoint,

        "request": {
            "inputs": {},
            "metadata": {}
        },

        "spans": [],
        "tools": [],

        "graph_reasoning": {
            "entities_detected": [],
            "relationships_traversed": [],
            "graph_confidence": None
        },

        "inference": {
            "model": None,
            "provider": None,
            "latency_ms": None,
            "tokens_input": None,
            "tokens_output": None,
            "temperature": None,
            "raw_response": None
        },

        "timing": {
            "component_latencies": {
                "validation": None,
                "retrieval": None,
                "graph_reasoning": None,
                "prompt_construction": None,
                "inference": None,
                "grounding_validation": None
            },
            "total_latency_ms": None
        },

        "reasoning": {
            "type": None,
            "summary": None,
            "decisions": []
        },

        "quality_flags": [],
        "hallucination_risk": None,
        "confidence_overall": None,

        "quality": {},

        "reproducibility": {
            "prompt_hash": None,
            "seed": None,
            "deterministic": None
        },

        "versions": {
            "code_version": None,
            "data_version": None,
            "prompt_version": None
        }
    }
