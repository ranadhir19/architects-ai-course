# Exercise — AIE 3.09
Choose the precision for a stated deployment constraint and defend it.

Deployment constraint: the model must fit in 200 bytes of weight memory and
keep at least 90% of the FP32 decisions on the fixed task set.

Pass condition: `quant_harness.py` passes all five bars in one run against
your candidate (quality-int8; quality-int4-row; memory-int4; failure-shown;
fix-verified), PLUS a short written report: the precision you chose for the
constraint and the measured memory and accuracy that defend it; why the
global-scale INT4 build failed (name the outlier weights and what they did
to the step size); and one deployment where you would still choose FP32,
with the measured cost of that choice. A report that quotes the memory
saving without the decision flips fails the exercise even when the harness
passes.
