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
    """TODO: implement the interleaved loop -- at every step, decide
    from the CURRENT observation (pick up a required item in this
    room; otherwise move toward the nearest uncollected required
    item; with everything collected, head for the exit), append
    thought / action / observation entries to the trace, and return
    success / reason / calls / actions / trace. One policy call per
    step. The harness in ../exercise/pattern_harness.py grades the
    volatile bar on this loop's willingness to reroute."""
    raise NotImplementedError("the ReAct loop is yours to build")


def _search_plan(graph, items, start, exit_node, required):
    """TODO: full state-space search over (room, collected) returning
    an action list -- ("pickup", item) and ("move", room) steps --
    or None. Item order is the search's choice, never a fixed list."""
    raise NotImplementedError("the planner is yours to build")


def run_plan(task):
    """TODO: plan ONCE from the starting world with _search_plan,
    open the trace with a single plan entry, then execute the plan
    in order with no replanning; a step the live world refuses ends
    the run as a failure. One policy call in total."""
    raise NotImplementedError("plan-and-execute is yours to build")


def run_suite(tasks=None):
    """TODO: run both patterns over every task and aggregate the
    per-class and total counts the driver prints (see
    ../solution/run_patterns.py for the shipped shape)."""
    raise NotImplementedError("the suite runner is yours to build")
