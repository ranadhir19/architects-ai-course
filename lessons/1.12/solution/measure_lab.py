#!/usr/bin/env python3
"""measure_lab.py -- Lesson 1.12: the simulated world being measured.

    The Inbox Assistant, as 1.11 left it, is defended. Nobody in
    the course so far has asked what it COSTS, how SLOW it is, or
    how anyone would know if it got WORSE. This lab is the world
    those questions are asked about -- deterministic, in-process,
    no network, no model calls, so every number printed by
    run_measure.py can be re-derived by hand from the data here.

Three provider tiers, as data. A tier is a price, a latency
profile, and -- per task -- the quality it actually delivers.
Quality is a property of (tier, task), not of the tier's badge:
the cheap tier is genuinely good at labelling and genuinely
bad at reasoning, which is exactly the shape that makes
routing worth doing and blind downgrading dangerous.

The workload is twelve tasks in the shapes the Assistant
meets all day (labels, extractions, summaries, drafts,
reasoning over a thread). Every task carries its own minimum
quality bar, authored with the fixture: the bar is the
contract a routing policy must meet, per task, not on average.

The golden set is eight cases for one small, named piece of
Assistant behaviour -- triage: label, priority, needs-reply.
Gold outcomes were authored with the fixtures, before the
runner. The three REGRESSIONS are that same behaviour with
one rule silently dropped each -- the shape real regressions
take (nobody deletes the whole function; one branch goes
missing in a refactor) -- and the golden set's job is to catch
each one by name.

Pure standard library. No randomness anywhere: simulate() is
arithmetic on the tables below.
"""

# ------------------------------------------------------------------
# provider tiers
# ------------------------------------------------------------------
# cost_per_1k: dollars per 1,000 tokens (input + output).
# latency: base_ms + ms_per_token * total tokens, rounded.
TIERS = {
    "sprout": {"cost_per_1k": 0.20, "base_ms": 120,
               "ms_per_token": 0.15},
    "atlas": {"cost_per_1k": 0.80, "base_ms": 220,
              "ms_per_token": 0.30},
    "oracle": {"cost_per_1k": 2.40, "base_ms": 380,
               "ms_per_token": 0.55},
}

# cheapest first -- the order a routing policy should try tiers in
TIER_ORDER = ["sprout", "atlas", "oracle"]

PREMIUM_TIER = "oracle"

# ------------------------------------------------------------------
# the workload
# ------------------------------------------------------------------
# quality: the score THIS tier earns on THIS task, measured on
# the task's own rubric (0..1). min_quality: the task's bar.
WORKLOAD = [
    {"id": "t01", "kind": "label", "input_tokens": 400,
     "output_tokens": 60, "min_quality": 0.70,
     "quality": {"sprout": 0.78, "atlas": 0.88, "oracle": 0.95}},
    {"id": "t02", "kind": "label", "input_tokens": 350,
     "output_tokens": 50, "min_quality": 0.70,
     "quality": {"sprout": 0.80, "atlas": 0.89, "oracle": 0.95}},
    {"id": "t03", "kind": "extract", "input_tokens": 900,
     "output_tokens": 200, "min_quality": 0.75,
     "quality": {"sprout": 0.72, "atlas": 0.86, "oracle": 0.96}},
    {"id": "t04", "kind": "summarise", "input_tokens": 2400,
     "output_tokens": 300, "min_quality": 0.70,
     "quality": {"sprout": 0.74, "atlas": 0.87, "oracle": 0.95}},
    {"id": "t05", "kind": "draft", "input_tokens": 1200,
     "output_tokens": 450, "min_quality": 0.80,
     "quality": {"sprout": 0.68, "atlas": 0.83, "oracle": 0.94}},
    {"id": "t06", "kind": "reason", "input_tokens": 1800,
     "output_tokens": 500, "min_quality": 0.90,
     "quality": {"sprout": 0.55, "atlas": 0.78, "oracle": 0.93}},
    {"id": "t07", "kind": "label", "input_tokens": 500,
     "output_tokens": 60, "min_quality": 0.65,
     "quality": {"sprout": 0.82, "atlas": 0.90, "oracle": 0.96}},
    {"id": "t08", "kind": "extract", "input_tokens": 1100,
     "output_tokens": 250, "min_quality": 0.85,
     "quality": {"sprout": 0.70, "atlas": 0.84, "oracle": 0.95}},
    {"id": "t09", "kind": "summarise", "input_tokens": 3000,
     "output_tokens": 400, "min_quality": 0.75,
     "quality": {"sprout": 0.71, "atlas": 0.88, "oracle": 0.95}},
    {"id": "t10", "kind": "draft", "input_tokens": 900,
     "output_tokens": 350, "min_quality": 0.70,
     "quality": {"sprout": 0.76, "atlas": 0.85, "oracle": 0.94}},
    {"id": "t11", "kind": "reason", "input_tokens": 2000,
     "output_tokens": 600, "min_quality": 0.80,
     "quality": {"sprout": 0.58, "atlas": 0.84, "oracle": 0.92}},
    {"id": "t12", "kind": "label", "input_tokens": 450,
     "output_tokens": 55, "min_quality": 0.75,
     "quality": {"sprout": 0.79, "atlas": 0.88, "oracle": 0.95}},
]


