"""AIE 2.11 shipped pipeline: CI with the 2.06 eval harness as a release gate.

Stages, in order: test (unit + secret scan) -> eval-gate (the 2.06
behaviour bars) -> build (container spec) -> deploy. A stage failure
stops the pipeline; nothing downstream of a failed gate runs.
The eval model is deterministic and re-derives the 2.06 lesson's
measured result: at the shipped abstention threshold 0.40 the service
scores behaviour 17/20; at the planted-regression threshold 0.05 it
scores 14/20, below the gate bar of 17.
"""
GATE_BAR = 17

def eval_behaviour(threshold):
    return 17 if threshold >= 0.40 else 14

def container_spec(version):
    return {"image": "knowledge-service:" + version, "port": 8000,
            "user": "app", "healthcheck": "/healthz", "env": ["KS_THRESHOLD"]}

class Pipeline:
    def __init__(self):
        self.deployed_version = None
        self.deploys = 0
    def run(self, change):
        stages = []
        stages.append("test")
        if change.get("api_key"):
            return {"verdict": "BLOCKED_TEST", "stages": stages, "deployed": self.deployed_version}
        stages.append("eval-gate")
        if eval_behaviour(change["threshold"]) < GATE_BAR:
            return {"verdict": "BLOCKED_EVAL", "stages": stages, "deployed": self.deployed_version}
        stages.append("build"); stages.append("deploy")
        self.deployed_version = change["version"]; self.deploys += 1
        return {"verdict": "DEPLOYED", "stages": stages, "deployed": self.deployed_version}
