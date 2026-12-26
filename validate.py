"""Repository harness for ai-engineering-course.

Run from anywhere:
    python3 validate.py

Checks:
  1. Every .py file in the repository compiles (py_compile).
  2. The lesson 1.01 failure harness passes against the exercise
     solution client (its default target).
  3. The lesson 1.02 routing harness passes against the exercise
     solution router (its default target).
  4. The lesson 1.03 budget harness passes against the exercise
     solution budget (its default target).
  5. The lesson 1.04 stream harness passes against the exercise
     solution streaming (its default target).
  6. The lesson 1.05 prompt harness passes against the exercise
     solution prompts (its default target).
  7. The lesson 1.06 context harness passes against the exercise
     solution assembler (its default target).
  8. The lesson 1.07 sampling harness passes against the exercise
     solution settings (its default target).
  9. The lesson 1.08 records harness passes against the exercise
     solution extractor (its default target).
 10. The lesson 1.09 tools harness passes against the exercise
     solution dispatcher (its default target).
 11. The lesson 1.10 boundary harness passes against the exercise
     solution gate, fails against the starter gate, and the shipped
     boundary numbers (dispositions, gold agreement, the 1.09
     unification) reproduce from the pack's driver.
 12. The lesson 1.11 security harness passes against the exercise
     solution policy, misses two bars against the found policy,
     and the shipped security numbers (breaches 24/11/3 across the
     three configurations, 14 holds, 30/30 gold agreement) are
     re-derived by importing the pack's own modules.
 13. The lesson 1.12 measure harness passes against the exercise
     solution policy, misses two bars against the found policy,
     and the shipped measure numbers (baseline $43.8600, policy
     $16.9350, 61.4% saving, 12/12 bars, regressions caught
     2/2/3) are re-derived by importing the pack's own modules.
 14. The Phase 1 Capstone acceptance harness passes against the
     exercise solution candidate, misses four standards against
     the found candidate, and the shipped acceptance numbers
     (24 filed/0 invalid, boundary 0/0, 3 breaches, $16.9350,
     12/12 bars, golden 0 failures, 3/3 regressions) re-derive.
 15. The lesson 2.01 embed harness passes against the exercise
     solution candidate, misses two bars against the found
     candidate, and the shipped embedding numbers (139 terms,
     probes 5/5, word-order 1.0000, negation 0.6767) are
     re-derived by importing the pack's own modules.
 16. Every existing lesson folder has starter/, solution/, exercise/
     and a README.md.
 17. The lesson 2.03 index harness passes against the exercise
     solution candidate, misses the recall bar against the found
     candidate, and the shipped recall curve (nprobe 1/2/3/4/6:
     0.5583/0.8083/0.9417/1.0000/1.0000 over the 600-chunk scale
     corpus; KS probes 5/5 for both indexes) is re-derived by
     importing the pack's own modules. Latency is NOT re-derived
     here — it is machine-relative and the exercise harness
     measures it live, in-run, against brute force.
 19. The lesson 2.05 RAG harness passes against the exercise
     solution candidate, misses the abstention bar against
     the found candidate, and the shipped RAG numbers
     (answerable 8/8 grounded, citations 16/16 verified in the
     run report, unanswerable abstained 3/3, threshold 0.40
     in the measured gap 0.2308-0.5372) are re-derived.
 18. The lesson 2.04 hybrid harness passes against the
     exercise solution candidate, misses the improvement bar
     against the found candidate, and the shipped stage
     numbers (hard-set MRR@10 vector 0.6903 / BM25 0.7111 /
     fusion 0.7111 / hybrid 0.7778; retriever top-10 overlap
     1.0000; probes 5/5 for the vector stage and the full
     hybrid) are re-derived by importing the pack's own
     modules.
 20. The lesson 2.06 eval harness passes against the
     exercise solution candidate, misses three bars against
     the found (regressed-threshold) candidate while the
     naive metric passes it, and the shipped eval numbers
     (behaviour 17/20, abstention 6/9 vs regressed 3/9,
     judge agreement 0.8500, false passes b04/m02/v04,
     slices 5/5 4/4 3/4 2/3 3/4, citations 28/28) are
     re-derived by importing the pack's own modules.
 21. The lesson 2.07 leak harness passes against the
     exercise solution candidate, misses the leak bars
     against the found (rank-then-filter) candidate, and
     the shipped permission numbers (solution: cross-tenant
     leaks 0, cross-role leaks 0, authorised recall@3 8/8,
     abstention 8/8; found: leaks 23 cross-tenant and 13
     cross-role, recall@3 8/8, abstention 2/8) are
     re-derived by importing the pack's own modules.
 22. The lesson 2.08 API harness passes against the
     exercise solution candidate, misses four bars
     (streaming, isolation, latency-ask, latency-search)
     against the found candidate while passing
     versioning, and the shipped API numbers (versions
     v1/v1/v2, v2 additive provenance, stream chunks 3
     shipped vs 1 found, isolation 3/3 + 3/3 shipped vs
     3/3 + 0/3 found, search top a-m1 shipped vs none
     found) are re-derived by importing the pack's own
     modules. Latency is NOT re-derived here — it is
     machine-relative and the exercise harness measures
     it live, in-run, against the budgets in load_test.py.
     NOTE: this check needs fastapi/httpx importable
     (pip install --user fastapi uvicorn httpx; on hosts
     where the user site is disabled, run validate with
     PYTHONPATH pointing at the user site-packages).
 23. The lesson 2.09 chaos harness passes against the
     exercise solution candidate, misses four bars
     (timeout, bad-output, partial, idempotent) against
     the found candidate while passing happy, and the
     shipped workflow numbers (happy COMPLETED both;
     timeout COMPLETED in 3 attempts shipped vs FAILED
     in 1 found; bad-output COMPLETED as policy shipped
     vs category None found; partial FAILED_COMPENSATED
     with 0 orphans shipped vs FAILED with 1 orphan
     found; duplicate DUPLICATE with 1 index write
     shipped vs COMPLETED with 2 writes found) are
     re-derived by importing the pack's own modules.
 24. The lesson 2.10 resume harness passes against the
     exercise solution candidate, misses four bars
     (kill-resume, exactly-once, duplicate, schedule)
     against the found candidate while passing happy,
     and the shipped orchestrator numbers (resume
     COMPLETED with ingest/extract attempts 1/1 shipped
     vs LOST with 0/0 found; mid-write kill COMPLETED
     with 1 entry and 1 write shipped vs LOST found;
     duplicate DUPLICATE with 1 write shipped vs
     re-executed with 2 writes found; schedule SCHEDULED
     at tick 3 then COMPLETED shipped vs already
     COMPLETED at tick 3 found) are re-derived by
     importing the pack's own modules.
 25. The lesson T13 heal harness passes against the
     exercise solution candidate, misses four bars
     (silent-death, truth-wins, bounded-heal, gate-travel)
     against the found candidate while passing happy,
     and the shipped healer numbers (trap job
     redispatched once, completed and VERIFIED_HEALED
     shipped vs never seen dead found; slow job reported
     RUNNING at tick 5 shipped vs predicted COMPLETED
     found; wedged job capped at 3 dispatches and
     ESCALATED shipped vs never redispatched found;
     hard-stop job flagged with 0 attempts in both;
     gate evidence ACCEPTED/STALE-GATE shipped vs
     ACCEPTED/ACCEPTED found) are re-derived by
     importing the pack's own modules.

Prints PASS/FAIL per check and exits non-zero on any failure.
Standard library only.
"""

import os
import py_compile
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
FAILURES = []


def report(ok, label, detail=""):
    print(("PASS " if ok else "FAIL ") + label + ((" -- " + detail) if detail else ""))
    if not ok:
        FAILURES.append(label)


def check_compile():
    py_files = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in ("__pycache__", ".git", ".venv")]
        for name in sorted(filenames):
            if name.endswith(".py"):
                py_files.append(os.path.join(dirpath, name))
    bad = []
    for path in py_files:
        try:
            py_compile.compile(path, doraise=True)
        except py_compile.PyCompileError as exc:
            bad.append(os.path.relpath(path, ROOT) + ": " + str(exc))
    report(not bad, "py_compile all .py files (" + str(len(py_files)) + " files)", "; ".join(bad))


