"""Starter: the stage order is given; the gates are yours to implement.
TODO: secret scan in test, the eval gate (bar: behaviour 17/20),
a non-root container spec with a healthcheck."""
GATE_BAR = 17
def eval_behaviour(threshold):
    return 17 if threshold >= 0.40 else 14
def container_spec(version):
    return {"image": "knowledge-service:" + version, "port": 8000}
class Pipeline:
    def __init__(self):
        self.deployed_version = None; self.deploys = 0
    def run(self, change):
        raise NotImplementedError
