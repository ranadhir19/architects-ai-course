# Exercise — AIE 3.10

Tune the continuous + paged server to the stated bound: p95 latency at or
below 260 steps at maximum throughput, and publish the full sweep (every
max_seqs x block-size row, not just the winner).

Pass condition: `serving_harness.py` passes all five bars in one run
against your finished starter build (throughput-gain, p95-cut,
paging-waste, failure-shown, tuned-bound), PLUS the written report: the
chosen configuration with its measured p95 and throughput; why the
contiguous build refused admissions while free memory remained, naming the
fragmentation count; and one workload where a larger block size is the
right choice despite its higher waste, with its measured waste row. A
report that quotes the tuned throughput without the sweep table fails the
exercise even when the harness passes.
