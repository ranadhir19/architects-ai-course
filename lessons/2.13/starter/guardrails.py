"""Starter: users, roles, prices and budgets are given; the policy is yours.
TODO: enforce the per-role allowlist on the normalised feature, charge
the canonical price against the per-user budget, deny by default, and
write EVERY decision (allow and deny) to the audit log."""
FEATURE_COSTS = {"answer": 1000, "summary": 2500, "export": 4000}
ROLE_ALLOWLIST = {
    "analyst": {"answer", "summary"},
    "viewer": {"answer"},
    "admin": {"answer", "summary", "export"},
}
USERS = {
    "alice": {"role": "analyst", "budget_micro": 10000},
    "bob": {"role": "viewer", "budget_micro": 3000},
    "carol": {"role": "admin", "budget_micro": 20000},
}
class Policy:
    def __init__(self):
        self.audit_log = []
    def handle(self, request):
        raise NotImplementedError
def run_bypass_pack(policy):
    raise NotImplementedError
