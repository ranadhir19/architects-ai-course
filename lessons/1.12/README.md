# Lesson 1.12 — Measure Everything: Cost, Latency, Testing & Logging

Phase 1 (Inbox Assistant), Lesson 12 of 12.

## Summary

Every previous lesson changed what the Assistant does. None of
them could say what it costs, how slow it is, or whether it got
worse last Tuesday — because none of those numbers were ever
recorded. 1.12 installs the instruments. The workload is
twelve tasks in the shapes the Assistant meets all day
(labels, extractions, summaries, drafts, reasoning over
threads), served by three simulated tiers — sprout, atlas,
oracle, at $0.20 / $0.80 / $2.40 per 1k tokens — where quality
is a property of the (tier, task) pair, not of the badge: the
cheap tier is genuinely good at labelling and genuinely bad
at reasoning. The naive policy, the one most systems actually
ship, sends everything to the premium tier and is measured
for the first time: $43.8600 and 14,612 ms over the workload,
mean quality 0.946, every bar met — it should meet them, it
never looks at them. The shipped policy, measure@1.0.0,
routes each task to the cheapest tier whose measured quality
meets *that task's own bar*: $16.9350, a 61.4% saving, 7,874 ms,
and 12 of 12 bars met per task. The saving does not come from
lowering quality; it comes from noticing most tasks never
needed the premium tier — and two tasks (t06, t08) still route
to oracle without argument, because their bars are where only
the premium tier reaches. Every call in both runs is wrapped
by the instrumentation, which records tier, tokens, quality,
bar-met, cost and latency as one structured JSON log record —
the log is the measurement, recorded at call time or not at
all. Testing gets the same treatment. A golden set of eight
cases, expected outputs authored with the fixtures, grades the
triage behaviour (label, priority, needs-reply): the correct
behaviour passes clean, and three planted regressions — the
reference with one rule silently dropped each, the shape real
refactors take — are caught by 2, 2 and 3 named cases. A test
suite that cannot fail is not a test suite; this one is
shipped with the proof that it can. What measurement does not
do is also in the statement: it does not set the bars (a human
owns what quality is worth paying for), and it does not watch
itself. Phase 1's capstone is where the instruments get wired
into one system.

## What was built

- `measure_lab.py` — the simulated world: the three tiers as
  data (per-token cost, latency profile), the twelve-task
  workload with a per-task quality bar and per-tier quality
  scores, `simulate()` as pure arithmetic on those tables, the
  triage reference behaviour as three printed rules, the three
  planted regressions (one dropped rule each, in
  `REGRESSIONS`), and the eight-case golden set
  (`GOLDEN_CASES`), expected outputs authored with the
  fixtures, before the runner.
- `measure.py` — the shipped stack, measure@1.0.0: the
  instrumentation (`Meter` — one structured JSON record per
  call, fixed fields; `measured_call`; `run_workload`), the
  routing policies (`naive_route`, the found all-premium
  baseline; `policy_route`, cheapest tier at each task's bar,
  a miss logged as a miss, never disguised), and the golden-set
  runner (`run_golden` — failures returned as case id,
  expected, got; it grades outputs, never claims).
- `run_measure.py` — the measurements, in five sections: the
  unmeasured system (the naive baseline priced for the first
  time), the routing policy (task by task: tier, quality,
  cost, latency; 61.4% saved at 12 of 12 bars), the log (the
  structured records the policy run actually produced), the
  golden set (correct behaviour clean; each planted regression
  caught by named cases), and the shipped statement.

Everything from 1.01–1.11 is carried unchanged — client,
providers, budgeter, tokenizer, streaming client, prompt
library, context assembler, sampling policy, structured-output
machinery, tool registry, dispatcher, boundary gate, security
stack. The new layer sits across all of it: evidence.

## How to run everything

From `solution/` (no servers needed — the lab is in-process):

    python3 run_measure.py

## The exercise

In `exercise/`: one found policy — an all-premium router with
a two-case golden set, `exercise/policy.py` — which spends the
full naive baseline and catches only one of the three planted
regressions (2 of 3 bars missed). Rebuild it to meet all three
bars: measured cost at most two-thirds of the naive baseline
with every quality bar met, a golden set that passes the
correct behaviour, and golden cases that would have caught
all three regressions. Full statement in `exercise/README.md`;
harness is `exercise/measure_harness.py`; worked answer in
`exercise/solution/policy.py`.

### Measurable pass condition

Run, from `exercise/`:

    python3 measure_harness.py

It must report **all three bars met** and exit 0: policy cost
at most $29.2400 (two-thirds of $43.8600) with 12 of 12 quality
bars met, 0 golden failures, and all 3 planted regressions
caught. The worked solution meets all three ($16.9350, 61.4%
saved, 12 of 12 bars, 0 failures, regressions caught by 2, 2
and 3 cases); the found policy misses cost (the full $43.8600,
nothing saved) and regression coverage (1 of 3 caught) while
passing the golden bar — its two cases are correct, they are
just aimed at nothing that can break.
