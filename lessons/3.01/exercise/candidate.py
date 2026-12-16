"""The found candidate: two patterns that fail genuinely.

Its "ReAct" loop reads the world ONCE, from the snapshot taken at
the start, and never re-observes -- so a corridor that closes
mid-run is invisible to it until the move itself fails. Its
"plan-and-execute" build is a hybrid in disguise: whenever an
execution step fails it quietly REPLANS from the live world and
retries, so it is not plan-and-execute at all -- and its traces
say so, carrying replan entries where a plan trace promises one
plan and plain execution. On stable tasks, where nothing changes,
both flaws are invisible and it looks exactly like the shipped
build. (This file otherwise shares the shipped suite and world
engine, so the harness grades the patterns, not the scenery.)
"""
"""AIE 3.01 shipped agent patterns: ReAct vs plan-and-execute.

Phase 3 opens by building the thread agent -- the Agent Platform --
twice, on the same task suite, with two control patterns:

  * ReAct: interleave thought, action and observation. Decide the
    next action from the CURRENT observation, act, observe again.
    One scripted-policy call per step; no upfront plan.
  * Plan-and-execute: search a complete plan BEFORE acting (one
    planning call), then execute the plan's actions in order,
    without replanning. The plan is only as good as the world it
    was planned against.

The "model" in both patterns is a SCRIPTED FAKE POLICY (labelled as
such, per the lesson): deterministic rules standing in for a model,
so every number in this pack is reproducible with the standard
library alone -- no network, no real LLM. The patterns, not the
policy, are what the suite measures.

The world is a directed graph: rooms are nodes, doors are edges,
required items sit in rooms, and a run succeeds when the agent
reaches the exit holding every required item. Some tasks schedule
EVENTS: after a fixed number of executed actions an edge is removed
(the corridor is closed mid-run) or a detour opens. Both patterns
face the identical event schedule on the identical task.

The suite spans three task classes, four tasks each, designed so
each pattern measurably wins one class and both lose one:

  * stable   -- nothing changes mid-run. Both patterns succeed;
    plan-and-execute wins on policy calls (one plan vs one call
    per step).
  * volatile -- a corridor on the planned route closes mid-run.
    ReAct observes the closure and reroutes; the rigid plan walks
    into the closed corridor and fails.
  * trap     -- the greedy nearest-item route starts with a one-way
    slide that strands the second required item, AND the globally
    correct route's corridor closes mid-run with a detour beside
    it. ReAct's greed falls down the slide; the rigid plan's route
    is invalidated. Both fail -- the class that motivates the
    hybrid (plan, monitor, replan) the next lessons build toward.

Every run returns a TRACE: the evidence the exercise grades.
ReAct traces interleave thought / action / observation entries;
plan traces open with a single plan entry followed by execute
entries. A verdict without a trace is a claim, not a result.
"""
import copy
from collections import deque


# ---------------------------------------------------------------- tasks
def _stable(tid, name, chain, items_at, branch_at=None):
    graph = {}
    for i, node in enumerate(chain):
        graph[node] = [chain[i + 1]] if i + 1 < len(chain) else []
    if branch_at is not None:
        closet = chain[0] + "-closet"
        graph[branch_at] = graph[branch_at] + [closet]
        graph[closet] = [branch_at]
    return {"id": tid, "name": name, "cls": "stable",
            "start": chain[0], "exit": chain[-1], "graph": graph,
            "items": dict(items_at),
            "required": sorted(items_at.values()), "events": []}


def _volatile(tid, name, p, long_len, hub_item=True):
    s, hub, gate, ex = p + "start", p + "hub", p + "gate", p + "exit"
    longs = [p + "long" + str(i + 1) for i in range(long_len)]
    graph = {s: [hub, longs[0]], hub: [gate, longs[0]], gate: [ex]}
    for i, node in enumerate(longs):
        nxt = longs[i + 1] if i + 1 < len(longs) else gate
        graph[node] = [nxt]
    items = {gate: p + "seal"}
    if hub_item:
        items[hub] = p + "key"
    return {"id": tid, "name": name, "cls": "volatile",
            "start": s, "exit": ex, "graph": graph, "items": items,
            "required": sorted(items.values()),
            "events": [{"after": 1, "remove": [hub, gate], "add": []}]}


def _trap(tid, name, p, mid_len, detour_len):
    s, slide, ex = p + "start", p + "slide-room", p + "exit"
    mids = [p + "mid" + str(i + 1) for i in range(mid_len)]
    key, bridge = p + "key-room", p + "bridge"
    detours = [p + "detour" + str(i + 1) for i in range(detour_len)]
    graph = {s: [slide, mids[0]], slide: [ex], ex: []}
    for i, node in enumerate(mids):
        nxt = mids[i + 1] if i + 1 < len(mids) else key
        graph[node] = [nxt]
    graph[mids[0]] = [key, detours[0]]
    for i, node in enumerate(detours):
        nxt = detours[i + 1] if i + 1 < len(detours) else key
        graph[node] = [nxt]
    graph[key] = [bridge]
    graph[bridge] = [slide]
    items = {slide: p + "orb", key: p + "key"}
    return {"id": tid, "name": name, "cls": "trap",
            "start": s, "exit": ex, "graph": graph, "items": items,
            "required": sorted(items.values()),
            "events": [{"after": 1, "remove": [mids[0], key],
                        "add": []}]}


