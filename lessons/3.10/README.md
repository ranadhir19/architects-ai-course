# AIE 3.10 — vLLM & Inference Serving

Serve the thread agent's model the way a production inference server does:
continuous batching instead of static batches, and a paged KV cache instead
of one contiguous slab per sequence — then tune the server to a stated p95
latency bound at maximum throughput and publish the sweep.

- `starter/serving_lab.py` — the workload and both allocators, with the
  serving loop left as a TODO.
- `solution/serving_lab.py` + `solution/run_lab.py` — the worked build and
  its measured serving table.
- `exercise/serving_harness.py` — the pass-condition harness (five bars);
  `exercise/candidate.py` is the naive static + contiguous build (fails by
  design); `exercise/solution/candidate.py` is the worked exercise solution.

Honesty notes: this is a deterministic step simulation in plain Python, not
a GPU benchmark and not the vLLM server itself. One step is one decode
iteration (every running sequence produces one token; a sequence's first
step is its prefill). Latency is reported in steps, throughput in output
tokens per step, and memory is counted in tokens and blocks. The design
being taught — continuous batching and block-paged KV allocation — is the
serving architecture used by vLLM-class servers; the numbers measure that
architecture's scheduling and allocation behaviour on this workload, not
any vendor's hardware performance. Every number in the lesson video is
re-derived from this pack by validate.py (check_harness_310).
