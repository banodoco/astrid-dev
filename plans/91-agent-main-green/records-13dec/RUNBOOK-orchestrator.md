# Agent green: runbook (draft for the owner's go)

Drafted 12 Dec 2026, 23:20 UTC, by `agent-green-orchestrator`, from seven read-only Opus research passes. Their outputs are in [`research/`](research/). Nothing has been dispatched, pushed or spent.

This runbook is written so that a less capable orchestrator can run the lane. Every judgement is made here, or by a script, ahead of time. The orchestrator looks things up and follows the loop. It asks the Lead only at the points listed in §8.

---

## 1. The work, in one table

The failure counts below come from the last full measurement (`514499de`). Every id was re-run locally at today's base, `f7efe996`:

- **CI:** 1,066 of 1,118 still fail, 34 now pass and 18 could not be run locally.
- **Lanes:** 811 of 827 still fail.

None of the large causes has gone away.

**About 1,880 failing tests reduce to about 60 named causes plus a tail of small ones.**

| Cause | Failing tests | Root cause (short) | Kind | First route | Proof | Free or held now |
|---|---:|---|---|---|---|---|
| CA01: Runtime installed from the archive (AG-A1) | 228 | CI installs the Runtime from its archive, but the tests need its source checkout | env | N | hosted | held: `ci.yml` (Plan 63, Plan 38) |
| L01 / AG-A7: `output.resolution` missing from fixtures | 187 + CI part | Test fixtures don't write a field the newer commit check requires | stale-test | N | local | **free** |
| L03 / AG-A9: frame rates written as fractions | 126 | Fixtures write fractional frame rates; the schema expects a number (D8) | contract | S (Opus) | local | free |
| L02 / AG-A8: clip-level data refused | 94 + CI part | The reader check is too strict (D13 already decided: keep the data) | product-bug | S, then X | local | held: `sync.py` (Plan 121) |
| L04 / AG-A10: fake client lacks `timeout=` | 80 | A test double's signature is out of date | stale-test | N | local | **free** |
| CA02 / AG-A5: installer fixtures classified as R0 | 77 | Each test needs sorting: retired, or current behaviour that must be kept | stale/retired | X | local | held: installer (Plan 09) |
| CA06: packs moved out (D10) | 75 | Tests still exercise packs that left the repository | retired | N (draft), Opus checks | local | mostly free |
| CA15 / AG-B1: pack discovery fixtures in v2 format | 64 | Old fixtures, plus possibly a real loss of strictness | stale + unknown | X | local | check list |
| CA03, CA04, CA12 / AG-A2: CI inputs unset | 103 | Node, esbuild and Remotion env vars are never set in CI | env | N | hosted | held: `ci.yml` |
| L05 / AG-P2: legacy archive (D12) | 48 + 4 | Hard-coded to a developer's scratch path; retired | retired | N (draft) | local | **free** |
| CA17 / AG-B2: pod budget | 44 | Test helpers count the wrong thing | stale-test | N | local | free once one stale branch is confirmed dead |
| CA05: `pod_bootstrap` moved into the runpod pack | 26 | **Port the tests, don't delete them** (corrects AG-P1) | stale-test | N | local | free |
| L07 / AG-B12: fixture pack lacks `pack_api` | 21 | Cause now known | stale-test | N | local | **free** |
| Other named causes (about 40) | about 300 | See the two cause files | mixed | per row | per row | per row |
| Tail (about 150 small causes) | about 490 | Grouped by file area | mixed | N, X after 2 fails | local | 187 of 235 files free |

The rows above add up to about 1,880, short of the 1,945 measured on `514499de`. The gap is tests that now pass, could not be run locally, or no longer exist (§1 above).

**Split by first route:** about 1,150 tests start on N (Muse), about 570 on X (GLM) and about 230 on S (Opus, mostly D8 and D13).

Full tables: [`research/ci-causes.md`](research/ci-causes.md) and [`research/lanes-causes-and-prune.md`](research/lanes-causes-and-prune.md).

