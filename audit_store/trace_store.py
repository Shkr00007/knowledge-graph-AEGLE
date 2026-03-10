import json
import threading
from pathlib import Path

TRACE_FILE = Path("audit_store/traces.jsonl")
LOCK = threading.Lock()

def persist_trace(trace: dict):
    """
    Append a trace to the audit log (JSONL).
    Thread-safe, append-only.
    """
    TRACE_FILE.parent.mkdir(parents=True, exist_ok=True)

    with LOCK:
        with TRACE_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(trace))
            f.write("\n")


def get_trace_by_id(trace_id: str):
    """
    Scan the audit log and return the trace with given trace_id.
    """
    if not TRACE_FILE.exists():
        return None

    with TRACE_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            try:
                record = json.loads(line)
                if record.get("trace_id") == trace_id:
                    return record
            except json.JSONDecodeError:
                continue

    return None
