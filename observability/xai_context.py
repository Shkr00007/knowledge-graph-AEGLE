# # # import time
# # # import uuid
# # # from contextlib import contextmanager

# # # class XAIContext:
# # #     def __init__(self, endpoint: str):
# # #         self.trace_id = str(uuid.uuid4())
# # #         self.endpoint = endpoint
# # #         self.spans = []
# # #         self.tools = []
# # #         self.metadata = {}

# # #     @contextmanager
# # #     def span(self, component: str, inputs: dict = None):
# # #         span_id = str(uuid.uuid4())
# # #         start = time.time()

# # #         span = {
# # #             "span_id": span_id,
# # #             "component": component,
# # #             "inputs": inputs or {},
# # #             "start_time": start
# # #         }

# # #         try:
# # #             yield span
# # #         finally:
# # #             end = time.time()
# # #             span["end_time"] = end
# # #             span["duration_ms"] = round((end - start) * 1000, 2)
# # #             self.spans.append(span)

# # #     @contextmanager
# # #     def tool_span(self, name: str, tool_type: str, operation: str):
# # #         with self.span(
# # #             component="tool_call",
# # #             inputs={
# # #                 "tool": name,
# # #                 "tool_type": tool_type,
# # #                 "operation": operation
# # #             }
# # #         ):
# # #             yield

# # #     def export(self):
# # #         return {
# # #             "trace_id": self.trace_id,
# # #             "endpoint": self.endpoint,
# # #             "spans": self.spans
# # #         }
# # import uuid
# # import time
# # from observability.trace_template import empty_trace

# # class XAIContext:
# #     def __init__(self, endpoint: str):
# #         self.trace_id = str(uuid.uuid4())
# #         self.endpoint = endpoint
# #         self.start_time = time.time()
# #         self.trace = empty_trace(endpoint, self.trace_id)

# #     def add_span(self, component: str, duration_ms: float, inputs=None, outputs=None):
# #         self.trace["spans"].append({
# #             "span_id": str(uuid.uuid4()),
# #             "component": component,
# #             "duration_ms": duration_ms,
# #             "inputs": inputs or {},
# #             "outputs": outputs or {}
# #         })
# #         self.trace["timing"]["component_latencies"][component] = duration_ms

# #     def add_tool(self, name: str, tool_type: str, operation: str):
# #         self.trace["tools"].append({
# #             "name": name,
# #             "type": tool_type,
# #             "operations": [operation],
# #             "version": None
# #         })

# #     def finalize(self):
# #         total = (time.time() - self.start_time) * 1000
# #         self.trace["timing"]["total_latency_ms"] = round(total, 2)
# #         return self.trace
# import uuid
# import time
# from observability.trace_template import empty_trace
# from audit_store.trace_store import persist_trace


# class XAIContext:
#     """
#     XAI / Governance context.
#     One instance per HTTP request.
#     Created by middleware and attached to request.state.xai
#     """

#     def __init__(self, endpoint: str):
#         self.trace_id = str(uuid.uuid4())
#         self.endpoint = endpoint
#         self.start_time = time.time()

#         # Canonical trace object (fixed structure)
#         self.trace = empty_trace(
#             endpoint=endpoint,
#             trace_id=self.trace_id
#         )

#     # =========================================================
#     # SPANS
#     # =========================================================
#     def add_span(
#         self,
#         component: str,
#         duration_ms: float,
#         inputs: dict | None = None,
#         outputs: dict | None = None
#     ):
#         """
#         Add a span entry and update component latency.
#         """
#         span = {
#             "span_id": str(uuid.uuid4()),
#             "component": component,
#             "start_time": None,
#             "end_time": None,
#             "duration_ms": duration_ms,
#             "inputs": inputs or {},
#             "outputs": outputs or {}
#         }

#         self.trace["spans"].append(span)

#         # Update timing section
#         if component in self.trace["timing"]["component_latencies"]:
#             self.trace["timing"]["component_latencies"][component] = duration_ms