**Corrections to Plan 91 from this research:**
- **The prune pass is about two-thirds false leads.** Its expected saving drops from 15–20 days to 6–8. Rows picked only by test name are about 90% wrong.
- **Two kinds of test must not be pruned:** `pod_bootstrap` (port it) and the Windows installer-lock tests (current behaviour).
- **AG-A7 and AG-A8 need re-splitting from fresh logs.** Part of the old C1 group now fails earlier, on a separate cause: the word-anchor check.
- **The 45 custody tests (C5) are not a mechanical fix.** They still fail after AG-A1, because the pinned Runtime dropped a helper they patch. They go to Plan 38 under D3.

## 2. The ladder (every card)

```
Muse (N), attempt 1 ─FAIL→ Muse, attempt 2 with the verifier's reason ─FAIL→ GLM (X) with both diffs and reasons
   ─FAIL→ Opus subagent (S) with the full history ─FAIL→ Lead, then owner
(Lead ruling, #4341 7663508881: X after two failed N attempts or a written reason; S after one failed X attempt; record each step on the board)
```

- **Start above Muse only where §1 says so,** and the card carries the reason. The reasons are:
  - a contract decision (D8, D13);
  - sorting retired from current behaviour;
  - a suspected product bug spanning several files;
  - diagnosing a flaky test;
  - a Darwin-only failure.
- **After 16 Dec 07:14 UTC no Muse attempt starts.** From then on GLM is the first rung.
- **A `HIDING:*` verdict is never escalated.** The attempt is discarded and the next rung starts clean. Two hiding attempts on one card send it straight to Opus.

## 3. The verifier decides, not the orchestrator

The verifier is [`research/verifier/verify_card.py`](research/verifier/); its 27 tests pass. Every attempt runs through it, and it returns one code:

| Code | Next step |
|---|---|
| `PASS` | Queue for the batch and the Opus hiding review |
| `STILL_RED`, `NEW_FAILURE` | Next attempt on the same rung, then move up a rung |
| `HIDING:<kind>`, `OUT_OF_SCOPE`, `CEILING_TOUCHED`, `DELETION_UNCITED` | Discard the attempt. Next rung, starting from a clean branch |
| `NOT_RED_ON_BASE` | Take the ids off the card; they leave the ceiling only after a hosted pass |
| `ENV_NEEDS_HOSTED` | Park the card for the next hosted batch |
| `FLAKY_NOT_20_OF_20` | GLM, run 20 hosted repeats |
| `ERROR` | Rerun once, then ask the Lead |

**Run proofs with `-v -rA`, not `-q -rA`.** `baseline-diff.py` drops failed subtests from `-q` output: 14 failures vanished and it still exited 0 ([`research/worker-env.md`](research/worker-env.md)). The fix is 5 lines and lands in R18-0.

**What Opus reviewers still check** (blind spots listed in the verifier README):
- whether a changed expectation is the intended behaviour;
- whether a citation is true;
- hiding done in product code or helpers;
- timeouts written as loops.

## 4. Machine and capacity

- **This container:** 4 vCPU, 15 GB RAM and 59 GB free disk. **The safe limit is 3 or 4 workers running at once,** because of CPU and memory, not disk.
- **Each workspace:** about 1 GB on disk, and about 1 minute to set up from cold.
- **Local test runs:** most sampled failures reproduce locally, in 5–11 seconds per test.
- **Not reproducible here, so proved on GitHub's hosted runners:**
  - tests that need Node 20, Remotion, Pinokio or ComfyUI;
  - tests that need historical git objects;
  - macOS-only tests.
- **Lanes tests need the marker filter** `-m "integration and not opt_in and not app_checkout"`. Without it, pytest silently deselects them.

## 5. Tooling to finish in R18-0, before the first card

The research found that the existing dispatcher cannot run this lane as it stands. Before any card goes out:

