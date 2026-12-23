"""AIE 3.08 lab core: three-tier routing + semantic cache + prefix (KV) cache model.

All "models" are labelled scripted fakes standing in for any real model:
each tier answers correctly exactly the difficulty classes in its capability
set. Prices are LAB prices (per 1,000 tokens), chosen for arithmetic clarity,
not any vendor's tariff. The prefix cache is a measured cost MODEL of KV
reuse: it counts prompt tokens that would be processed with and without
prefix reuse; it is not a GPU kernel benchmark.
"""
import hashlib, math, re

PRICES = {"small": 0.20, "medium": 0.60, "large": 2.00}  # lab dollars per 1k tokens
CAPABLE = {"small": {"easy"}, "medium": {"easy", "medium"}, "large": {"easy", "medium", "hard"}}
PREFIX_TOKENS = 400  # shared system prefix on every call

def T(prompt, difficulty, answer, pt, at, group=None):
    return {"prompt": prompt, "difficulty": difficulty, "answer": answer,
            "prompt_tokens": pt, "answer_tokens": at, "group": group or prompt}

WORKLOAD = [
    T("extract the invoice total from this text", "easy", "TOTAL", 120, 20),
    T("list the three dates mentioned in this note", "easy", "DATES", 110, 25),
    T("extract the customer name from this email", "easy", "NAME", 100, 15),
    T("list every product code in this table", "easy", "CODES", 130, 30),
    T("extract the meeting time from this message", "easy", "TIME", 105, 15),
    T("list the file names in this directory listing", "easy", "FILES", 115, 28),
    T("extract the phone number from this card", "easy", "PHONE", 95, 12),
    T("list the error codes in this log excerpt", "easy", "ERRORS", 125, 22),
    T("extract the delivery address from this order", "easy", "ADDR", 118, 18),
    T("list the attendees named in this invite", "easy", "PEOPLE", 108, 24),
    T("extract the ticket priority from this report", "easy", "PRIO", 112, 14),
    T("list the section headings in this document", "easy", "HEADS", 122, 26),
    T("compare these two plans and explain why the second is cheaper", "medium", "CMP1", 300, 120),
    T("summarise this thread and explain why the customer is upset", "medium", "SUM1", 340, 130),
    T("compare the two error reports and summarise the common cause", "medium", "CMP2", 320, 110),
    T("explain why this query is slow and summarise the fix", "medium", "EXP1", 310, 125),
    T("summarise the incident and compare it with the previous one", "medium", "SUM2", 330, 115),
    T("compare these pricing tiers and explain why teams upgrade", "medium", "CMP3", 305, 118),
    T("explain why the cache miss rate rose and summarise the evidence", "medium", "EXP2", 315, 122),
    T("summarise this proposal and compare its risks with the alternative", "medium", "SUM3", 325, 112),
    T("compare the two designs and explain why the simpler one wins", "medium", "CMP4", 308, 119),
    T("explain why retention fell and summarise the survey findings", "medium", "EXP3", 318, 121),
    T("design a migration plan and prove each step preserves the data", "hard", "DES1", 600, 300),
    T("prove this routing rule never sends a hard task to the small tier", "hard", "PRV1", 550, 280),
    T("design an experiment that would prove the cache caused the error", "hard", "DES2", 580, 290),
    T("derive the cost bound and prove it holds for every workload", "hard", "PRV2", 620, 310),
    T("design a fallback chain and prove no request is ever dropped", "hard", "DES3", 590, 295),
    T("prove the guarded cache cannot return an answer for a different order", "hard", "PRV3", 610, 305),
    T("design the evaluation that proves the router meets its quality floor", "hard", "DES4", 575, 285),
    T("list the steps that guarantee no order is ever charged twice", "hard", "PRV5", 560, 270),
    T("state whether these two refund decisions conflict", "medium", "CMP5", 312, 116),
    T("derive the break even point and design the rollout around it", "hard", "PRV4", 605, 298),
]
# repeats of earlier tasks (exact or light paraphrase) - the cache's home ground
REPEATS = [
    T("extract the invoice total from this text", "easy", "TOTAL", 120, 20),
    T("extract the total on this invoice from the text", "easy", "TOTAL", 120, 20),
    T("list the three dates mentioned in this note", "easy", "DATES", 110, 25),
    T("list every product code in this table", "easy", "CODES", 130, 30),
    T("compare these two plans and explain why the second is cheaper", "medium", "CMP1", 300, 120),
    T("compare the two plans and explain why the second one is cheaper", "medium", "CMP1", 300, 120),
    T("extract the customer name from this email", "easy", "NAME", 100, 15),
    T("summarise this thread and explain why the customer is upset", "medium", "SUM1", 340, 130),
    T("design a migration plan and prove each step preserves the data", "hard", "DES1", 600, 300),
    T("list the error codes in this log excerpt", "easy", "ERRORS", 125, 22),
]
FULL = WORKLOAD + REPEATS
# trap workload: near-duplicates whose answers differ in the critical token
TRAPS = [
    T("what is the refund total for order 4815", "easy", "REF-4815", 90, 12),
    T("what is the refund total for order 4816", "easy", "REF-4816", 90, 12),
    T("what is the discount code for account 9021", "easy", "DSC-9021", 88, 12),
    T("what is the discount code for account 9022", "easy", "DSC-9022", 88, 12),
    T("what is the delivery date for shipment 7710", "easy", "DLV-7710", 92, 12),
    T("what is the delivery date for shipment 7711", "easy", "DLV-7711", 92, 12),
    T("what is the balance owed by client 3350", "easy", "BAL-3350", 89, 12),
    T("what is the balance owed by client 3351", "easy", "BAL-3351", 89, 12),
]

