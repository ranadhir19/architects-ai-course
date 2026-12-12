# Exercise 2.06 — The Regression the Naive Metric Misses

`candidate.py` in this folder is what you FOUND: the
shipped 2.05 Knowledge Service with one configuration
value changed. A teammate lowered the abstention
threshold from the measured 0.40 to 0.05 so the service
would "answer more questions". Run the naive check first
— answer accuracy and hit@1 over the answerable questions
only:

```
python3 ../solution/run_eval.py --service found
```

The naive line is identical to the shipped service's:
answer accuracy 1.0000, hit@1 1.0000. By that metric,
nothing regressed. Now run the full harness:

```
python3 eval_harness.py
```

It fails three of its four bars. The full report shows
where the damage lives: behaviour-correct falls from
17/20 to 14/20, abstention accuracy from 6/9 to 3/9, and
the negative slice from 4/4 to 2/4 — the service now
answers the salary-band and VPN-setup questions (and the
boundary false-premise question) from whatever chunk is
nearest, confidently and with valid citations. Retrieval
never changed; the regression is entirely in a behaviour
the naive metric never looks at.

## Your task

1. **Catch it.** Run the full harness against the found
   candidate and name, from the report, the slices and
   the metric that expose the regression — and state why
   the naive metric is structurally blind to it (it is
   computed over the answer-expected items only, so a
   change that only affects abstain-expected items cannot
   move it).
2. **Fix it.** Restore the measured configuration: the
   abstention threshold 2.05 derived from the score gap
   (0.40, inside 0.2308–0.5372) — not a new number tuned
   until this harness passes.
3. **Prove it.** The harness, in one run on your machine,
   must meet all four bars:

   - **Retrieval** — hit@1 at least 0.90 over the
     answer-expected items.
   - **Abstention** — at least 5 of 9 abstain-expected
     items correctly abstained.
   - **Negative slice** — at least 3 of 4 negative items
     correct.
   - **Behaviour** — at least 16 of 20 items
     behaviour-correct across the five scenario classes.

The worked answer is in `solution/candidate.py`:

```
python3 eval_harness.py --candidate solution/candidate.py
```

It meets all four bars (hit@1 1.0000; abstention 6/9;
negative 4/4; behaviour 17/20) with the shipped
configuration restored. Note what it does NOT do: it
does not reach 20/20. The shipped system's three
remaining failures (b04, m02, v04 — grounded answers to
questions that needed abstention) are threshold-and-
relevance problems no single config value fixes, and
the harness's job is to keep them visible, not to be
tuned until they disappear.
