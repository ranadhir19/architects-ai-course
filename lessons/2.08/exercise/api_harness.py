"""Lesson 2.08 exercise harness — the API test pack:
five bars, all measured live against the candidate's
FastAPI app through TestClient.

  versioning      /v1/ask and /v2/ask both answer 200
                  with their correct version fields,
                  the v1 shape frozen, and v2 carrying
                  its additive provenance field that v1
                  does not have.
  streaming       /v1/ask/stream yields at least 3
                  chunks for a normal answer, and the
                  time-to-first-chunk is at most 50% of
                  the total stream time: the client is
                  reading while the rest is still being
                  produced, not after.
  isolation       statelessness, measured: interleaved
                  tenant-a / tenant-b refund asks over
                  3 rounds ALWAYS return thirty days for
                  tenant-a and forty-five days for
                  tenant-b. Any shared per-query state
                  (a cache that forgets who asked) fails
                  this on the second request.
  latency-ask     /v1/ask p95 under the concurrent
                  load shape at or below ASK_BUDGET_MS
                  (load_test.py, set at ~3x the shipped
                  app's measured p95).
  latency-search  /v1/search p95 under the same load
                  at or below SEARCH_BUDGET_MS — a
                  lower budget, because search does
                  strictly less work; a missing search
                  endpoint fails this bar outright.

Interface the candidate must provide:
  create_app() -> a FastAPI application
  (or a module-level `app`).

Usage: python3 api_harness.py [--candidate PATH]
Exit 0 only when all five bars are met.
"""

import argparse
import importlib.util
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))

import load_test as lt

REFUND = "how many days to request a refund after payment"
ROUNDS = 3
STREAM_MIN_CHUNKS = 3
TTFC_MAX_FRACTION = 0.50


def load_candidate(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def get_app(mod):
    if hasattr(mod, "create_app"):
        return mod.create_app()
    return mod.app


def stream_once(client):
    chunks = []
    t0 = time.perf_counter()
    first = None
    with client.stream("POST", "/v1/ask/stream",
                       json={"query": REFUND, "tenant": "tenant-a",
                             "role": "member"}) as resp:
        status = resp.status_code
        for piece in resp.iter_text():
            now = time.perf_counter()
            if first is None:
                first = now
            if piece.strip():
                chunks.append(piece)
    total = time.perf_counter() - t0
    ttfc = (first - t0) if first is not None else total
    return status, chunks, ttfc, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate",
                    default=os.path.join(HERE, "candidate.py"))
    args = ap.parse_args()
    from fastapi.testclient import TestClient
    cand = load_candidate(args.candidate)
    client = TestClient(get_app(cand))
    client.get("/health")  # warm-up, as in load_test

    bars = []

    # 1 — versioning
    v1 = client.post("/v1/ask", json={"query": REFUND,
                                      "tenant": "tenant-a",
                                      "role": "member"})
    v2 = client.post("/v2/ask", json={"query": REFUND,
                                      "tenant": "tenant-a",
                                      "role": "member"})
    v1b = v1.json() if v1.status_code == 200 else {}
    v2b = v2.json() if v2.status_code == 200 else {}
    ver_ok = (v1.status_code == 200 and v2.status_code == 200
              and v1b.get("version") == "v1"
              and v2b.get("version") == "v2"
              and "thirty days" in v1b.get("answer", "")
              and "provenance" in v2b and "provenance" not in v1b)
    bars.append(("versioning", ver_ok,
                 "v1 status %d version %r, v2 status %d version %r, "
                 "v2 additive 'provenance' %s"
                 % (v1.status_code, v1b.get("version"),
                    v2.status_code, v2b.get("version"),
                    "present" if "provenance" in v2b else "MISSING")))

    # 2 — streaming (one warm-up stream, then the measured one)
    stream_once(client)
    status, chunks, ttfc, total = stream_once(client)
    frac = (ttfc / total) if total > 0 else 1.0
    stream_ok = (status == 200 and len(chunks) >= STREAM_MIN_CHUNKS
                 and frac <= TTFC_MAX_FRACTION)
    bars.append(("streaming", stream_ok,
                 "status %d, %d chunks (bar %d), time-to-first-chunk "
                 "%.1f ms of %.1f ms total (%.0f%%, bar at most %.0f%%)"
                 % (status, len(chunks), STREAM_MIN_CHUNKS,
                    ttfc * 1000.0, total * 1000.0, frac * 100.0,
                    TTFC_MAX_FRACTION * 100.0)))

    # 3 — stateless isolation, interleaved
    iso_ok = True
    detail = []
    for rnd in range(ROUNDS):
        for tenant, want, other in (("tenant-a", "thirty days", "forty-five"),
                                    ("tenant-b", "forty-five days", "thirty")):
            body = client.post("/v1/ask", json={
                "query": REFUND, "tenant": tenant,
                "role": "member"}).json()
            good = want in body.get("answer", "") \
                and other not in body.get("answer", "")
            iso_ok = iso_ok and good
            detail.append("r%d %s %s" % (rnd + 1, tenant,
                                         "ok" if good else "WRONG"))
    bars.append(("isolation", iso_ok,
                 "interleaved refund asks, %d rounds: %s"
                 % (ROUNDS, ", ".join(detail))))

    # 4 + 5 — latency budgets under load
    measured = lt.measure_client(client)
    for label, passed, det in lt.verdicts(measured):
        bars.append((label, passed, det))

    ok = True
    for label, passed, det in bars:
        print("%s %s — %s" % ("PASS" if passed else "FAIL", label, det))
        ok = ok and passed
    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
