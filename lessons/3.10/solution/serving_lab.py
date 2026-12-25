"""AIE 3.10 serving lab: continuous batching and paged KV-cache, simulated
in plain Python (no GPU, no server). The simulation is a step model: one
step is one decode iteration in which every running sequence produces one
token; a sequence's first step is its prefill. Memory is counted in tokens
and blocks, never measured on hardware. Every number is deterministic
(seeded workload) and re-derived by validate.py (check_harness_310).

Two serving designs are compared on the same 48-request workload:
  scheduling: "static" (a batch runs to completion before the next batch
              is admitted) vs "continuous" (a finished sequence's slot is
              refilled the next step)
  allocation: "contiguous" (one slab per sequence, sized prompt + MAX_OUT,
              because the output length is not known in advance) vs
              "paged" (fixed-size blocks, allocated as the sequence grows)
"""
import random

NREQ = 48
MAX_OUT = 192          # maximum generation length a contiguous server must reserve for
KV_TOKENS = 12288      # total KV-cache capacity, in tokens
DEFAULT_SEQS = 16
DEFAULT_BLOCK = 16


def workload():
    rng = random.Random(310)
    reqs, t = [], 0
    for i in range(NREQ):
        t += rng.randint(0, 6)
        reqs.append({"id": i, "arrival": t,
                     "prompt": rng.randint(180, 900),
                     "output": rng.randint(24, MAX_OUT)})
    return reqs


