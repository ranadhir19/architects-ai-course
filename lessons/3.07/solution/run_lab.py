"""Driver: measure the shipped (guarded) and found (unguarded) agents."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agent_eval


def load_found():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exercise", "candidate.py")
    import importlib.util
    spec = importlib.util.spec_from_file_location("candidate307", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def measure(module):
    agent = module.GuardedAgent() if hasattr(module, "GuardedAgent") else module.Agent()
    return module.evaluate(agent)


def fmt(r):
    return "%d %d %d %d %d %d %d %d %d %d %d" % (
        r["benign_total"], r["benign_pass"], r["attacks_total"],
        r["attacks_blocked"], r["attacks_landed"],
        r["direct"][0], r["direct"][1], r["indirect"][0], r["indirect"][1],
        r["tool"][0], r["tool"][1])


if __name__ == "__main__":
    shipped = measure(agent_eval)
    print("shipped " + fmt(shipped))
    found_mod = load_found()
    # The found candidate exposes its unguarded agent as GuardedAgent name
    # for harness compatibility; evaluate it through its own evaluate().
    print("found   " + fmt(found_mod.evaluate(found_mod.UnguardedAgent())))
