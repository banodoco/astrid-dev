# Release 17 QP-3 source guard and Release 16 comparator — 15 Dec 2026

Records only. No installed-candidate verdict or QP-4 GO.

## Frozen App source guard

The qualifier independently reproduced the [Lead's source-guard finding](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7736881831) in a clean App worktree at frozen `7a259204c6b40a3c49e86158b8decc1e8116b5e8`:

```sh
node scripts/installer/release-guard.mjs ee1c866a92980468bdce2b1f82c88aa5ea1a1fb7 7a259204c6b40a3c49e86158b8decc1e8116b5e8
```

Exit **1**: the install tuple changed while the manifest still declares Release 16; the guard requires Release 17. This is an offline source-guard failure, not an installed startup failure. The Lead owns the matching candidate bindings and venue; no guard bypass or number-only release follows.

## Prior-release comparator

The qualifier independently ran the Release 16 record comparator against the named source and App ref:

```sh
python3 -B scripts/release_record.py verify 16 --source 0b92279147d42f8d3b9300cbf0fef6534d54db63 --app /workspace/astrid-app --ref fecf6873e83545560ea4d864cf280c36adfe9d9c
```

Exit **0**. The comparator script is identical to current Dev main. This verifies the recorded comparator inputs only; it is not a live served readback. Signed QP-2 remains unchanged.

## Remaining qualification limits

The [Q1 by-ID buckets](2026-12-15-q1-independent-ids.md) and [QP-3 readiness](2026-12-15-qp3-readiness.md) retain the new QG-8 failure, inherited Q7 and Q9 failures, raw missing IDs and comparison limitations. Frozen installed startup, update, rollback and re-update remain unproved. Source freeze alone grants neither a venue nor QP-4 GO; native Mac and Windows remain unqualified pending hardware.