class PagedAllocator:
    def __init__(self, kv_tokens, block):
        self.block = block
        self.free = kv_tokens // block
        self.held = {}          # req id -> blocks held

    def _need(self, tokens):
        return -(-tokens // self.block)

    def try_alloc(self, rid, tokens):
        need = self._need(tokens)
        if need > self.free:
            return False
        self.free -= need
        self.held[rid] = need
        return True

    def grow(self, rid, tokens):
        need = self._need(tokens)
        extra = need - self.held[rid]
        if extra > self.free:
            return False
        self.free -= extra
        self.held[rid] = need
        return True

    def release(self, rid):
        self.free += self.held.pop(rid, 0)

    def reserved(self, rid):
        return self.held.get(rid, 0) * self.block


class ContiguousAllocator:
    """First-fit over a token address space; one slab of prompt + MAX_OUT
    per sequence. Fragmentation failure = no single hole fits while the
    total free space would."""
    def __init__(self, kv_tokens):
        self.holes = [(0, kv_tokens)]   # (start, size)
        self.held = {}                  # req id -> (start, size)
        self.frag_events = 0

    def try_alloc(self, rid, tokens):
        need = tokens  # caller passes the slab size
        for k, (start, size) in enumerate(self.holes):
            if size >= need:
                self.held[rid] = (start, need)
                if size == need:
                    self.holes.pop(k)
                else:
                    self.holes[k] = (start + need, size - need)
                return True
        if sum(s for _, s in self.holes) >= need:
            self.frag_events += 1
        return False

    def grow(self, rid, tokens):
        return True  # the slab was reserved up front; growth is free and wasteful

    def release(self, rid):
        start, size = self.held.pop(rid)
        self.holes.append((start, size))
        self.holes.sort()
        merged = []
        for s, z in self.holes:
            if merged and merged[-1][0] + merged[-1][1] == s:
                merged[-1] = (merged[-1][0], merged[-1][1] + z)
            else:
                merged.append((s, z))
        self.holes = merged

    def reserved(self, rid):
        return self.held.get(rid, (0, 0))[1]


def simulate(schedule="continuous", alloc="paged", max_seqs=DEFAULT_SEQS,
             block=DEFAULT_BLOCK, kv_tokens=KV_TOKENS):
    reqs = workload()
    if alloc == "paged":
        allocator = PagedAllocator(kv_tokens, block)
        slab = lambda r: r["prompt"]
    else:
        allocator = ContiguousAllocator(kv_tokens)
        slab = lambda r: r["prompt"] + MAX_OUT
    waiting = list(reqs)
    running = []               # dicts with gen count and prefill flag
    finished = {}
    t = 0
    reserved_steps = 0
    used_steps = 0
    reserved_final = 0
    used_final = 0
    idle_slot_steps = 0
    total_out = sum(r["output"] for r in reqs)
    while len(finished) < len(reqs):
        arrived = [r for r in waiting if r["arrival"] <= t]
        if schedule == "continuous" or not running:
            for r in list(arrived):
                if len(running) >= max_seqs:
                    break
                if allocator.try_alloc(r["id"], slab(r)):
                    waiting.remove(r)
                    arrived.remove(r)
                    running.append({"r": r, "gen": 0, "prefilled": False})
                else:
                    break  # FCFS head-of-line: a blocked head blocks the queue
        for s in running:
            reserved_steps += allocator.reserved(s["r"]["id"])
            used_steps += s["r"]["prompt"] + s["gen"]
        if running:
            idle_slot_steps += max_seqs - len(running)
        done = []
        for s in running:
            if not s["prefilled"]:
                s["prefilled"] = True
                continue
            s["gen"] += 1
            if alloc == "paged":
                allocator.grow(s["r"]["id"], s["r"]["prompt"] + s["gen"])
            if s["gen"] >= s["r"]["output"]:
                done.append(s)
        for s in done:
            running.remove(s)
            reserved_final += allocator.reserved(s["r"]["id"])
            used_final += s["r"]["prompt"] + s["r"]["output"]
            allocator.release(s["r"]["id"])
            finished[s["r"]["id"]] = t + 1
        if not running and not arrived and waiting:
            t = min(r["arrival"] for r in waiting)
            continue
        t += 1
        if t > 100000:
            raise RuntimeError("simulation did not terminate")
    lat = sorted(finished[r["id"]] - r["arrival"] for r in reqs)
    makespan = max(finished.values())
    return {
        "makespan_steps": makespan,
        "throughput_tok_per_step": round(total_out / makespan, 4),
        "mean_latency_steps": round(sum(lat) / len(lat), 2),
        "p95_latency_steps": lat[int(0.95 * len(lat)) - 1],
        "waste_ratio": round(1 - used_steps / reserved_steps, 4) if reserved_steps else 0.0,
        "reservation_waste": round(1 - used_final / reserved_final, 4) if reserved_final else 0.0,
        "idle_slot_steps": idle_slot_steps,
        "frag_events": getattr(allocator, "frag_events", 0),
        "total_output_tokens": total_out,
    }


def sweep():
    """Tuning sweep for the continuous + paged build: p95 latency against
    throughput for max_seqs x block size. Returns (rows, best) where best is
    the highest-throughput row meeting the exercise p95 bound."""
    rows = []
    for seqs in (8, 16, 24, 32):
        for block in (8, 16, 32):
            m = simulate("continuous", "paged", max_seqs=seqs, block=block)
            rows.append({"max_seqs": seqs, "block": block,
                         "p95": m["p95_latency_steps"],
                         "throughput": m["throughput_tok_per_step"],
                         "waste": m["waste_ratio"]})
    return rows


P95_BOUND = 260  # exercise bound, in steps, for the tuned configuration


def measure():
    out = {}
    for sched in ("static", "continuous"):
        for alloc in ("contiguous", "paged"):
            out[sched + "-" + alloc] = simulate(sched, alloc)
    rows = sweep()
    feasible = [r for r in rows if r["p95"] <= P95_BOUND]
    best = max(feasible, key=lambda r: r["throughput"]) if feasible else None
    out["sweep_best"] = best
    out["sweep_rows"] = rows
    return out


if __name__ == "__main__":
    m = measure()
    for k in ("static-contiguous", "static-paged", "continuous-contiguous", "continuous-paged"):
        print(k, m[k])
    print("sweep_best", m["sweep_best"])
