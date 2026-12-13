"""The load script for lesson 2.08 — per-endpoint
latency stats and budget verdicts for the Knowledge
Service API.

Two endpoints, two budgets. /v1/ask composes a cited
answer (retrieval + sentence selection); /v1/search is
retrieval only, so it carries a LOWER budget — an
endpoint's budget is a claim about the work it does,
and one budget for the whole API would let the fast
endpoint hide behind the slow one's allowance.

Budgets are set from measurement, not aspiration: they
are roughly 3x the p95 this pack measured for the
shipped app on the build host (see the lesson's
pack_numbers record), rounded. That is enough headroom
for host jitter, and far too little for a candidate
that serialises generation behind a lock with a sleep
— which is the point: the budget is a test, and the
found candidate fails it by seconds under concurrency.

Load shape: a sequential phase (20 ask + 20 search,
mixed tenants and topics) and a concurrent phase
(12 ask + 12 search, 12 worker threads — every
concurrent request in flight at once, so a serialising
candidate's queue is fully exposed) — 64 requests
in total. Every request carries a DISTINCT query
string (a numbered follow-up suffix): the load test
measures serving work, and a candidate with a response
cache must not be able to turn it into a cache test —
a first-time question is the honest unit of load. The
budgets are judged on the CONCURRENT phase:
serialisation defects are invisible one request at a
time and obvious the moment requests overlap.

Usage: python3 load_test.py
Prints per-endpoint, per-phase p50/p95/max in
milliseconds and a PASS/FAIL verdict per budget.
Exit 0 only when both budgets hold.
"""

import math
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

ASK_BUDGET_MS = 2000.0     # ~3x the measured concurrent p95 (see README)
SEARCH_BUDGET_MS = 1500.0  # ~3x the measured concurrent p95 (see README)

ASK_WORK = [
    ("how many days to request a refund after payment", "tenant-a", "member"),
    ("how many days to request a refund after payment", "tenant-b", "member"),
    ("what happens when a payment fails", "tenant-a", "member"),
    ("when are contractor accounts removed", "tenant-b", "member"),
    ("who approves a large refund before it is paid", "tenant-a", "manager"),
    ("how long do we keep customer files before deleting them", "tenant-b", "member"),
]

SEQ_PER_ENDPOINT = 20
CONC_PER_ENDPOINT = 12
WORKERS = 12


def _pct(values, p):
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, math.ceil(p / 100.0 * len(ordered)) - 1)
    return ordered[idx]


def stats(values):
    return {"n": len(values),
            "p50": _pct(values, 50),
            "p95": _pct(values, 95),
            "max": max(values) if values else 0.0}


def _timed(client, path, payload):
    t0 = time.perf_counter()
    resp = client.post(path, json=payload)
    ms = (time.perf_counter() - t0) * 1000.0
    return ms, resp.status_code


def measure_client(client):
    """Run the load shape against an open TestClient.
    Returns {endpoint: {"sequential": stats+codes,
    "concurrent": stats+codes}} with times in ms."""
    out = {}
    counter = [0]

    def payload():
        q, t, r = ASK_WORK[counter[0] % len(ASK_WORK)]
        counter[0] += 1
        return {"query": "%s (follow-up %d)" % (q, counter[0]),
                "tenant": t, "role": r}

    plans = (("/v1/ask", "ask"), ("/v1/search", "search"))
    for path, name in plans:
        payloads = [payload() for _ in range(SEQ_PER_ENDPOINT)]
        seq_ms, seq_codes = [], []
        for p in payloads:
            ms, code = _timed(client, path, p)
            seq_ms.append(ms)
            seq_codes.append(code)
        conc_payloads = [payload() for _ in range(CONC_PER_ENDPOINT)]
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            results = list(pool.map(
                lambda p: _timed(client, path, p), conc_payloads))
        conc_ms = [ms for ms, _c in results]
        conc_codes = [c for _ms, c in results]
        out[name] = {
            "sequential": dict(stats(seq_ms), codes=seq_codes),
            "concurrent": dict(stats(conc_ms), codes=conc_codes),
        }
    return out


def verdicts(measured):
    """[(label, passed, detail)] for the two budgets,
    judged on the concurrent phase."""
    rows = []
    for name, budget in (("ask", ASK_BUDGET_MS),
                         ("search", SEARCH_BUDGET_MS)):
        conc = measured[name]["concurrent"]
        ok_codes = all(c == 200 for c in conc["codes"])
        passed = ok_codes and conc["p95"] <= budget
        detail = ("/v1/%s concurrent p95 %.1f ms (budget %.0f ms), "
                  "max %.1f ms, statuses %s"
                  % (name, conc["p95"], budget, conc["max"],
                     "all 200" if ok_codes else "NOT all 200"))
        rows.append(("latency-" + name, passed, detail))
    return rows


def main():
    from fastapi.testclient import TestClient
    import app as app_mod
    client = TestClient(app_mod.create_app())
    # warm-up: first requests pay import/JIT costs that
    # are not the endpoint's steady-state latency
    client.get("/health")
    client.post("/v1/ask", json={"query": ASK_WORK[0][0],
                                  "tenant": ASK_WORK[0][1],
                                  "role": ASK_WORK[0][2]})
    measured = measure_client(client)
    total = 0
    for name in ("ask", "search"):
        for phase in ("sequential", "concurrent"):
            s = measured[name][phase]
            total += s["n"]
            print("/v1/%-6s %-10s n=%d p50=%.1f ms p95=%.1f ms "
                  "max=%.1f ms"
                  % (name, phase, s["n"], s["p50"], s["p95"], s["max"]))
    print("total requests: %d" % total)
    ok = True
    for label, passed, detail in verdicts(measured):
        print("%s %s — %s" % ("PASS" if passed else "FAIL", label, detail))
        ok = ok and passed
    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
