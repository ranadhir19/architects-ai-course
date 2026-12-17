"""The found candidate: a memory design that fails genuinely.

Its "tiered" memory keeps observations verbatim in the working set
and compacts by dropping the oldest half of its entries -- pinned
facts included, because it has no pins. On short tasks both flaws
are invisible and it matches the shipped build exactly. On recall
tasks the code the exit demands was observed early, so it is among
the first entries dropped, and the run ends code-forgotten at the
exit door; the long class dies the same way, every task. Its
prompts stay under the budget -- dropping entries does bound the
prompt -- which is what makes the design dangerous: the cheap
number looks healthy while the fact that mattered is gone. (This file otherwise
shares the shipped suite, world and exploration loop, so the
harness grades the memory design, not the scenery.)
"""
"""AIE 3.02 shipped memory system: working, episodic, compacted.

Phase 3's thread agent (born in 3.01 as a ReAct loop and a planner
over a deterministic graph world) now gains MEMORY -- and the lesson
is that memory is an architecture, not a transcript:

  * Working memory -- what the policy actually sees on each call:
    the current room, what is held, and the PINNED facts (required
    item locations once seen, and any code a notice revealed).
    Small by construction, so the prompt stays inside its budget
    however long the run gets.
  * Episodic memory -- the append-only record of every observation,
    kept OUTSIDE the prompt. It is the evidence a run can be audited
    against, and the index navigation searches -- but no policy call
    ever pays tokens for all of it.
  * Compaction -- when the working set of per-room detail entries
    grows past its threshold, the detail is folded into one summary
    line (rooms visited, frontier size) and dropped from the working
    set. Compaction is lossy compression WITH a budget and a rule:
    pinned facts are never compacted away. Who decides what is
    forgotten is the design -- that decision is this lesson.

The comparison build is the NAIVE agent: the same exploration loop,
but its memory is the full verbatim history, re-sent in every prompt.
On short tasks it is indistinguishable from the shipped build. On
long-horizon tasks its prompt grows one entry per step until it
crosses the context budget and the run dies mid-task -- the measured
failure the exercise asks for.

The "model" is a SCRIPTED FAKE POLICY (labelled as such): a
deterministic exploration rule standing in for a model, so every
number here reproduces with the standard library alone -- no
network, no real LLM. The memory designs, not the policy, are what
the suite measures. Tokens are counted as whitespace-separated words
of the assembled prompt, the pack's stated token proxy.

The suite spans three classes of four tasks each:

  * short  -- a handful of rooms. Both designs succeed; the naive
    prompt never gets near the budget.
  * long   -- long chains with side branches, and a code revealed
    at the start that the exit demands at the end. The naive prompt
    crosses the budget mid-run and the run fails; the tiered design
    pins the code, compacts the detail, and finishes.
  * recall -- medium runs whose exit demands a code revealed in an
    early room, after enough steps that any design which compacts
    by dropping its oldest entries -- pinned facts included -- has
    already thrown the code away.

Every run returns a TRACE carrying its memory evidence: pin and
compact events for the tiered design, the per-call prompt sizes for
both. A verdict without a trace is a claim, not a result.
"""
import copy
from collections import deque

BUDGET = 420         # max prompt tokens (word proxy) per policy call
COMPACT_AFTER = 10    # working detail entries before compaction fires


# ---------------------------------------------------------------- tasks
def _chain_task(tid, name, cls, p, n_rooms, branch_every, items_at,
                code=None):
    """A chain of n_rooms rooms with a side closet every branch_every
    rooms (0 = none). items_at maps room index -> item name. code is
    (room index, code word) or None; the exit demands the code."""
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
    return {"id": tid, "name": name, "cls": cls, "start": rooms[0],
            "exit": rooms[-1], "graph": graph, "items": items,
            "required": sorted(items.values()),
            "code_room": rooms[code[0]] if code else None,
            "code": code[1] if code else None}


