# Lesson 2.12 exercise

From traces alone, find the injected slow stage and the injected
cost leak. Reach a candidate for which `ops_harness.py` reports
all five bars in one run, exit 0: every request is served; every
trace is complete (five stage spans, in order, each carrying a
duration and a cost); the slow stage is identified from the
traces; the cost leak is identified from the traces; and cost
attributed per tenant per feature reconciles exactly with the
trace totals.
