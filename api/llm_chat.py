# # from fastapi import APIRouter
# # from api.kg_views import get_patient_context, get_biomedical_context
# # from api.llm_engine import run_llm

# # router = APIRouter()

# # @router.post("/llm/chat")
# # def llm_chat(payload: dict):
# #     question = payload.get("question", "")

# #     # --- simple intent detection ---
# #     context = {}

# #     if "patient" in question.lower():
# #         context["patient"] = get_patient_context(question)

# #     if any(x in question.lower() for x in ["drug", "disease", "gene", "protein"]):
# #         context["biomedical"] = get_biomedical_context(question)

# #     # --- 🔥 ACTUAL LLM CALL ---
# #     answer = run_llm(question, context)

# #     return {
# #         "question": question,
# #         "answer": answer,
# #         "context_used": list(context.keys())
# #     }
# from fastapi import APIRouter
# from api.kg_retrieval import (
#     get_patient_context,
#     get_biomedical_context
# )
# from api.llm_engine import run_llm

# router = APIRouter()

# @router.post("/llm/chat")
# def llm_chat(payload: dict):
#     question = payload.get("question", "").strip()

#     if not question:
#         return {"error": "Question is required"}

#     context = {
#         "patient_context": get_patient_context(question),
#         "biomedical_context": get_biomedical_context(question)
#     }

#     answer = run_llm(question, context)

#     return {
#         "question": question,
#         "answer": answer
#     }


from fastapi import APIRouter
from observability.xai_context import XAIContext
from api.kg_retrieval import (
    get_patient_context,
    get_biomedical_context
)
from api.llm_engine import run_llm

router = APIRouter()

@router.post("/llm/chat")
def llm_chat(payload: dict):
    # 1. Create XAI context at HTTP boundary
    xai = XAIContext(endpoint="/llm/chat")

    question = payload.get("question", "").strip()

    if not question:
        return {"error": "Question is required"}

    # 2. Retrieval spans
    with xai.span(component="retrieval", inputs={"type": "patient_context"}):
        patient_context = get_patient_context(question)

    with xai.span(component="retrieval", inputs={"type": "biomedical_context"}):
        biomedical_context = get_biomedical_context(question)

    context = {
        "patient_context": patient_context,
        "biomedical_context": biomedical_context
    }

    # 3. Inference span
    with xai.span(
        component="inference",
        inputs={"model": "llama3.2:latest"}
    ):
        answer = run_llm(question, context)

    # 4. Return answer + trace
    return {
        "question": question,
        "answer": answer,
        "trace": xai.export()
    }
