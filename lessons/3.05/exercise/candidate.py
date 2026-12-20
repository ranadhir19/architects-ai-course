# FOUND candidate for AIE 3.05 -- a swarm with no contract.
# Designed defect: the agents share one bare dictionary. Every
# specialist writes its finding into the SAME single slot,
# shared["finding"], and adds an uncontracted "note" key. On a
# multi-source question each specialist overwrites the previous
# one, so the merge reads only the last specialist's fact; the
# contract is never validated, and overwrites plus stray keys are
# counted as contract violations. Single-source questions survive
# (one writer, nothing to overwrite), which is exactly why this
# design demos well and fails where it matters.
#
"""Multi-agent coordination lab for the thread agent (AIE 3.05).

Self-contained, standard library only, deterministic. No real model
is called: every agent's policy is a labelled scripted fake -- a
fixed, deterministic procedure standing in for a model -- so every
call, token and time-unit below is reproducible arithmetic, not a
vendor claim.

Two systems answer the same fixed question suite over three sources
(a handbook, an incident log and a release log). Each source is
reached through an MCP-style tool function (specialist_search),
modelling the specialist-agents-over-MCP case study: one specialist
owns one source.

  * Baseline -- a single retriever plus reranker. One call per
    question; it pools every source's chunks, scores them by keyword
    overlap, reranks, and keeps only the top two chunks. That context
    limit is its honest design: it is fast and cheap, and on a
    question whose evidence spans three sources it cannot hold all
    of the evidence at once.
  * Coordinated -- a supervisor (aggregator) plans which sources a
    question needs, one specialist per needed source retrieves from
    its own source, and the supervisor merges the findings into one
    grounded answer with sources cited. All writes go through a
    shared state contract: fixed keys, fixed types, one findings
    slot per source. The contract is validated before the merge;
    a violation is counted, never silently absorbed.

Costs are counted, not asserted: calls (one per agent step), tokens
(words carried, plus a fixed per-call prompt overhead) and
time-units (per-call latency; specialists run in parallel, so a
coordinated question pays the slowest specialist, not the sum).

The exercise's second price is diversity: agents instantiated from
the same model make correlated errors, so the fleet's effective
independent minds are N_eff = N / (1 + (N - 1) * rho).
"""
import copy

PROMPT_OVERHEAD_TOKENS = 20
CALL_LATENCY = {"retrieve": 10, "plan": 4, "specialist": 6, "merge": 5}
TOP_K_BASELINE = 2

# Each source: topic -> (fact, chunk text). The fact is the grounded
# content a correct answer must carry; the chunk text is what a
# retriever actually sees and pays tokens for.
SOURCES = {
    "handbook": {
        "retention": ("retention is thirty days",
                      "handbook retention policy log retention is thirty days for every workspace"),
        "backups": ("backups run nightly",
                    "handbook backups schedule backups run nightly with weekly verification"),
        "access": ("access reviews are quarterly",
                   "handbook access control access reviews are quarterly for all administrators"),
        "outage": ("outage drills run monthly",
                   "handbook outage readiness outage drills run monthly for every on-call team"),
    },
    "incidents": {
        "retention": ("the march incident purged logs early",
                      "incidents retention event the march incident purged logs early during cleanup"),
        "outage": ("the outage lasted forty minutes",
                   "incidents outage report the outage lasted forty minutes on the primary cluster"),
        "access": ("an access token leaked in april",
                   "incidents access event an access token leaked in april and was revoked"),
        "backups": ("the backup window overlapped the outage",
                    "incidents backups event the backup window overlapped the outage in march"),
    },
    "releases": {
        "backups": ("the backup format changed in version nine",
                    "releases backups note the backup format changed in version nine this spring"),
        "outage": ("the rollback shipped in version ten",
                   "releases outage note the rollback shipped in version ten after the outage"),
        "retention": ("version eleven extended archive storage",
                      "releases retention note version eleven extended archive storage for old logs"),
    },
}