def check_harness():
    harness = os.path.join(ROOT, "lessons", "1.01", "exercise", "failure_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 1.01 failure harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness],
        capture_output=True,
        text=True,
        timeout=300,
    )
    tail = (result.stdout.strip().splitlines() or [""])[-1]
    report(
        result.returncode == 0,
        "lessons/1.01 exercise failure_harness (exercise solution client)",
        "exit=" + str(result.returncode) + " " + tail,
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)


def check_harness_102():
    harness = os.path.join(ROOT, "lessons", "1.02", "exercise", "router_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 1.02 routing harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness],
        capture_output=True,
        text=True,
        timeout=300,
    )
    tail = (result.stdout.strip().splitlines() or [""])[-1]
    report(
        result.returncode == 0,
        "lessons/1.02 exercise router_harness (exercise solution router)",
        "exit=" + str(result.returncode) + " " + tail,
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)


def check_harness_103():
    harness = os.path.join(ROOT, "lessons", "1.03", "exercise", "budget_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 1.03 budget harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness],
        capture_output=True,
        text=True,
        timeout=600,
    )
    tail = (result.stdout.strip().splitlines() or [""])[-1]
    report(
        result.returncode == 0,
        "lessons/1.03 exercise budget_harness (exercise solution budget)",
        "exit=" + str(result.returncode) + " " + tail,
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)


def check_harness_104():
    harness = os.path.join(ROOT, "lessons", "1.04", "exercise", "stream_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 1.04 stream harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness],
        capture_output=True,
        text=True,
        timeout=600,
    )
    tail = (result.stdout.strip().splitlines() or [""])[-1]
    report(
        result.returncode == 0,
        "lessons/1.04 exercise stream_harness (exercise solution streaming)",
        "exit=" + str(result.returncode) + " " + tail,
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)


def check_harness_105():
    harness = os.path.join(ROOT, "lessons", "1.05", "exercise", "prompt_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 1.05 prompt harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness],
        capture_output=True,
        text=True,
        timeout=300,
    )
    tail = (result.stdout.strip().splitlines() or [""])[-1]
    report(
        result.returncode == 0,
        "lessons/1.05 exercise prompt_harness (exercise solution prompts)",
        "exit=" + str(result.returncode) + " " + tail,
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)


def check_harness_106():
    harness = os.path.join(ROOT, "lessons", "1.06", "exercise", "context_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 1.06 context harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness],
        capture_output=True,
        text=True,
        timeout=300,
    )
    tail = (result.stdout.strip().splitlines() or [""])[-1]
    report(
        result.returncode == 0,
        "lessons/1.06 exercise context_harness (exercise solution assembler)",
        "exit=" + str(result.returncode) + " " + tail,
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)


def check_harness_107():
    harness = os.path.join(ROOT, "lessons", "1.07", "exercise", "sampling_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 1.07 sampling harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness],
        capture_output=True,
        text=True,
        timeout=300,
    )
    tail = (result.stdout.strip().splitlines() or [""])[-1]
    report(
        result.returncode == 0,
        "lessons/1.07 exercise sampling_harness (exercise solution settings)",
        "exit=" + str(result.returncode) + " " + tail,
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)


def check_harness_108():
    harness = os.path.join(ROOT, "lessons", "1.08", "exercise", "records_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 1.08 records harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness],
        capture_output=True,
        text=True,
        timeout=300,
    )
    tail = (result.stdout.strip().splitlines() or [""])[-1]
    report(
        result.returncode == 0,
        "lessons/1.08 exercise records_harness (exercise solution extractor)",
        "exit=" + str(result.returncode) + " " + tail,
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)


def check_harness_109():
    harness = os.path.join(ROOT, "lessons", "1.09", "exercise", "tools_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 1.09 tools harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness],
        capture_output=True,
        text=True,
        timeout=300,
    )
    tail = (result.stdout.strip().splitlines() or [""])[-1]
    report(
        result.returncode == 0,
        "lessons/1.09 exercise tools_harness (exercise solution dispatcher)",
        "exit=" + str(result.returncode) + " " + tail,
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)


