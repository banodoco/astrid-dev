# Pass 1: Deep sense check of Plan 148 (Personal cloud workspaces)

- **Reviewer model:** `aws/us.anthropic.claude-opus-5-6`
- **Route:** `plan_judgment`
- **Date:** 2026-12-22
- **Base:** `banodoco/astrid-dev@eda2471b04b031643bfa3ce8602ad7701243a93a`
- **Head:** `banodoco/astrid-dev@834c51c496ec21558769cdf38a41cd41a897c086` (confirmed as the checked-out HEAD, clean tree)
- **Complexity tier:** Tier 2 (custody, data model, and an order that crosses repositories and plans)
- **Verdict:** **HOLD**. Six findings block (F1–F6) and eight do not (F7–F14).

The direction is sound, and a separate plan is warranted as a bounded exploration. It is not warranted as an eight-card delivery plan. All six blockers can be fixed by editing the three plan documents.

**Method.** Source review only, with no tests run. Product claims were read at the plan's own pins through `gh api` GET. Paths below are relative to `astrid-dev` unless a repository is named.

## 1. Independent simpler alternative

This was formed from the owner's goal and live source.

**Fork out, return beside the original.**

1. **Back up everything.** Use the existing `create_backup`, encrypt its output, and restore with an explicit key. `restore_backup` already accepts `key` and `key_path` (`astrid-runtime@8ec76ce runtime_protocol/backup.py:823-832`).
2. **Send A as a copy** into a fresh remote realm that never contains B.
3. **Edit the copy remotely.** The laptop's A stays writable.
4. **Return it as a new sibling** of A. The creator picks one or keeps both. Nothing is overwritten.

This needs no cross-host lease, stale-writer fence or break-glass reclaim. B is untouched because no step writes to it.

The timeline part already exists. Plan 137's `.astrid` export and import are shipped, with `import_timeline` at `astrid-agent@4b85af5 astrid/sdk/timeline_import.py:233` and `export_timeline` at `timeline_export.py:406`. The Runtime import is atomic (`contract/openapi/workspace-v1.yaml:327-333`).

**What it gives up:** one continuous identity and history for A, and anything the archive does not carry. Measuring that loss is the most useful R19 result, because it shows which new Runtime work is actually needed.

**Is Plan 148 warranted?**

| Option | Judgment |
| --- | --- |
| Fold into Plan 105 | No. It is queued in R22 behind Plan 103, so the exploration could not happen now. |
| Fold into Plan 25 | No. Plan 25 keeps project authority local by design. |
| Keep all eight cards | No. PC-4 to PC-8 overlap Plans 103, 105, 26 and Otto `#646`. |
| **Keep `PC-1`–`PC-3` + `RS1`, then hand off** | **Yes.** |

## 2. Blocking findings

### F1. The lease is recommended without considering the lease-free option
- **What is wrong:** `inputs.md:24` (D2) and `plan.md:27` recommend a `local_writable` ↔ `leased_remote` lease. Neither names fork-and-return as an alternative. The plan already requires divergence to preserve both versions (`plan.md:27`, `tasks.md:17`), so the return-beside path must be built anyway. The lease is an addition to it.
- **Impact:** The owner would decide D2 without seeing the cheaper choice. The lease also drives PC-6's `S` route and two of the six Plan 103 cases.
- **Minimum fix:** Add fork-and-return to D2 with its losses. Add one PC-3 output: a round trip of A through the existing `.astrid` path between two local realms, listing every asset, history, setting and identity lost. Justify the lease only from that list.
- **Blocking:** yes

### F2. PC-2 cannot run as written because of the door's admission rules
- **What is wrong:** PC-2 (`tasks.md:12`) calls for an "isolated App session" over a loopback or SSH forward. The door is stricter than that:
  - It accepts only an exact **HTTPS** configured origin, `https://astrid.haus` by default (`door.py:54, 134-158, 597-598`). An App page served from plain `http://` and calling the door directly gets a 403.
  - `Host` must equal `127.0.0.1:<the door's own bound port>` (`door.py:595-596`). The local forwarded port must therefore match the remote door port.
  - Both sides default to port 17340 (`door.py:53`; `astrid-app@c53bbbb scripts/hosted-build-origin.mjs:3`). A default tunnel collides with the laptop's own Runtime.
