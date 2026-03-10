# import uuid, time
# from datetime import datetime

# class Trace:
#     def __init__(self, service: str, endpoint: str, request: dict):
#         self.trace_id = str(uuid.uuid4())
#         self.service = service
#         self.endpoint = endpoint
#         self.request = request
#         self.start_time = time.time()
#         self.spans = []

#         self.trace = {
#             "trace_id": self.trace_id,
#             "service": service,
#             "endpoint": endpoint,
#             "request": request,
#             "spans": self.spans,
#             "timestamp": datetime.utcnow().isoformat()
#         }

#     def add_span(self, span: dict):
#         self.spans.append(span)

#     def finalize(self):
#         self.trace["total_latency_ms"] = round(
#             (time.time() - self.start_time) * 1000, 2
#         )
#         return self.trace


import uuid, time
from datetime import datetime

class Trace:
    def __init__(self, endpoint: str, request: dict):
        self.trace_id = str(uuid.uuid4())
        self.endpoint = endpoint
        self.request = request
        self.start_time = time.time()
        self.spans = []

        self.data = {
            "trace_id": self.trace_id,
            "endpoint": endpoint,
            "request": request,
            "spans": self.spans,
            "timestamp": datetime.utcnow().isoformat()
        }

    def add_span(self, span: dict):
        self.spans.append(span)

    def finalize(self):
        self.data["total_latency_ms"] = round(
            (time.time() - self.start_time) * 1000, 2
        )
        return self.data
