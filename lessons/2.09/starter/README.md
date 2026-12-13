# Starter — AIE 2.09

`workflow.py` gives you the three step bodies (ingest,
extract, index over the lesson's document set) and the
artefact stores. The runner is a stub: wiring it —
retry policy, the extract step's output contract,
compensation, idempotent re-entry — is the exercise.

Test your work from `lessons/2.09/exercise`:

    python3 chaos_harness.py --candidate ../starter/workflow.py
