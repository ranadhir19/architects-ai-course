# Starter — AIE 3.10

`serving_lab.py` gives you the seeded 48-request workload and both KV
allocators (paged and contiguous). Implement `simulate()` and `measure()`:
FCFS admission under the slot and memory caps, one prefill step per
sequence, one decoded token per sequence per step, slots refilled the next
step in continuous mode, blocks released at completion. Then run the
exercise harness.
