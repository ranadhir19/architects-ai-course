# Starter — AIE 2.10

`orchestrator.py` gives you the step bodies' shape and
the scheduler's interface. Durability is the exercise:
a state store in the store directory, a checkpoint after
every step, a persisted run registry, resume that never
re-executes a checkpointed step, and an index commit
counted exactly once per run.

Test your work from `lessons/2.10/exercise`:

    python3 resume_harness.py --candidate ../starter/orchestrator.py
