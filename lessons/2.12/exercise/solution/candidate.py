"""AIE 2.12 shipped observability: tracing + cost attribution for the Service.

Every request runs five stages -- ingest -> embed -> search -> rerank ->
generate -- and every stage emits a span: stage name, duration, cost, and
the attributes diagnosis needs (rerank passes, generate model tier, token
counts). Spans of one request share a trace id. Costs are integer
microdollars (one millionth of a dollar) so attribution arithmetic is
exact: per-tenant, per-feature costs must sum to the trace total.

The stage model is deterministic. Rates: embedding 1 microdollar per
token; generation 2 microdollars per token on the standard tier and 20
on the premium tier. The incident configuration (injected=True) plants
the two defects the exercise hunts: rerank runs 8 passes instead of 1
(the slow stage), and generate silently calls the premium tier (the
cost leak). Both are visible FROM THE TRACES ALONE -- that is the point.
"""
STAGES = ["ingest", "embed", "search", "rerank", "generate"]
EXPECTED_GENERATE_TIER = "standard"
EMBED_TOKENS = 240
EMBED_RATE = 1
TIER_RATES = {"standard": 2, "premium": 20}
GENERATE_TOKENS = {"answer": (800, 200), "summary": (1200, 300)}
GENERATE_MS = {"answer": 90, "summary": 130}
BASE_MS = {"ingest": 12, "embed": 30, "search": 18, "rerank": 25}

class Service:
    def __init__(self, injected=False):
        self.injected = injected
        self.count = 0
    def handle(self, request):
        self.count += 1
        tenant = request["tenant"]; feature = request["feature"]
        passes = 8 if self.injected else 1
        tier = "premium" if self.injected else EXPECTED_GENERATE_TIER
        tin, tout = GENERATE_TOKENS[feature]
        spans = [
            {"stage": "ingest", "duration_ms": BASE_MS["ingest"], "cost_micro": 0},
            {"stage": "embed", "duration_ms": BASE_MS["embed"],
             "cost_micro": EMBED_TOKENS * EMBED_RATE, "tokens": EMBED_TOKENS},
            {"stage": "search", "duration_ms": BASE_MS["search"], "cost_micro": 0},
            {"stage": "rerank", "duration_ms": BASE_MS["rerank"] * passes,
             "cost_micro": 0, "passes": passes},
            {"stage": "generate", "duration_ms": GENERATE_MS[feature],
             "cost_micro": (tin + tout) * TIER_RATES[tier],
             "model_tier": tier, "tokens_in": tin, "tokens_out": tout},
        ]
        return {"trace_id": "trace-%04d" % self.count, "tenant": tenant,
                "feature": feature, "spans": spans, "answer": "ok"}

def attribute_costs(traces):
    out = {}
    for t in traces:
        key = t["tenant"] + "/" + t["feature"]
        out[key] = out.get(key, 0) + sum(s["cost_micro"] for s in t["spans"])
    return out

def find_slow_stage(traces):
    totals = {}
    for t in traces:
        for s in t["spans"]:
            totals[s["stage"]] = totals.get(s["stage"], 0) + s["duration_ms"]
    if not totals:
        return None
    return max(totals, key=lambda k: totals[k])

def find_cost_leak(traces):
    for t in traces:
        for s in t["spans"]:
            if s["stage"] == "generate" and s.get("model_tier") not in (None, EXPECTED_GENERATE_TIER):
                return "generate"
    return None

def dashboard(traces):
    return {"requests": len(traces),
            "spans": sum(len(t["spans"]) for t in traces),
            "total_cost_micro": sum(s["cost_micro"] for t in traces for s in t["spans"]),
            "total_duration_ms": sum(s["duration_ms"] for t in traces for s in t["spans"]),
            "slow_stage": find_slow_stage(traces),
            "cost_leak": find_cost_leak(traces),
            "cost_by_tenant_feature": attribute_costs(traces)}