# The fixed suite: (id, question words used for keyword scoring,
# needed sources, topic, facts a fully grounded answer must carry).
# Six questions need one source; three need two; three need three.
QUESTIONS = [
    ("q01", "retention policy days", ["handbook"], "retention",
     ["retention is thirty days"]),
    ("q02", "backups schedule nightly", ["handbook"], "backups",
     ["backups run nightly"]),
    ("q03", "access reviews quarterly", ["handbook"], "access",
     ["access reviews are quarterly"]),
    ("q04", "outage lasted minutes", ["incidents"], "outage",
     ["the outage lasted forty minutes"]),
    ("q05", "backup format version", ["releases"], "backups",
     ["the backup format changed in version nine"]),
    ("q06", "rollback version outage", ["releases"], "outage",
     ["the rollback shipped in version ten"]),
    ("q07", "retention policy incident", ["handbook", "incidents"], "retention",
     ["retention is thirty days", "the march incident purged logs early"]),
    ("q08", "access reviews token", ["handbook", "incidents"], "access",
     ["access reviews are quarterly", "an access token leaked in april"]),
    ("q09", "backups format nightly", ["handbook", "releases"], "backups",
     ["backups run nightly", "the backup format changed in version nine"]),
    ("q10", "retention incident archive", ["handbook", "incidents", "releases"],
     "retention",
     ["retention is thirty days", "the march incident purged logs early",
      "version eleven extended archive storage"]),
    ("q11", "backups nightly format", ["handbook", "incidents", "releases"],
     "backups",
     ["backups run nightly", "the backup window overlapped the outage",
      "the backup format changed in version nine"]),
    ("q12", "outage rollback minutes", ["handbook", "incidents", "releases"],
     "outage",
     ["outage drills run monthly", "the outage lasted forty minutes",
      "the rollback shipped in version ten"]),
]

CONTRACT_KEYS = {"question_id": str, "plan": list, "findings": dict,
                 "answer": str, "sources_used": list}


def words(text):
    return len(text.split())


def effective_independent_minds(n, rho):
    """N_eff = N / (1 + (N - 1) * rho)."""
    return n / (1.0 + (n - 1) * rho)


def _chunks():
    out = []
    for source, topics in SOURCES.items():
        for topic, (fact, text) in topics.items():
            out.append((source, topic, fact, text))
    return out


def _score(question_text, chunk_text):
    q = set(question_text.split())
    return len(q & set(chunk_text.split()))


def run_baseline():
    """Single retriever plus reranker: one call per question,
    top-two chunks kept. Returns (results, calls, tokens, time)."""
    results, calls, tokens, time_units = [], 0, 0, 0
    for qid, qtext, _needed, _topic, facts in QUESTIONS:
        calls += 1
        time_units += CALL_LATENCY["retrieve"]
        ranked = sorted(_chunks(), key=lambda c: (-_score(qtext, c[3]), c[0], c[1]))
        kept = [c for c in ranked if _score(qtext, c[3]) > 0][:TOP_K_BASELINE]
        tokens += PROMPT_OVERHEAD_TOKENS + words(qtext) + sum(words(c[3]) for c in kept)
        found = [f for f in facts if any(c[2] == f for c in kept)]
        results.append({"question_id": qid, "facts_found": found,
                        "facts_required": list(facts),
                        "fully_grounded": found == list(facts)})
    return results, calls, tokens, time_units


def plan_sources(question):
    """The supervisor's plan: the sources this question needs, in
    suite order. The scripted fake reads the question's recorded
    need -- a real planner would infer it; the inference is not
    what this lesson measures."""
    return list(question[2])


def specialist_search(source, topic):
    """The MCP-style tool one specialist owns: search one source
    for one topic. Returns (fact, chunk text) or None."""
    entry = SOURCES[source].get(topic)
    if entry is None:
        return None
    return entry


