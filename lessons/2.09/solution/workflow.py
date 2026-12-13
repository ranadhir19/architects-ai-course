"""AIE 2.09 shipped solution: a three-step document workflow.

Deterministic control flow, model steps inside. The workflow
code -- never a model -- decides what runs next, what is
retried, and what is undone when a step cannot succeed.

Steps (each writes exactly one artefact, each has a
compensation that removes exactly that artefact):
  1. ingest  -- load the document, validate it, stage it.
  2. extract -- the model step: classify the document and
     extract its key field. Its output is UNTRUSTED until
     it passes the step's output contract.
  3. index   -- summarise the staged document and write
     its entry into the Knowledge Service index.

Retry policy (per step, stated once, applied uniformly):
transient faults (timeout, crash) and contract violations
(bad output) are retried up to MAX_ATTEMPTS attempts. A
step that exhausts its attempts fails the run, and the
runner compensates every completed step in reverse
order, so a failed run leaves no orphan artefacts.

Idempotency: a run_id that already completed is a no-op
on re-entry -- the same workflow re-submitted by a
retrier above it can never double-index a document.
"""

DOCS = {
    "d1": {"tenant": "tenant-a", "title": "Refund Policy A",
           "text": "Customers can request a refund within thirty days of payment. Refunds return to the original payment method."},
    "d2": {"tenant": "tenant-b", "title": "Refund Policy B",
           "text": "Customers can request a refund within forty-five days of payment. Refunds return to the original payment method."},
    "d3": {"tenant": "tenant-a", "title": "Onboarding Guide",
           "text": "New engineers complete onboarding in their first week. Onboarding pairs each hire with a mentor."},
}

MAX_ATTEMPTS = 3
CATEGORIES = ("policy", "guide", "general")


class StepTimeout(Exception):
    pass


class StepCrash(Exception):
    pass


class BadOutput(Exception):
    pass


def classify(text):
    """The deterministic stand-in for the model step.

    In production this is a model call; the workflow treats
    its output identically either way -- as a proposal that
    must pass the output contract before anything trusts it.
    """
    low = text.lower()
    if "refund" in low:
        category = "policy"
        field = "thirty days" if "thirty days" in low else ("forty-five days" if "forty-five days" in low else None)
    elif "onboarding" in low:
        category, field = "guide", "first week"
    else:
        category, field = "general", None
    return {"category": category, "key_field": field, "confidence": 0.9}


def valid_extraction(out):
    return (
        isinstance(out, dict)
        and out.get("category") in CATEGORIES
        and isinstance(out.get("confidence"), (int, float))
        and 0.0 <= out["confidence"] <= 1.0
        and "key_field" in out
    )


class Workflow:
    """The shipped workflow: retries, contract checks,
    compensation, idempotent re-entry."""

    def __init__(self):
        self.staging = {}
        self.extractions = {}
        self.index = {}
        self.completed_runs = {}
        self.index_writes = 0

    # -- steps -------------------------------------------------
    def _ingest(self, doc_id, faults):
        if "timeout" in faults:
            faults.remove("timeout")
            raise StepTimeout("ingest timed out")
        doc = DOCS[doc_id]
        if not doc["text"].strip():
            raise BadOutput("empty document")
        self.staging[doc_id] = dict(doc)
        return doc

    def _extract(self, doc_id, faults):
        if "timeout" in faults:
            faults.remove("timeout")
            raise StepTimeout("extract timed out")
        if "bad_output" in faults:
            faults.remove("bad_output")
            out = {"category": None, "confidence": "high"}
        else:
            out = classify(self.staging[doc_id]["text"])
        if not valid_extraction(out):
            raise BadOutput("extraction failed its output contract: " + repr(out))
        self.extractions[doc_id] = out
        return out

    def _index(self, doc_id, faults):
        if "crash_after_write" in faults:
            faults.remove("crash_after_write")
            self.index[doc_id] = {"partial": True}
            self.index_writes += 1
            raise StepCrash("worker died after a partial index write")
        doc = self.staging[doc_id]
        ext = self.extractions[doc_id]
        summary = doc["text"].split(". ")[0] + "."
        self.index[doc_id] = {"summary": summary, "category": ext["category"],
                               "key_field": ext["key_field"], "tenant": doc["tenant"]}
        self.index_writes += 1
        return self.index[doc_id]

    # -- compensations ------------------------------------------
    def _undo_ingest(self, doc_id):
        self.staging.pop(doc_id, None)

    def _undo_extract(self, doc_id):
        self.extractions.pop(doc_id, None)

    def _undo_index(self, doc_id):
        self.index.pop(doc_id, None)

    # -- runner ---------------------------------------------------
    def run(self, doc_id, run_id, faults=None):
        if run_id in self.completed_runs:
            return {"status": "DUPLICATE", "attempts": {},
                    "result": self.completed_runs[run_id]}
        plan = {k: list(v) for k, v in (faults or {}).items()}
        steps = [("ingest", self._ingest, self._undo_ingest),
                 ("extract", self._extract, self._undo_extract),
                 ("index", self._index, self._undo_index)]
        attempts = {}
        done = []
        try:
            for name, fn, undo in steps:
                attempts[name] = 0
                while True:
                    attempts[name] += 1
                    try:
                        fn(doc_id, plan.get(name, []))
                        break
                    except (StepTimeout, StepCrash, BadOutput):
                        if attempts[name] >= MAX_ATTEMPTS:
                            raise
                done.append((name, undo))
        except (StepTimeout, StepCrash, BadOutput) as exc:
            for _name, undo in reversed(done):
                undo(doc_id)
            # a partial write by the failing step itself is
            # also compensated: the runner owns cleanup of
            # every artefact this run touched
            self._undo_index(doc_id)
            self._undo_extract(doc_id)
            self._undo_ingest(doc_id)
            return {"status": "FAILED_COMPENSATED", "attempts": attempts,
                    "error": type(exc).__name__}
        result = self.index[doc_id]
        self.completed_runs[run_id] = result
        return {"status": "COMPLETED", "attempts": attempts, "result": result}

    def orphans(self, doc_id):
        n = 0
        if doc_id in self.staging and doc_id not in self.index:
            n += 1
        if doc_id in self.extractions and doc_id not in self.index:
            n += 1
        if doc_id in self.index and self.index[doc_id].get("partial"):
            n += 1
        return n
