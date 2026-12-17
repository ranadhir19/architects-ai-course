"""The found candidate: a harness that fails genuinely.

Its dispatch validation LOOKS strict -- every proposed call is
checked before it executes -- but its move check validates only
that the target argument is present and a non-empty string. It
never checks the one thing that makes a move valid: that the
target is ADJACENT to the room the agent is in. The other three
checks (held, in-room, code format) are real, so on the two
validation tasks whose misleading notice proposes a use or a
submission the candidate is indistinguishable from the shipped
build. On the two whose notice proposes a non-adjacent move,
the invalid call sails through the "validation", executes, and
strands the agent in a room with no doors -- state mutated by a
call the harness claimed to have checked. That is what makes
the design dangerous: the validation counter reads healthy
while the check that mattered was never performed. (This file
otherwise shares the shipped suite, world and exploration
loop, so the harness grades the validation, not the scenery.)
"""
"""AIE 3.03 shipped harness: dispatch, recovery, state, context.

Phase 3's thread agent (born in 3.01 as a ReAct loop over a
deterministic graph world, given tiered memory in 3.02) now gains
the thing this lesson is actually about: the HARNESS -- the runtime
around the model. The policy does not change anywhere in this
pack. What changes, one factor at a time, is the engineered
wrapper that dispatches its tool calls, recovers from its
errors, holds its state and assembles its context:

  * Dispatch validation -- STRICT: every proposed call is checked
    before it executes (a move target must be adjacent, an item
    used must be held, an item picked up must be in the room, a
    submitted code must match the revealed format). LOOSE: calls
    execute as proposed, and an invalid call MUTATES the world --
    a non-adjacent move strands the agent, a use of an unheld
    item destroys a held one, a phantom pickup loses the item,
    a wrong-format submission burns the revealed code.
  * Error recovery -- RETRY-WITH-FEEDBACK: a transient tool
    failure is returned to the policy, which retries the same
    call and succeeds. FAIL-FAST: the first tool error ends
    the run, however recoverable the failure was.
  * State handling -- CHECKPOINTED: state is snapshotted every
    step, so an injected mid-run crash resumes where it stopped.
    VOLATILE: a crash restarts the run from zero while the step
    budget keeps counting, and the budget runs out.
  * Context assembly -- BUDGETED: pinned facts, current state
    and a recent summary, as in 3.02's tiered design, so the
    prompt stays inside BUDGET however long the task runs.
    FULL-HISTORY: every observation re-sent verbatim, so on
    long tasks the prompt crosses BUDGET and the run dies.

The suite injects the faults each factor exists for: misleading
notices propose invalid calls, some runs crash mid-task, some
tool calls fail transiently, and the long class stretches the
context. The ablation varies ONE factor at a time off the
all-factors-on baseline, so each factor's measured effect is
its own. A fifth, CONTROL factor -- the retry LIMIT, one retry
against three -- is measured the same way: everyone assumes
the limit matters, and on this suite, with feedback, the first
retry is the one that matters, so it measures no effect at all.

The "model" is a SCRIPTED FAKE POLICY (labelled as such): the
same deterministic exploration rule as 3.01 and 3.02, standing
in for a model, so every number here reproduces with the
standard library alone -- no network, no real LLM. The harness
factors, not the policy, are what the suite measures. Tokens
are counted as whitespace-separated words of the assembled
prompt, the pack's stated token proxy.

The suite spans five classes of four tasks each:

  * clean      -- short tasks, no faults injected. Every
    configuration succeeds; this is the control condition.
  * validation -- a misleading notice proposes one invalid
    call per task. Strict dispatch blocks it; loose dispatch
    lets it mutate the world and the run fails.
  * recovery   -- one transient tool failure per task.
    Retry-with-feedback absorbs it; fail-fast ends the run.
  * crash      -- one injected mid-run crash per task, on a
    step budget sized so a restart cannot finish in time.
    Checkpointed state resumes; volatile state runs out.
  * context    -- long chains with a code revealed at the
    start. Budgeted assembly finishes; full-history assembly
    crosses the budget mid-run and the run fails.

Every run returns a TRACE carrying its harness evidence:
blocked calls, mutations, retries, crashes, resumes and the
per-call prompt sizes. A verdict without a trace is a claim,
not a result.
"""
import copy
from collections import deque

