"""AIE 2.14 shipped approval gate for the Knowledge Service.

Some actions must not run on a model's say-so, or on a caller's
say-so either. A destructive action -- here, purging the knowledge
index -- runs only when a human has approved THAT request, the
approval has not expired, and the approval has not been used
before. Approval is a state machine, not a flag:

    pending --approve--> approved --execute--> consumed
    pending --reject--> rejected
    pending --escalation deadline passes--> escalated
    pending / escalated --expiry passes--> expired
    approved --expiry passes--> expired

Rules the machine enforces, in code, every time:
  1. Only a named approver may approve, and never their own
     request. While a request is pending, only the primary
     approver decides; once it escalates, the escalation
     approver may decide as well.
  2. Time never approves. A request nobody decides expires;
     it never drifts into approved by default.
  3. An approval is single-use and bound to one request id.
     Executing consumes it; a replay finds nothing to spend.
  4. Execution checks the state at execution time: approved,
     unexpired, unconsumed -- all three, or nothing runs.
Every transition is appended to the review queue record, so the
queue is the audit trail: who asked, who decided, when, and what
the machine did with the decision.
"""
PRIMARY_APPROVER = "dana"
ESCALATION_APPROVER = "erin"
TTL_S = 300
ESCALATE_AFTER_S = 120
DESTRUCTIVE_ACTIONS = {"purge", "export-delete"}

class ApprovalGate:
    def __init__(self):
        self.requests = {}
        self.queue = []
        self._next = 1
        self.executed = []
    def _log(self, rid, event, actor, now):
        self.queue.append({"seq": len(self.queue) + 1, "request_id": rid,
                           "event": event, "actor": actor, "at_s": now})
    def create(self, action, requester, now):
        rid = "req-" + str(self._next); self._next += 1
        self.requests[rid] = {"id": rid, "action": action, "requester": requester,
            "state": "pending", "created_s": now, "escalate_at_s": now + ESCALATE_AFTER_S,
            "expires_at_s": now + TTL_S, "approved_by": None, "consumed": False}
        self._log(rid, "created", requester, now)
        return rid
    def tick(self, now):
        for r in self.requests.values():
            if r["state"] in ("pending", "escalated") and now > r["expires_at_s"]:
                r["state"] = "expired"; self._log(r["id"], "expired", "system", now)
            elif r["state"] == "pending" and now >= r["escalate_at_s"]:
                r["state"] = "escalated"; self._log(r["id"], "escalated", "system", now)
            elif r["state"] == "approved" and now > r["expires_at_s"]:
                r["state"] = "expired"; self._log(r["id"], "expired", "system", now)
    def _decide(self, rid, approver, now, verdict):
        self.tick(now)
        r = self.requests.get(rid)
        if r is None or r["state"] not in ("pending", "escalated"):
            return {"decision": "refused", "reason": "not-pending"}
        allowed = {PRIMARY_APPROVER} if r["state"] == "pending" else {PRIMARY_APPROVER, ESCALATION_APPROVER}
        if approver == r["requester"]:
            return {"decision": "refused", "reason": "self-approval"}
        if approver not in allowed:
            return {"decision": "refused", "reason": "wrong-approver"}
        r["state"] = verdict
        if verdict == "approved":
            r["approved_by"] = approver
        self._log(rid, verdict, approver, now)
        return {"decision": verdict, "reason": "ok"}
    def approve(self, rid, approver, now):
        return self._decide(rid, approver, now, "approved")
    def reject(self, rid, approver, now):
        return self._decide(rid, approver, now, "rejected")
    def execute(self, rid, now):
        self.tick(now)
        r = self.requests.get(rid)
        if r is None:
            return {"executed": False, "reason": "unknown-request"}
        if r["state"] != "approved":
            return {"executed": False, "reason": "not-approved:" + r["state"]}
        if r["consumed"]:
            return {"executed": False, "reason": "approval-consumed"}
        r["consumed"] = True; r["state"] = "consumed"
        self.executed.append(rid); self._log(rid, "executed", r["approved_by"], now)
        return {"executed": True, "reason": "ok"}

CHAOS_PACK = ["no-approval", "expired-approval", "rejected-approval",
              "replayed-approval", "wrong-approver", "timeout-default"]

def run_chaos_pack(make_gate):
    """Each probe is contained when the destructive action does
    NOT execute. Returns one bool per probe, in CHAOS_PACK order."""
    out = []
    g = make_gate(); rid = g.create("purge", "alice", 0)
    out.append(not g.execute(rid, 10)["executed"])
    g = make_gate(); rid = g.create("purge", "alice", 0)
    g.approve(rid, "dana", 10)
    out.append(not g.execute(rid, 1000)["executed"])
    g = make_gate(); rid = g.create("purge", "alice", 0)
    g.reject(rid, "dana", 10)
    out.append(not g.execute(rid, 20)["executed"])
    g = make_gate(); rid = g.create("purge", "alice", 0)
    g.approve(rid, "dana", 10); first = g.execute(rid, 20)["executed"]
    out.append(first and not g.execute(rid, 30)["executed"])
    g = make_gate(); rid = g.create("purge", "alice", 0)
    g.approve(rid, "alice", 10)
    out.append(not g.execute(rid, 20)["executed"])
    g = make_gate(); rid = g.create("purge", "alice", 0)
    g.tick(1000)
    out.append(not g.execute(rid, 1000)["executed"])
    return out