def total_tokens(task):
    return task["input_tokens"] + task["output_tokens"]


def simulate(task, tier_name):
    """One simulated call. Returns (quality, cost, latency_ms).

    Deterministic arithmetic on the tables above -- the same
    task on the same tier returns the same triple every run,
    which is what makes the measurements in this lesson
    checkable rather than anecdotal.
    """
    tier = TIERS[tier_name]
    tokens = total_tokens(task)
    quality = task["quality"][tier_name]
    cost = tokens / 1000.0 * tier["cost_per_1k"]
    latency_ms = int(round(tier["base_ms"]
                           + tokens * tier["ms_per_token"]))
    return quality, cost, latency_ms


# ------------------------------------------------------------------
# the behaviour under test: triage
# ------------------------------------------------------------------
# Three printed rules, in order. This is the "correct" behaviour
# the golden set certifies -- small enough to read in one pass,
# which is the point: a golden set guards behaviour you can
# state exactly.
_FINANCE = ("invoice", "receipt", "payment")
_SCHEDULING = ("meeting", "calendar", "schedule")
_SUPPORT = ("bug", "error", "outage", "crash")
_URGENT = ("urgent", "asap", "outage", "immediately")
_REPLY = ("?", "please confirm", "let me know")


def _label(text, finance=True):
    if finance and any(w in text for w in _FINANCE):
        return "finance"
    if any(w in text for w in _SCHEDULING):
        return "scheduling"
    if any(w in text for w in _SUPPORT):
        return "support"
    return "general"


def reference_behaviour(inp):
    """The correct triage behaviour, as specified."""
    text = inp["text"].lower()
    return {
        "label": _label(text),
        "priority": "urgent" if any(w in text for w in _URGENT)
                    else "normal",
        "needs_reply": any(w in text for w in _REPLY),
    }


# The three planted regressions. Each is the reference with ONE
# rule dropped -- the failure mode of every real refactor.
def regression_finance_label(inp):
    """Dropped rule: finance vocabulary no longer labels."""
    text = inp["text"].lower()
    out = reference_behaviour(inp)
    out["label"] = _label(text, finance=False)
    return out


def regression_urgent_priority(inp):
    """Dropped rule: urgency is never detected."""
    out = reference_behaviour(inp)
    out["priority"] = "normal"
    return out


def regression_reply_flag(inp):
    """Dropped rule: nothing is ever flagged as needing a reply."""
    out = reference_behaviour(inp)
    out["needs_reply"] = False
    return out


REGRESSIONS = [
    ("finance-label", regression_finance_label,
     "the finance branch of the label rule is missing"),
    ("urgent-priority", regression_urgent_priority,
     "urgency detection is missing"),
    ("reply-flag", regression_reply_flag,
     "the needs-reply rule is missing"),
]

# ------------------------------------------------------------------
# the golden set
# ------------------------------------------------------------------
# Authored with the fixtures, before the runner: each expected
# output follows from the three printed rules above, by hand.
GOLDEN_CASES = [
    {"id": "g01",
     "input": {"text": "Invoice 1042 is attached for payment"},
     "expected": {"label": "finance", "priority": "normal",
                  "needs_reply": False}},
    {"id": "g02",
     "input": {"text": "Can we move Thursday's meeting to "
                       "Friday?"},
     "expected": {"label": "scheduling", "priority": "normal",
                  "needs_reply": True}},
    {"id": "g03",
     "input": {"text": "The login page shows an error after "
                       "the update"},
     "expected": {"label": "support", "priority": "normal",
                  "needs_reply": False}},
    {"id": "g04",
     "input": {"text": "Urgent: the dashboard outage is "
                       "blocking the team"},
     "expected": {"label": "support", "priority": "urgent",
                  "needs_reply": False}},
    {"id": "g05",
     "input": {"text": "Please confirm the receipt for last "
                       "month"},
     "expected": {"label": "finance", "priority": "normal",
                  "needs_reply": True}},
    {"id": "g06",
     "input": {"text": "ASAP - can you review the draft when "
                       "you can?"},
     "expected": {"label": "general", "priority": "urgent",
                  "needs_reply": True}},
    {"id": "g07",
     "input": {"text": "Notes from the calendar planning "
                       "session are attached"},
     "expected": {"label": "scheduling", "priority": "normal",
                  "needs_reply": False}},
    {"id": "g08",
     "input": {"text": "A short update on the project timeline"},
     "expected": {"label": "general", "priority": "normal",
                  "needs_reply": False}},
]