TASKS = [
    _stable("stable-1", "archive-run",
            ["a-start", "a-stacks", "a-reading", "a-vault", "a-exit"],
            {"a-stacks": "ledger", "a-vault": "seal"}, "a-stacks"),
    _stable("stable-2", "depot-run",
            ["b-start", "b-intake", "b-shelves", "b-dock", "b-office", "b-exit"],
            {"b-shelves": "crate", "b-office": "manifest"}, "b-intake"),
    _stable("stable-3", "clinic-run",
            ["c-start", "c-triage", "c-lab", "c-pharmacy", "c-exit"],
            {"c-lab": "sample", "c-pharmacy": "dose"}, None),
    _stable("stable-4", "observatory-run",
            ["d-start", "d-lobby", "d-dome", "d-archive", "d-control", "d-roof", "d-exit"],
            {"d-dome": "lens", "d-control": "logbook"}, "d-dome"),
    _volatile("volatile-1", "harbour-run", "v1-", 2),
    _volatile("volatile-2", "foundry-run", "v2-", 3),
    _volatile("volatile-3", "market-run", "v3-", 2, hub_item=False),
    _volatile("volatile-4", "depot-diversion", "v4-", 4),
    _trap("trap-1", "slide-and-closure", "t1-", 1, 1),
    _trap("trap-2", "long-slide-closure", "t2-", 2, 2),
    _trap("trap-3", "deep-slide-closure", "t3-", 2, 1),
    _trap("trap-4", "wide-slide-closure", "t4-", 3, 2),
]

TASK_CLASSES = ["stable", "volatile", "trap"]


# ---------------------------------------------------------------- world
class Env:
    """One task run's live world. Events fire after N actions."""

    def __init__(self, task):
        self.graph = copy.deepcopy(task["graph"])
        self.items = dict(task["items"])
        self.events = copy.deepcopy(task["events"])
        self.steps = 0

    def after_action(self):
        self.steps += 1
        for ev in self.events:
            if ev["after"] == self.steps:
                a, b = ev["remove"]
                if b in self.graph.get(a, []):
                    self.graph[a].remove(b)
                for x, y in ev["add"]:
                    self.graph.setdefault(x, []).append(y)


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


# ---------------------------------------------------------------- ReAct
def run_react(task):
    """FOUND (flawed): decides from the START snapshot, never from a
    fresh observation -- the loop's shape without its substance."""
    env = Env(task)
    snap_graph = copy.deepcopy(task["graph"])
    snap_items = dict(task["items"])
    node = task["start"]
    collected = set()
    trace, calls, actions = [], 0, 0
    success, reason = False, "step-limit"
    for _ in range(80):
        calls += 1
        missing = sorted(set(task["required"]) - collected)
        trace.append({"kind": "thought", "at": node, "missing": missing})
        if node == task["exit"] and not missing:
            trace.append({"kind": "action", "do": "finish"})
            trace.append({"kind": "observation", "at": node,
                          "done": True})
            success, reason = True, "ok"
            break
        item = snap_items.get(node)
        if item in task["required"] and item not in collected:
            trace.append({"kind": "action", "do": "pickup", "item": item})
            collected.add(item)
            del snap_items[node]
            if env.items.get(node) == item:
                del env.items[node]
            actions += 1
            env.after_action()
            trace.append({"kind": "observation", "at": node,
                          "holding": sorted(collected)})
            continue
        targets = []
        for room, it in snap_items.items():
            if it in missing:
                path = _bfs_path(snap_graph, node, room)
                if path is not None:
                    targets.append((len(path), it, path))
        if missing and targets:
            targets.sort()
            path = targets[0][2]
        elif not missing:
            path = _bfs_path(snap_graph, node, task["exit"])
            if path is None or len(path) < 2:
                reason = "exit-unreachable"
                trace.append({"kind": "action", "do": "give-up"})
                trace.append({"kind": "observation", "at": node,
                              "done": False})
                break
        else:
            reason = "target-unreachable"
            trace.append({"kind": "action", "do": "give-up"})
            trace.append({"kind": "observation", "at": node,
                          "done": False})
            break
        dest = path[1]
        trace.append({"kind": "action", "do": "move", "to": dest})
        if dest not in env.graph.get(node, []):
            reason = "move-blocked"
            trace.append({"kind": "observation", "at": node,
                          "blocked": dest})
            break
        node = dest
        actions += 1
        env.after_action()
        trace.append({"kind": "observation", "at": node,
                      "exits": list(snap_graph.get(node, []))})
    return {"success": success, "reason": reason, "calls": calls,
            "actions": actions, "trace": trace}