TASKS = [
    _chain_task("short-1", "errand-run", "short", "s1-", 6, 3,
                {2: "s1-key", 4: "s1-seal"}),
    _chain_task("short-2", "pantry-run", "short", "s2-", 7, 0,
                {3: "s2-crate", 5: "s2-list"}),
    _chain_task("short-3", "studio-run", "short", "s3-", 8, 4,
                {2: "s3-lens", 6: "s3-log"}),
    _chain_task("short-4", "clinic-run", "short", "s4-", 6, 0,
                {1: "s4-sample", 4: "s4-dose"}),
    _chain_task("long-1", "archive-traverse", "long", "l1-", 30, 5,
                {9: "l1-ledger", 21: "l1-seal"}, (0, "l1-opal")),
    _chain_task("long-2", "depot-traverse", "long", "l2-", 34, 6,
                {11: "l2-crate", 25: "l2-manifest"}, (0, "l2-ember")),
    _chain_task("long-3", "observatory-traverse", "long", "l3-", 28, 4,
                {8: "l3-lens", 19: "l3-logbook"}, (0, "l3-comet")),
    _chain_task("long-4", "harbour-traverse", "long", "l4-", 32, 7,
                {13: "l4-chart", 24: "l4-lantern"}, (0, "l4-harbour")),
    _chain_task("recall-1", "coded-vault", "recall", "r1-", 12, 4,
                {5: "r1-key", 9: "r1-seal"}, (1, "r1-willow")),
    _chain_task("recall-2", "coded-depot", "recall", "r2-", 12, 5,
                {5: "r2-crate", 9: "r2-manifest"}, (1, "r2-birch")),
    _chain_task("recall-3", "coded-clinic", "recall", "r3-", 12, 0,
                {4: "r3-sample", 9: "r3-dose"}, (2, "r3-cedar")),
    _chain_task("recall-4", "coded-studio", "recall", "r4-", 12, 5,
                {5: "r4-lens", 9: "r4-log"}, (1, "r4-aspen")),
]

TASK_CLASSES = ["short", "long", "recall"]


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


# ------------------------------------------------------- memory designs
class NaiveMemory:
    """Full-history memory: every observation kept verbatim and
    re-sent in every prompt. Nothing is ever forgotten -- and that
    is exactly what breaks it on long horizons."""

    def __init__(self, task):
        self.task = task
        self.entries = []
        self.graph = {}
        self.code = None

    def observe(self, step, obs, holding, code_seen):
        self.entries.append(_entry_text(step, obs, holding, code_seen))
        self.graph[obs["room"]] = list(obs["exits"])
        if code_seen:
            self.code = code_seen

    def prompt(self, room, holding):
        head = ("task: collect the required items and reach the exit; "
                "required %s; exit %s" % (
                    ",".join(self.task["required"]), self.task["exit"]))
        return "\n".join([head] + self.entries)

    def has_code(self):
        return self.code is not None

    def compactions(self):
        return 0


class TieredMemory:
    """The found candidate's "tiered" memory -- plausible, and flawed
    in the two ways this lesson exists to expose. It keeps every
    observation VERBATIM in the working set (so its prompt grows
    almost like the naive agent's), and when the working set passes
    sixteen entries it "compacts" by DROPPING THE OLDEST HALF of the
    entries -- with no pin protection at all. A code revealed early
    in a run is exactly the kind of entry that policy throws away:
    the prompt stays bounded and looks healthy while the fact that
    mattered is gone. Its
    navigation index is kept separately and survives, which is why
    it looks fine on short tasks: nothing there is old enough to
    drop, and no prompt gets near the budget."""

    DROP_AFTER = 16

    def __init__(self, task):
        self.task = task
        self.entries = []
        self.graph = {}
        self.n_compact = 0
        self.trace_marks = []

    def observe(self, step, obs, holding, code_seen):
        self.entries.append(_entry_text(step, obs, holding, code_seen))
        self.graph[obs["room"]] = list(obs["exits"])
        if len(self.entries) > self.DROP_AFTER:
            dropped = len(self.entries) // 2
            del self.entries[:dropped]
            self.n_compact += 1
            self.trace_marks.append({"kind": "compact",
                                     "dropped": dropped,
                                     "kept_pins": 0})

    def prompt(self, room, holding):
        head = ("task: collect the required items and reach the exit; "
                "required %s; exit %s" % (
                    ",".join(self.task["required"]), self.task["exit"]))
        return "\n".join([head] + self.entries)

    def has_code(self):
        if not self.task["code"]:
            return True
        return any(self.task["code"] in e for e in self.entries)

    def compactions(self):
        return self.n_compact


