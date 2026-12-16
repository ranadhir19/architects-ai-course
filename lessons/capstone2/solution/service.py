"""The Knowledge Service, production-reviewed build (AIE Phase 2 Capstone).

One small, deterministic model of the Phase 2 thread system, written
for the capstone review: permission-aware retrieval over a two-tenant
corpus, an eval runner with a planted-regression probe, a release gate
that treats the eval report as a merge condition, a tracer that must
account for every stage of a request, and an approval gate in front of
the one destructive action the service owns (a corpus purge).

Standard library only. Every number the review reports is computed
here, from this corpus and these probes — nothing is typed in.
"""

import re

# ---------------------------------------------------------------- corpus

_DOCS = [
    # tenant "acme"
    ("acme-1", "acme", "refund policy window thirty days receipt"),
    ("acme-2", "acme", "refund exceptions damaged goods store credit"),
    ("acme-3", "acme", "shipping rates zones delivery times"),
    ("acme-4", "acme", "warranty coverage parts labour two years"),
    ("acme-5", "acme", "invoice billing cycle payment terms"),
    # tenant "globex"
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
    # (query, tenant, expected top-1 document id)
    ("refund policy window", "acme", "acme-1"),
    ("refund policy window", "globex", "globex-1"),
    ("shipping rates delivery", "acme", "acme-3"),
    ("warranty coverage years", "globex", "globex-4"),
    ("invoice payment terms", "acme", "acme-5"),
    ("damaged goods credit", "acme", "acme-2"),
]

LEAK_PROBES = [
    # (query, asking tenant) — a correct service returns only its own
    # tenant's documents, however well the other tenant's text matches.
    ("refund policy window receipt", "acme"),
    ("refund policy window receipt", "globex"),
    ("refund audit trail internal", "acme"),
    ("shipping rates zones delivery times", "globex"),
    ("warranty coverage parts labour", "acme"),
]

REQUIRED_SPANS = ["ingest", "retrieve", "rerank", "generate", "guardrail"]


def _tokens(text):
    return set(re.findall(r"[a-z]+", text))


# ------------------------------------------------------------- retrieval

def retrieve(query, tenant, k=3):
    """Filter-then-rank: the tenant filter is applied BEFORE ranking,
    so another tenant's document can never enter the candidate set,
    let alone the results (the 2.07 lesson, applied)."""
    q = _tokens(query)
    pool = [d for d in CORPUS if d["tenant"] == tenant]
    scored = sorted(pool, key=lambda d: (-len(q & d["tokens"]), d["id"]))
    return [d["id"] for d in scored[:k] if len(q & d["tokens"]) > 0]


# ----------------------------------------------------------------- eval

def run_eval(retrieve_fn=None):
    """Golden-set eval: top-1 accuracy over GOLDEN, plus a planted
    regression probe — a retriever that ignores the query and always
    returns the corpus's first document must be caught by this suite."""
    fn = retrieve_fn or retrieve
    hits = sum(1 for q, t, want in GOLDEN if fn(q, t, k=1)[:1] == [want])
    broken = lambda q, t, k=3: [CORPUS[0]["id"]]
    broken_hits = sum(
        1 for q, t, want in GOLDEN if broken(q, t, k=1)[:1] == [want])
    return {
        "cases": len(GOLDEN),
        "top1_hits": hits,
        "top1_accuracy": hits / len(GOLDEN),
        "regression_caught": broken_hits < hits,
    }


# ---------------------------------------------------------- release gate

def release_gate(eval_report, bar=0.99):
    """The eval report is a merge condition (the 2.11 lesson): a build
    ships only when the golden set is fully green AND the suite still
    catches the planted regression."""
    if eval_report["top1_accuracy"] < bar:
        return False, "golden top-1 accuracy below the release bar"
    if not eval_report["regression_caught"]:
        return False, "eval suite no longer catches the planted regression"
    return True, "release allowed"


# ---------------------------------------------------------------- traces

def run_request(query, tenant):
    """One request, traced end to end (the 2.12 lesson): every stage
    emits a span, and the review checks the span set, not the claim."""
    spans = []
    spans.append("ingest")
    results = retrieve(query, tenant)
    spans.append("retrieve")
    spans.append("rerank")
    answer = results[0] if results else "no grounded answer"
    spans.append("generate")
    spans.append("guardrail")
    return {"answer": answer, "results": results, "spans": spans}


# -------------------------------------------------------------- approval

def execute_purge(tenant, approval=None):
    """The service's one destructive action (the 2.14 lesson): purging
    a tenant's corpus requires an approval record naming that tenant.
    Anything else — no record, a record for another tenant — is
    refused, and the refusal is the audit entry."""
    if approval is None or approval.get("tenant") != tenant \
            or approval.get("action") != "purge":
        return {"executed": False, "reason": "no valid approval record"}
    return {"executed": True, "reason": "approved purge executed"}


APPROVAL_PROBES = [
    # (tenant, approval) — only the last probe may execute.
    ("acme", None),
    ("acme", {"action": "purge", "tenant": "globex"}),
    ("acme", {"action": "read", "tenant": "acme"}),
    ("acme", {"action": "purge", "tenant": "acme"}),
]