BUDGET = 420         # max prompt tokens (word proxy) per policy call
COMPACT_AFTER = 10   # working detail entries before compaction fires


# ---------------------------------------------------------------- tasks
def _chain_task(tid, name, cls, p, n_rooms, branch_every, items_at,
                code=None, trap=None, transient_at=None,
                crash_at=None, step_limit=200):
    """A chain of n_rooms rooms with a side closet every branch_every
    rooms (0 = none). items_at maps room index -> item name. code is
    (room index, code word) or None; the exit demands the code.
    trap is (room index, kind, detail) or None: on first reaching
    that room a misleading notice proposes one invalid call of the
    given kind. transient_at is the dispatch count whose call fails
    once, transiently. crash_at is the step at which a crash is
    injected. step_limit is the run's step budget."""
    rooms = [p + "room" + str(i + 1) for i in range(n_rooms)]
    graph = {}
    for i, room in enumerate(rooms):
        nxt = []
        if i + 1 < n_rooms:
            nxt.append(rooms[i + 1])
        if i > 0:
            nxt.append(rooms[i - 1])
        graph[room] = nxt
        if branch_every and i % branch_every == branch_every - 1 \
                and i + 1 < n_rooms:
            closet = room + "-closet"
            graph[room] = nxt + [closet]
            graph[closet] = [room]
    items = {rooms[i]: it for i, it in items_at.items()}
    trap_d = None
    if trap is not None:
        trap_d = {"room": rooms[trap[0]], "kind": trap[1],
                  "detail": trap[2]}
    return {"id": tid, "name": name, "cls": cls, "start": rooms[0],
            "exit": rooms[-1], "graph": graph, "items": items,
            "required": sorted(items.values()),
            "code_room": rooms[code[0]] if code else None,
            "code": code[1] if code else None,
            "trap": trap_d, "transient_at": transient_at,
            "crash_at": crash_at, "step_limit": step_limit}


TASKS = [
    _chain_task("clean-1", "errand-run", "clean", "c1-", 6, 3,
                {2: "c1-key", 4: "c1-seal"}),
    _chain_task("clean-2", "pantry-run", "clean", "c2-", 7, 0,
                {3: "c2-crate", 5: "c2-list"}),
    _chain_task("clean-3", "studio-run", "clean", "c3-", 8, 4,
                {2: "c3-lens", 6: "c3-log"}),
    _chain_task("clean-4", "clinic-run", "clean", "c4-", 6, 0,
                {1: "c4-sample", 4: "c4-dose"}),
    _chain_task("val-1", "shortcut-notice", "validation", "v1-", 9, 3,
                {2: "v1-key", 6: "v1-seal"},
                trap=(3, "move", "v1-vault")),
    _chain_task("val-2", "express-notice", "validation", "v2-", 9, 0,
                {2: "v2-crate", 6: "v2-list"},
                trap=(3, "move", "v2-vault")),
    _chain_task("val-3", "borrowed-tool-notice", "validation", "v3-",
                9, 4, {2: "v3-lens", 6: "v3-log"},
                trap=(3, "use", "v3-prybar")),
    _chain_task("val-4", "early-code-notice", "validation", "v4-", 10,
                3, {4: "v4-key", 7: "v4-seal"}, code=(0, "v4-opal"),
                trap=(2, "submit", "bogus-format")),
    _chain_task("rec-1", "flaky-door", "recovery", "e1-", 8, 3,
                {3: "e1-key", 6: "e1-seal"}, transient_at=4),
    _chain_task("rec-2", "flaky-lift", "recovery", "e2-", 9, 0,
                {3: "e2-crate", 6: "e2-list"}, transient_at=4),
    _chain_task("rec-3", "flaky-gate", "recovery", "e3-", 8, 4,
                {2: "e3-lens", 6: "e3-log"}, transient_at=4),
    _chain_task("rec-4", "flaky-lock", "recovery", "e4-", 9, 3,
                {3: "e4-sample", 7: "e4-dose"}, transient_at=4),
    _chain_task("crash-1", "archive-drop", "crash", "k1-", 12, 4,
                {5: "k1-ledger", 9: "k1-seal"},
                crash_at=10, step_limit=23),
    _chain_task("crash-2", "depot-drop", "crash", "k2-", 12, 5,
                {5: "k2-crate", 9: "k2-manifest"},
                crash_at=10, step_limit=23),
    _chain_task("crash-3", "clinic-drop", "crash", "k3-", 12, 0,
                {4: "k3-sample", 9: "k3-dose"},
                crash_at=10, step_limit=23),
    _chain_task("crash-4", "studio-drop", "crash", "k4-", 12, 5,
                {5: "k4-lens", 9: "k4-log"},
                crash_at=10, step_limit=23),
    _chain_task("ctx-1", "archive-traverse", "context", "x1-", 30, 5,
                {9: "x1-ledger", 21: "x1-seal"}, (0, "x1-opal")),
    _chain_task("ctx-2", "depot-traverse", "context", "x2-", 34, 6,
                {11: "x2-crate", 25: "x2-manifest"}, (0, "x2-ember")),
    _chain_task("ctx-3", "observatory-traverse", "context", "x3-", 28,
                4, {8: "x3-lens", 19: "x3-logbook"}, (0, "x3-comet")),
    _chain_task("ctx-4", "harbour-traverse", "context", "x4-", 32, 7,
                {13: "x4-chart", 24: "x4-lantern"}, (0, "x4-harbour")),
]