#     # =========================================================
#     # TOOLS
#     # =========================================================
#     def add_tool(
#         self,
#         name: str,
#         tool_type: str,
#         operation: str
#     ):
#         """
#         Register tool usage (ArangoDB, Neo4j, LLM, etc.)
#         """
#         self.trace["tools"].append({
#             "name": name,
#             "type": tool_type,
#             "operations": [operation],
#             "version": None
#         })

#     # =========================================================
#     # REQUEST METADATA
#     # =========================================================
#     def set_request_inputs(self, inputs: dict):
#         self.trace["request"]["inputs"] = inputs

#     def set_request_metadata(self, metadata: dict):
#         self.trace["request"]["metadata"] = metadata

#     # =========================================================
#     # INFERENCE
#     # =========================================================
#     def set_inference(
#         self,
#         model: str | None = None,
#         provider: str | None = None,
#         latency_ms: float | None = None,
#         tokens_input: int | None = None,
#         tokens_output: int | None = None,
#         temperature: float | None = None,
#         raw_response: str | None = None
#     ):
#         inf = self.trace["inference"]

#         if model is not None:
#             inf["model"] = model
#         if provider is not None:
#             inf["provider"] = provider
#         if latency_ms is not None:
#             inf["latency_ms"] = latency_ms
#         if tokens_input is not None:
#             inf["tokens_input"] = tokens_input
#         if tokens_output is not None:
#             inf["tokens_output"] = tokens_output
#         if temperature is not None:
#             inf["temperature"] = temperature
#         if raw_response is not None:
#             inf["raw_response"] = raw_response

#     # =========================================================
#     # GRAPH REASONING
#     # =========================================================
#     def set_graph_reasoning(
#         self,
#         entities_detected: list | None = None,
#         relationships_traversed: list | None = None,
#         graph_confidence: float | None = None
#     ):
#         gr = self.trace["graph_reasoning"]

#         if entities_detected is not None:
#             gr["entities_detected"] = entities_detected
#         if relationships_traversed is not None:
#             gr["relationships_traversed"] = relationships_traversed
#         if graph_confidence is not None:
#             gr["graph_confidence"] = graph_confidence

#     # =========================================================
#     # REASONING / DECISIONS
#     # =========================================================
#     def add_reasoning_decision(
#         self,
#         step: str,
#         claim: str,
#         confidence: float,
#         evidence: dict | None = None
#     ):
#         self.trace["reasoning"]["decisions"].append({
#             "step": step,
#             "claim": claim,
#             "confidence": confidence,
#             "evidence": evidence or {}
#         })

#     def set_reasoning_summary(self, summary: str, rag_type: str | None = None):
#         self.trace["reasoning"]["summary"] = summary
#         if rag_type:
#             self.trace["reasoning"]["type"] = rag_type

#     # =========================================================
#     # QUALITY / RISK
#     # =========================================================
#     def add_quality_flag(self, flag: str):
#         self.trace["quality_flags"].append(flag)

#     def set_hallucination_risk(self, risk: float):
#         self.trace["hallucination_risk"] = risk

#     def set_confidence_overall(self, confidence: float):
#         self.trace["confidence_overall"] = confidence

#     # =========================================================
#     # FINALIZE (PERSIST + RETURN)
#     # =========================================================
#     def finalize(self) -> dict:
#         """
#         Finalize trace:
#         - compute total latency
#         - persist to audit store
#         - return trace
#         """
#         total_latency = (time.time() - self.start_time) * 1000
#         self.trace["timing"]["total_latency_ms"] = round(total_latency, 2)

#         # Persist for audit / trace-id lookup
#         persist_trace(self.trace)

#         return self.trace
# import hashlib

# def record_prompt(self, prompt: str):
#     prompt_hash = hashlib.sha256(prompt.encode()).hexdigest()
#     self.trace["reproducibility"]["prompt_hash"] = prompt_hash
#     return prompt_hash


# def finalize_reasoning(
#     self,
#     hallucination_risk: float,
#     confidence_overall: float,
#     summary: str,
#     rag_type: str = "structured_rag"
# ):
#     self.trace["hallucination_risk"] = hallucination_risk
#     self.trace["confidence_overall"] = confidence_overall
#     self.trace["reasoning"]["summary"] = summary
#     self.trace["reasoning"]["type"] = rag_type