- **Impact:** A worker would hit 403s or have to stop the laptop Runtime. Stopping it breaks the "B keeps working locally" promise.
- **Minimum fix:** Specify a non-default remote door port, the same local forward port, and a hosted App build using `ASTRID_APP_DIRECT_DOOR_PORT` (`hosted-build-origin.mjs:2`). Name the HTTPS origin that serves it and configure the door to match. Add a proof that the laptop Runtime stays up on 17340 throughout.
- **Blocking:** yes

### F3. A loopback run cannot answer the streaming question
- **What is wrong:** PC-2 records time to first frame and seek latency, then decides "whether direct streaming avoids a separate playback bucket" (`tasks.md:12`). In R19 it runs over local loopback with synthetic media.
- **Impact:** Loopback has almost no delay and no realistic bandwidth limit, so it will pass. RS1 would then consume a false answer to an explicit owner question.
- **Minimum fix:** Run PC-2 through a shaped link with stated round-trip time and bandwidth. Use media at a stated realistic bitrate and set the pass threshold beforehand. Label the result "simulated" and leave the real-network verdict to the live trial. State the egress calculation separately.
- **Also state:** a replaceable machine still needs a durable off-host copy. Direct streaming can remove a second *playback* copy, but not the upload that makes recovery possible.
- **Blocking:** yes

### F4. Plan 80 has no external media references
- **What is wrong:** The pack relies on "Plan 80 external/in-place media" in `plan.md:27`, `plan.md:47`, `inputs.md:15`, `tasks.md:11`, `tasks.md:17` and trace lines 51, 65 and 67. Plan 80 imports each file into the managed store:
  - True links are "Withdrawn" and links as a storage detail are "Rejected for now" (`plans/80-use-media-in-place/inputs.md:40-41`).
  - Decision D7 says the plan "keeps no path after import" (`inputs.md:90`).
  - The `objects` table has no location column (`canonical_schema.py:70-73`).
- **Impact:** PC-1 cannot build its required fixture. Plan 103 cases 1 and 3 would ask for support for a feature the project rejected.
- **Minimum fix:** Remove every external-reference requirement. Replace the fixture item with a Plan 80 import that lands in the managed store, plus one missing-object case.
- **Blocking:** yes

### F5. The recovery design omits the interleavings that break it
- **What is wrong:** PC-3's state table covers a missing key, stale local writer, crashed return, interrupted transfer and replaced host (`tasks.md:13`). It omits these:

| Interleaving | First unsafe outcome |
| --- | --- |
| Back up the workspace, lease A out, then restore that backup locally | The restored database predates the lease, so A is writable in two places. |
| Remote `/commit` is acknowledged, then the host dies before the next checkpoint | Cold restore silently loses an acknowledged edit. |
| A paid job is admitted, then the host dies and restores an older checkpoint | The idempotency record lives in the same database (`canonical_schema.py:83-87`), so a retry can pay twice. |
| A replacement starts while the old host is only unreachable | Two remote writers exist. |

- **Impact:** Completion item 3 promises no duplicate edit or paid job (`plan.md:55`). Cold restore alone cannot keep that promise. No card owns checkpoint timing.
- **Minimum fix:** Add these four rows to PC-3, each with the step that rules it out or an explicit "unsupported". Add to D2 the acceptable lost-work window and a rule that a checkpoint is durable off-host before a paid job is admitted. If a lease survives F1, require an epoch held outside the restorable database.
- **Blocking:** yes

### F6. PC-6 builds custody in a seam reserved for other plans
- **What is wrong:** PC-6 (`tasks.md:17`) implements a Runtime project bundle and durable custody fence "post-R20 writer freeze or inside Plan 103". The release records already assign this ground:
  - R22 reserves "the runtime placement and custody seam (`105` only)" and the "export seam (`26` only)" (`releases/22.md:57`).
  - R21 reserves retirement of the Python `service.py`/`store.py` for Plan 103 only (`releases/21.md:60`).
- **Impact:** A Python version built between R20 and R21 is disposable. It also creates a second custody design ahead of Plan 105. Leaving the choice to RS1 keeps an `S` card open with no default.
- **Minimum fix:** Set the default now. Plan 148 ends at `RS1` plus handoff. Snapshot and restore go to 103, custody to 105, and hosted export to 26. Turn PC-5 to PC-8 into a short "deferred, with receiving owner" table. Any exception needs an owner decision.
- **Blocking:** yes

