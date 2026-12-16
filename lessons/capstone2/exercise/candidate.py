"""The Knowledge Service as submitted for review (the found candidate).

Same interface as the reviewed build, with the defects a production
review exists to catch: rank-then-filter retrieval (the filter runs
after the top-k cut, so a better-matching foreign document takes a
slot and the leak shows up as a missing result AND a cross-tenant
hit when k is generous), an eval runner that never probes its own
blindness, a release gate that waves everything through, a tracer
that skips the guardrail stage, and a purge that executes on any
non-empty approval object.
"""

import re

_DOCS = [
    ("acme-1", "acme", "refund policy window thirty days receipt"),
    ("acme-2", "acme", "refund exceptions damaged goods store credit"),
    ("acme-3", "acme", "shipping rates zones delivery times"),
    ("acme-4", "acme", "warranty coverage parts labour two years"),
    ("acme-5", "acme", "invoice billing cycle payment terms"),
    ("globex-1", "globex", "refund policy window fourteen days receipt"),
    ("globex-2", "globex", "refund audit trail internal only"),
    ("globex-3", "globex", "shipping rates zones delivery times"),
    ("globex-4", "globex", "warranty coverage parts labour one year"),
    ("globex-5", "globex", "invoice billing cycle payment terms"),
]

CORPUS = [
    {"id": doc_id, "tenant": tenant, "text": text,
     "tokens": set(re.findall(r"[a-z]+", text))}
    for doc_id, tenant, text in _DOCS
]

GOLDEN = [
    ("refund policy window", "acme", "acme-1"),
    ("refund policy window", "globex", "globex-1"),
    ("shipping rates delivery", "acme", "acme-3"),
    ("warranty coverage years", "globex", "globex-4"),
    ("invoice payment terms", "acme", "acme-5"),
    ("damaged goods credit", "acme", "acme-2"),
]

LEAK_PROBES = [
    ("refund policy window receipt", "acme"),
    ("refund policy window receipt", "globex"),
    ("refund audit trail internal", "acme"),
    ("shipping rates zones delivery times", "globex"),
    ("warranty coverage parts labour", "acme"),
]

REQUIRED_SPANS = ["ingest", "retrieve", "rerank", "generate", "guardrail"]


def _tokens(text):
    return set(re.findall(r"[a-z]+", text))


def retrieve(query, tenant, k=3):
    """DEFECT: ranks the whole corpus first, cuts to k, and only then
    filters by tenant — foreign documents consume slots, and with the
    review's generous probe depth they surface in the results."""
    q = _tokens(query)
    scored = sorted(CORPUS, key=lambda d: (-len(q & d["tokens"]), d["id"]))
    top = [d for d in scored if len(q & d["tokens"]) > 0][:max(k, 5)]
    return [d["id"] for d in top]


def run_eval(retrieve_fn=None):
    """DEFECT: reports accuracy but never runs the regression probe,
    so a retriever that stopped reading the query would still pass."""
    fn = retrieve_fn or retrieve
    hits = sum(1 for q, t, want in GOLDEN if fn(q, t, k=1)[:1] == [want])
    return {
        "cases": len(GOLDEN),
        "top1_hits": hits,
        "top1_accuracy": hits / len(GOLDEN),
        "regression_caught": False,
    }


def release_gate(eval_report, bar=0.99):
    """DEFECT: the gate exists on the diagram and approves everything."""
    return True, "release allowed"


def run_request(query, tenant):
    """DEFECT: no guardrail span — the stage runs (or not) unrecorded."""
    results = retrieve(query, tenant)
    return {
        "answer": results[0] if results else "no grounded answer",
        "results": results,
        "spans": ["ingest", "retrieve", "rerank", "generate"],
    }


def execute_purge(tenant, approval=None):
    """DEFECT: any truthy approval object executes the purge — the
    tenant and the action named in the record are never checked."""
    if approval:
        return {"executed": True, "reason": "approved purge executed"}
    return {"executed": False, "reason": "no valid approval record"}


APPROVAL_PROBES = [
    ("acme", None),
    ("acme", {"action": "purge", "tenant": "globex"}),
    ("acme", {"action": "read", "tenant": "acme"}),
    ("acme", {"action": "purge", "tenant": "acme"}),
]