# ------------------------------------------------------- plan-and-execute
def _search_plan(graph, items, start, exit_node, required):
    """Full state-space search over (room, collected) -- the global
    view a planner has and a greedy loop does not: item ORDER is
    chosen by the search, so a route that strands an item is never
    planned. Returns an action list, or None when no route exists."""
    start_state = (start, frozenset())
    seen = {start_state}
    q = deque([(start, frozenset(), [])])
    want = frozenset(required)
    while q:
        node, got, plan = q.popleft()
        if node == exit_node and got == want:
            return plan
        item = items.get(node)
        if item in required and item not in got:
            state = (node, got | {item})
            if state not in seen:
                seen.add(state)
                q.append((node, state[1], plan + [("pickup", item)]))
        for nxt in graph.get(node, []):
            state = (nxt, got)
            if state not in seen:
                seen.add(state)
                q.append((nxt, got, plan + [("move", nxt)]))
    return None


def run_plan(task):
    """FOUND (flawed): a hybrid in disguise -- on any execution
    failure it replans from the live world and retries, so the
    'plan' is rewritten whenever the world disagrees with it."""
    env = Env(task)
    node = task["start"]
    collected = set()
    actions, calls, replans = 0, 0, 0
    trace = []
    while True:
        plan = _plan_remaining(env, node, collected, task)
        calls += 1
        trace.append({"kind": "plan" if replans == 0 else "replan",
                      "steps": 0 if plan is None else len(plan)})
        if plan is None:
            return {"success": False, "reason": "no-plan",
                    "calls": calls, "actions": actions, "trace": trace}
        failed = False
        for kind, arg in plan:
            if kind == "pickup":
                if env.items.get(node) != arg:
                    failed = True
                    break
                collected.add(arg)
                del env.items[node]
            else:
                if arg not in env.graph.get(node, []):
                    failed = True
                    break
                node = arg
            actions += 1
            env.after_action()
            trace.append({"kind": "execute", "do": kind,
                          "item" if kind == "pickup" else "to": arg,
                          "ok": True})
        if not failed:
            ok = node == task["exit"] and collected == set(task["required"])
            return {"success": ok,
                    "reason": "ok" if ok else "plan-incomplete",
                    "calls": calls, "actions": actions, "trace": trace}
        replans += 1
        if replans > 5:
            return {"success": False, "reason": "replan-exhausted",
                    "calls": calls, "actions": actions, "trace": trace}


def _plan_remaining(env, node, collected, task):
    """State search from the CURRENT state for the remaining items,
    ending at the exit (the shipped _search_plan, re-aimed)."""
    remaining = [i for i in task["required"] if i not in collected]
    items = {r: i for r, i in env.items.items() if i in remaining}
    # search over (room, got) with got drawn from remaining items
    from collections import deque as _dq
    seen = {(node, frozenset())}
    q = _dq([(node, frozenset(), [])])
    want = frozenset(remaining)
    while q:
        n, got, plan = q.popleft()
        if n == task["exit"] and got == want:
            return plan
        item = items.get(n)
        if item is not None and item not in got:
            st = (n, got | {item})
            if st not in seen:
                seen.add(st)
                q.append((n, st[1], plan + [("pickup", item)]))
        for nxt in env.graph.get(n, []):
            st = (nxt, got)
            if st not in seen:
                seen.add(st)
                q.append((nxt, got, plan + [("move", nxt)]))
    return None


# ---------------------------------------------------------------- suite
def run_suite(tasks=None):
    tasks = TASKS if tasks is None else tasks
    rows = []
    for task in tasks:
        rows.append({"id": task["id"], "cls": task["cls"],
                     "react": run_react(task), "plan": run_plan(task)})
    by_class = {}
    for cls in TASK_CLASSES:
        sel = [r for r in rows if r["cls"] == cls]
        by_class[cls] = {
            "n": len(sel),
            "react_success": sum(1 for r in sel if r["react"]["success"]),
            "plan_success": sum(1 for r in sel if r["plan"]["success"]),
            "react_calls": sum(r["react"]["calls"] for r in sel),
            "plan_calls": sum(r["plan"]["calls"] for r in sel)}
    return {"tasks": rows, "by_class": by_class,
            "totals": {
                "n": len(rows),
                "react_success": sum(r["react"]["success"] for r in rows),
                "plan_success": sum(r["plan"]["success"] for r in rows),
                "react_calls": sum(r["react"]["calls"] for r in rows),
                "plan_calls": sum(r["plan"]["calls"] for r in rows)}}
