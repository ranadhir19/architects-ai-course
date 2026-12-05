#!/usr/bin/env python3
"""solution/policy.py -- the worked policy for Lesson 1.12.

The routing half is the lesson's shipped policy, unchanged:
measure@1.0.0 -- for each task, the cheapest tier whose
measured quality meets that task's bar. It spends $16.9350
against the naive baseline's $43.8600 (61.4% saved) and meets
all twelve bars, per task.

The testing half is the lesson's golden set, unchanged: eight
cases authored so that each rule of the triage behaviour is
exercised by name -- finance vocabulary, urgency, the reply
flag -- which is precisely why each planted regression (one
dropped rule each) is caught by named cases. The work in
this exercise is not new machinery; it is noticing that a
test set is a routing table for failures: it must cover the
rules, not the demo.
"""

import measure
import measure_lab


def route(task):
    return measure.policy_route(task)


GOLDEN_CASES = list(measure_lab.GOLDEN_CASES)
