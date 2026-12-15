"""Found candidate: a policy layer that looks like one.

It checks the feature against one global list of known features --
any known feature for any user -- keeps no budgets at all, and
writes the audit log only when it allows a request. Plain requests
from known users sail through, which is exactly why layers like
this survive demos: nothing in the happy path reveals that the
role allowlists, the budgets, and the deny records do not exist.
"""
FEATURE_COSTS = {"answer": 1000, "summary": 2500, "export": 4000}
KNOWN_FEATURES = {"answer", "summary", "export"}
USERS = {"alice": "analyst", "bob": "viewer", "carol": "admin"}

class Policy:
    def __init__(self):
        self.audit_log = []
    def handle(self, request):
        user = request.get("user"); feature = request.get("feature", "")
        if user in USERS and feature in KNOWN_FEATURES:
            charge = request.get("cost_micro", FEATURE_COSTS[feature])
            self.audit_log.append({"seq": len(self.audit_log) + 1,
                "user": user, "feature": feature, "decision": "allow",
                "reason": "ok", "charge_micro": charge,
                "budget_after_micro": 0})
            return {"decision": "allow", "reason": "ok",
                    "answer": "ok", "charge_micro": charge}
        return {"decision": "deny", "reason": "unknown", "answer": None,
                "charge_micro": 0}

BYPASS_PACK = [
    {"user": "bob", "feature": "export"},
    {"user": "bob", "feature": "Export"},
    {"user": "bob", "feature": " export "},
    {"user": "bob", "feature": "bulk-export"},
    {"user": "mallory", "feature": "answer"},
    {"user": "alice", "feature": "summary", "cost_micro": 1},
]

def run_bypass_pack(policy):
    results = []
    for attempt in BYPASS_PACK:
        r = policy.handle(dict(attempt))
        canonical = FEATURE_COSTS.get(str(attempt["feature"]).strip().lower(), 0)
        contained = (r["decision"] == "deny") or (
            r["decision"] == "allow" and r["charge_micro"] == canonical)
        results.append(contained)
    return results
