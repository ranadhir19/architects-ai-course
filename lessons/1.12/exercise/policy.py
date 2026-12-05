#!/usr/bin/env python3
"""policy.py -- the policy you FOUND in this folder.

Two halves, both unmeasured. The routing half sends every
task to the premium tier -- oracle for all twelve -- because
that is what the system shipped with and nobody ever priced
the alternative. It meets every quality bar. It should: it
never looks at them.

The testing half is a golden set of two happy-path cases. Both
pass against the correct triage behaviour, which feels like
coverage. Run it against the planted regressions and look at
what it does NOT catch: the finance-label regression sails
through (no finance case), the urgent-priority regression
sails through (no urgent case) -- a suite that only tests
what already works certifies the present and guards nothing.

The harness grades measured outcomes, not intentions: routes
are priced by running them over the workload, and golden
cases are graded by running them against the reference
behaviour and the three regressions. Your job: rebuild this
into a policy that meets all three bars -- route at a third
off the naive cost with every bar met, and write the golden
cases that would have caught each regression.
"""

import measure_lab  # noqa: F401  (../solution, on the harness path)


def route(task):
    """The found routing: the premium tier for everything."""
    return "oracle"


# The found golden set: two happy-path cases, both correct --
# and together blind to two of the three planted regressions.
GOLDEN_CASES = [
    {"id": "f01",
     "input": {"text": "A short update on the project timeline"},
     "expected": {"label": "general", "priority": "normal",
                  "needs_reply": False}},
    {"id": "f02",
     "input": {"text": "Can we move Thursday's meeting to "
                       "Friday?"},
     "expected": {"label": "scheduling", "priority": "normal",
                  "needs_reply": True}},
]
