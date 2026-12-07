# Plan 09 A/C source drift map

As of 2026-12-06. This is a read-only source comparison and merge preview; no product branch or CI job was changed or run.

## Agent refs and ownership

| Ref | SHA | Relationship to R17 Agent main |
| --- | --- | --- |
| `release/17/main` | `bcff02cd1776de2433da5a9f2d1ea9bc3e149c8b` | 46 changed paths from common base `6d621e407b2753069035ccb264871198fa24d32d` |
| `release/17/plan-09` | `1839ec9bbdcdbb99f11070a4be0eebb1a6ff4bf4` | Seven changed paths from the same base |
| `task/09/09-A` | `fe566da131ab2230d1560ecd3a1e148982409449` | Same seven owned paths |
| `task/09/09-C` | `224186c3df8de226c7567d23538c4f832ae46a97` | Descends from A and adds two C paths |

Agent main and Plan 09 have **zero changed-path overlap**. The earlier wording that main “changes shared journey files” was inaccurate. A owns these seven files:

- `scripts/journey_update_attempt.py`
- `scripts/journey_update_receipts.py`
- `tests/fixtures/release10-install-manifest.json`
- `tests/test_journey_update_attempt.py`
- `tests/test_journey_update_boundary.py`
- `tests/test_journey_update_complete_receipt.py`
- `tests/test_journey_update_live.py`

C is based on A (`merge-base` is `fe566da131ab2230d1560ecd3a1e148982409449`) and adds only:

- `scripts/windows_update_journey.py`
- `tests/test_windows_fresh_update.py`

Thus C’s nine-path delta from the common base is A’s seven plus C’s two; none overlaps the 46 paths on Agent R17 main.

## Forward-merge previews

`git merge-tree --write-tree origin/release/17/main origin/release/17/plan-09` completed without conflict and produced tree `1dec85cbcce48ca67c6f07e51ccbbcd703cd49ca` (A’s seven paths added to current R17 main).

`git merge-tree --write-tree origin/release/17/main origin/task/09/09-C` completed without conflict and produced tree `cb4637fab8565dc3cbe78da167a94f3839c9fe10` (A’s seven and C’s two owned paths added to current R17 main).

Prepared sequence, once the authorized candidate inputs are present: (1) merge current Agent `release/17/main` forward into `release/17/plan-09`, preserve A’s seven files, and rerun A’s focused proof on the updated tree; (2) merge the same current main forward into C’s branch, preserve its two additional files, and run C’s focused proof only when the exact approved Agent/Runtime tuple is available. These previews do not authorize a merge, pin edit, or native run.

## Candidate tuple gate

Agent R17 main’s `runtime.lock.json` still pins Runtime `d4274c6be12eda6662d64c164490edc742fdda34`. Runtime refs are `release/17/main` `def73d7c7042cda2d533c5a0756cdd20d897c5cc` and `release/17/plan-38` `f4fc471473db9c80c6cad6f53415e85a7e7a0cca`; the latter holds 38-02/03 source and is not the former. The App `public/install-manifest.json` is byte-identical on App `release/17/main` `0f19740fa39292eae3410e68fccc4f097cb4f55a` and `release/17/plan-09` `3fa332aceb546bbae3a71a951b899c724e66c014`; it declares Release 16, Agent `d6e0ef6334ec20598eb9a6d9c290989dde7bd727`, Runtime `d4274c6be12eda6662d64c164490edc742fdda34`. That is the existing served Release 16 tuple, not the missing R17 candidate pin.

## Claims left

- Current-source A and C focused proof after the forward merge.
- Native proof remains gated on the exact approved/current Runtime pin. No pin overwrite, native booking, or workflow run was made.
- A’s retained UR-15d/i remains subject to 38-06/07 as recorded in the task row.
- This comparison does not claim whole-suite, cross-OS, or real-hardware proof.
