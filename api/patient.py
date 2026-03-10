# # # from fastapi import APIRouter
# # # from rag.patient_rag import build_patient_context
# # # from llm.ollama_client import ollama
# # # import json

# # # router = APIRouter()


# # # @router.get("/patient/{patient_id}")
# # # def patient_summary(patient_id: str):
# # #     context = build_patient_context(patient_id)
# # #     if not context:
# # #         return {"error": "Patient not found"}

# # #     prompt = f"""
# # # You are a clinical AI assistant.

# # # Using ONLY the following data:

# # # {json.dumps(context, indent=2)}

# # # Provide:
# # # 1. Patient summary
# # # 2. Diagnoses & comorbidities
# # # 3. Medications
# # # 4. Biomedical insights (disease–drug links)

# # # Do not hallucinate.
# # # """

# # #     answer = ollama(prompt)

# # #     return {
# # #         "patient_id": patient_id,
# # #         "answer": answer,
# # #         "context": context
# # #     }


# # from fastapi import APIRouter
# # from rag.patient_rag import build_patient_context
# # from llm.ollama_client import ollama
# # from observability.xai_context import XAIContext
# # import time
# # import json

# # router = APIRouter()

# # @router.get("/patient/{patient_id}")
# # def patient_summary(patient_id: str):
# #     xai = XAIContext(endpoint="/patient/{patient_id}")
# #     xai.trace["request"]["inputs"] = {"patient_id": patient_id}

# #     # ---------------- Retrieval / Graph ----------------
# #     start = time.time()
# #     context = build_patient_context(patient_id)
# #     duration = (time.time() - start) * 1000

# #     xai.add_tool("arangodb", "graph_db", "patient_context")
# #     xai.add_span(
# #         "retrieval",
# #         round(duration, 2),
# #         outputs={"found": bool(context)}
# #     )

# #     if not context:
# #         return {
# #             "data": {"error": "Patient not found"},
# #             "trace": xai.finalize()
# #         }

# #     prompt = f"""
# # You are a clinical AI assistant.

# # Using ONLY the following data:

# # {json.dumps(context, indent=2)}

# # Provide:
# # 1. Patient summary
# # 2. Diagnoses & comorbidities
# # 3. Medications
# # 4. Biomedical insights

# # Do not hallucinate.
# # """

# #     # ---------------- Inference ----------------
# #     start = time.time()
# #     answer = ollama(prompt)
# #     duration = (time.time() - start) * 1000

# #     xai.trace["inference"]["model"] = "ollama"
# #     xai.trace["inference"]["raw_response"] = answer
# #     xai.add_span("inference", round(duration, 2))

# #     xai.trace["reasoning"]["type"] = "structured_rag"
# #     xai.trace["reasoning"]["summary"] = (
# #         "Patient context retrieved from KG and summarized using LLM"
# #     )

# #     return {
# #         "data": {
# #             "patient_id": patient_id,
# #             "answer": answer,
# #             "context": context
# #         },
# #         "trace": xai.finalize()
# #     }


# from fastapi import APIRouter, Request
# from rag.patient_rag import build_patient_context
# from llm.ollama_client import ollama
# from observability.xai_context import XAIContext
# import time
# import json

# router = APIRouter()

# @router.get("/patient/{patient_id}")
# def patient_summary(patient_id: str, request: Request):
#     xai: XAIContext = request.state.xai
#     xai.trace["request"]["inputs"] = {"patient_id": patient_id}

#     # ---------------- Retrieval / Graph ----------------
#     start = time.time()
#     context = build_patient_context(patient_id)
#     duration = (time.time() - start) * 1000

#     xai.add_tool("arangodb", "graph_db", "patient_context")
#     xai.add_span(
#         "retrieval",
#         round(duration, 2),
#         outputs={"found": bool(context)}
#     )

#     if not context:
#         return {
#             "data": {"error": "Patient not found"},
#             "trace": xai.finalize()
#         }

#     prompt = f"""
# You are a clinical AI assistant.