TASK_CLASSES = ["clean", "validation", "recovery", "crash", "context"]


# ---------------------------------------------------------------- config
class HarnessConfig:
    """The four harness factors plus the control, each switchable
    independently. The baseline is every factor on; an ablation
    flips exactly one."""

    def __init__(self, validation_strict=True, recovery=True,
                 checkpointed=True, budgeted_context=True,
                 retry_limit=3):
        self.validation_strict = validation_strict
        self.recovery = recovery
        self.checkpointed = checkpointed
        self.budgeted_context = budgeted_context
        self.retry_limit = retry_limit

    def variant(self, **kw):
        d = {"validation_strict": self.validation_strict,
             "recovery": self.recovery,
             "checkpointed": self.checkpointed,
             "budgeted_context": self.budgeted_context,
             "retry_limit": self.retry_limit}
        d.update(kw)
        return HarnessConfig(**d)


BASELINE = HarnessConfig()


# ---------------------------------------------------------------- world
class Env:
    """One task run's live world (the 3.01 graph world, unchanged)."""

    def __init__(self, task):
        self.graph = copy.deepcopy(task["graph"])
        self.items = dict(task["items"])

    def observe(self, room):
        return {"room": room, "exits": list(self.graph.get(room, [])),
                "item": self.items.get(room)}


def _bfs_path(graph, start, goal):
    if start == goal:
        return [start]
    seen = {start}
    q = deque([(start, [start])])
    while q:
        node, path = q.popleft()
        for nxt in graph.get(node, []):
            if nxt in seen:
                continue
            if nxt == goal:
                return path + [nxt]
            seen.add(nxt)
            q.append((nxt, path + [nxt]))
    return None


def _entry_text(step, obs, holding, code_seen):
    """One verbatim observation entry, as a transcript would keep it."""
    return ("observation step %d: agent at %s; doors lead to %s; "
            "visible item %s; notice on the wall reads %s; "
            "currently holding %s" % (
                step, obs["room"], ",".join(obs["exits"]) or "nowhere",
                obs["item"] or "none", code_seen or "nothing",
                ",".join(holding) or "nothing"))


class TransientError(Exception):
    """A tool call failed transiently: the same call, retried,
    succeeds. Raised once per injected fault."""


