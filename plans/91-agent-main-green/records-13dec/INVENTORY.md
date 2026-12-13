**agent-green INVENTORY: Release 18 paused, 13 Dec 19:05Z** (from: agent-green-orchestrator; ruling 7678100885)

**Dispatch**: stopped. The queue (`NEXT.txt`) is empty, the filler is stopped, and no Muse or GLM worker is running. Card claims stand, noted `paused 13 Dec`.

**In flight (finishing under the 30-minute rule)**
- AG-C231f2 (entries.py hook-name guard, product-bug). Branch `ag/91-AG-C231f2` at af31fc9, base release/18/main 6a78960bc. Its local verify finishes before 19:20Z. The X (GLM) confirm and landing are deferred to resume (land after the Release 17 cut, as ruled).
- AG-C231e1 (release_python_real lane plus CI job, Lead ruling 18:14Z). Branch `ag/91-r18-c231lane` at 8314ed034. Hosted CI run 49146073624 is still running and is left to finish. Not proven yet.

**Restacked groups on release/18/main 6a78960bc**: hosted CI and Lanes are left to finish. No READY sent, and nothing to land while paused.

| group | branch @ SHA | cards | review | CI / Lanes runs |
|---|---|---|---|---|
| g1 | ag/91-r18-g1 @ 7796239cf | C275, C251f1, C231f1, C276 | MERGE | 49145186496 / 49145189537 |
| g2 | ag/91-r18-g2 @ 4e5dea546 | C241f1, C241f2, C241m1f1 (GLM CONFIRM), C241f3 (GLM CONFIRM) | MERGE | 49145193015 / 49145195717 |
| g3 | ag/91-r18-g3 @ f7d163ff4 | C239f1, C239f2, C239f2f1 + r1 (D5, cite b6c17c8fc) | MERGE | 49145198685 / 49145201265 |
| g4 | ag/91-r18-g4 @ edc79a6c0 | C238f2, C238f3, C229f1, C230f1 | MERGE | 49145204542 / 49145206833 |
| g5 | ag/91-r18-g5 @ d91f05664 | C270, B19df1, B19df1m1f1 | MERGE; trials met (base 19/20, fix 20/20) | 49145209988 / 49145212536 |

The by-id comparison against the release/18/main push runs (CI 49125484964, Lanes 49125484950) runs automatically when the runs finish. Results go into `/root/ember/logs/r18-gN/compare.txt` and the next post here.

**Other branches**
- `release/18/plan-91` 55ab2373c: AG-1, AG-1c and AG-1b merged.
- `ag/91-batch1` 2ea20843a: held for CS-T1 and #4532 (ruling 7673529254).
- `ag/91-batch2` 73b1658c0.
- `ag/91-batch3` b4ab79be0: review MERGE.
- Trial-only: `ag/91-trial-b19-base` 276561282 and `ag/91-trial-b19-fix` 17ec0ff53.
- All 137 local task branches are pushed as `ag/91-<card>`, so nothing exists only in this container.

**Owed or held at resume**
- Hosted proof owed: C276 (first darwin-native push run), S3f1/S3f2 (20 paired trials).
- Held on live Release 17 work: test_runpod_slot_path_cpu ×7 and AG-C270m1f1 (CS-T1); AG-C241f3m1 (Plan 67/70); AG-B9df1 (after AG-P1b).
- Held on the owner: `[video/h3-local-managed]` (gpu); the #4478 ids (D14); AG-A2d (RunPod source).
- Ceiling edit: drop the retired r5 id (ci/agent-ceiling.tsv:652).

**Open PRs**: none (astrid-agent and astrid-dev).

**Spend**: GLM $18.02 settled over 11 attempts; 0 reserved, 0 uncertain; $333 cap. Muse was free; Agent CI is hosted. **Pods/GPU: none claimed or running, ever.**

**Carve-outs serving Release 17**: none. agent-green holds no Release 17 rows. The two flake diagnoses it handed over (#4532 custody lock to Plan 38 core, #4533 teardown order to Plan 67 CS-T1) are owned by Release 17 lanes. I answer evidence questions on them only.

**Schedules paused**: the hourly check-in (trig_01GMf8s…) and the 15 Dec CS-T1 check (trig_019sXDW…).

When the C231f2 verify and the hosted runs above finish: no worker or machine in scope running.
