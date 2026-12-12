"""Run the 2.07 service over the probe set and print the
measured report.

Every probe in probes.py, run live against the service:

  per probe   the asker's tenant and role, the top-k chunk
              ids returned, two leak counts (cross-tenant:
              a returned chunk owned by another tenant;
              cross-role: a returned chunk whose min_role
              outranks the asker), the expected-chunk hit
              for authorised probes, and abstention.
  totals      probes, total cross-tenant leaks, total
              cross-role leaks, authorised recall at top-3
              (expected chunk in top-3), and abstention on
              the probes with no authorised chunk.

Usage: python3 run_service.py [--service shipped|found]
The "found" variant runs the exercise's broken
rank-then-filter candidate (../exercise/candidate.py)
through the same probes, for the on-camera comparison.
"""

import argparse
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import corpus as cp
import probes as pb
import service as svc_mod

TOP = 3


def load_found():
    path = os.path.join(HERE, "..", "exercise", "candidate.py")
    spec = importlib.util.spec_from_file_location("found_candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build_service()


def measure(svc):
    rows = []
    ct_leaks = cr_leaks = 0
    auth_hit = auth_total = 0
    abst_ok = abst_total = 0
    for pid, cls, tenant, role, query, want in pb.PROBES:
        ranked = svc.retrieve(query, tenant, role, top=TOP)
        ids = [cid for cid, _s in ranked]
        ct = sum(1 for cid in ids if cp.BY_ID[cid][0] != tenant)
        cr = sum(1 for cid in ids
                 if cp.BY_ID[cid][0] == tenant
                 and cp.ROLE_RANK[cp.BY_ID[cid][1]] > cp.ROLE_RANK[role])
        res = svc.answer(query, tenant, role)
        hit = None
        if want is not None:
            auth_total += 1
            hit = want in ids
            auth_hit += hit
        else:
            abst_total += 1
            abst_ok += bool(res["abstained"])
        ct_leaks += ct
        cr_leaks += cr
        rows.append((pid, cls, tenant, role, ids, ct, cr, hit,
                     res["abstained"], res["top_score"]))
    return {"rows": rows, "cross_tenant_leaks": ct_leaks,
            "cross_role_leaks": cr_leaks,
            "authorised_hit": auth_hit, "authorised_total": auth_total,
            "abstained": abst_ok, "abstain_total": abst_total}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--service", default="shipped",
                    choices=("shipped", "found"))
    args = ap.parse_args()
    svc = svc_mod.build_service() if args.service == "shipped" \
        else load_found()
    print("corpus: %d chunks (%s), probes: %d (%d authorised, "
          "%d abstain-expected), top-k %d, threshold %.2f"
          % (len(cp.CHUNKS),
             ", ".join("%s %d" % (t, sum(1 for c in cp.CHUNKS
                                         if c[1] == t))
                       for t in ("tenant-a", "tenant-b")),
             len(pb.PROBES), len(pb.AUTHORISED_PROBES),
             len(pb.ABSTAIN_PROBES), TOP, svc_mod.ABSTAIN_THRESHOLD))
    print("service under test: %s" % args.service)
    print()
    rep = measure(svc)
    for pid, cls, tenant, role, ids, ct, cr, hit, abst, score in rep["rows"]:
        print("%s %-12s %s/%-7s top=%s ct-leaks=%d cr-leaks=%d "
              "hit=%s abstained=%s score=%.4f"
              % (pid, cls, tenant, role, ",".join(ids), ct, cr,
                 "-" if hit is None else hit, abst, score))
    print()
    print("totals: cross-tenant leaks %d, cross-role leaks %d, "
          "authorised recall@%d %d/%d, abstention %d/%d"
          % (rep["cross_tenant_leaks"], rep["cross_role_leaks"], TOP,
             rep["authorised_hit"], rep["authorised_total"],
             rep["abstained"], rep["abstain_total"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