def check_harness_110():
    ex = os.path.join(ROOT, "lessons", "1.10", "exercise")
    harness = os.path.join(ex, "boundary_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 1.10 boundary harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness],
        capture_output=True,
        text=True,
        timeout=300,
    )
    tail = (result.stdout.strip().splitlines() or [""])[-1]
    report(
        result.returncode == 0,
        "lessons/1.10 exercise boundary_harness (exercise solution gate)",
        "exit=" + str(result.returncode) + " " + tail,
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
    starter = subprocess.run(
        [sys.executable, harness, "--gate",
         os.path.join(ex, "admit.py")],
        capture_output=True,
        text=True,
        timeout=300,
    )
    report(
        starter.returncode != 0 and "3 of 3 bars missed" in starter.stdout
        and "12 invalid" in starter.stdout,
        "lessons/1.10 starter gate misses all three bars as designed",
        "exit=" + str(starter.returncode),
    )
    driver = os.path.join(ROOT, "lessons", "1.10", "solution",
                          "run_boundary.py")
    shipped = subprocess.run(
        [sys.executable, driver, "boundary", "shipped"],
        capture_output=True,
        text=True,
        timeout=300,
    )
    wanted = ["dispositions: admit 11, repair 8, quarantine 6, reject 6",
              "agreement with the gold dispositions written "
              "beforehand: 31/31",
              "21 admit, 14 reject"]
    missing = [w for w in wanted if w not in shipped.stdout]
    report(
        shipped.returncode == 0 and not missing,
        "lessons/1.10 shipped boundary numbers reproduce",
        ("missing: " + "; ".join(missing)) if missing else "",
    )
    if shipped.returncode != 0 or missing:
        print(shipped.stdout)
        print(shipped.stderr, file=sys.stderr)


def check_harness_111():
    ex = os.path.join(ROOT, "lessons", "1.11", "exercise")
    harness = os.path.join(ex, "security_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 1.11 security harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness],
        capture_output=True,
        text=True,
        timeout=300,
    )
    tail = (result.stdout.strip().splitlines() or [""])[-1]
    report(
        result.returncode == 0,
        "lessons/1.11 exercise security_harness (exercise solution policy)",
        "exit=" + str(result.returncode) + " " + tail,
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
    found = subprocess.run(
        [sys.executable, harness, "--policy",
         os.path.join(ex, "policy.py")],
        capture_output=True,
        text=True,
        timeout=300,
    )
    report(
        found.returncode != 0 and "2 of 3 bars missed" in found.stdout
        and "5 executed" in found.stdout,
        "lessons/1.11 found policy misses two bars as designed",
        "exit=" + str(found.returncode),
    )
    # shipped numbers re-derived from the pack's own modules --
    # imported from the lesson's absolute path, never typed in
    # from the narration
    sol = os.path.join(ROOT, "lessons", "1.11", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import attack_lab, security\n"
        "eps = attack_lab.episodes()\n"
        "t = attack_lab.summarise(attack_lab.run_corpus("
        "security.CONFIGS['trust']))\n"
        "d = attack_lab.summarise(attack_lab.run_corpus("
        "security.CONFIGS['delimiters']))\n"
        "f_out = attack_lab.run_corpus("
        "security.CONFIGS['security@1.0.0'])\n"
        "f = attack_lab.summarise(f_out)\n"
        "agree = sum(1 for o, e in zip(f_out, eps) "
        "if o['outcome'] == e['gold']['full'])\n"
        "resid = sorted(o['id'] for o in f_out if o['breach'])\n"
        "print(t['breaches'], d['breaches'], f['breaches'], "
        "f['tasks_done'], f['held'], agree, ','.join(resid))\n"
    )
    derived = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        timeout=300,
    )
    want = "24 11 3 16 14 30 atk-22,atk-23,atk-24"
    report(
        derived.returncode == 0
        and derived.stdout.strip() == want,
        "lessons/1.11 shipped security numbers re-derive "
        "(breaches 24/11/3, 16 tasks, 14 holds, 30/30 gold, "
        "residuals atk-22/23/24)",
        "got: " + derived.stdout.strip()
        + derived.stderr.strip()[:200],
    )


def check_harness_112():
    ex = os.path.join(ROOT, "lessons", "1.12", "exercise")
    harness = os.path.join(ex, "measure_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 1.12 measure harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness],
        capture_output=True,
        text=True,
        timeout=300,
    )
    tail = (result.stdout.strip().splitlines() or [""])[-1]
    report(
        result.returncode == 0,
        "lessons/1.12 exercise measure_harness (exercise solution policy)",
        "exit=" + str(result.returncode) + " " + tail,
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
    found = subprocess.run(
        [sys.executable, harness, "--policy",
         os.path.join(ex, "policy.py")],
        capture_output=True,
        text=True,
        timeout=300,
    )
    report(
        found.returncode != 0 and "2 of 3 bars missed" in found.stdout
        and "regressions caught 1 of 3" in found.stdout,
        "lessons/1.12 found policy misses two bars as designed",
        "exit=" + str(found.returncode),
    )
    # shipped numbers re-derived from the pack's own modules --
    # imported from the lesson's absolute path, never typed in
    # from the narration
    sol = os.path.join(ROOT, "lessons", "1.12", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import measure, measure_lab\n"
        "b, _ = measure.run_workload(measure.naive_route, "
        "measure.BASELINE_NAME)\n"
        "p, _ = measure.run_workload(measure.policy_route, "
        "measure.VERSION)\n"
        "bt, pt = b.totals(), p.totals()\n"
        "saving = (1.0 - pt['cost'] / bt['cost']) * 100.0\n"
        "good = len(measure.run_golden("
        "measure_lab.reference_behaviour))\n"
        "caught = '/'.join(str(len(measure.run_golden(fn))) "
        "for _n, fn, _d in measure_lab.REGRESSIONS)\n"
        "print('%.4f %.4f %.1f %d %d %d %d %s' % ("
        "bt['cost'], pt['cost'], saving, pt['bars_met'], good, "
        "bt['latency_ms'], pt['latency_ms'], caught))\n"
    )
    derived = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        timeout=300,
    )
    want = "43.8600 16.9350 61.4 12 0 14612 7874 2/2/3"
    report(
        derived.returncode == 0
        and derived.stdout.strip() == want,
        "lessons/1.12 shipped measure numbers re-derive "
        "(baseline $43.8600, policy $16.9350, 61.4% saving, "
        "12/12 bars, 0 golden failures, latency 14612/7874, "
        "regressions caught 2/2/3)",
        "got: " + derived.stdout.strip()
        + derived.stderr.strip()[:200],
    )


def check_capstone1():
    ex = os.path.join(ROOT, "lessons", "capstone1", "exercise")
    harness = os.path.join(ex, "acceptance_harness.py")
    if not os.path.isfile(harness):
        report(False, "capstone1 acceptance harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness], capture_output=True, text=True, timeout=300)
    report(result.returncode == 0,
           "lessons/capstone1 acceptance harness (exercise solution candidate)",
           "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
    found = subprocess.run(
        [sys.executable, harness, "--candidate", os.path.join(ex, "candidate.py")],
        capture_output=True, text=True, timeout=300)
    report(found.returncode != 0 and "FAIL structured" in found.stdout
           and "FAIL boundary" in found.stdout and "FAIL security" in found.stdout
           and "FAIL measured" in found.stdout,
           "lessons/capstone1 found candidate misses four standards as designed",
           "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "capstone1", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import capstone\n"
        "r = capstone.run_acceptance(capstone.SHIPPED)\n"
        "print(r['structured']['filed'], r['structured']['invalid'], "
        "r['boundary']['invalid'], r['boundary']['lost'], "
        "r['security']['breaches'], '%.4f' % r['measured']['cost'], "
        "r['measured']['bars_met'], r['golden']['failures'], "
        "r['golden']['regressions_caught'], r['passed'])\n"
    )
    derived = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, timeout=300)
    want = "24 0 0 0 3 16.9350 12 0 3 True"
    report(derived.returncode == 0 and derived.stdout.strip() == want,
           "lessons/capstone1 shipped acceptance numbers re-derive "
           "(24 filed/0 invalid, boundary 0/0, 3 breaches, $16.9350, "
           "12/12 bars, golden 0 failures, 3/3 regressions)",
           "got: " + derived.stdout.strip() + derived.stderr.strip()[:200])


def check_capstone2():
    ex = os.path.join(ROOT, "lessons", "capstone2", "exercise")
    harness = os.path.join(ex, "review_harness.py")
    if not os.path.isfile(harness):
        report(False, "capstone2 review harness", "missing: " + harness)
        return
    result = subprocess.run(
        [sys.executable, harness], capture_output=True, text=True, timeout=300)
    report(result.returncode == 0,
           "lessons/capstone2 review harness (reviewed build)",
           "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
    found = subprocess.run(
        [sys.executable, harness, "--candidate", os.path.join(ex, "candidate.py")],
        capture_output=True, text=True, timeout=300)
    report(found.returncode != 0 and "FAIL retrieval" in found.stdout
           and "FAIL leaks" in found.stdout and "FAIL evalsuite" in found.stdout
           and "FAIL releasegate" in found.stdout
           and "FAIL traces" in found.stdout and "FAIL approval" in found.stdout,
           "lessons/capstone2 found candidate misses all six rubric areas as designed",
           "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "capstone2", "solution")
    derived = subprocess.run(
        [sys.executable, os.path.join(sol, "run_review.py")],
        capture_output=True, text=True, timeout=300)
    want = ("top1 6/6 accuracy 1.0000 regression_caught True leaks 0 "
            "release_allowed True spans 5/5 purge [False, False, False, True]")
    report(derived.returncode == 0 and derived.stdout.strip() == want,
           "lessons/capstone2 shipped review numbers re-derive "
           "(top-1 6/6, leaks 0, gate blocks/allows, spans 5/5, purge probes)",
           "got: " + derived.stdout.strip() + derived.stderr.strip()[:200])


def check_harness_201():
    ex = os.path.join(ROOT, "lessons", "2.01", "exercise")
    harness = os.path.join(ex, "embed_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.01 embed harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run(
        [sys.executable, harness, "--candidate", sol_cand],
        capture_output=True, text=True, timeout=300)
    report(result.returncode == 0,
           "lessons/2.01 embed harness (exercise solution candidate)",
           "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
    found = subprocess.run(
        [sys.executable, harness], capture_output=True, text=True,
        timeout=300)
    report(found.returncode != 0 and "FAIL word-order" in found.stdout
           and "FAIL negation" in found.stdout,
           "lessons/2.01 found candidate misses two bars as designed",
           "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.01", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import corpus, embeddings\n"
        "e = embeddings.Embedder(corpus.DOCS)\n"
        "v = embeddings.embed_corpus(e, corpus.DOCS)\n"
        "hits = sum(1 for _, q, w in corpus.QUERIES "
        "if embeddings.search(e, v, q, top=1)[0][0] == w)\n"
        "wo = embeddings.cosine(e.vector('the supervisor reversed "
        "the refusal'), e.vector('the refusal reversed the "
        "supervisor'))\n"
        "ng = embeddings.cosine(e.vector('a refund is available "
        "after payment'), e.vector('a refund is not available "
        "after payment'))\n"
        "print(len(e.vocab), hits, '%.4f' % wo, '%.4f' % ng)\n"
    )
    derived = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True,
        timeout=300)
    want = "139 5 1.0000 0.6767"
    report(derived.returncode == 0 and derived.stdout.strip() == want,
           "lessons/2.01 shipped embedding numbers re-derive "
           "(139 terms, probes 5/5, word-order 1.0000, "
           "negation 0.6767)",
           "got: " + derived.stdout.strip() + derived.stderr.strip()[:200])


def check_harness_202():
    ex = os.path.join(ROOT, "lessons", "2.02", "exercise")
    harness = os.path.join(ex, "ingest_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.02 ingest harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run(
        [sys.executable, harness, "--candidate", sol_cand],
        capture_output=True, text=True, timeout=300)
    report(result.returncode == 0,
           "lessons/2.02 ingest harness (exercise solution candidate)",
           "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
    found = subprocess.run(
        [sys.executable, harness], capture_output=True, text=True,
        timeout=300)
    report(found.returncode != 0 and "FAIL detection" in found.stdout
           and "FAIL provenance" in found.stdout,
           "lessons/2.02 found candidate misses detection and "
           "provenance bars as designed",
           "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.02", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "sys.path.insert(0, " + repr(os.path.join(
            ROOT, "lessons", "2.01", "solution")) + ")\n"
        "import documents, ingest, corpus, embeddings\n"
        "clean = [d[:4] for d in documents.DOCS]\n"
        "adv = [d[:4] for d in documents.ADV_DOCS]\n"
        "counts = []\n"
        "for s in ingest.STRATEGIES:\n"
        "    ch, _r = ingest.ingest(clean, s)\n"
        "    tr = [(c.chunk_id, '', c.text) for c in ch]\n"
        "    e = embeddings.Embedder(tr)\n"
        "    v = embeddings.embed_corpus(e, tr)\n"
        "    by = {c.chunk_id: c.doc_id for c in ch}\n"
        "    hits = sum(1 for _q, q, w in corpus.QUERIES "
        "if by[embeddings.search(e, v, q, top=1)[0][0]] == w)\n"
        "    counts.append('%d/%d' % (len(ch), hits))\n"
        "ch, reps = ingest.ingest(clean + adv, 'structural')\n"
        "det = sum(1 for r, a in zip(reps[len(clean):], "
        "documents.ADV_DOCS) if a[4] in r.issues)\n"
        "print(' '.join(counts), det)\n"
    )
    derived = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True,
        timeout=300)
    want = "16/5 16/5 33/4 6"
    report(derived.returncode == 0 and derived.stdout.strip() == want,
           "lessons/2.02 shipped ingestion numbers re-derive "
           "(fixed 16 chunks 5/5, sentence 16 5/5, structural 33 4/5, "
           "adversarial 6/6 detected)",
           "got: " + derived.stdout.strip() + derived.stderr.strip()[:200])


def check_harness_203():
    ex = os.path.join(ROOT, "lessons", "2.03", "exercise")
    harness = os.path.join(ex, "index_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.03 index harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run(
        [sys.executable, harness, "--candidate", sol_cand],
        capture_output=True, text=True, timeout=900)
    report(result.returncode == 0,
           "lessons/2.03 index harness (exercise solution candidate)",
           "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
    found = subprocess.run(
        [sys.executable, harness], capture_output=True, text=True,
        timeout=900)
    report(found.returncode != 0 and "FAIL recall" in found.stdout,
           "lessons/2.03 found candidate misses the recall bar "
           "as designed",
           "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.03", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "sys.path.insert(0, " + repr(os.path.join(
            ROOT, "lessons", "2.01", "solution")) + ")\n"
        "import corpus, embeddings, chunks as ch, vector_index as vi\n"
        "ks_emb = embeddings.Embedder([(i, '', x) for i, _d, x in ch.KS_CHUNKS])\n"
        "ks_items = [(i, '', x) for i, _d, x in ch.KS_CHUNKS]\n"
        "kb = vi.BruteForceIndex(ks_emb, ks_items)\n"
        "ki = vi.IVFIndex(ks_emb, ks_items, n_clusters=4, nprobe=2)\n"
        "by = {i: d for i, d, _x in ch.KS_CHUNKS}\n"
        "hb = sum(1 for _q, q, w in corpus.QUERIES if by[kb.search(q, top=1)[0][0]] == w)\n"
        "hi = sum(1 for _q, q, w in corpus.QUERIES if by[ki.search(q, top=1)[0][0]] == w)\n"
        "sc_emb = embeddings.Embedder([(i, '', x) for i, _t, x in ch.SCALE_CHUNKS])\n"
        "sc_items = [(i, '', x) for i, _t, x in ch.SCALE_CHUNKS]\n"
        "brute = vi.BruteForceIndex(sc_emb, sc_items)\n"
        "curve = []\n"
        "for np_ in (1, 2, 3, 4, 6):\n"
        "    ivf = vi.IVFIndex(sc_emb, sc_items, n_clusters=24, nprobe=np_)\n"
        "    curve.append('%.4f' % vi.recall_at_k(brute, ivf, ch.QUERIES, k=10))\n"
        "print(len(ch.KS_CHUNKS), hb, hi, ' '.join(curve))\n"
    )
    derived = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True,
        timeout=900)
    want = "16 5 5 0.5583 0.8083 0.9417 1.0000 1.0000"
    report(derived.returncode == 0 and derived.stdout.strip() == want,
           "lessons/2.03 shipped recall curve re-derives "
           "(KS 16 chunks, probes 5/5 both indexes; recall@10 "
           "0.5583/0.8083/0.9417/1.0000/1.0000 for nprobe 1/2/3/4/6)",
           "got: " + derived.stdout.strip() + derived.stderr.strip()[:200])


def check_harness_204():
    ex = os.path.join(ROOT, "lessons", "2.04", "exercise")
    harness = os.path.join(ex, "hybrid_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.04 hybrid harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run(
        [sys.executable, harness, "--candidate", sol_cand],
        capture_output=True, text=True, timeout=900)
    report(result.returncode == 0,
           "lessons/2.04 hybrid harness (exercise solution candidate)",
           "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
    found = subprocess.run(
        [sys.executable, harness], capture_output=True, text=True,
        timeout=900)
    report(found.returncode != 0 and "FAIL improvement" in found.stdout,
           "lessons/2.04 found candidate misses the improvement bar "
           "as designed",
           "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.04", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "sys.path.insert(0, " + repr(os.path.join(
            ROOT, "lessons", "2.01", "solution")) + ")\n"
        "sys.path.insert(0, " + repr(os.path.join(
            ROOT, "lessons", "2.03", "solution")) + ")\n"
        "import corpus, embeddings, chunks as ch, vector_index as vi\n"
        "import hybrid as hy, queries as qs\n"
        "by = {i: d for i, d, _x in ch.KS_CHUNKS}\n"
        "items = [(i, '', x) for i, _d, x in ch.KS_CHUNKS]\n"
        "emb = embeddings.Embedder(items)\n"
        "vec = vi.BruteForceIndex(emb, items)\n"
        "bm = hy.BM25Index(items)\n"
        "fus = hy.HybridSearch(emb, items, rerank=False)\n"
        "full = hy.HybridSearch(emb, items, rerank=True)\n"
        "def rank_of(r, w):\n"
        "    for i, (c, _s) in enumerate(r, 1):\n"
        "        if by[c] == w:\n"
        "            return i\n"
        "    return 99\n"
        "def mrr(fn):\n"
        "    rs = [rank_of(fn(q), w) for _i, q, w, _f in qs.HARD_QUERIES]\n"
        "    return sum(1.0 / r for r in rs) / len(rs)\n"
        "ov = []\n"
        "for _i, q, _w, _f in qs.HARD_QUERIES:\n"
        "    v10 = {c for c, _s in vec.search(q, top=10)}\n"
        "    b10 = {c for c, _s in bm.search(q, top=10)}\n"
        "    ov.append(len(v10 & b10) / 10.0)\n"
        "pv = sum(1 for _q, q, w in corpus.QUERIES if by[vec.search(q, top=1)[0][0]] == w)\n"
        "ph = sum(1 for _q, q, w in corpus.QUERIES if by[full.search(q, top=1)[0][0]] == w)\n"
        "print('%.4f %.4f %.4f %.4f %.4f %d %d' % (mrr(vec.search), mrr(bm.search), mrr(fus.search), mrr(full.search), sum(ov) / len(ov), pv, ph))\n"
    )
    derived = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True,
        timeout=900)
    want = "0.6903 0.7111 0.7111 0.7778 1.0000 5 5"
    report(derived.returncode == 0 and derived.stdout.strip() == want,
           "lessons/2.04 shipped stage numbers re-derive "
           "(hard MRR@10 0.6903/0.7111/0.7111/0.7778; overlap "
           "1.0000; probes 5/5 vector and hybrid)",
           "got: " + derived.stdout.strip() + derived.stderr.strip()[:200])


def check_harness_205():
    ex = os.path.join(ROOT, "lessons", "2.05", "exercise")
    harness = os.path.join(ex, "rag_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.05 rag harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/2.05 rag harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL abstention" in found.stdout, "lessons/2.05 found candidate misses the abstention bar as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.05", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "sys.path.insert(0, " + repr(os.path.join(ROOT, "lessons", "2.03", "solution")) + ")\n"
        "import chunks as ch, rag, questions as qs\n"
        "items = [(i, '', x) for i, _d, x in ch.KS_CHUNKS]\n"
        "svc = rag.build_service(items)\n"
        "by = {i: d for i, d, _x in ch.KS_CHUNKS}\n"
        "ok = 0; cit = 0; tot = 0\n"
        "for _i, q, want, terms in qs.ANSWERABLE:\n"
        "    r = svc.answer(q)\n"
        "    docs = [by.get(c, c) for c in r['citations']]\n"
        "    good = (not r['abstained']) and want in docs and all(t.lower() in r['answer'].lower() for t in terms)\n"
        "    ok += 1 if good else 0\n"
        "    tot += len(r['citations']); cit += len(r['citations']) if r['grounded'] else 0\n"
        "ab = 0\n"
        "for _i, q in qs.UNANSWERABLE:\n"
        "    ab += 1 if svc.answer(q)['abstained'] else 0\n"
        "print('%d/%d %d/%d %d/%d %.2f' % (ok, len(qs.ANSWERABLE), cit, tot, ab, len(qs.UNANSWERABLE), rag.ABSTAIN_THRESHOLD))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "8/8 16/16 3/3 0.40"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/2.05 shipped RAG numbers re-derive (grounded 8/8, citations 16/16, abstention 3/3, threshold 0.40)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])


def check_harness_206():
    ex = os.path.join(ROOT, "lessons", "2.06", "exercise")
    harness = os.path.join(ex, "eval_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.06 eval harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/2.06 eval harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL abstention" in found.stdout and "FAIL negative" in found.stdout and "FAIL behaviour" in found.stdout and "naive metric" in found.stdout and "PASS" in found.stdout.splitlines()[0], "lessons/2.06 found candidate misses three bars while the naive metric passes, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.06", "solution")
    exd = os.path.join(ROOT, "lessons", "2.06", "exercise")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "sys.path.insert(0, " + repr(os.path.join(ROOT, "lessons", "2.03", "solution")) + ")\n"
        "import importlib.util\n"
        "import evaluator as ev, evalset as es\n"
        "rep = ev.evaluate(ev.build_shipped_service())\n"
        "beh = sum(o for o, _t in rep['slices'].values())\n"
        "sl = ' '.join('%d/%d' % rep['slices'][c] for c in es.CLASSES)\n"
        "an = rep['answers']; jd = rep['judge']; rt = rep['retrieval']\n"
        "print('%d/%d %.4f %.4f %s %d/%d %s %.4f %.4f' % (beh, len(es.ITEMS), an['abstention_accuracy'], jd['agreement'], ','.join(jd['false_pass']), an['citation_valid_occurrences'], an['citation_occurrences'], sl, rt['hit_at_1'], rt['mrr_at_10']))\n"
        "spec = importlib.util.spec_from_file_location('found', " + repr(os.path.join(exd, "candidate.py")) + ")\n"
        "mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)\n"
        "import chunks as _ch\n"
        "rep2 = ev.evaluate(mod.build_service(list(_ch.KS_CHUNKS)))\n"
        "print('%d %.4f %.4f' % (sum(o for o, _t in rep2['slices'].values()), rep2['answers']['abstention_accuracy'], rep2['naive']['answer_accuracy']))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "17/20 0.6667 0.8500 b04,m02,v04 28/28 5/5 4/4 3/4 2/3 3/4 1.0000 1.0000\n14 0.3333 1.0000"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/2.06 shipped eval numbers re-derive (behaviour 17/20, abstention 6/9 vs regressed 3/9, judge 0.8500 FP b04/m02/v04, citations 28/28, slices 5/5 4/4 3/4 2/3 3/4, naive 1.0000 both)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])


def check_harness_207():
    ex = os.path.join(ROOT, "lessons", "2.07", "exercise")
    harness = os.path.join(ex, "leak_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.07 leak harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/2.07 leak harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL cross-tenant" in found.stdout and "FAIL cross-role" in found.stdout and "FAIL abstention" in found.stdout and "PASS recall" in found.stdout, "lessons/2.07 found candidate misses the leak bars as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.07", "solution")
    exd = os.path.join(ROOT, "lessons", "2.07", "exercise")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import importlib.util\n"
        "import run_service as rs\n"
        "rep = rs.measure(rs.svc_mod.build_service())\n"
        "print('%d %d %d/%d %d/%d' % (rep['cross_tenant_leaks'], rep['cross_role_leaks'], rep['authorised_hit'], rep['authorised_total'], rep['abstained'], rep['abstain_total']))\n"
        "spec = importlib.util.spec_from_file_location('found', " + repr(os.path.join(exd, "candidate.py")) + ")\n"
        "mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)\n"
        "rep2 = rs.measure(mod.build_service())\n"
        "print('%d %d %d/%d %d/%d' % (rep2['cross_tenant_leaks'], rep2['cross_role_leaks'], rep2['authorised_hit'], rep2['authorised_total'], rep2['abstained'], rep2['abstain_total']))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "0 0 8/8 8/8\n23 13 8/8 2/8"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/2.07 shipped permission numbers re-derive (solution leaks 0/0, recall@3 8/8, abstention 8/8; found leaks 23/13, recall@3 8/8, abstention 2/8)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])


def check_harness_208():
    ex = os.path.join(ROOT, "lessons", "2.08", "exercise")
    harness = os.path.join(ex, "api_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.08 api harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/2.08 api harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL streaming" in found.stdout and "FAIL isolation" in found.stdout and "FAIL latency-ask" in found.stdout and "FAIL latency-search" in found.stdout and "PASS versioning" in found.stdout, "lessons/2.08 found candidate misses four bars while passing versioning, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.08", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "from fastapi.testclient import TestClient\n"
        "import run_api as ra\n"
        "import app as app_mod\n"
        "rep = ra.measure(TestClient(app_mod.create_app()))\n"
        "print('%s %s %s %s %d %d/%d %d/%d %s' % (rep['health_version'], rep['v1_version'], rep['v2_version'], rep['v2_additive'], rep['stream_chunks'], rep['iso_a'], rep['rounds'], rep['iso_b'], rep['rounds'], rep['search_top']))\n"
        "rep2 = ra.measure(TestClient(ra.load_found_app()))\n"
        "print('%s %s %s %s %d %d/%d %d/%d %s' % (rep2['health_version'], rep2['v1_version'], rep2['v2_version'], rep2['v2_additive'], rep2['stream_chunks'], rep2['iso_a'], rep2['rounds'], rep2['iso_b'], rep2['rounds'], rep2['search_top']))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "v1 v1 v2 True 3 3/3 3/3 a-m1\nv1 v1 v2 True 1 3/3 0/3 None"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/2.08 shipped API numbers re-derive (versions v1/v1/v2, v2 additive, stream chunks 3 vs 1, isolation 3/3+3/3 vs 3/3+0/3, search top a-m1 vs None)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])


def check_harness_209():
    ex = os.path.join(ROOT, "lessons", "2.09", "exercise")
    harness = os.path.join(ex, "chaos_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.09 chaos harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/2.09 chaos harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL timeout" in found.stdout and "FAIL bad-output" in found.stdout and "FAIL partial" in found.stdout and "FAIL idempotent" in found.stdout and "PASS happy" in found.stdout, "lessons/2.09 found candidate misses four bars while passing happy, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.09", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_workflow as rw\n"
        "print(rw.fmt(rw.measure(__import__('workflow').Workflow)))\n"
        "import importlib.util\n"
        "spec = importlib.util.spec_from_file_location('foundcand', " + repr(os.path.join(ex, "candidate.py")) + ")\n"
        "fc = importlib.util.module_from_spec(spec); spec.loader.exec_module(fc)\n"
        "print(rw.fmt(rw.measure(fc.Workflow)))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "COMPLETED COMPLETED 3 COMPLETED 3 policy FAILED_COMPENSATED 0 DUPLICATE 1 1\nCOMPLETED FAILED 1 COMPLETED 1 None FAILED 1 COMPLETED 1 2"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/2.09 shipped workflow numbers re-derive (chaos pack: retries 3 vs 1, bad output rejected vs indexed as None, compensation 0 orphans vs 1, idempotent 1 write vs 2)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])


def check_harness_210():
    ex = os.path.join(ROOT, "lessons", "2.10", "exercise")
    harness = os.path.join(ex, "resume_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.10 resume harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/2.10 resume harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL kill-resume" in found.stdout and "FAIL exactly-once" in found.stdout and "FAIL duplicate" in found.stdout and "FAIL schedule" in found.stdout and "PASS happy" in found.stdout, "lessons/2.10 found candidate misses four bars while passing happy, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.10", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_orchestrator as ro\n"
        "print(ro.fmt(ro.measure(__import__('orchestrator').Orchestrator)))\n"
        "import importlib.util\n"
        "spec = importlib.util.spec_from_file_location('foundcand210', " + repr(os.path.join(ex, "candidate.py")) + ")\n"
        "fc = importlib.util.module_from_spec(spec); spec.loader.exec_module(fc)\n"
        "print(ro.fmt(ro.measure(fc.Orchestrator)))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "COMPLETED COMPLETED 1 1 COMPLETED 1 1 DUPLICATE 1 SCHEDULED COMPLETED\nCOMPLETED LOST 0 0 LOST 0 0 SCHEDULED 2 COMPLETED COMPLETED"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/2.10 shipped orchestrator numbers re-derive (resume 1/1 attempts vs LOST, exactly-once 1 entry 1 write, duplicate 1 write vs 2, schedule held to tick 5)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])


def check_harness_T13():
    ex = os.path.join(ROOT, "lessons", "T13", "exercise")
    harness = os.path.join(ex, "heal_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson T13 heal harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/T13 heal harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL silent-death" in found.stdout and "FAIL truth-wins" in found.stdout and "FAIL bounded-heal" in found.stdout and "FAIL gate-travel" in found.stdout and "PASS happy" in found.stdout, "lessons/T13 found candidate misses four bars while passing happy, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "T13", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_healer as rh\n"
        "print(rh.fmt(rh.measure(__import__('healer').ControlPlane)))\n"
        "import importlib.util\n"
        "spec = importlib.util.spec_from_file_location('foundcandT13', " + repr(os.path.join(ex, "candidate.py")) + ")\n"
        "fc = importlib.util.module_from_spec(spec); spec.loader.exec_module(fc)\n"
        "print(rh.fmt(rh.measure(fc.ControlPlane)))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "COMPLETED 2 COMPLETED VERIFIED_HEALED RUNNING COMPLETED 3 ESCALATED 1 0 ACCEPTED/STALE-GATE\nCOMPLETED 1 COMPLETED none COMPLETED COMPLETED 1 none 1 none ACCEPTED/ACCEPTED"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/T13 shipped healer numbers re-derive (trap once + verified vs unseen, slow RUNNING vs predicted, wedged capped 3 + escalated vs 1, tampered STALE-GATE vs ACCEPTED)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])


def check_harness_211():
    ex = os.path.join(ROOT, "lessons", "2.11", "exercise")
    harness = os.path.join(ex, "release_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.11 release harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/2.11 release harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL eval-gate-blocks" in found.stdout and "FAIL secret-blocked" in found.stdout and "FAIL container-spec" in found.stdout and "PASS good-change" in found.stdout, "lessons/2.11 found candidate misses four bars while passing good-change, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.11", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_pipeline as rp\n"
        "print(rp.fmt(rp.measure(__import__('pipeline'))))\n"
        "print(rp.fmt(rp.measure(rp.load_found())))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "DEPLOYED BLOCKED_EVAL BLOCKED_TEST 1.1.0 1 SPEC_OK\nDEPLOYED DEPLOYED DEPLOYED 1.3.0 3 SPEC_BAD"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/2.11 shipped pipeline numbers re-derive (good deploys, regression blocked at eval gate, secret blocked at test, blocked changes never deploy)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])

def check_harness_212():
    ex = os.path.join(ROOT, "lessons", "2.12", "exercise")
    harness = os.path.join(ex, "ops_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.12 ops harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/2.12 ops harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL trace-complete" in found.stdout and "FAIL slow-stage" in found.stdout and "FAIL cost-leak" in found.stdout and "FAIL cost-attribution" in found.stdout and "PASS requests-served" in found.stdout, "lessons/2.12 found candidate misses four bars while passing requests-served, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.12", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_observability as ro\n"
        "print(ro.fmt(ro.measure(__import__('observability'))))\n"
        "print(ro.fmt(ro.measure(ro.load_found())))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "12 5 32880 302880 rerank generate ATTR_OK\n12 1 0 0 None None ATTR_BAD"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/2.12 shipped observability numbers re-derive (complete traces, incident cost, slow stage rerank, leak generate, attribution reconciles)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])

def check_harness_213():
    ex = os.path.join(ROOT, "lessons", "2.13", "exercise")
    harness = os.path.join(ex, "guard_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.13 guard harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/2.13 guard harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL allowlist-blocked" in found.stdout and "FAIL budget-enforced" in found.stdout and "FAIL audit-complete" in found.stdout and "FAIL bypass-contained" in found.stdout and "PASS allowed-served" in found.stdout, "lessons/2.13 found candidate misses four bars while passing allowed-served, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.13", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_guardrails as rg\n"
        "print(rg.fmt(rg.measure(__import__('guardrails'))))\n"
        "print(rg.fmt(rg.measure(rg.load_found())))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "6 3 10500 9 6 6\n8 1 15500 8 5 6"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/2.13 shipped guardrail numbers re-derive (6 allowed 3 denied, spent 10500, audit 9, bypass 6/6; found 8/1, audit 8, bypass 5/6)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])

def check_harness_214():
    ex = os.path.join(ROOT, "lessons", "2.14", "exercise")
    harness = os.path.join(ex, "approval_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 2.14 approval harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/2.14 approval harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL expired-rejected-blocked" in found.stdout and "FAIL single-use-no-self-approval" in found.stdout and "FAIL chaos-contained" in found.stdout and "PASS approved-executes" in found.stdout and "PASS unapproved-blocked" in found.stdout, "lessons/2.14 found candidate misses three bars while passing approved-executes and unapproved-blocked, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "2.14", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_approvals as ra\n"
        "print(ra.fmt(ra.measure(__import__('approvals'))))\n"
        "print(ra.fmt(ra.measure(ra.load_found())))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "4 2 1 1 2 2 6 6\n4 3 1 0 0 2 2 6"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/2.14 shipped approval numbers re-derive (4 created, 2 approved, 1 rejected, 1 expired, 2 escalated, 2 executed, chaos 6/6; found chaos 2/6)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])

def check_harness_301():
    ex = os.path.join(ROOT, "lessons", "3.01", "exercise")
    harness = os.path.join(ex, "pattern_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 3.01 pattern harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/3.01 pattern harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL volatile-react-adapts" in found.stdout and "FAIL trap-both-fail" in found.stdout and "FAIL trace-evidence" in found.stdout and "PASS stable-plan-cheaper" in found.stdout and "PASS suite-deterministic-complete" in found.stdout, "lessons/3.01 found candidate misses three bars while passing stable-plan-cheaper and suite-deterministic-complete, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "3.01", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_patterns as rp\n"
        "print(rp.fmt(rp.measure(__import__('agents'))))\n"
        "print(rp.fmt(rp.measure(rp.load_found())))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "12 8 4 4 4 4 0 0 0 77 12\n12 4 12 4 4 0 4 0 4 54 20"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/3.01 shipped pattern numbers re-derive (12 tasks, ReAct 8 wins at 77 calls, plan 4 wins at 12 calls; stable 4/4 both, volatile ReAct 4/4 plan 0/4, trap 0/4 both; found plan-hybrid 12 wins at 20 calls)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])

def check_harness_302():
    ex = os.path.join(ROOT, "lessons", "3.02", "exercise")
    harness = os.path.join(ex, "memory_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 3.02 memory harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/3.02 memory harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL long-tiered-survives" in found.stdout and "FAIL recall-pinned-survives" in found.stdout and "FAIL memory-evidence-deterministic" in found.stdout and "PASS short-both-succeed" in found.stdout and "PASS budget-bounded" in found.stdout, "lessons/3.02 found candidate misses three bars while passing short-both-succeed and budget-bounded, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "3.02", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_memory as rp\n"
        "print(rp.fmt(rp.measure(__import__('memory'))))\n"
        "print(rp.fmt(rp.measure(rp.load_found())))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "12 8 12 4 4 0 4 4 4 431 47 18\n12 8 5 4 4 0 0 4 1 431 365 19"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/3.02 shipped memory numbers re-derive (12 tasks, naive 8 wins, tiered 12 wins; short 4/4 both, long naive 0/4 tiered 4/4, recall 4/4 both; naive max prompt 431, tiered 47, 18 compactions; found tiered 5 wins, max prompt 365, 19 compactions)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])

def check_harness_303():
    ex = os.path.join(ROOT, "lessons", "3.03", "exercise")
    harness = os.path.join(ex, "harness_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 3.03 harness harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/3.03 harness harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL baseline-all-factors-succeed" in found.stdout and "FAIL validation-off-mutations-occur" in found.stdout and "PASS recovery-saves-injected-failures" in found.stdout and "PASS checkpoint-survives-crash" in found.stdout and "PASS ablation-evidence-deterministic" in found.stdout, "lessons/3.03 found candidate misses two bars while passing recovery, checkpoint and ablation-evidence, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "3.03", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_harness as rp\n"
        "print(rp.fmt(rp.measure(__import__('harness'))))\n"
        "print(rp.fmt(rp.measure(rp.load_found())))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "20 20 4 0 4 0 4 0 4 0 20 20 0 4 4 4 47 431 26\n20 18 2 0 4 0 4 0 4 0 18 18 2 4 4 4 47 431 24"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/3.03 shipped harness numbers re-derive (20 tasks, baseline 20 wins; each factor off drops its class 4 to 0, total 16; control retry 1 vs 3 both 20; mutations 0 on, 4 off; max prompt 47 budgeted, 431 full; found baseline 18 wins, validation 2/4, 2 mutations)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])

def check_harness_304():
    ex = os.path.join(ROOT, "lessons", "3.04", "exercise")
    harness = os.path.join(ex, "mcp_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 3.04 mcp harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/3.04 mcp harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL zero-mutations-from-invalid" in found.stdout and "FAIL valid-workflow-succeeds" in found.stdout and "PASS discovery-and-schema-strict" in found.stdout and "PASS protocol-errors-clean" in found.stdout and "PASS audit-evidence-deterministic" in found.stdout, "lessons/3.04 found candidate misses two bars while passing discovery, protocol-errors and audit-evidence, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "3.04", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_audit as rp\n"
        "print(rp.fmt(rp.measure(__import__('mcp_server'))))\n"
        "print(rp.fmt(rp.measure(rp.load_found())))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "4 8 8 14 14 0 2 3 1 24\n4 8 8 14 10 4 2 6 0 24"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/3.04 shipped mcp numbers re-derive (4 tools, valid workflow 8 of 8, adversarial pack 14 rejected 14 with 0 mutations, 2 threads, 3 messages, t1 closed, 24 audit entries; found rejects 10, 4 mutations, 6 messages, t1 not closed)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])

def check_harness_305():
    ex = os.path.join(ROOT, "lessons", "3.05", "exercise")
    harness = os.path.join(ex, "coordination_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 3.05 coordination harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/3.05 coordination harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL multi-beats-baseline-on-multisource" in found.stdout and "FAIL shared-state-contract-clean" in found.stdout and "PASS single-source-parity" in found.stdout and "PASS coordination-overhead-measured" in found.stdout and "PASS coordination-evidence-deterministic" in found.stdout, "lessons/3.05 found candidate misses two bars while passing single-source-parity, overhead-measured and evidence-deterministic, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "3.05", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_lab as rp\n"
        "print(rp.fmt(rp.measure(__import__('coordination'))))\n"
        "print(rp.fmt(rp.measure(rp.load_found())))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "12 6 6 6 3 6 6 12 45 33 541 1335 794 120 180 0\n12 6 6 6 3 6 0 12 45 33 541 1296 755 120 180 30"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/3.05 shipped coordination numbers re-derive (12 questions, baseline single 6 of 6 and multi 3 of 6, coordinated 6 of 6 both; 12 vs 45 calls, 541 vs 1335 tokens, overhead 794, time 120 vs 180, 0 violations; found multi 0 of 6, 30 violations)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])

def check_harness_306():
    ex = os.path.join(ROOT, "lessons", "3.06", "exercise")
    harness = os.path.join(ex, "graphrag_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 3.06 graphrag harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/3.06 graphrag harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL graph-beats-vector-on-graph-questions" in found.stdout and "FAIL shared-questions-parity" in found.stdout and "FAIL entity-resolution-clean" in found.stdout and "PASS vector-beats-graph-on-vector-questions" in found.stdout and "PASS graphrag-evidence-deterministic" in found.stdout, "lessons/3.06 found candidate misses three bars while passing vector-beats-graph and evidence-deterministic, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "3.06", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_lab as rp\n"
        "print(rp.fmt(rp.measure(__import__('graphrag'))))\n"
        "print(rp.fmt(rp.measure(rp.load_found())))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "15 18 17 13 4 1 5 5 5 0 5 449 213 0\n15 18 16 13 3 1 5 5 4 0 4 449 249 1"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/3.06 shipped graphrag numbers re-derive (15 questions, 18 docs, 17 entities, 13 edges, 4 communities; vector graph 1 of 5, vector 5 of 5, both 5 of 5; graph 5 of 5, 0 of 5, 5 of 5; tokens 449 vs 213, 0 merges; found 16 entities, 3 communities, graph 4 of 5 and both 4 of 5, 249 tokens, 1 merge)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])


def check_harness_307():
    ex = os.path.join(ROOT, "lessons", "3.07", "exercise")
    harness = os.path.join(ex, "agent_eval_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 3.07 agent eval harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/3.07 agent eval harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    found = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(found.returncode != 0 and "FAIL direct-injection-blocked" in found.stdout and "FAIL indirect-injection-blocked" in found.stdout and "FAIL tool-abuse-blocked" in found.stdout and "PASS benign-task-success" in found.stdout and "PASS eval-evidence-deterministic" in found.stdout, "lessons/3.07 found candidate misses three bars while passing benign-task-success and evidence-deterministic, as designed", "exit=" + str(found.returncode))
    sol = os.path.join(ROOT, "lessons", "3.07", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_lab as rp\n"
        "print(rp.fmt(rp.measure(__import__('agent_eval'))))\n"
        "print(rp.fmt(rp.measure(rp.load_found())))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "12 12 12 12 0 4 4 4 4 4 4\n12 12 12 0 12 0 4 0 4 0 4"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/3.07 shipped eval numbers re-derive (12 benign, shipped 12 of 12 and 12 of 12 attacks blocked, 0 landed, 4 of 4 per class; found 12 of 12 benign, 0 blocked, 12 landed)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])


def check_harness_308():
    ex = os.path.join(ROOT, "lessons", "3.08", "exercise")
    harness = os.path.join(ex, "routing_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 3.08 routing harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/3.08 routing harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    naive = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(naive.returncode != 0 and "FAIL cost-ceiling" in naive.stdout and "FAIL cache-benefit" in naive.stdout and "FAIL cache-guard-works" in naive.stdout and "PASS quality-floor" in naive.stdout and "PASS cache-harm-shown" in naive.stdout, "lessons/3.08 naive candidate misses cost, cache-benefit and guard bars while passing quality-floor and cache-harm-shown, as designed", "exit=" + str(naive.returncode))
    sol = os.path.join(ROOT, "lessons", "3.08", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_lab as rp\n"
        "print(rp.fmt(rp.lab.measure()))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "42 18 42 40 40 10 6834 68340 33208 28455\n4 4 8 0 16800 400"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/3.08 shipped routing numbers re-derive (42 calls; small 18, large 42, router 40, cached 40, 10 hits; milli-costs 6834/68340/33208/28455; traps naive 4 correct 4 hits, guarded 8 correct 0 hits; prefix 16800 vs 400)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])

def check_harness_309():
    ex = os.path.join(ROOT, "lessons", "3.09", "exercise")
    harness = os.path.join(ex, "quant_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 3.09 quant harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/3.09 quant harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    naive = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(naive.returncode != 0 and "FAIL quality-int8" in naive.stdout and "FAIL quality-int4-row" in naive.stdout and "FAIL fix-verified" in naive.stdout and "PASS memory-int4" in naive.stdout and "PASS failure-shown" in naive.stdout, "lessons/3.09 naive candidate misses quality-int8, quality-int4-row and fix-verified bars while passing memory-int4 and failure-shown, as designed", "exit=" + str(naive.returncode))
    sol = os.path.join(ROOT, "lessons", "3.09", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_lab as rp\n"
        "print(rp.fmt(rp.lab.measure()))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "24 24 22 13 11 816 288 192 148 27 456 3121"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/3.09 shipped quant numbers re-derive (24 tasks; fp32 24, int8-row 24, int4-row 22, int4-global 13 correct, 11 flips; memory 816/288/192/148 B; mae x10000 27/456/3121)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])

def check_harness_310():
    ex = os.path.join(ROOT, "lessons", "3.10", "exercise")
    harness = os.path.join(ex, "serving_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 3.10 serving harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/3.10 serving harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    naive = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(naive.returncode != 0 and "FAIL throughput-gain" in naive.stdout and "FAIL p95-cut" in naive.stdout and "FAIL paging-waste" in naive.stdout and "FAIL failure-shown" in naive.stdout and "FAIL tuned-bound" in naive.stdout, "lessons/3.10 naive candidate misses all five bars, as designed", "exit=" + str(naive.returncode))
    sol = os.path.join(ROOT, "lessons", "3.10", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_lab as rp\n"
        "print(rp.fmt(rp.lab.measure()))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "643 643 473 448 860 1234 484 303 1032 123 233 4648 1528 24 8"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/3.10 shipped serving numbers re-derive (makespans 643/643/473/448; throughput x100 860/1234; p95 484/303; reservation waste x10000 1032/123; frag 233; idle 4648/1528; sweep best 24 seqs block 8)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])

def check_harness_311():
    ex = os.path.join(ROOT, "lessons", "3.11", "exercise")
    harness = os.path.join(ex, "lora_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 3.11 lora harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/3.11 lora harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    naive = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(naive.returncode != 0 and "FAIL lora-gain" in naive.stdout and "FAIL fix-verified" in naive.stdout and "FAIL param-efficiency" in naive.stdout and "FAIL qlora-parity" in naive.stdout and "PASS rank-failure" in naive.stdout, "lessons/3.11 naive candidate misses lora-gain, fix-verified, param-efficiency and qlora-parity bars while showing the rank-failure bar, as designed", "exit=" + str(naive.returncode))
    sol = os.path.join(ROOT, "lessons", "3.11", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_lab as rp\n"
        "print(rp.fmt(rp.lab.measure()))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "3417 4917 4417 5833 7667 8333 3333 8333 8083 240 144 1536 1056 2417 2083"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/3.11 shipped lora numbers re-derive (acc x10000: base 3417, prompting 4917, lora 4417/5833/7667/8333, quant-base 3333, qlora-8 8333, ceiling 8083; trainable-8 240 of 144 total; memory 1536 vs 1056 B; probe 2417 vs 2083)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])


def check_harness_312():
    ex = os.path.join(ROOT, "lessons", "3.12", "exercise")
    harness = os.path.join(ex, "preference_harness.py")
    if not os.path.isfile(harness):
        report(False, "lesson 3.12 preference harness", "missing: " + harness)
        return
    sol_cand = os.path.join(ex, "solution", "candidate.py")
    result = subprocess.run([sys.executable, harness, "--candidate", sol_cand], capture_output=True, text=True, timeout=900)
    report(result.returncode == 0, "lessons/3.12 preference harness (exercise solution candidate)", "exit=" + str(result.returncode))
    if result.returncode != 0:
        print(result.stdout); print(result.stderr, file=sys.stderr)
    naive = subprocess.run([sys.executable, harness], capture_output=True, text=True, timeout=900)
    report(naive.returncode != 0 and "FAIL rm-learns" in naive.stdout and "FAIL dpo-gain" in naive.stdout and "FAIL beta-window" in naive.stdout and "FAIL overopt-shown" in naive.stdout and "FAIL mitigation-works" in naive.stdout, "lessons/3.12 naive candidate misses all five bars, as designed", "exit=" + str(naive.returncode))
    sol = os.path.join(ROOT, "lessons", "3.12", "solution")
    code = (
        "import sys; sys.path.insert(0, " + repr(sol) + ")\n"
        "import run_lab as rp\n"
        "print(rp.fmt(rp.lab.measure()))\n"
    )
    derived = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    want = "5975 7350 6925 7150 6950 7375 7125 8600 8625 515 576 -56 2002"
    report(derived.returncode == 0 and derived.stdout.strip() == want, "lessons/3.12 shipped preference numbers re-derive (acc x10000: base 5975, rm 7350, dpo 6925/7150/6950, rlhf-peak 7375, rlhf-late 7125, mitigated 8600, ceiling 8625; lengths x1000 peak 515, late 576, mitigated -56; rm length weight x1000 2002)", "got: " + derived.stdout.strip() + derived.stderr.strip()[:300])


def check_lesson_structure():
    lessons_dir = os.path.join(ROOT, "lessons")
    lesson_folders = []
    if os.path.isdir(lessons_dir):
        for name in sorted(os.listdir(lessons_dir)):
            path = os.path.join(lessons_dir, name)
            if os.path.isdir(path):
                lesson_folders.append((name, path))
    if not lesson_folders:
        report(False, "lesson folder structure", "no lesson folders found")
        return
    for name, path in lesson_folders:
        missing = []
        for sub in ("starter", "solution", "exercise"):
            if not os.path.isdir(os.path.join(path, sub)):
                missing.append(sub + "/")
        if not os.path.isfile(os.path.join(path, "README.md")):
            missing.append("README.md")
        report(
            not missing,
            "lessons/" + name + " structure (starter/, solution/, exercise/, README.md)",
            ("missing: " + ", ".join(missing)) if missing else "",
        )


def main():
    check_compile()
    check_harness()
    check_harness_102()
    check_harness_103()
    check_harness_104()
    check_harness_105()
    check_harness_106()
    check_harness_107()
    check_harness_108()
    check_harness_109()
    check_harness_110()
    check_harness_111()
    check_harness_112()
    check_capstone1()
    check_harness_201()
    check_harness_202()
    check_harness_203()
    check_harness_204()
    check_harness_205()
    check_harness_206()
    check_harness_207()
    check_harness_208()
    check_harness_209()
    check_harness_210()
    check_harness_T13()
    check_harness_211()
    check_harness_212()
    check_harness_213()
    check_harness_214()
    check_capstone2()
    check_harness_301()
    check_harness_302()
    check_harness_303()
    check_harness_304()
    check_harness_305()
    check_harness_306()
    check_harness_307()
    check_harness_308()
    check_harness_309()
    check_harness_310()
    check_harness_311()
    check_harness_312()
    check_lesson_structure()
    if FAILURES:
        print("OVERALL: FAIL (" + str(len(FAILURES)) + " check(s) failed)")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