1. **Local Muse runner.** It runs `muse exec` headless, with the key on stdin. It does not push or post. It refuses to start after 07:14 UTC on 16 Dec. It replaces `ember_runner.py`, which pushes on every attempt and so triggers hosted runs. **Launch every Muse worker with `HOME` and `XDG_CONFIG_HOME` pointing at a clean per-lane directory.** Otherwise Muse loads the host's personal Claude skills from `~/.claude/skills` into the worker (Lead, 13 Dec). `ember_runner.py` does this by default since astrid-dev `1a4a4d86` (#4391). The lane-local runner must do the same.
2. **GLM runner (changed 13 Dec, Lead).** Use the shared `scripts/glm_runner.py` on oh-my-pi (`omp` 19.5.1), merged to main as b3a5890f (#4386), not Codex. Give it this lane's own ledger file, `--ceiling 333` and `--reserve 10`. Each attempt gets its own HOME, the key is passed by name only, and later attempts are held on a timeout or missing usage. `omp` is installed in this container. The Codex draft in `research/` is superseded.
3. **Verifier** (from §3), moved into astrid-dev `env/`.
4. **Held-file refresh,** [`research/held_files.py`](research/held_files.py), run before every batch.
5. **One gate comparison command:** `env/baseline-diff.py`, fixed. #618's comparator and its old ceiling are retired.
6. **Brief fixes the tools need:**
   - the branch line needs `astrid-agent:` written with a colon, or the tools drop the Agent branch;
   - the board title;
   - `release/18/main` is now `f7efe996`;
   - "manager" duties are reassigned to the orchestrator.

## 6. The schedule

The Muse window closes on 16 Dec at 07:59 UTC, with no Muse start after 07:14 UTC. Assuming the go comes on the morning of 13 Dec, about 70 hours remain.

| When | What |
|---|---|
| Go, first 3 hours | Cut `release/18/plan-91`. Land the R18-0 tooling (§5). Run a Muse dry run on AG-A10, the smallest card. Send one GLM probe to confirm the endpoint and price. Phase 0 measures from runs 49029954194 and 49029979782, which run on `f7efe996`, and seals `ci/agent-ceiling.tsv`. |
| Day 1 | 4 Muse workers on the free N cards, largest first: AG-A7 (L01), AG-A10, AG-B12, AG-P2's drafts (L05), CA05 `pod_bootstrap` ports and CA06 moved-pack drafts. At the same time, Opus starts the D8 frame-rate search (AG-A9). Negotiate `ci.yml` with Release 17 core on #2686, by function, so AG-1, A1 and A2 can start. |
| Days 1–3 | Muse works through the free Wave C files (187), in batches of up to 10 tests from one area. Prune drafts go out in batches of 10–15 rows. One hosted batch runs every 5 accepted cards, only when the CI slot is free (§7). |
| 16 Dec, 07:14 UTC | Last Muse start. From then on, GLM is the first rung. |
| After the window | GLM takes X cards and N cards that failed on Muse ($333, stop at $300). Opus takes S cards. Held cards wait for Release 17's freeze, which is Phase 2. |

**Expected Muse output:** 4 workers over about 65 hours, at about 1 attempt per worker per hour including setup and verification, is about 250 attempts. That covers every free N card with a second attempt to spare.

## 7. The loop, every 30–60 minutes

Follow `agent/shared/workstreams/run-in-claude-code-cloud.md` (merged 13 Dec):
- **Wakes:** an hourly server check-in through `create_trigger`, proved first with a `send_later` wake. A one-off wake just before 16 Dec 07:14 UTC, the last Muse start. A background heartbeat while no worker runs.
- **Workers:** one worktree and one background task per worker.
- **Disk:** keep at least 15 GB free.
- **GitHub:** pull requests through the REST API only.


1. **Refresh:** worker states, the ledger, free disk, the Muse clock, the GLM ledger, `held_files.py`, and whether any Release 17 run is queued.
2. **Collect finished workers:** run the verifier, then act on its code (§3).
3. **Fill free slots,** up to 4: take the next ledger row that is `free` and `ready` on its rung. Never split a held card to get round its hold.
4. **Batch:** once 5 or more cards have passed, the CI slot is free and no Release 17 run is queued, dispatch CI and Lanes. Compare by test id against the ceiling.
   - **Green:** merge the cards, run the Opus hiding review, then ratchet the ceiling down.
   - **New red:** revert the cards one at a time, in reverse order, until the batch is clean.
5. **Post STATUS on the lane board:** ceiling count, ids cleared, runs in flight, held-list changes, GLM spend and the Muse clock.

**State lives in git and on the board, never only in the session.** A new session can pick up from the ledger and the board alone.

## 8. When to ask the Lead (anything else has a default)

- A card has failed on Opus.
- A fix would change what an existing test asserts, a product deadline (D14) or a Runtime release (D8).
- A file another lane holds is involved, and agreement on the other board stalls for more than 1 hour.
- GLM spend is unknown or passes $300.
- Release 17 asks for its CI slots back.
- A batch is still red after reverting all of its cards.

## 9. Decisions: ruled by the Lead, 13 Dec 2026 (DECISION #4341 7663508881, under the owner's standing permission)

1. **Write early, merge late.** Cards are written and proved early. They merge into `release/18/plan-91` only after AG-1 passes for that range.
2. **RS1 is split.** Wave C rows that don't touch D13 or D8 go first. Rows that do touch them may be written now, but merge only after their own verdict.
3. **The ladder.** Every card starts on N. It moves to X after two failed N attempts, or on a written reason. It moves to S after one failed X attempt. Each step is recorded on the board.
4. **GLM ceiling:** $333, run with `--ceiling 333 --reserve 10` and this lane's own ledger.
5. **D1–D15 apply to Release 18.** Where a Release 18 ruling differs, the Release 18 ruling wins.
6. **Workers:** 4 at once, up to 6 if the board shows memory and disk headroom.
7. **Read-only Muse diagnosis cards** are approved.

`ci.yml` and `ci/agent-ceiling.tsv` stay held until a split is agreed with Release 17 core on #2686. The R18-0 records PR fixes the `inputs.md` parsing and the repo prefixes.

**Lesson (13 Dec, 04:0xZ):** never `rm -rf /tmp/verify-card-*` while any `verify_card.py` is running (`pgrep -f verify_card.py`). Doing it once broke the AG-WC-CA34f1 re-verify (ERROR: missing base-importers log). Delete only the dirs whose pid is gone.

**Cadence (Lead, 13 Dec 04:07Z):** event-driven. Wake only on worker exit/death, a board post addressed to us, or a dispatched CI run finishing. Keep one hourly server-side check-in. Use the idle heartbeat `sleep 1500` only when nothing runs. The watcher exits only on a finish, restart or death (cap 115 min). Post STATUS hourly on #4418 and on #4341. Post per card only when something is BLOCKED.

**Full history (13 Dec):** the worktrees are depth 1. A read-only blobless clone with full history is at `/tmp/claude-0/s/347072209355/scratchpad/r4/full`. Use it for `git log -S` and `git blame` when dating stale-test sources. Never write to it.

**Disk rule (13 Dec 05:0xZ):** with 8 workers, run at most 2 verifies at once. Each verify makes a full ~2 GB temp copy; 6 at once plus 8 envs drove free disk to 8 GB. Before each dispatch or verify: free disk must be >= 20 GB. Delete a card's env as soon as its verdict is final.

**Orchestrator rulings (13 Dec, round 5):**
- **Successor cards:** a fix card may share its parent's scope once the parent has landed on `release/18/plan-91`. Disjointness only applies to work that runs at the same time. Card the five MOVED fixes as each parent lands.
- **Flaky kind for the AG-S3 speed-ups (AG-S3f1/f2):** accepted. Proof is 20 paired hosted trials, run when Agent CI is idle. No timeout is raised.
- **Held until the parent lands:** see `/root/ember/HELD-UNTIL-PARENT.txt`.
- **Escalated, not ours:**
  - the D14 claim-script defaults (#4478, harm-class, with the Release 17 Lead on #2696);
  - the focused-proof override port (`2d51239e0`), which puts opt_in/gpu nodes in the unit shard. That needs a Lead ruling after AG-S2 merges.
  - The X-ruling list in QUEUE3 Round 5, point 4, waits for an X reviewer pass.

**Verifier and marker-gated ids (13 Dec):** when a card's ids carry a lane marker (integration, opt_in, installed and so on), the default addopts deselect them, and the verifier reports NOT_RED_ON_BASE/absent. Write `/root/ember/cards/<CARD>.pytest-args` with one pytest argument per line, e.g. `-m` and `integration or not integration`, then re-verify. This only widens collection; it hides nothing.

**Owner DECISION (via the Release 17 Lead, 13 Dec 06:36Z, #2696):** agent-green never claims a RunPod pod, by any route, attended or not. A card that needs a claimed GPU stays BLOCKED on the owner; do not route around it. `scripts/claim_runpod_5090_backup.py` stays untouched until the owner's D14 call on #4478.
GLM PAUSED 07:5x: unknown charge on glm-20261213T075248Z-4ec4bd61 (timeout); reported to the Lead on #4341; wait for ack
GLM RESUMED 08:4x per the Lead's ACK; C257f2 attempt held at its USD 3.07 bound. Two more unknown-charge timeouts in a row pause GLM again.

**Round 6 rulings (13 Dec 10:0xZ):**
- Successor cards may share their parent's files and ids once the parent has merged (confirmed again).
- The numpy 1.26.4 pin has no cp313 wheel. Only the 3.13 worker image hits it; the installer and CI use 3.11/3.12. Left uncarded; raise it with the Lead as an env question.
- AG-C241f3 and AG-S3f3 need an X ruling before dispatch, once their parents merge.
- The doctor fix is filed as astrid-dev #4530 and posted to fixes board #4423. Part (c) is in held gateway/__init__.py, owned by I14 or R17.

**Flake ruling (Release 17 Lead on #2696, relayed 10:24Z):** #4532 (custody lock, audio render) goes to core as a Plan 38 card; #4533 (dry_run teardown) goes to h3 as a Plan 67 card. Each needs 3 of 3 passes on hosted re-runs. Until they land, agent-green re-runs only the one affected job per batch and reports it each time. Any file still unfixed at the Release 17 freeze is released to Release 18.

**13 Dec 13:53Z, Lead RULING #4341 7673529254 (batch 1).** Hold batch 1: no #4533 moving group and no more re-runs. Run hosted once after CS-T1 (#4533) and the #4532 fix are on release/18/main and plan-91. Batches 2 and 3 keep building. If CS-T1 is not on plan-91 by 15 Dec 18:00Z, report with its holder's estimate.

**13 Dec 14:39Z, Lead message: owner decisions delegated to release-18-lead; GLM uncapped for R18 lanes.** Not yet confirmed by the owner in this session. Only primary record: R17 relay note 7673535162 ("Budget is unlimited, GLM cost not tracked", R17 lanes incl. carried). Until the owner confirms here, keep the $333 GLM cap. Send owner-reserved items (spend beyond share, AG-A2d/D14 claims, required checks, moving-group widening) to the Lead as DECISION REQUEST on #4341 and to the owner. Never delegable: the no-pod rule, the anti-hiding bar.

**13 Dec, lesson (AG-C239f2f1 x1):** a RunPod integration test whose fakes do not cover every lifecycle call can reach the real api.runpod.io (seen with placeholder key 'fake-only', no credential, no claim). Every RunPod card prompt now requires a non-loopback network block (a pytest plugin in $TMPDIR that refuses non-loopback connect/DNS) on every run, not only the final one.