# ---------------------------------------------------------------- agent
def run_agent(task, memory):
    """One exploration loop (scripted fake policy) over either memory
    design: pick up a required item in this room; otherwise move
    toward the nearest known uncollected item, else the nearest
    frontier room, else the exit. Each step assembles the prompt the
    design would send and measures it; a prompt over BUDGET ends the
    run as a budget-overflow failure, and an exit that demands a
    forgotten code ends it as code-forgotten."""
    env = Env(task)
    node = task["start"]
    collected = set()
    trace, calls, actions = [], 0, 0
    max_prompt = 0
    success, reason = False, "step-limit"
    for step in range(200):
        obs = env.observe(node)
        code_seen = task["code"] if node == task["code_room"] else None
        memory.observe(step, obs, sorted(collected), code_seen)
        prompt = memory.prompt(node, sorted(collected))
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
            if task["code"] and not memory.has_code():
                reason = "code-forgotten"
                trace.append({"kind": "give-up", "at": node,
                              "why": reason})
                break
            success, reason = True, "ok"
            trace.append({"kind": "finish", "at": node})
            break
        item = obs["item"]
        if item in task["required"] and item not in collected:
            collected.add(item)
            del env.items[node]
            actions += 1
            continue
        graph = memory.graph
        targets = []
        for room, it in graph.items():
            pass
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
        node = dest
        actions += 1
    trace = trace + list(getattr(memory, "trace_marks", []))
    return {"success": success, "reason": reason, "calls": calls,
            "actions": actions, "max_prompt": max_prompt,
            "compactions": memory.compactions(), "trace": trace}


def run_naive(task):
    return run_agent(task, NaiveMemory(task))


def run_tiered(task):
    return run_agent(task, TieredMemory(task))


# ---------------------------------------------------------------- suite
def run_suite(tasks=None):
    tasks = TASKS if tasks is None else tasks
    rows = []
    for task in tasks:
        rows.append({"id": task["id"], "cls": task["cls"],
                     "naive": run_naive(task),
                     "tiered": run_tiered(task)})
    by_class = {}
    for cls in TASK_CLASSES:
        sel = [r for r in rows if r["cls"] == cls]
        by_class[cls] = {
            "n": len(sel),
            "naive_success": sum(1 for r in sel if r["naive"]["success"]),
            "tiered_success": sum(1 for r in sel
                                  if r["tiered"]["success"]),
            "naive_calls": sum(r["naive"]["calls"] for r in sel),
            "tiered_calls": sum(r["tiered"]["calls"] for r in sel),
            "naive_max_prompt": max(r["naive"]["max_prompt"]
                                    for r in sel),
            "tiered_max_prompt": max(r["tiered"]["max_prompt"]
                                     for r in sel)}
    return {"tasks": rows, "by_class": by_class,
            "totals": {
                "n": len(rows),
                "naive_success": sum(r["naive"]["success"] for r in rows),
                "tiered_success": sum(r["tiered"]["success"]
                                      for r in rows),
                "naive_calls": sum(r["naive"]["calls"] for r in rows),
                "tiered_calls": sum(r["tiered"]["calls"] for r in rows),
                "naive_max_prompt": max(r["naive"]["max_prompt"]
                                        for r in rows),
                "tiered_max_prompt": max(r["tiered"]["max_prompt"]
                                         for r in rows),
                "tiered_compactions": sum(r["tiered"]["compactions"]
                                          for r in rows)}}
