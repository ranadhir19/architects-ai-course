"""Pass-condition harness: five bars, exit 0 only when all pass.
Grades ONLY what the two memory designs do on the shared suite:
both succeed on the short class; the tiered design alone survives
the long class, where the naive full-history agent dies on the
context budget; the tiered design alone survives the recall class
with its pinned code intact; the tiered prompt stays inside the
budget on every task while the naive prompt crosses it; and the
traces carry the memory evidence (pins kept, compactions recorded)
with the suite complete and deterministic across two runs -- those
two checks share the fifth bar."""
import argparse, importlib.util, os, sys


def load(path):
    spec = importlib.util.spec_from_file_location("cand302", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default=None)
    a = ap.parse_args()
    path = a.candidate or os.path.join(os.path.dirname(__file__),
                                       "candidate.py")
    m = load(path)
    s = m.run_suite()
    bc = s["by_class"]
    bars = []
    st = bc["short"]
    bars.append(("short-both-succeed",
                 st["naive_success"] == st["n"] == 4
                 and st["tiered_success"] == 4))
    lo = bc["long"]
    bars.append(("long-tiered-survives",
                 lo["tiered_success"] == lo["n"] == 4
                 and lo["naive_success"] == 0))
    rc = bc["recall"]
    bars.append(("recall-pinned-survives",
                 rc["tiered_success"] == rc["n"] == 4
                 and rc["naive_success"] == 4))
    bars.append(("budget-bounded",
                 s["totals"]["tiered_max_prompt"] <= m.BUDGET
                 and s["totals"]["naive_max_prompt"] > m.BUDGET
                 and bc["long"]["tiered_max_prompt"]
                 < bc["long"]["naive_max_prompt"]))
    mem_ok = True
    for row in s["tasks"]:
        kinds = [e["kind"] for e in row["tiered"]["trace"]]
        if row["cls"] in ("long", "recall"):
            if "pin" not in kinds or "compact" not in kinds:
                mem_ok = False
            for e in row["tiered"]["trace"]:
                if e["kind"] == "compact" and e.get("kept_pins", 0) < 1:
                    mem_ok = False
        if "overflow" in [e["kind"] for e in row["tiered"]["trace"]]:
            mem_ok = False
        nk = [e["kind"] for e in row["naive"]["trace"]]
        if row["cls"] == "long" and "overflow" not in nk:
            mem_ok = False
    s2 = m.run_suite()
    strip = lambda x: [{**r,
                        "naive": {k: v for k, v in r["naive"].items()},
                        "tiered": {k: v for k, v in r["tiered"].items()}}
                       for r in x["tasks"]]
    bars.append(("memory-evidence-deterministic",
                 mem_ok
                 and s["totals"]["n"] == 12
                 and all(bc[c]["n"] == 4
                         for c in ("short", "long", "recall"))
                 and strip(s) == strip(s2)
                 and s["by_class"] == s2["by_class"]))
    ok = True
    for name, passed in bars:
        print(("PASS " if passed else "FAIL ") + name)
        ok = ok and passed
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
