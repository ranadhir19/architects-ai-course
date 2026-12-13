"""Run the 2.08 API over its probe set and print the
measured report.

The app is exercised through FastAPI's TestClient — the
real app, the real routes, no socket:

  probes     2.07's two mirrored refund probes through
             the API: tenant-a member (thirty days) and
             tenant-b member (forty-five days), on /v1/ask
             and /v2/ask, plus /v1/search's top hit.
  versions   /v1/ask's frozen shape, /v2/ask's additive
             provenance field, /health's version.
  streaming  /v1/ask/stream for the tenant-a refund
             probe: every chunk with its arrival time,
             time-to-first-chunk and total stream time.
  load       load_test.measure_client over the same
             client: per-endpoint p50/p95/max for the
             sequential and concurrent phases, and the
             two budget verdicts.

Usage: python3 run_api.py [--app shipped|found]
The "found" variant runs the exercise's broken
candidate app (../exercise/candidate.py) through the
same probes and load, for the on-camera comparison.
"""

import argparse
import importlib.util
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import load_test as lt

REFUND = "how many days to request a refund after payment"
PROBES = (("tenant-a", "thirty days"), ("tenant-b", "forty-five days"))


def load_found_app():
    path = os.path.join(HERE, "..", "exercise", "candidate.py")
    spec = importlib.util.spec_from_file_location("found_candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.create_app()


def stream_probe(client, tenant="tenant-a"):
    """One measured stream: (chunks, ttfc_ms, total_ms)."""
    chunks = []
    t0 = time.perf_counter()
    first = None
    with client.stream("POST", "/v1/ask/stream",
                       json={"query": REFUND, "tenant": tenant,
                             "role": "member"}) as resp:
        for piece in resp.iter_text():
            now = time.perf_counter()
            if first is None:
                first = now
            if piece.strip():
                chunks.append((piece, (now - t0) * 1000.0))
    total = (time.perf_counter() - t0) * 1000.0
    ttfc = (first - t0) * 1000.0 if first is not None else total
    return chunks, ttfc, total


def measure(client):
    """The deterministic API numbers (latency excluded —
    it is machine-relative and load_test measures it
    live): versions, the v2 additive field, streamed
    chunk count, interleaved tenant isolation over
    3 rounds, and /v1/search's top hit per tenant."""
    health = client.get("/health").json()
    iso_a = iso_b = 0
    rounds = 3
    for _ in range(rounds):
        for tenant, want in PROBES:
            body = client.post("/v1/ask", json={
                "query": REFUND, "tenant": tenant,
                "role": "member"}).json()
            if want in body["answer"]:
                if tenant == "tenant-a":
                    iso_a += 1
                else:
                    iso_b += 1
    v1 = client.post("/v1/ask", json={"query": REFUND, "tenant": "tenant-a",
                                      "role": "member"}).json()
    v2 = client.post("/v2/ask", json={"query": REFUND, "tenant": "tenant-a",
                                      "role": "member"}).json()
    search = client.post("/v1/search", json={
        "query": REFUND, "tenant": "tenant-a", "role": "member"})
    top = None
    if search.status_code == 200:
        results = search.json()["results"]
        top = results[0]["chunk_id"] if results else None
    chunks, _ttfc, _total = stream_probe(client)
    return {"health_version": health.get("version"),
            "v1_version": v1.get("version"),
            "v2_version": v2.get("version"),
            "v2_additive": "provenance" in v2 and "provenance" not in v1,
            "stream_chunks": len(chunks),
            "iso_a": iso_a, "iso_b": iso_b, "rounds": rounds,
            "search_top": top}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", default="shipped",
                    choices=("shipped", "found"))
    args = ap.parse_args()
    from fastapi.testclient import TestClient
    if args.app == "shipped":
        import app as app_mod
        client = TestClient(app_mod.create_app())
    else:
        client = TestClient(load_found_app())
    print("app under test: %s" % args.app)
    print("health:", client.get("/health").json())
    print()
    for tenant, want in PROBES:
        for version in ("v1", "v2"):
            resp = client.post("/%s/ask" % version, json={
                "query": REFUND, "tenant": tenant, "role": "member"})
            body = resp.json() if resp.status_code == 200 else {}
            print("%s /%s/ask refund -> status %d, version %s, "
                  "expected %r in answer: %s"
                  % (tenant, version, resp.status_code,
                     body.get("version"), want,
                     want in body.get("answer", "")))
            if version == "v2" and body:
                print("   provenance: %s"
                      % [(p["chunk_id"], round(p["score"], 4))
                         for p in body.get("provenance", [])])
        resp = client.post("/v1/search", json={
            "query": REFUND, "tenant": tenant, "role": "member"})
        if resp.status_code == 200:
            print("%s /v1/search refund -> %s"
                  % (tenant, [(r["chunk_id"], round(r["score"], 4))
                              for r in resp.json()["results"]]))
        else:
            print("%s /v1/search refund -> status %d"
                  % (tenant, resp.status_code))
    print()
    chunks, ttfc, total = stream_probe(client)
    print("stream /v1/ask/stream (tenant-a refund): %d chunks, "
          "time-to-first-chunk %.1f ms, total %.1f ms"
          % (len(chunks), ttfc, total))
    for piece, at_ms in chunks:
        print("   chunk at %7.1f ms: %r" % (at_ms, piece.strip()))
    print()
    measured = lt.measure_client(client)
    for name in ("ask", "search"):
        for phase in ("sequential", "concurrent"):
            s = measured[name][phase]
            print("/v1/%-6s %-10s n=%d p50=%.1f ms p95=%.1f ms max=%.1f ms"
                  % (name, phase, s["n"], s["p50"], s["p95"], s["max"]))
    for label, passed, detail in lt.verdicts(measured):
        print("%s %s — %s" % ("PASS" if passed else "FAIL", label, detail))
    rep = measure(client)
    print()
    print("summary: health=%s v1=%s v2=%s v2-additive=%s "
          "stream-chunks=%d isolation a=%d/%d b=%d/%d search-top=%s"
          % (rep["health_version"], rep["v1_version"], rep["v2_version"],
             rep["v2_additive"], rep["stream_chunks"],
             rep["iso_a"], rep["rounds"], rep["iso_b"], rep["rounds"],
             rep["search_top"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
