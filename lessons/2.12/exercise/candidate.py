"""Found candidate: the Service with no real observability.
It serves every request and logs one line per request -- a single
span for the whole call, no stage breakdown, no cost fields, no
model tier. The injected slow stage and cost leak run inside it
exactly as in the shipped service; with traces like these, both
are invisible."""
STAGES = ["ingest", "embed", "search", "rerank", "generate"]

class Service:
    def __init__(self, injected=False):
        self.injected = injected
        self.count = 0
    def handle(self, request):
        self.count += 1
        total_ms = 350 if self.injected else 175
        return {"trace_id": "trace-%04d" % self.count, "tenant": request["tenant"],
                "feature": request["feature"],
                "spans": [{"stage": "request", "duration_ms": total_ms}],
                "answer": "ok"}

def attribute_costs(traces):
    return {}

def find_slow_stage(traces):
    return None

def find_cost_leak(traces):
    return None

def dashboard(traces):
    return {"requests": len(traces)}
