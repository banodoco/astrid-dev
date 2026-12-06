"""Assign discovered unittest IDs to documentation-test shards by recorded duration.

Every discovered ID is assigned to exactly one shard. Heaviest IDs are placed
first, each on the currently lightest shard (ties go to the lower shard and the
lower ID), so the assignment is deterministic for a given inventory and weight
file. An ID without a recorded weight gets the file's default weight and is
still assigned; nothing is ever dropped. Within a shard, IDs keep discovery
order, so a shard runs its tests in the order the full census would.

Weights are evidence, not tuning: they come from a named census, recorded in
`ci_shard_weights.json` together with its source.
"""
import json
from pathlib import Path

WEIGHTS = Path(__file__).resolve().parent / "ci_shard_weights.json"
SHARDS = 6


def load_weights(path=WEIGHTS):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    weights, default = data["weights"], data["default_weight"]
    values = [default, *weights.values()]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0 for v in values):
        raise ValueError("Shard weights must be non-negative numbers")
    return {str(k): float(v) for k, v in weights.items()}, float(default)


def assign(ids, weights, default, shards=SHARDS):
    """Return {shard name: [IDs in discovery order]} for shards "0".."shards-1"."""
    ids = list(ids)
    if shards < 1:
        raise ValueError("At least one shard is required")
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate test IDs")
    loads = [0.0] * shards
    owner = {}
    for test_id in sorted(ids, key=lambda i: (-weights.get(i, default), i)):
        shard = min(range(shards), key=lambda s: (loads[s], s))
        loads[shard] += weights.get(test_id, default)
        owner[test_id] = shard
    return {str(s): [i for i in ids if owner[i] == s] for s in range(shards)}
