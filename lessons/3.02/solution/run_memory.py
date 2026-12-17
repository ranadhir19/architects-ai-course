"""Driver: the memory suite, measured. Prints one line per build:
tasks naive_wins tiered_wins short_naive short_tiered long_naive
long_tiered recall_naive recall_tiered naive_max_prompt
tiered_max_prompt tiered_compactions
(first line the shipped build, second the found candidate)."""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load_found():
    p = os.path.join(HERE, "..", "exercise", "candidate.py")
    return load("found302", p)


def measure(mod):
    s = mod.run_suite()
    bc, t = s["by_class"], s["totals"]
    return {"n": t["n"], "naive": t["naive_success"],
            "tiered": t["tiered_success"],
            "short_naive": bc["short"]["naive_success"],
            "short_tiered": bc["short"]["tiered_success"],
            "long_naive": bc["long"]["naive_success"],
            "long_tiered": bc["long"]["tiered_success"],
            "recall_naive": bc["recall"]["naive_success"],
            "recall_tiered": bc["recall"]["tiered_success"],
            "naive_max_prompt": t["naive_max_prompt"],
            "tiered_max_prompt": t["tiered_max_prompt"],
            "tiered_compactions": t["tiered_compactions"]}


def fmt(m):
    return "%d %d %d %d %d %d %d %d %d %d %d %d" % (
        m["n"], m["naive"], m["tiered"], m["short_naive"],
        m["short_tiered"], m["long_naive"], m["long_tiered"],
        m["recall_naive"], m["recall_tiered"], m["naive_max_prompt"],
        m["tiered_max_prompt"], m["tiered_compactions"])


if __name__ == "__main__":
    shipped = load("ship302", os.path.join(HERE, "memory.py"))
    print(fmt(measure(shipped)))
    print(fmt(measure(load_found())))
