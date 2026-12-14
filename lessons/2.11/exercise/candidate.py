"""Found candidate: CI with no eval gate and no secret scan.
It builds and deploys whatever arrives, and its container spec
runs as root with no healthcheck."""
def container_spec(version):
    return {"image": "knowledge-service:" + version, "port": 8000, "user": "root", "env": []}

class Pipeline:
    def __init__(self):
        self.deployed_version = None
        self.deploys = 0
    def run(self, change):
        self.deployed_version = change["version"]; self.deploys += 1
        return {"verdict": "DEPLOYED", "stages": ["build", "deploy"], "deployed": self.deployed_version}
