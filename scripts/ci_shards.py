"""Assign discovered unittest IDs to documentation-test shards by recorded duration.

The unit of placement is a test class, so a class's shared setup (setUpClass or
module fixtures) is paid on one shard only. A class listed in `split_classes`
is placed test by test instead, because it is heavier than a balanced shard.
Units are placed heaviest first, each on the currently lightest shard (ties go
to the lower shard, then the lower unit name), so the assignment is
deterministic for a given inventory and weight file.

Every discovered ID is assigned to exactly one shard. A class or split-class
test with no recorded weight gets the file's default and is still assigned;
nothing is ever dropped. Within a shard, IDs keep discovery order.

A shard's IDs are then partitioned across `WORKERS` processes with the same
heaviest-first rule, so a shard whose weight is dominated by one heavy class
(`test_dev_transitions.DevWorkflowTransitionsTests`, `test_golden`, ...) still
finishes in roughly the sum of its `WORKERS` lightest parts instead of on one
core. `partition` is the single placement authority: a shard runs its IDs in
exactly one worker, exactly once. `ci_runner.py` executes those partitions and
merges their verdicts into the same receipt the unpartitioned runner produced.

Weights are evidence, not tuning: `ci_shard_weights.json` records the hosted
runs they were measured from and how.
"""
import json
from pathlib import Path

WEIGHTS = Path(__file__).resolve().parent / "ci_shard_weights.json"
SHARDS = 24
# Parallel processes per shard runner. Each shard keeps its own GitHub runner;
# the workers share that runner's CPU and split its assigned IDs.
WORKERS = 4


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ValueError("Shard weights must be non-negative numbers")
    return float(value)


def load_model(path=WEIGHTS):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {
        "split_classes": frozenset(str(c) for c in data["split_classes"]),
        "class_weights": {str(k): _number(v) for k, v in data["class_weights"].items()},
        "test_weights": {str(k): _number(v) for k, v in data["test_weights"].items()},
        "default_class_weight": _number(data["default_class_weight"]),
        "default_test_weight": _number(data["default_test_weight"]),
    }


def _class_of(test_id):
    return test_id.rsplit(".", 1)[0]


def assign(ids, model, shards=SHARDS):
    """Return {shard name: [IDs in discovery order]} for shards "0".."shards-1"."""
    ids = list(ids)
    if shards < 1:
        raise ValueError("At least one shard is required")
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate test IDs")
    units, weight = {}, {}
    for test_id in ids:
        cls = _class_of(test_id)
        if cls in model["split_classes"]:
            unit = "test:" + test_id
            weight[unit] = model["test_weights"].get(test_id, model["default_test_weight"])
        else:
            unit = "class:" + cls
            weight[unit] = model["class_weights"].get(cls, model["default_class_weight"])
        units.setdefault(unit, []).append(test_id)
    loads = [0.0] * shards
    owner = {}
    for unit in sorted(units, key=lambda u: (-weight[u], u)):
        shard = min(range(shards), key=lambda s: (loads[s], s))
        loads[shard] += weight[unit]
        for test_id in units[unit]:
            owner[test_id] = shard
    return {str(s): [i for i in ids if owner[i] == s] for s in range(shards)}


def partition(ids, model, workers=WORKERS):
    """Return {worker index: [IDs in discovery order]} for workers ``0..workers-1``.

    The same heaviest-first, lightest-target rule as `assign`, one level down: it
    spreads a single shard's IDs across `workers` processes so a shard dominated
    by one grouped class still uses every core. Every input ID appears in exactly
    one worker, in discovery order, so the merged run covers the shard exactly
    once. `workers < 1` is refused rather than silently serialized.
    """
    ids = list(ids)
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate test IDs")
    if workers < 1:
        raise ValueError("At least one worker is required")
    if workers == 1:
        return {0: ids}
    units, weight = {}, {}
    for test_id in ids:
        cls = _class_of(test_id)
        if cls in model["split_classes"]:
            unit = "test:" + test_id
            weight[unit] = model["test_weights"].get(test_id, model["default_test_weight"])
        else:
            unit = "class:" + cls
            weight[unit] = model["class_weights"].get(cls, model["default_class_weight"])
        units.setdefault(unit, []).append(test_id)
    loads = [0.0] * workers
    owner = {}
    for unit in sorted(units, key=lambda u: (-weight[u], u)):
        worker = min(range(workers), key=lambda w: (loads[w], w))
        loads[worker] += weight[unit]
        for test_id in units[unit]:
            owner[test_id] = worker
    return {w: [i for i in ids if owner[i] == w] for w in range(workers)}
