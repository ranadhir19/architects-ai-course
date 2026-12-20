"""Driver: the coordination lab, measured. Prints one line per
build (first the shipped build, second the found candidate):
questions single_questions multi_questions baseline_single_pass
baseline_multi_pass multi_single_pass multi_multi_pass
baseline_calls multi_calls extra_calls baseline_tokens
multi_tokens overhead_tokens baseline_time multi_time
contract_violations
"""
import importlib.util, os
HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load_found():
    p = os.path.join(HERE, "..", "exercise", "candidate.py")
    return load("found305", p)


def measure(mod):
    return mod.run_lab()


def fmt(m):
    return "%d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d" % (
        m["questions"], m["single_questions"], m["multi_questions"],
        m["baseline_single_pass"], m["baseline_multi_pass"],
        m["multi_single_pass"], m["multi_multi_pass"],
        m["baseline_calls"], m["multi_calls"], m["extra_calls"],
        m["baseline_tokens"], m["multi_tokens"], m["overhead_tokens"],
        m["baseline_time"], m["multi_time"], m["contract_violations"])


if __name__ == "__main__":
    shipped = load("ship305", os.path.join(HERE, "coordination.py"))
    print(fmt(measure(shipped)))
    print(fmt(measure(load_found())))
