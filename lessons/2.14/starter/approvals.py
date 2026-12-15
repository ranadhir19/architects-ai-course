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
    """TODO: implement create / tick / approve / reject / execute
    so the state machine in the module docstring holds, and the
    chaos pack in exercise/approval_harness.py is contained."""
    pass