## 3. Non-blocking findings

### F7. A dedicated R19 lane is not justified
- **What is wrong:** D1 (`inputs.md:23`) recommends a `personal-cloud` lane for three cards and one review. The lane rules put small independent work in a shared lane when separate setup and owner attention would cost more than they save (`agent/roles/leader/lane-orchestrators.md`, "Grouping and route criteria"). A new lane also brings a brief, board, orchestrator, rehearsal, owner go and a three-hourly Deep Dive (`releases/19.md:52`).
- **Impact:** The overhead outweighs the work. There is also no R19 deadline: no Release 21 row starts before Release 20 publishes (`releases/21.md:54`).
- **Minimum fix:** Recommend holding `queued` until a running lane has room, then adding the cards there as non-gating guest rows. Stopping at freeze is safe because the outputs are evidence only.
- **Blocking:** no

### F8. The Plan 103 handoff has no receiver, and the six cases need sorting
- **What is wrong:** No record in Plans 103, 105 or 26, or in any release page, mentions Plan 148. Plan 103's required interfaces are tenant-scoped storage, object store, auth and event replay (`releases/21.md:28`). The six cases do not all fit:

| Case | Judgment |
| --- | --- |
| 1. Single-project snapshot/restore | Valid new requirement. Drop the Plan 80 reference. Test: B's rows and head are unchanged after A is restored. |
| 2. Custody lease | Belongs to 105. 103 needs only a storage hook, and only if F1 justifies a lease. |
| 3. `Range` streaming | Already works. Reframe as a parity test based on `tests/test_door_transport.py:371-400`. |
| 4. State separation and backup key | Two cases. Split them. |
| 5. Resumable handoff and replay | Valid. Add the lost-checkpoint case from F5. |
| 6. Host-independent identity | Valid. Merge it with the actor half of case 4. |

- **Impact:** The cases could be delivered and never read before the freeze.
- **Minimum fix:** Make RS1's completion include a landed edit to Plan 103's inputs, consumed by `NR-1`. Give each case an input, expected result and failing example.
- **Blocking:** no

### F9. The Otto dependency is misread
- **What is wrong:** `plan.md:46` and `tasks.md:16` wait on "fixes" for `#646` H4 and H6. The issue describes H6 as a "design boundary (documented)", so no fix is coming. H4's fix is to reap daemons after job death.
- **Impact:** PC-5 would wait forever on H6. A Runtime started inside an Otto job would be killed by H4's fix, breaking "close the tab while an agent finishes".
- **Minimum fix:** Remove H6 as a dependency and design within the one-operation lease. Require the workspace Runtime to run as its own host service, outside any agent job.
- **Blocking:** no for the R19 slice; required before any live-host card is ready.

### F10. The backup-key fix waits for no reason
- **What is wrong:** PC-4 depends on RS1 (`tasks.md:15`), but whole-workspace adoption uses nothing from the custody review. The gap is one call that omits a key (`workspace_adopt.py:46`).
- **Impact:** A useful portability fix is stuck behind unrelated design work.
- **Minimum fix:** File the key parameter as a standalone Runtime issue with a focused case in `tests/test_workspace_adopt.py`. Keep the encryption choice in D2.
- **Blocking:** no

### F11. Actor rebinding is smaller than described
- **What is wrong:** The trace (lines 20-22) treats `actor_id` as tied to the token. It is derived at creation, but afterwards the stored `actor_id` is read separately from the token (`bootstrap.py:594-602`).
- **Impact:** The plan may specify new identity machinery where a new token with the existing `actor_id` could be enough. [INFERENCE: I did not trace credential registration at startup.]
- **Minimum fix:** Have PC-3 test that option first. Never copy the token itself.
- **Blocking:** no

### F12. Source citations are off
- **What is wrong:** Several line references do not match the pinned revision:

| Cited | Actual at `8ec76ce` |
| --- | --- |
| `workspace_adopt.py:42` | `:46` (same at all three Runtime pins) |
| `workspace_adopt.py` L253-256 (disk floor) | L285-288 |
| `bootstrap.py:568-585` | `:587-606` |
| `door.py:165` (denied routes) | `:170` |
| `door.py` L510-539 (Host/Origin) | L595-598 |
| `workspace-v1.yaml:334-341` (import) | `:327-333` |

