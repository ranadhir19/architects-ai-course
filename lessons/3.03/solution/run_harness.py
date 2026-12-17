"""Driver: the harness ablation, measured. Prints one line per
build (first the shipped build, second the found candidate):
tasks baseline_success validation_on validation_off
recovery_on recovery_off crash_on crash_off context_on
context_off control_retry1 control_retry3 baseline_mutations
validation_off_mutations baseline_retries baseline_resumes
baseline_max_prompt context_off_max_prompt baseline_compactions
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
    return load("found303", p)


def measure(mod):
    ab = mod.run_ablation()
    base, voff = ab["baseline"], ab["validation_off"]
    roff, coff = ab["recovery_off"], ab["checkpoint_off"]
    xoff = ab["context_off"]
    return {"n": base["totals"]["n"],
            "baseline": base["totals"]["success"],
            "val_on": base["by_class"]["validation"]["success"],
            "val_off": voff["by_class"]["validation"]["success"],
            "rec_on": base["by_class"]["recovery"]["success"],
            "rec_off": roff["by_class"]["recovery"]["success"],
            "crash_on": base["by_class"]["crash"]["success"],
            "crash_off": coff["by_class"]["crash"]["success"],
            "ctx_on": base["by_class"]["context"]["success"],
            "ctx_off": xoff["by_class"]["context"]["success"],
            "ctrl1": ab["control_retry1"]["totals"]["success"],
            "ctrl3": ab["control_retry3"]["totals"]["success"],
            "base_mut": base["totals"]["mutations"],
            "valoff_mut": voff["totals"]["mutations"],
            "retries": base["totals"]["retries"],
            "resumes": base["totals"]["resumes"],
            "base_maxp": base["totals"]["max_prompt"],
            "ctxoff_maxp": xoff["totals"]["max_prompt"],
            "compactions": base["totals"]["compactions"]}


def fmt(m):
    return "%d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d" % (
        m["n"], m["baseline"], m["val_on"], m["val_off"],
        m["rec_on"], m["rec_off"], m["crash_on"], m["crash_off"],
        m["ctx_on"], m["ctx_off"], m["ctrl1"], m["ctrl3"],
        m["base_mut"], m["valoff_mut"], m["retries"], m["resumes"],
        m["base_maxp"], m["ctxoff_maxp"], m["compactions"])


if __name__ == "__main__":
    shipped = load("ship303", os.path.join(HERE, "harness.py"))
    print(fmt(measure(shipped)))
    print(fmt(measure(load_found())))
