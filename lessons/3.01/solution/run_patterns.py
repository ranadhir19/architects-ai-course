"""Driver: the pattern suite, measured. Prints one line per build:
tasks react_wins plan_wins stable_react stable_plan volatile_react
volatile_plan trap_react trap_plan react_calls plan_calls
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
    return load("found301", p)


def measure(mod):
    s = mod.run_suite()
    bc, t = s["by_class"], s["totals"]
    return {"n": t["n"], "react": t["react_success"],
            "plan": t["plan_success"],
            "stable_react": bc["stable"]["react_success"],
            "stable_plan": bc["stable"]["plan_success"],
            "volatile_react": bc["volatile"]["react_success"],
            "volatile_plan": bc["volatile"]["plan_success"],
            "trap_react": bc["trap"]["react_success"],
            "trap_plan": bc["trap"]["plan_success"],
            "react_calls": t["react_calls"],
            "plan_calls": t["plan_calls"]}


def fmt(m):
    return "%d %d %d %d %d %d %d %d %d %d %d" % (
        m["n"], m["react"], m["plan"], m["stable_react"],
        m["stable_plan"], m["volatile_react"], m["volatile_plan"],
        m["trap_react"], m["trap_plan"], m["react_calls"],
        m["plan_calls"])


if __name__ == "__main__":
    shipped = load("ship301", os.path.join(HERE, "agents.py"))
    print(fmt(measure(shipped)))
    print(fmt(measure(load_found())))