- **Impact:** The underlying claims hold, but workers will land on the wrong code.
- **Minimum fix:** Correct the lines in `inputs.md`, `tasks.md` and the trace.
- **Blocking:** no

### F13. Card details are incomplete
- **What is wrong:**
  - `X` and `S` rows do not state the reasoning that justifies the route, as `assess-task-difficulty.md` requires.
  - The test inventory (`tasks.md:7`) lists files but no commands.
  - PC-2 omits the existing browser harness, `astrid-app scripts/astrid-release/hosted-browser.mjs` and `hosted-proof.py`.
  - `plan.md:13` still says Pass 1 is blocked on model registration.
- **Impact:** Avoidable rework, and a stale catalog row.
- **Minimum fix:** Add one reason per `X`/`S` row and exact commands. Name the harness to reuse and refresh the header. PC-2 may drop to `N` once F2 is specified. PC-3 stays `X`.
- **Blocking:** no

### F14. "Read-only" is the wrong label for PC-2
- **What is wrong:** PC-2 is a "read-only harness" that also performs a `/commit` edit (`tasks.md:12`).
- **Impact:** It does not breach R19, because it uses an existing route on synthetic data. The label invites a dispute, and the result could be mistaken for R19 qualification evidence.
- **Minimum fix:** Say "no product code changes; writes only to disposable fixtures; not qualification evidence".
- **Blocking:** no

## 4. Programme fit

| Plan / release | Reuse | Boundary result |
| --- | --- | --- |
| 25 | Consent, spend and result contracts | Clean |
| 26 | None yet | Owns hosted export (F6) |
| 35 | Scope categories for settings | Clean; see F11 |
| 80 | Managed import only | **Misread (F4)** |
| 100 / 130 | Public contracts | Preserved: no schema edit or Python shim proposed |
| 103 | Receives the interface cases | No receiving record (F8) |
| 105 | Receives the custody design | **Seam conflict (F6)** |
| 132 | Digest-verified transfer pattern | Clean |
| 137 | Working export and import | **Underused (F1)** |
| 146 | Machine-local pins | Clean |
| 147 | None | Correctly rejected as a home |
| R18 | Plan 137 is done | No new R18 work |
| R19 read-only boundary | — | Preserved by `PC-1`–`PC-3`; wording in F14 |
| R20 writer ownership | — | Preserved for the R19 slice; PC-6 is at risk until F6 |
| R22 "build once on Rust" | — | Preserved for the R19 slice; PC-6 is at risk until F6 |

**Disposable work:** the PC-2 harness and link shaping. **Durable work:** the two-film fixture, state map, interleaving table and Plan 103 cases.

## 5. Delivery and reviews

- **Order:** PC-1, then PC-2 and PC-3 in parallel, then RS1. These waits are justified, since both cards use PC-1's fixture and pins.
- **Reviews:** RS1 alone is enough for the narrowed plan. `R` goes away with the deferred cards.
- **Sizing:** PC-3 is the heaviest card. If F1's round trip makes it too large, split that into its own `N` card after PC-1.

## 6. What stays and what goes

- **Keep:** disposable compute, the door instead of the stale paired proxy, B never entering the remote realm, no credential copying, and the two-film fixture. Keeping B out matters because `GET /v1/objects/:` carries no project ID (`door.py:225`).
- **Remove:** external media references, the dedicated lane, the H6 dependency, and PC-5 to PC-8 as live cards.
- **Move out:** the backup-key fix, to a Runtime issue.

## 7. Questions for the owner after the fixes

1. **Custody:** is returning A beside the original acceptable for a first version, or must it be one continuous project?
2. **Lost work:** how much recent remote work may be lost if the machine dies?
3. **Placement:** hold `queued` until an existing R19 lane has room? I recommend yes.

## 8. Limits of this review

- Otto was checked at local `878aa558`, not the plan's `00d4da0c`. A search of its AWS driver and tests found no volume or port-forwarding support, which matches the plan.
- I did not independently verify the claimed gaps in `pairedRoutePolicy.ts`, the contents of `settingsStore.ts`, or how the door port is set from the Runtime command line.
- GitHub code search was unavailable, so absence claims about product repositories rest on the files read.

**Verdict: HOLD.** Fix F1–F6 in the plan documents, then send the revised head to Pass 2.