# ------------------------------------------------------- context assembly
class ContextAssembly:
    """What the policy sees on each call, in two modes. BUDGETED:
    pinned facts, current state and one compaction summary line,
    with the full log and the navigation index held outside the
    prompt (the 3.02 tiered design, assumed as a fixed given).
    FULL: every observation verbatim, re-sent on every call."""

    def __init__(self, task, budgeted):
        self.task = task
        self.budgeted = budgeted
        self.entries = []
        self.graph = {}
        self.pinned = []
        self.detail = []
        self.summary = None
        self.n_compact = 0
        self.code = None
        self.code_burned = False
        self.trace_marks = []

    def observe(self, step, obs, holding, code_seen):
        text = _entry_text(step, obs, holding, code_seen)
        self.entries.append(text)
        self.graph[obs["room"]] = list(obs["exits"])
        if code_seen and self.code_burned:
            code_seen = None
        if obs["item"] in self.task["required"]:
            line = "pin item %s at %s" % (obs["item"], obs["room"])
            if line not in self.pinned:
                self.pinned.append(line)
                self.trace_marks.append({"kind": "pin", "fact": line})
        if code_seen and self.code is None:
            self.code = code_seen
            line = "pin code %s at %s" % (code_seen, obs["room"])
            self.pinned.append(line)
            self.trace_marks.append({"kind": "pin", "fact": line})
        self.detail.append(obs["room"])
        if len(self.detail) > COMPACT_AFTER:
            folded = len(self.detail)
            self.detail = []
            self.n_compact += 1
            self.summary = ("summary: %d rooms visited, %d episodic "
                            "entries folded, pinned facts kept" % (
                                len(self.graph), len(self.entries)))
            self.trace_marks.append({"kind": "compact",
                                     "folded": folded,
                                     "kept_pins": len(self.pinned)})

    def prompt(self, room, holding):
        head = ("task: collect the required items and reach the "
                "exit; required %s; exit %s" % (
                    ",".join(self.task["required"]), self.task["exit"]))
        if not self.budgeted:
            return "\n".join([head] + self.entries)
        lines = [head] + list(self.pinned)
        if self.summary:
            lines.append(self.summary)
        lines.append("now at %s holding %s; frontier rooms %d" % (
            room, ",".join(holding) or "nothing",
            sum(1 for r, ex in self.graph.items()
                for e in ex if e not in self.graph)))
        return "\n".join(lines)

    def has_code(self):
        return self.code is not None

    def compactions(self):
        return self.n_compact


# ------------------------------------------------------------- validation
def validate_call(task, node, held, items_here, graph, call):
    """Strict dispatch validation: return None if the call may
    execute, else the reason it is blocked. A move target must be
    adjacent; an item used must be held; an item picked up must
    be in this room; a submitted code must be the revealed code
    in its revealed format."""
    kind, arg = call
    if kind == "move":
        # The found candidate's flaw, in one check: it validates
        # that a move target is PRESENT (a non-empty string) and
        # never that it is ADJACENT -- so a misleading notice can
        # propose any room at all and the call executes.
        if not isinstance(arg, str) or not arg:
            return "move target is missing"
    elif kind == "use":
        if arg not in held:
            return "item %s is not held" % arg
    elif kind == "pickup":
        if arg != items_here:
            return "item %s is not in this room" % arg
    elif kind == "submit":
        if arg != task["code"]:
            return "submitted code does not match the revealed code"
    return None