#     if hallucination_risk > 0.4:
#         self.trace["quality_flags"].append("potential_hallucination")


# def set_versions(self, code_version: str, data_version: str, prompt_version: str):
#     self.trace["versions"] = {
#         "code_version": code_version,
#         "data_version": data_version,
#         "prompt_version": prompt_version
#     }
import uuid
import time
import hashlib
from datetime import datetime
from audit_store.trace_store import persist_trace


def empty_trace(endpoint: str, trace_id: str):
    return {
        "trace_id": trace_id,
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
            "raw_response": None
        },
        "timing": {
            "component_latencies": {
                "retrieval": 0,
                "graph_reasoning": 0,
                "inference": 0
            },
            "total_latency_ms": None
        },
        "reproducibility": {
            "prompt_hash": None,
            "seed": None,
            "deterministic": None
        },
        "reasoning": {
            "decisions": [],
            "summary": None,
            "type": None
        },
        "quality_flags": [],
        "quality": {},
        "confidence_overall": None,
        "hallucination_risk": None,
        "versions": {
            "code_version": None,
            "data_version": None,
            "prompt_version": None
        },
        "timestamp": None
    }


class XAIContext:
    def __init__(self, endpoint: str):
        self.trace_id = str(uuid.uuid4())
        self.start_time = time.time()
        self.trace = empty_trace(endpoint, self.trace_id)

    # =================================================
    # SPANS
    # =================================================
    def add_span(self, component: str, duration_ms: float, inputs=None, outputs=None):
        self.trace["spans"].append({
            "span_id": str(uuid.uuid4()),
            "component": component,
            "start_time": None,
            "end_time": None,
            "duration_ms": duration_ms,
            "inputs": inputs or {},
            "outputs": outputs or {}
        })
        self.trace["timing"]["component_latencies"][component] = duration_ms

    # =================================================
    # INFERENCE
    # =================================================
    def set_inference(
        self,
        model: str,
        provider: str,
        latency_ms: float,
        tokens_input: int,
        tokens_output: int,
        raw_response: str
    ):
        self.trace["inference"].update({
            "model": model,
            "provider": provider,
            "latency_ms": latency_ms,
            "tokens_input": tokens_input,
            "tokens_output": tokens_output,
            "raw_response": raw_response
        })
        self.trace["timing"]["component_latencies"]["inference"] = latency_ms

    # =================================================
    # PROMPT HASH (THIS FIXES YOUR ERROR)
    # =================================================
    def record_prompt(self, prompt: str) -> str:
        prompt_hash = hashlib.sha256(prompt.encode()).hexdigest()
        self.trace["reproducibility"]["prompt_hash"] = prompt_hash
        return prompt_hash

    # =================================================
    # REASONING
    # =================================================
    def add_reasoning_decision(self, step, claim, confidence, evidence):
        self.trace["reasoning"]["decisions"].append({
            "step": step,
            "claim": claim,
            "confidence": confidence,
            "evidence": evidence
        })

    def finalize_reasoning(self, risk: float):
        self.trace["hallucination_risk"] = risk
        self.trace["confidence_overall"] = round(1.0 - risk, 2)
        self.trace["reasoning"]["summary"] = (
            "Validated request → Retrieved grounded data → "
            "Prompt constructed → LLM inference executed → "
            "Grounding validated"
        )
        self.trace["reasoning"]["type"] = "structured_rag"

        if risk > 0.4:
            self.trace["quality_flags"].append("potential_hallucination")

    # =================================================
    # VERSIONS
    # =================================================
    def set_versions(self):
        self.trace["versions"] = {
            "code_version": "1.0.0",
            "data_version": "2026-01-14",
            "prompt_version": "rag-v1"
        }

    # =================================================
    # FINALIZE
    # =================================================
    def finalize(self):
        self.trace["timing"]["total_latency_ms"] = round(
            (time.time() - self.start_time) * 1000, 2
        )
        self.trace["timestamp"] = datetime.utcnow().isoformat() + "Z"
        persist_trace(self.trace)
        return self.trace
