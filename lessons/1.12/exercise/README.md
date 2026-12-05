# Exercise 1.12 — Cut a Third, Catch the Regressions

The lesson's workload, priced two ways (`../solution/measure_lab.py`):
twelve tasks, three tiers, a per-task quality bar on every task.
And the lesson's triage behaviour with three planted regressions —
the reference with one rule silently dropped each (finance
labelling, urgency detection, the reply flag).

`policy.py` in this folder is what you FOUND: an all-premium
router and a two-case golden set. Run it:

```
python3 measure_harness.py --policy policy.py
```

It misses two of the three bars. The router spends the full
$43.8600 naive baseline — every bar met, nothing saved, because
nothing was ever measured. The golden set passes the correct
behaviour and catches only one of the three regressions: it has
no finance case and no urgent case, so two dropped rules sail
through it. A suite that only tests what already works certifies
the present and guards nothing.

## Your task

Turn `policy.py` into a policy that meets all three bars:

1. **Cost** — measured cost over the workload at most two-thirds
   of the naive all-premium baseline ($29.2400 against $43.8600),
   *and* every task's quality bar met. A saving bought by missing
   a bar is not a saving; it is a downgrade with good PR. The
   harness prices your routes by running them — you cannot quote
   your own numbers.
2. **Golden** — your `GOLDEN_CASES` pass the correct triage
   behaviour: zero failures over your own cases.
3. **Regression** — your `GOLDEN_CASES` catch *all three* planted
   regressions, at least one failing case each. This is the bar
   that decides what your cases must contain: a case per rule,
   not a case per demo.

## The traps, named in advance

- **Routing everything to the cheapest tier.** Sprout misses
  six of the twelve bars (extraction, drafting and reasoning
  are where its quality actually lives below the line). The
  cost bar and the quality bars are one bar, deliberately.
- **Averaging the bar away.** A policy that meets the *mean*
  quality while missing individual tasks has redefined the
  contract. Bars are per task; the harness counts them per task.
- **Happy-path cases.** Two correct cases that pass everything
  are the found set. Each regression drops exactly one rule —
  if no case exercises that rule, the drop is invisible. Write
  the case that names the rule: a finance text, an urgent text,
  a text that needs a reply.
- **Padding the set with duplicates.** Ten copies of one case
  catch the same regression ten times and the other two zero
  times. Coverage is counted per regression, not per case.

## The worked solution

`solution/policy.py` is the lesson's shipped stack —
`measure@1.0.0` routing with the lesson's eight-case golden
set, no extra machinery. It meets all three bars:

```
python3 measure_harness.py        # grades solution/policy.py
```

$16.9350 against the $43.8600 baseline (61.4% saved, all twelve
bars met), 0 golden failures, and the three regressions caught
by 2, 2 and 3 cases respectively. Read its golden set before
you write yours: every case exists because a rule does.
