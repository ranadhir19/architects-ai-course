# Exercise 2.08 — The API Test Pack

`candidate.py` in this folder is what you FOUND: the
2.08 Knowledge Service API as it came out of a
production review. The retrieval core is 2.07's,
unchanged and correct. The serving layer has four
defects:

- **(a) A global answer cache keyed by query only.**
  The first asker's answer is served to everyone who
  asks the same question. Tenant-a's refund window
  (thirty days) is cached; tenant-b asks and receives
  tenant-a's answer — the permission-aware core never
  runs. Run the driver first:

  ```
  python3 ../solution/run_api.py --app found
  ```

- **(b) A global lock held across a 0.30 s sleep**
  inside ask, simulating blocking generation under a
  mutex. Sequentially it is merely slow. Under
  concurrent load the queue behind the lock stretches
  every later request: its measured concurrent
  `/v1/ask` p95 is over 3700 ms against a 2000 ms
  budget.
- **(c) A fake stream.** `/v1/ask/stream` yields the
  whole answer once — a download wearing a stream's
  content type.
- **(d) No `/v1/search` endpoint.** Retrieval-only
  clients must pay for full answer composition; the
  fast endpoint was never built.

Its versioning, to be fair, is right: `/v2/ask` is
additive over a frozen `/v1/ask`, and the harness
passes it on that bar. Run the harness:

```
python3 api_harness.py
```

It fails four of its five bars — streaming,
isolation, and both latency budgets.

## Your task

1. **Catch it.** From the harness report, name which
   defect causes which failed bar — and why the
   isolation failure is a *serving* bug, not a
   retrieval bug (the core, asked directly, answers
   each tenant correctly; the cache never lets the
   second tenant's request reach it).
2. **Fix it.** In the serving layer only: delete the
   cache (stateless means stateless — if a cache is
   ever reintroduced, its key must carry tenant and
   role, and this exercise's answer is to not need
   one); remove the lock and the sleep so requests
   are served as they arrive; make the stream yield
   sentence-by-sentence; add `/v1/search` as
   retrieval only. Do not change the retrieval core,
   the corpus, or the budgets.
3. **Prove it.** The harness, in one run on your
   machine, must meet all five bars:

   - **Versioning** — `/v1/ask` and `/v2/ask` both
     200, correct version fields, v1's shape frozen,
     v2's `provenance` additive.
   - **Streaming** — `/v1/ask/stream` yields at least
     3 chunks for a normal answer, and the
     time-to-first-chunk is at most 50% of the total
     stream time.
   - **Isolation** — interleaved tenant-a / tenant-b
     refund asks over 3 rounds always return thirty
     days for tenant-a and forty-five days for
     tenant-b.
   - **Latency A** — `/v1/ask` p95 under the
     concurrent load shape at or below 2000 ms.
   - **Latency B** — `/v1/search` p95 under the same
     load at or below 1500 ms — lower, because search
     does strictly less work.

The worked answer is in `solution/candidate.py`:

```
python3 api_harness.py --candidate solution/candidate.py
```

It meets all five bars with the shipped serving
layer and the same retrieval core. Note the shape of
the exercise: the second endpoint was not an extra
feature — it was the second budget. An API with one
latency number for everything lets its fast paths
hide behind its slow ones, exactly as a cache keyed
by query alone lets one tenant hide inside another's
answers. Serving is where identity and cost stop
being abstractions.
