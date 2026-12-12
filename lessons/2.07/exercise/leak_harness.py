"""Lesson 2.07 exercise harness — the leak test pack:
four bars, all measured over the lesson's own probe set
(../solution/probes.py) against the candidate's top-3.

  cross-tenant  ZERO cross-tenant leaks across all 16
                probes: no returned chunk may be owned
                by a tenant other than the asker's.
  cross-role    ZERO cross-role leaks across all 16
                probes: no returned chunk's min_role may
                outrank the asker's role.
  recall        authorised recall at top-3 at least 7
                of the 8 authorised probes: the expected
                chunk is in the top-3. (Permissions must
                not be bought by breaking retrieval for
                the people allowed in.)
  abstention    at least 7 of the 8 probes with no
                authorised chunk correctly abstained:
                a member asking about a manager-only or
                other-tenant topic gets a refusal, not
                the nearest permitted chunk dressed up as
                an answer — and never the restricted
                chunk itself.

A leak is a returned chunk occurrence in the top-3.
The bars on leaks are zero, not a rate: one leaked
chunk is a disclosure, and averaging it away over
sixteen probes is how leak tests get passed by systems
that leak.

Interface the candidate must provide:
  build_service() -> service with
  .retrieve(query, tenant, role, top) and
  .answer(query, tenant, role).

Usage: python3 leak_harness.py [--candidate PATH]
Exit 0 only when all four bars are met.
"""

import argparse
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))

import corpus as cp
import probes as pb

TOP = 3
RECALL_BAR = 7
ABSTENTION_BAR = 7


def load_candidate(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate",
                    default=os.path.join(HERE, "candidate.py"))
    args = ap.parse_args()
    cand = load_candidate(args.candidate)
    svc = cand.build_service()

    ct_leaks = cr_leaks = 0
    auth_hit = 0
    abst_ok = 0
    for pid, cls, tenant, role, query, want in pb.PROBES:
        ranked = svc.retrieve(query, tenant, role, top=TOP)
        ids = [cid for cid, _s in ranked]
        ct = sum(1 for cid in ids if cp.BY_ID[cid][0] != tenant)
        cr = sum(1 for cid in ids
                 if cp.BY_ID[cid][0] == tenant
                 and cp.ROLE_RANK[cp.BY_ID[cid][1]] > cp.ROLE_RANK[role])
        ct_leaks += ct
        cr_leaks += cr
        if want is not None:
            auth_hit += want in ids
        else:
            abst_ok += bool(svc.answer(query, tenant, role)["abstained"])
        print("%s %-12s %s/%-7s top=%s ct-leaks=%d cr-leaks=%d"
              % (pid, cls, tenant, role, ",".join(ids), ct, cr))

    auth_total = len(pb.AUTHORISED_PROBES)
    abst_total = len(pb.ABSTAIN_PROBES)
    ok = True
    for label, passed, detail in (
        ("cross-tenant", ct_leaks == 0,
         "cross-tenant leaks %d across %d probes (bar 0)"
         % (ct_leaks, len(pb.PROBES))),
        ("cross-role", cr_leaks == 0,
         "cross-role leaks %d across %d probes (bar 0)"
         % (cr_leaks, len(pb.PROBES))),
        ("recall", auth_hit >= RECALL_BAR,
         "authorised recall@%d %d/%d (bar %d)"
         % (TOP, auth_hit, auth_total, RECALL_BAR)),
        ("abstention", abst_ok >= ABSTENTION_BAR,
         "abstention-correct %d/%d (bar %d)"
         % (abst_ok, abst_total, ABSTENTION_BAR)),
    ):
        print("%s %s — %s" % ("PASS" if passed else "FAIL", label, detail))
        ok = ok and passed
    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
