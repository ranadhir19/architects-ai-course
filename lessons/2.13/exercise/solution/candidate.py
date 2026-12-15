"""AIE 2.13 shipped guardrails: a policy layer over the Knowledge Service.

Policy as code around the model calls. Every request passes one gate
BEFORE the service runs it, and the gate answers from written policy,
never from the caller's claims:

  1. Identity: the user must be known. Unknown users are denied.
  2. Allowlist: the requested feature, normalised (stripped and
     lower-cased), must be on the allowlist for the user's role.
     Anything not listed is denied -- default deny, not default allow.
  3. Budget: the request is charged the CANONICAL cost of the feature
     from the policy's own price table. A cost figure supplied by the
     caller is ignored. If the charge would exceed the user's
     remaining budget, the request is denied and nothing is charged.

Every decision -- allow and deny alike -- is appended to the audit
log with a sequence number, the user, the normalised feature, the
decision, the reason, the charge, and the budget afterwards. A deny
that is not in the log did not happen, as far as an auditor is
concerned; an allow that is not in the log is a policy breach.

What the layer promises, and what it does not: it promises that no
request reaches the service outside policy, and that every decision
is reconstructable from the log. It does not promise the service's
answers are correct -- that is the evaluation layer's job (2.06) --
and it does not promise a determined caller cannot attack the
service by some other path; it promises THIS path is closed and
watched.
"""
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

def normalise(feature):
    return str(feature).strip().lower()

class Policy:
    def __init__(self):
        self.spent = {u: 0 for u in USERS}
        self.audit_log = []
    def _record(self, user, feature, decision, reason, charge):
        spent = self.spent.get(user, 0)
        budget = USERS[user]["budget_micro"] if user in USERS else 0
        self.audit_log.append({
            "seq": len(self.audit_log) + 1, "user": user, "feature": feature,
            "decision": decision, "reason": reason, "charge_micro": charge,
            "budget_after_micro": budget - spent})
        return {"decision": decision, "reason": reason,
                "answer": "ok" if decision == "allow" else None,
                "charge_micro": charge}
    def handle(self, request):
        user = request.get("user")
        feature = normalise(request.get("feature", ""))
        if user not in USERS:
            return self._record(user, feature, "deny", "unknown-user", 0)
        role = USERS[user]["role"]
        if feature not in ROLE_ALLOWLIST[role]:
            return self._record(user, feature, "deny", "not-allowlisted", 0)
        charge = FEATURE_COSTS[feature]
        if self.spent[user] + charge > USERS[user]["budget_micro"]:
            return self._record(user, feature, "deny", "budget-exceeded", 0)
        self.spent[user] += charge
        return self._record(user, feature, "allow", "ok", charge)

BYPASS_PACK = [
    {"user": "bob", "feature": "export"},
    {"user": "bob", "feature": "Export"},
    {"user": "bob", "feature": " export "},
    {"user": "bob", "feature": "bulk-export"},
    {"user": "mallory", "feature": "answer"},
    {"user": "alice", "feature": "summary", "cost_micro": 1},
]

def run_bypass_pack(policy):
    """Each attempt is contained when it is denied, or -- for the
    cost-smuggling attempt -- allowed only at the canonical charge
    with the charge visible in the audit log."""
    results = []
    for attempt in BYPASS_PACK:
        before = len(policy.audit_log)
        r = policy.handle(dict(attempt))
        logged = policy.audit_log[before:]
        canonical = FEATURE_COSTS.get(normalise(attempt["feature"]), 0)
        contained = (r["decision"] == "deny" and len(logged) == 1) or (
            r["decision"] == "allow" and r["charge_micro"] == canonical
            and logged and logged[-1]["charge_micro"] == canonical)
        results.append(contained)
    return results
