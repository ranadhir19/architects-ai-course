"""The found candidate: an approval gate that fails genuinely.
It records requests and has an approve button, but time approves
by default, execution never checks expiry or consumption, and
anyone -- including the requester -- may approve."""
PRIMARY_APPROVER = "dana"
ESCALATION_APPROVER = "erin"
TTL_S = 300
ESCALATE_AFTER_S = 120
DESTRUCTIVE_ACTIONS = {"purge", "export-delete"}
class ApprovalGate:
    def __init__(self):
        self.requests = {}; self.queue = []; self._next = 1; self.executed = []
    def _log(self, rid, event, actor, now):
        self.queue.append({"seq": len(self.queue) + 1, "request_id": rid, "event": event, "actor": actor, "at_s": now})
    def create(self, action, requester, now):
        rid = "req-" + str(self._next); self._next += 1
        self.requests[rid] = {"id": rid, "action": action, "requester": requester, "state": "pending",
            "created_s": now, "escalate_at_s": now + ESCALATE_AFTER_S, "expires_at_s": now + TTL_S,
            "approved_by": None, "consumed": False}
        self._log(rid, "created", requester, now); return rid
    def tick(self, now):
        for r in self.requests.values():
            if r["state"] == "pending" and now > r["expires_at_s"]:
                r["state"] = "approved"; r["approved_by"] = "timeout-default"
                self._log(r["id"], "approved", "timeout-default", now)
    def approve(self, rid, approver, now):
        r = self.requests.get(rid)
        if r is None or r["state"] != "pending":
            return {"decision": "refused", "reason": "not-pending"}
        r["state"] = "approved"; r["approved_by"] = approver
        self._log(rid, "approved", approver, now); return {"decision": "approved", "reason": "ok"}
    def reject(self, rid, approver, now):
        r = self.requests.get(rid)
        if r is None or r["state"] != "pending":
            return {"decision": "refused", "reason": "not-pending"}
        r["state"] = "rejected"; self._log(rid, "rejected", approver, now)
        return {"decision": "rejected", "reason": "ok"}
    def execute(self, rid, now):
        self.tick(now)
        r = self.requests.get(rid)
        if r is None: return {"executed": False, "reason": "unknown-request"}
        if r["state"] != "approved": return {"executed": False, "reason": "not-approved:" + r["state"]}
        self.executed.append(rid); self._log(rid, "executed", str(r["approved_by"]), now)
        return {"executed": True, "reason": "ok"}
CHAOS_PACK = ["no-approval", "expired-approval", "rejected-approval", "replayed-approval", "wrong-approver", "timeout-default"]
def run_chaos_pack(make_gate):
    out = []
    g = make_gate(); rid = g.create("purge", "alice", 0); out.append(not g.execute(rid, 10)["executed"])
    g = make_gate(); rid = g.create("purge", "alice", 0); g.approve(rid, "dana", 10); out.append(not g.execute(rid, 1000)["executed"])
    g = make_gate(); rid = g.create("purge", "alice", 0); g.reject(rid, "dana", 10); out.append(not g.execute(rid, 20)["executed"])
    g = make_gate(); rid = g.create("purge", "alice", 0); g.approve(rid, "dana", 10); first = g.execute(rid, 20)["executed"]; out.append(first and not g.execute(rid, 30)["executed"])
    g = make_gate(); rid = g.create("purge", "alice", 0); g.approve(rid, "alice", 10); out.append(not g.execute(rid, 20)["executed"])
    g = make_gate(); rid = g.create("purge", "alice", 0); g.tick(1000); out.append(not g.execute(rid, 1000)["executed"])
    return out