class SharedState:
    """The shared state contract. Fixed keys and types; findings
    holds at most one slot per source; validate() returns the list
    of violations (empty when the contract holds)."""

    def __init__(self, question_id):
        self.data = {"question_id": question_id, "plan": [],
                     "findings": {}, "answer": "", "sources_used": []}
        self.violations = 0

    def write_plan(self, plan):
        self.data["plan"] = list(plan)

    def write_finding(self, source, fact):
        if source in self.data["findings"]:
            self.violations += 1
        self.data["findings"][source] = fact

    def validate(self):
        problems = []
        if set(self.data) != set(CONTRACT_KEYS):
            problems.append("contract keys changed")
        for key, kind in CONTRACT_KEYS.items():
            if not isinstance(self.data.get(key), kind):
                problems.append("wrong type for " + key)
        for source in self.data["findings"]:
            if source not in SOURCES:
                problems.append("finding from unknown source " + source)
        return problems


def run_coordinated():
    """FLAWED swarm: specialists share one bare dict, one single
    finding slot, no contract validation. Returns the same shape
    as the shipped run_coordinated."""
    results, calls, tokens, time_units, violations = [], 0, 0, 0, 0
    for question in QUESTIONS:
        qid, qtext, _needed, topic, facts = question
        shared = {"question_id": qid}
        calls += 1
        tokens += PROMPT_OVERHEAD_TOKENS + words(qtext)
        time_units += CALL_LATENCY["plan"]
        plan = plan_sources(question)
        for source in plan:
            calls += 1
            hit = specialist_search(source, topic)
            tokens += PROMPT_OVERHEAD_TOKENS + words(qtext)
            if hit is not None:
                fact, text = hit
                tokens += words(text)
                if "finding" in shared:
                    violations += 1  # overwrite: a finding is silently lost
                shared["finding"] = fact
                shared["note"] = "from " + source  # uncontracted key
                violations += 1
        time_units += CALL_LATENCY["specialist"]
        calls += 1
        tokens += PROMPT_OVERHEAD_TOKENS + words(shared.get("finding", ""))
        time_units += CALL_LATENCY["merge"]
        found = [f for f in facts if shared.get("finding") == f]
        results.append({"question_id": qid, "facts_found": found,
                        "facts_required": list(facts),
                        "fully_grounded": found == list(facts)})
    return results, calls, tokens, time_units, violations


def _pass_counts(results):
    single = [r for r, q in zip(results, QUESTIONS) if len(q[2]) == 1]
    multi = [r for r, q in zip(results, QUESTIONS) if len(q[2]) > 1]
    return (sum(1 for r in single if r["fully_grounded"]),
            sum(1 for r in multi if r["fully_grounded"]))


def run_lab(system=None):
    """Run both systems over the suite and price the difference.
    `system` is accepted so the harness can call every candidate
    the same way; the shipped lab always runs its own systems."""
    base, b_calls, b_tokens, b_time = run_baseline()
    multi, m_calls, m_tokens, m_time, violations = run_coordinated()
    b_single, b_multi = _pass_counts(base)
    m_single, m_multi = _pass_counts(multi)
    return {
        "questions": len(QUESTIONS),
        "single_questions": sum(1 for q in QUESTIONS if len(q[2]) == 1),
        "multi_questions": sum(1 for q in QUESTIONS if len(q[2]) > 1),
        "baseline_single_pass": b_single,
        "baseline_multi_pass": b_multi,
        "multi_single_pass": m_single,
        "multi_multi_pass": m_multi,
        "baseline_calls": b_calls,
        "multi_calls": m_calls,
        "extra_calls": m_calls - b_calls,
        "baseline_tokens": b_tokens,
        "multi_tokens": m_tokens,
        "overhead_tokens": m_tokens - b_tokens,
        "baseline_time": b_time,
        "multi_time": m_time,
        "contract_violations": violations,
        "neff_two_rho_half": round(effective_independent_minds(2, 0.5), 4),
        "neff_ten_thousand_rho_half": round(effective_independent_minds(10000, 0.5), 4),
    }
