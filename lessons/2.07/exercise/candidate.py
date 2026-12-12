"""A found candidate — the 2.07 service in its
rank-then-filter state: retrieval ranks the whole
multi-tenant corpus first, and the permission filter
is applied (if at all) only after the ranked list has
already been produced and consumed.

In this code the defect is one flag: the service is
built with enforce=False, so its searcher is built over
all sixteen chunks and retrieve() returns the global
top-k to any asker. The other tenant's refund window,
the manager-only salary band — whatever scores highest
comes back, cited, to whoever asked. Nothing downstream
can un-leak a chunk the answer was already composed
from; that is why "we filter the results afterwards"
is not a permission system.

Interface the harness expects:
  build_service() -> service with
  .retrieve(query, tenant, role, top) and
  .answer(query, tenant, role).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))

import service as _svc


def build_service():
    return _svc.build_service(enforce=False)
