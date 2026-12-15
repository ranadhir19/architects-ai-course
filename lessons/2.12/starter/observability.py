"""Starter: the stage order and cost model are given; the instrumentation is yours.
TODO: emit one span per stage with duration and cost on every request,
attribute cost per tenant per feature, and make the slow stage and the
cost leak findable from the traces alone."""
STAGES = ["ingest", "embed", "search", "rerank", "generate"]
EXPECTED_GENERATE_TIER = "standard"
class Service:
    def __init__(self, injected=False):
        self.injected = injected; self.count = 0
    def handle(self, request):
        raise NotImplementedError
def attribute_costs(traces):
    raise NotImplementedError
def find_slow_stage(traces):
    raise NotImplementedError
def find_cost_leak(traces):
    raise NotImplementedError
