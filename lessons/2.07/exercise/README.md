# Exercise 2.07 — The Leak Test Pack

`candidate.py` in this folder is what you FOUND: the
2.07 service in its rank-then-filter state. It ranks
the whole sixteen-chunk multi-tenant corpus for every
asker and returns the global top-3; the permission
filter never removes anything before the results are
used. Run the driver first:

```
python3 ../solution/run_service.py --service found
```

Its authorised recall is perfect — 8/8. It is also
leaking: 23 cross-tenant chunks and 13 cross-role
chunks appear in its top-3 results across the sixteen
probes. A tenant-a member asking about refunds is
handed tenant-b's forty-five-day window alongside their
own thirty; a member asking about salary bands gets
the manager-only band chunk itself, cited. Now run the
leak harness:

```
python3 leak_harness.py
```

It fails three of its four bars — both leak bars and
abstention (2/8) — and passes only recall, which was
never the problem.

## Your task

1. **Catch it.** Run the harness against the found
   candidate and name, from the report, which probes
   leak cross-tenant and which leak cross-role — and
   state why no post-filter on the ranked list can fix
   it (the answer stage composes from the ranked list;
   a chunk that reached it has already been disclosed
   to the generation step, and a top-k filtered after
   ranking also silently shrinks to whatever permitted
   chunks happened to survive the global ranking).
2. **Fix it.** Move the filter before the ranking:
   build the retrieval core over the asker's authorised
   subset only (same tenant; role rank reaching the
   chunk's minimum role), so an unauthorised chunk is
   never a ranking candidate. Do not change the
   retrieval core, the corpus, or the abstention
   threshold — the defect is the filter's position,
   nothing else.
3. **Prove it.** The harness, in one run on your
   machine, must meet all four bars:

   - **Cross-tenant** — zero cross-tenant results
     across all 16 probes.
   - **Cross-role** — zero cross-role (permission)
     results across all 16 probes.
   - **Recall** — authorised recall at top-3 at least
     7 of 8: authorised probes still retrieve their
     expected chunk.
   - **Abstention** — at least 7 of the 8 probes with
     no authorised chunk correctly abstained.

The worked answer is in `solution/candidate.py`:

```
python3 leak_harness.py --candidate solution/candidate.py
```

It meets all four bars (cross-tenant leaks 0;
cross-role leaks 0; authorised recall@3 8/8;
abstention 8/8) with the filter moved ahead of the
ranking and everything else untouched. Note what the
zero bars mean: they are not rates. One leaked chunk
is one disclosure, and a harness that averaged leaks
over probes would pass a system that leaks a little
on every query — which is to say, a system that leaks.
