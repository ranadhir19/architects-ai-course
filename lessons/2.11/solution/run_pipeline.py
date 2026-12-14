"""Driver: both pipelines through the release scenarios, measured."""
import importlib.util, os
import pipeline as pl

GOOD = {"version": "1.1.0", "threshold": 0.40}
REGRESSED = {"version": "1.2.0", "threshold": 0.05}
SECRET = {"version": "1.3.0", "threshold": 0.40, "api_key": "plaintext"}

def measure(mod):
    p = mod.Pipeline()
    good = p.run(dict(GOOD)); reg = p.run(dict(REGRESSED)); sec = p.run(dict(SECRET))
    try:
        s = mod.container_spec("x")
        spec = "SPEC_OK" if s.get("healthcheck") and s.get("user") != "root" else "SPEC_BAD"
    except Exception:
        spec = "SPEC_BAD"
    return (good["verdict"], reg["verdict"], sec["verdict"], p.deployed_version, p.deploys, spec)

def fmt(m):
    return " ".join(str(x) for x in m)

def load_found():
    path = os.path.join(os.path.dirname(__file__), "..", "exercise", "candidate.py")
    spec = importlib.util.spec_from_file_location("found211", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

if __name__ == "__main__":
    print(fmt(measure(pl)))
    print(fmt(measure(load_found())))
