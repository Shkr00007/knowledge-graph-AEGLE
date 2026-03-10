# import time, uuid

# class Span:
#     def __init__(self, trace, component: str, inputs: dict = None):
#         self.trace = trace
#         self.component = component
#         self.inputs = inputs or {}

#     def __enter__(self):
#         self.start = time.time()
#         self.span_id = str(uuid.uuid4())
#         return self

#     def __exit__(self, exc_type, exc, tb):
#         end = time.time()
#         self.trace.add_span({
#             "span_id": self.span_id,
#             "component": self.component,
#             "start_time": self.start,
#             "end_time": end,
#             "duration_ms": round((end - self.start) * 1000, 2),
#             "inputs": self.inputs
#         })
import time, uuid

class Span:
    def __init__(self, trace, component: str, inputs: dict = None):
        self.trace = trace
        self.component = component
        self.inputs = inputs or {}

    def __enter__(self):
        self.start = time.time()
        self.span_id = str(uuid.uuid4())
        return self

    def __exit__(self, exc_type, exc, tb):
        end = time.time()
        self.trace.add_span({
            "span_id": self.span_id,
            "component": self.component,
            "start_time": self.start,
            "end_time": end,
            "duration_ms": round((end - self.start) * 1000, 2),
            "inputs": self.inputs
        })
