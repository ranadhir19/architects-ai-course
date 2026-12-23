# AIE 3.08 — Inference Economics: Model Routing & Caching

Build a three-tier model router with two caches, and measure each lever
separately and together: routing (which model answers), the semantic cache
above the model (whether a model answers at all), and prefix/KV reuse inside
the call (how much of the prompt is processed again).

- `starter/routing_lab.py` — the lab data and fake tiers, with the router and
  the cache guard left as TODOs.
- `solution/routing_lab.py` + `solution/run_lab.py` — the worked build and
  its measured policy table.
- `exercise/routing_harness.py` — the pass-condition harness (five bars);
  `exercise/candidate.py` is the naive always-large policy (fails by design);
  `exercise/solution/candidate.py` is the worked exercise solution.

Honesty notes: the three tiers are labelled scripted fakes standing in for
any real model (each answers exactly its capability classes correctly);
prices are lab prices per 1,000 tokens, chosen for arithmetic clarity, not a
vendor tariff; the prefix figure is a counted cost model of KV reuse, not a
GPU benchmark. Every number in the lesson video is re-derived from this pack
by validate.py (check_harness_308).