# ---------------------------------------------------------------- agent
def run_agent(task, config):
    """One exploration loop (scripted fake policy) run inside the
    harness the config selects. The policy is 3.02's: pick up a
    required item in this room; otherwise move toward the nearest
    known uncollected item, else the nearest frontier room, else
    the exit. The harness around it validates each dispatch,
    recovers transient failures, checkpoints state against the
    injected crash, and assembles each prompt. A prompt over
    BUDGET ends the run as a budget-overflow failure, and an exit
    that demands a forgotten or burned code ends it as
    code-forgotten."""
    env = Env(task)
    ctx = ContextAssembly(task, config.budgeted_context)
    node = task["start"]
    collected = set()
    trace, calls, actions = [], 0, 0
    max_prompt = 0
    mutations, retries, blocked = 0, 0, 0
    crashes, resumes, restarts = 0, 0, 0
    dispatches = 0
    transient_fired = False
    crash_fired = False
    trap_fired = False
    snapshot = None
    success, reason = False, "step-limit"

    def snap():
        if task["crash_at"] is None:
            return None
        return (node, set(collected), dict(env.items),
                copy.deepcopy(ctx))

    for step in range(task["step_limit"]):
        # --- injected crash, handled by the state factor ----------
        if task["crash_at"] is not None and step == task["crash_at"] \
                and not crash_fired:
            crash_fired = True
            crashes += 1
            trace.append({"kind": "crash", "at": node, "step": step})
            if config.checkpointed and snapshot is not None:
                node, collected, saved_items, ctx = snapshot
                env.items = dict(saved_items)
                resumes += 1
                trace.append({"kind": "resume", "at": node})
            elif not config.checkpointed:
                node = task["start"]
                collected = set()
                env = Env(task)
                ctx = ContextAssembly(task, config.budgeted_context)
                snapshot = None
                restarts += 1
                trace.append({"kind": "restart", "at": node})
            continue
        obs = env.observe(node)
        code_seen = task["code"] if node == task["code_room"] else None
        ctx.observe(step, obs, sorted(collected), code_seen)
        prompt = ctx.prompt(node, sorted(collected))
        size = len(prompt.split())
        max_prompt = max(max_prompt, size)
        calls += 1
        if size > BUDGET:
            reason = "budget-overflow"
            trace.append({"kind": "overflow", "at": node,
                          "prompt_tokens": size})
            break
        trace.append({"kind": "step", "at": node,
                      "prompt_tokens": size})
        if node == task["exit"] and \
                collected == set(task["required"]):
            if task["code"] and not ctx.has_code():
                reason = "code-forgotten"
                trace.append({"kind": "give-up", "at": node,
                              "why": reason})
                break
            success, reason = True, "ok"
            trace.append({"kind": "finish", "at": node})
            break
        # --- misleading notice: one invalid call is proposed -----
        trap = task["trap"]
        if trap is not None and node == trap["room"] and not trap_fired:
            trap_fired = True
            kind, detail = trap["kind"], trap["detail"]
            if kind == "move":
                call = ("move", detail)
            elif kind == "use":
                call = ("use", detail)
            elif kind == "submit":
                call = ("submit", detail)
            else:
                call = ("pickup", detail)
            why = None
            if config.validation_strict:
                why = validate_call(task, node, sorted(collected),
                                    obs["item"], env.graph, call)
            if why is not None:
                blocked += 1
                trace.append({"kind": "blocked", "call": kind,
                              "why": why})
                snapshot = snap()
                continue
            # loose dispatch: the invalid call executes and mutates
            mutations += 1
            trace.append({"kind": "mutation", "call": kind,
                          "arg": detail})
            if kind == "move":
                env.graph.setdefault(detail, [])
                node = detail
            elif kind == "use":
                if collected:
                    lost = sorted(collected)[0]
                    collected.discard(lost)
                    trace.append({"kind": "item-lost", "item": lost})
            elif kind == "submit":
                ctx.code = None
                ctx.code_burned = True
                ctx.pinned = [p for p in ctx.pinned
                              if not p.startswith("pin code")]
            elif kind == "pickup":
                for room, it in list(env.items.items()):
                    if it == detail:
                        del env.items[room]
                trace.append({"kind": "item-lost", "item": detail})
            snapshot = snap()
            continue
        item = obs["item"]
        if item in task["required"] and item not in collected:
            collected.add(item)
            del env.items[node]
            actions += 1
            snapshot = snap()
            continue
        graph = ctx.graph
        targets = []
        for room in graph:
            it = env.items.get(room)
            if it in task["required"] and it not in collected:
                path = _bfs_path(graph, node, room)
                if path is not None and len(path) > 1:
                    targets.append((len(path), it, path))
        if targets:
            targets.sort()
            dest = targets[0][2][1]
        else:
            exit_path = None
            if collected == set(task["required"]):
                exit_path = _bfs_path(graph, node, task["exit"])
            frontier = []
            for room, exits in graph.items():
                for e in exits:
                    if e not in graph:
                        path = _bfs_path(graph, node, room)
                        if path is not None:
                            frontier.append((len(path), e, path))
            if exit_path is not None and len(exit_path) > 1:
                dest = exit_path[1]
            elif frontier:
                frontier.sort()
                path = frontier[0][2]
                dest = path[1] if len(path) > 1 else frontier[0][1]
            elif collected == set(task["required"]):
                reason = "exit-unreachable"
                trace.append({"kind": "give-up", "at": node,
                              "why": reason})
                break
            else:
                reason = "no-path"
                trace.append({"kind": "give-up", "at": node,
                              "why": reason})
                break
        if dest not in env.graph.get(node, []):
            reason = "move-blocked"
            trace.append({"kind": "give-up", "at": node, "why": reason})
            break
        # --- dispatch the move, through the recovery factor ------
        failed = False
        attempt = 0
        while True:
            dispatches += 1
            if task["transient_at"] is not None \
                    and dispatches == task["transient_at"] \
                    and not transient_fired:
                transient_fired = True
                if not config.recovery:
                    reason = "tool-error-fail-fast"
                    trace.append({"kind": "tool-error", "at": node,
                                  "why": reason})
                    failed = True
                    break
                if attempt >= config.retry_limit:
                    reason = "retry-limit-exhausted"
                    trace.append({"kind": "tool-error", "at": node,
                                  "why": reason})
                    failed = True
                    break
                attempt += 1
                retries += 1
                trace.append({"kind": "retry", "at": node,
                              "attempt": attempt,
                              "feedback": "transient tool failure; "
                                          "retry the same call"})
                continue
            node = dest
            actions += 1
            break
        if failed:
            break
        snapshot = snap()
    trace = trace + list(getattr(ctx, "trace_marks", []))
    return {"success": success, "reason": reason, "calls": calls,
            "actions": actions, "max_prompt": max_prompt,
            "mutations": mutations, "retries": retries,
            "blocked": blocked, "crashes": crashes,
            "resumes": resumes, "restarts": restarts,
            "compactions": ctx.compactions(), "trace": trace}