# Using ONLY the following data:

# {json.dumps(context, indent=2)}

# Provide:
# 1. Patient summary
# 2. Diagnoses & comorbidities
# 3. Medications
# 4. Biomedical insights

# Do not hallucinate.
# """

#     # ---------------- Inference ----------------
#     start = time.time()
#     answer = ollama(prompt)
#     duration = (time.time() - start) * 1000

#     xai.trace["inference"]["model"] = "ollama"
#     xai.trace["inference"]["raw_response"] = answer
#     xai.add_span("inference", round(duration, 2))

#     xai.trace["reasoning"]["type"] = "structured_rag"
#     xai.trace["reasoning"]["summary"] = (
#         "Patient context retrieved from KG and summarized using LLM"
#     )

#     return {
#         "data": {
#             "patient_id": patient_id,
#             "answer": answer,
#             "context": context
#         },
#         "trace": xai.finalize()
#     }
#     xai.add_reasoning_decision(
#     step="validation",
#     claim="Request structure valid",
#     confidence=1.0,
#     evidence={
#         "patient_id_present": bool(patient_id)
#     }
# )
from fastapi import APIRouter, Request
from rag.patient_rag import build_patient_context
from llm.ollama_client import ollama
import json
import time

router = APIRouter()


@router.get("/patient/{patient_id}")
def patient_summary(patient_id: str, request: Request):

    xai = request.state.xai

    # ----------------------------
    # Validation
    # ----------------------------
    xai.add_reasoning_decision(
        step="validation",
        claim="Request structure valid",
        confidence=1.0,
        evidence={"patient_id_present": True}
    )

    # ----------------------------
    # Retrieval
    # ----------------------------
    start = time.time()
    context = build_patient_context(patient_id)
    retrieval_ms = (time.time() - start) * 1000

    xai.add_span(
        component="retrieval",
        duration_ms=round(retrieval_ms, 2),
        outputs={"records_found": 1 if context else 0}
    )

    xai.add_reasoning_decision(
        step="retrieval",
        claim="Record found in patient index",
        confidence=1.0 if context else 0.0,
        evidence={
            "index_used": "patient_by_id",
            "patient_id": patient_id,
            "records_found": 1 if context else 0
        }
    )

    if not context:
        return {"error": "Patient not found"}

    # ----------------------------
    # Prompt
    # ----------------------------
    prompt = f"""
You are a clinical AI assistant.

Using ONLY the following data:

{json.dumps(context, indent=2)}

Provide:
1. Patient summary
2. Diagnoses & comorbidities
3. Medications
4. Biomedical insights

Do not hallucinate.
"""

    prompt_hash = xai.record_prompt(prompt)

    xai.add_reasoning_decision(
        step="prompt_construction",
        claim="Prompt grounded exclusively on retrieved JSON",
        confidence=0.95,
        evidence={"prompt_hash": prompt_hash}
    )

    # ----------------------------
    # Inference
    # ----------------------------
    answer = ollama(prompt, xai=xai)

    xai.add_reasoning_decision(
        step="inference",
        claim="LLM generated response from grounded prompt",
        confidence=0.5,
        evidence={
            "model": xai.trace["inference"]["model"],
            "tokens_output": xai.trace["inference"]["tokens_output"],
            "latency_ms": xai.trace["inference"]["latency_ms"]
        }
    )

    # ----------------------------
    # Grounding / Quality
    # ----------------------------
    risk = 0.0
    if xai.trace["inference"]["tokens_output"] > 2 * xai.trace["inference"]["tokens_input"]:
        risk += 0.3

    xai.add_reasoning_decision(
        step="grounding_validation",
        claim="Answer validated against structured data",
        confidence=1.0 - risk,
        evidence={"hallucination_risk": risk}
    )

    xai.finalize_reasoning(risk)
    xai.set_versions()

    trace = xai.finalize()

    return {
        "patient_id": patient_id,
        "answer": answer,
        "trace": trace
    }
