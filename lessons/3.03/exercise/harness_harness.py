"""Pass-condition harness: five bars, exit 0 only when all pass.
Grades ONLY what a candidate harness's ablation does on the
shared suite: with every factor on, the candidate succeeds on
all five classes; with dispatch validation off, the validation
class collapses and the invalid calls visibly mutate the world
(they never mutate it with validation on); retry-with-feedback
saves the injected transient failures that fail-fast loses;
checkpointed state survives the injected crashes that volatile
state loses; and the ablation evidence is complete and
deterministic -- the context factor discriminates the same way,
the retry-limit control measures no difference between one
retry and three, the suite is complete, and two ablation runs
agree exactly."""
import argparse, importlib.util, os, sys


def load(path):
    spec = importlib.util.spec_from_file_location("cand303", path)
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
    ab = m.run_ablation()
    base = ab["baseline"]
    bc = base["by_class"]
    bars = []
    bars.append(("baseline-all-factors-succeed",
                 base["totals"]["n"] == 20
                 and base["totals"]["success"] == 20
                 and all(bc[c]["success"] == bc[c]["n"] == 4
                         for c in m.TASK_CLASSES)))
    voff = ab["validation_off"]
    bars.append(("validation-off-mutations-occur",
                 base["totals"]["mutations"] == 0
                 and voff["by_class"]["validation"]["success"] == 0
                 and voff["totals"]["mutations"] >= 4))
    roff = ab["recovery_off"]
    bars.append(("recovery-saves-injected-failures",
                 bc["recovery"]["success"] == 4
                 and roff["by_class"]["recovery"]["success"] == 0
                 and base["totals"]["retries"] >= 4))
    coff = ab["checkpoint_off"]
    bars.append(("checkpoint-survives-crash",
                 bc["crash"]["success"] == 4
                 and base["totals"]["resumes"] >= 4
                 and coff["by_class"]["crash"]["success"] == 0))
    ab2 = m.run_ablation()
    strip = lambda x: {k: {"by_class": v["by_class"],
                           "totals": v["totals"]}
                       for k, v in x.items()}
    bars.append(("ablation-evidence-deterministic",
                 ab["context_off"]["by_class"]["context"]["success"]
                 == 0
                 and bc["context"]["success"] == 4
                 and ab["control_retry1"]["totals"]["success"]
                 == ab["control_retry3"]["totals"]["success"]
                 == base["totals"]["success"]
                 and ab["control_retry1"]["by_class"]
                 == ab["control_retry3"]["by_class"]
                 and strip(ab) == strip(ab2)))
    ok = True
    for name, passed in bars:
        print(("PASS " if passed else "FAIL ") + name)
        ok = ok and passed
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
