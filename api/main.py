# from fastapi import FastAPI
# from api.patient import router as patient_router
# from api.graph import router as graph_router
# from api.audit import router as audit_router
# from api.llm_chat import router as llm_router
# app = FastAPI(title="Healthcare Knowledge Graph API")

# app.include_router(patient_router)
# app.include_router(graph_router)
# app.include_router(audit_router)
# app.include_router(llm_router) 
# from api.biomedical import router as biomedical_router

# app.include_router(biomedical_router)
# from api.kg_views import router as kg_views_router

# app.include_router(kg_views_router) 



from fastapi import FastAPI, Request
from observability.xai_context import XAIContext

from api.patient import router as patient_router
from api.graph import router as graph_router
from api.audit import router as audit_router
from api.llm_chat import router as llm_router
from api.biomedical import router as biomedical_router
from api.kg_views import router as kg_views_router

app = FastAPI(title="Healthcare Knowledge Graph API")

# =========================================================
# 🌐 GLOBAL XAI MIDDLEWARE  (THIS WAS MISSING)
# =========================================================
@app.middleware("http")
async def xai_middleware(request: Request, call_next):
    xai = XAIContext(endpoint=request.url.path)
    request.state.xai = xai
    response = await call_next(request)
    return response

# =========================================================
# Routers
# =========================================================
app.include_router(patient_router)
app.include_router(graph_router)
app.include_router(audit_router)
app.include_router(llm_router)
app.include_router(biomedical_router)
app.include_router(kg_views_router)