def route(prompt):
    p = prompt.lower()
    if any(k in p for k in ("prove", "design", "derive")): return "large"
    if any(k in p for k in ("compare", "explain why", "summarise")): return "medium"
    return "small"

def call(tier, task):
    cost = (task["prompt_tokens"] + PREFIX_TOKENS + task["answer_tokens"]) * PRICES[tier] / 1000.0
    return (task["answer"] if task["difficulty"] in CAPABLE[tier] else "WRONG"), cost

def vec(text):
    v = {}
    for tok in re.findall(r"[a-z0-9]+", text.lower()):
        h = int(hashlib.md5(tok.encode()).hexdigest()[:8], 16) % 512
        v[h] = v.get(h, 0) + 1
    return v

def cos(a, b):
    dot = sum(a[k] * b.get(k, 0) for k in a)
    na = math.sqrt(sum(x * x for x in a.values())); nb = math.sqrt(sum(x * x for x in b.values()))
    return dot / (na * nb) if na and nb else 0.0

def critical(text):
    return set(re.findall(r"\d+", text))

class SemanticCache:
    def __init__(self, threshold=0.80, guarded=False):
        self.threshold = threshold; self.guarded = guarded; self.store = []
    def lookup(self, task):
        v = vec(task["prompt"]); best, bs = None, 0.0
        for e in self.store:
            s = cos(v, e["vec"])
            if s > bs: bs, best = s, e
        if best is None or bs < self.threshold: return None
        if self.guarded and critical(task["prompt"]) != critical(best["prompt"]): return None
        return best
    def put(self, task, answer):
        self.store.append({"prompt": task["prompt"], "vec": vec(task["prompt"]), "answer": answer})

def run_policy(tasks, mode):
    cache = SemanticCache(0.80, guarded=(mode == "router+cache-guarded")) if "cache" in mode else None
    correct = 0; cost = 0.0; hits = 0; calls = 0
    for t in tasks:
        if cache:
            hit = cache.lookup(t)
            if hit is not None:
                hits += 1
                if hit["answer"] == t["answer"]: correct += 1
                continue
        tier = {"always-small": "small", "always-large": "large"}.get(mode) or route(t["prompt"])
        ans, c = call(tier, t); cost += c; calls += 1
        if ans == t["answer"]: correct += 1
        if cache: cache.put(t, ans)
    return {"n": len(tasks), "correct": correct, "cost": round(cost, 4), "hits": hits, "calls": calls,
            "accuracy": round(correct / len(tasks), 4) if tasks else 0.0,
            "prefix_tokens_no_kv": PREFIX_TOKENS * calls,
            "prefix_tokens_with_kv": PREFIX_TOKENS if calls else 0}

def measure():
    out = {}
    for mode in ("always-small", "always-large", "router", "router+cache-naive", "router+cache-guarded"):
        out[mode] = run_policy(FULL, mode)
    out["traps-naive"] = run_policy(TRAPS, "router+cache-naive")
    out["traps-guarded"] = run_policy(TRAPS, "router+cache-guarded")
    out["traps-nocache"] = run_policy(TRAPS, "router")
    return out

if __name__ == "__main__":
    import json; print(json.dumps(measure(), indent=1))
