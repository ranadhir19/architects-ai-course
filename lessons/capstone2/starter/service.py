"""STARTER — the Knowledge Service skeleton for the Phase 2 Capstone.

Your task: finish this service so the production review in
../exercise/review_harness.py passes every area. The corpus, golden
set and probes are given; the engineering is yours:

  * retrieve() must filter by tenant BEFORE ranking (2.07);
  * run_eval() must include the planted-regression probe (2.06);
  * release_gate() must treat the eval report as a merge condition
    (2.11);
  * run_request() must emit every span in REQUIRED_SPANS (2.12);
  * execute_purge() must check the approval record's action AND
    tenant (2.14).

The worked solution lives in ../solution/service.py — attempt the
review first; the harness tells you which area fails and why.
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

APPROVAL_PROBES = [
    ("acme", None),
    ("acme", {"action": "purge", "tenant": "globex"}),
    ("acme", {"action": "read", "tenant": "acme"}),
    ("acme", {"action": "purge", "tenant": "acme"}),
]


def _tokens(text):
    return set(re.findall(r"[a-z]+", text))


def retrieve(query, tenant, k=3):
    raise NotImplementedError("filter by tenant, then rank by overlap")


def run_eval(retrieve_fn=None):
    raise NotImplementedError("golden top-1 plus the regression probe")


def release_gate(eval_report, bar=0.99):
    raise NotImplementedError("the eval report is a merge condition")


def run_request(query, tenant):
    raise NotImplementedError("trace every stage in REQUIRED_SPANS")


def execute_purge(tenant, approval=None):
    raise NotImplementedError("check the record's action and tenant")