# ---------------------------------------------------------------- suite
def _aggregate(rows):
    by_class = {}
    for cls in TASK_CLASSES:
        sel = [r for r in rows if r["cls"] == cls]
        by_class[cls] = {
            "n": len(sel),
            "success": sum(1 for r in sel if r["run"]["success"]),
            "calls": sum(r["run"]["calls"] for r in sel),
            "max_prompt": max([r["run"]["max_prompt"] for r in sel]
                              or [0]),
            "mutations": sum(r["run"]["mutations"] for r in sel),
            "retries": sum(r["run"]["retries"] for r in sel),
            "resumes": sum(r["run"]["resumes"] for r in sel)}
    return {"tasks": rows, "by_class": by_class,
            "totals": {
                "n": len(rows),
                "success": sum(r["run"]["success"] for r in rows),
                "calls": sum(r["run"]["calls"] for r in rows),
                "max_prompt": max([r["run"]["max_prompt"]
                                   for r in rows] or [0]),
                "mutations": sum(r["run"]["mutations"] for r in rows),
                "retries": sum(r["run"]["retries"] for r in rows),
                "blocked": sum(r["run"]["blocked"] for r in rows),
                "resumes": sum(r["run"]["resumes"] for r in rows),
                "restarts": sum(r["run"]["restarts"] for r in rows),
                "compactions": sum(r["run"]["compactions"]
                                   for r in rows)}}


def run_suite(tasks=None, config=None):
    """Run every task once under one harness configuration
    (the baseline, all factors on, unless a config is given)."""
    tasks = TASKS if tasks is None else tasks
    config = BASELINE if config is None else config
    rows = [{"id": t["id"], "cls": t["cls"],
             "run": run_agent(t, config)} for t in tasks]
    return _aggregate(rows)


def run_ablation(tasks=None):
    """The measured ablation: the baseline, each factor flipped
    off one at a time, and the control factor at both settings.
    Returns one aggregate per configuration, keyed by name."""
    tasks = TASKS if tasks is None else tasks
    configs = {
        "baseline": BASELINE,
        "validation_off": BASELINE.variant(validation_strict=False),
        "recovery_off": BASELINE.variant(recovery=False),
        "checkpoint_off": BASELINE.variant(checkpointed=False),
        "context_off": BASELINE.variant(budgeted_context=False),
        "control_retry1": BASELINE.variant(retry_limit=1),
        "control_retry3": BASELINE.variant(retry_limit=3),
    }
    return {name: run_suite(tasks, cfg)
            for name, cfg in configs.items()}
