# Readiness pass: core-a (Plans 38 and 09)

> **Read-only card check, 7 Dec 2026, about 20:30Z**, by the [card check](../../../agent/shared/workstreams/sense-check.md#card-check). Each line is evidence to verify against the source before it becomes row text, as for any sense-check finding.
>
> **Since this pass:**
> - Plan 38 landing: REQUEST to r17-p38-manager ([#2693/7495562550](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7495562550)).

Sources: astrid-dev origin/main `8be85e4c` (7 Dec 21:09Z); astrid-agent `release/17/main` `ce4b4e3e`, `release/17/plan-38` `c074c49d`, `release/17/plan-09` `224186c3`; astrid-runtime `release/17/main` `def73d7c`, `release/17/plan-38` `3e8b4156`; boards #2693 (Plan 38) and #2687 (Plan 09); `task ready 38` and `task ready 09` run on main. Merge checks used `git merge-tree` with a scratch object directory. No repository was changed.

## Plan 38 (plans/38-one-process-identity)

### What stops Plan 38 landing on astrid-agent `release/17/main` (the gate on Plan 87's 87-05)

1. **No row, owner or PR does the landing.** No plan PR from `release/17/plan-38` into `release/17/main` is open in either repository. No tasks.md row says when or how phase one lands. The only nearby row is 38-11, and it is a review that posts pins on the Release 16 boards (#2050, #2030). The pipeline's "Land early" rule (agent/shared/pipeline.md:18) already allows the landing now: 38-01 to 38-09 are merged on the plan branches, and RS1 (38-RS) is accepted. 38-11 is the final review, so it is not a stop that has to come before the landing.
2. **The Runtime has to land first, and the Agent then re-vendors.** inputs.md "Alignment with Plan 31" requires this order. Agent plan-38's `runtime.lock.json` pins Runtime `3e8b4156`. That commit is only on Runtime `release/17/plan-38`; it is not on Runtime `release/17/main`. Runtime plan-38 is 45 commits ahead and 6 behind, and it merges into `release/17/main` with no conflicts. Agent plan-38 is 13 commits ahead and 302 behind. Its merge conflicts only in `runtime.lock.json`, `astrid/resources/runtime.lock.json` and `tests/test_vendor_lock.py`, the pinned `source_commit` and the file count of 17. Re-vendoring against the landed Runtime resolves all three; `scripts/regenerate_runtime_pins.py` writes the packaged copy.
3. **38-09 has merged, but its row still shows it open.** It was accepted by fast-forward at `c074c49d` (#2693/7481036429, 7 Dec 11:47Z). Its row still reads `[ ]` with `holder: r17-p38-09-agent-guard-sol-author`, so `task ready 38` reports 38-09 HELD and 38-11 WAITING on 38-09.
4. **38-11 cannot be met as written.** It re-runs `host-spawn`, which 38-10 is still building: `tests/test_host_only_spawn.py` is not on Runtime plan-38, and counted run 2/3 (47890415474) was red. It also inherits R's "green on every OS, no skip" bar while no Mac is booked (releases/17/briefs/core.md:135). If the landing waits on 38-11, it waits on 38-10, a working GitHub Actions (Actions has been in an outage since 19:24Z) and a Mac. The owner's deadline is Thursday 10 Dec: if Plan 38 hasn't landed by then, the Lead brings the owner what is left (releases/17.md:139).
5. **Plan 121 also re-pins the same lock and the overlap is not recorded.** Agent `release/17/plan-121` changes `runtime.lock.json` too. Plan 38 doesn't mention it. Whichever plan lands second re-vendors against a Runtime `release/17/main` that holds both.

Recommended row to add under the recovery table. It is a paste-ready proposal for the RULING on 38-11 below:

`| 38-L Land phase one on release/17/main (Runtime first, then Agent re-vendor) | N | 38-RS, 38-01 to 38-09 (all merged on plan-38) | R: merge release/17/main into release/17/plan-38 (clean); A: merge release/17/main into release/17/plan-38, resolve runtime.lock.json, astrid/resources/runtime.lock.json and tests/test_vendor_lock.py by re-vendoring to the landed Runtime commit (python scripts/vendor_lock.py update runtime.lock.json --producer ../astrid-runtime; python scripts/regenerate_runtime_pins.py). Plan 121 also writes runtime.lock.json: whichever lands second re-vendors | Runtime: one ci.yml workflow_dispatch on the merged head, compared by test id with release/17/main; the Lead merges. Agent: python scripts/vendor_lock.py check runtime.lock.json --producer ../astrid-runtime exits 0 and pt tests/test_vendor_lock.py passes, then one ci.yml run compared by id; the Lead merges. claims left: 38-10, 38-11, 38-12 to 38-14, native macOS and Windows qualification | [ ] |`

### Cards

Phase 1 and Phase 2 summary rows. These duplicate the 38-xx rows, but `task ready` parses them as live cards: 10 of its 17 WAITING lines are these rows.

P1 | DONE? | 2 | Maps to 38-01 to 38-04. All four are `[x]`: 38-02 `1ebb6b52` and 38-03 `f4fc4714` are both on Runtime plan-38. `task ready` reports CHECK | Progress → `moved to rows 38-01 to 38-04 (all [x]; 38-02 1ebb6b52, 38-03 f4fc4714)`
RS1 | DONE? | 2 | Progress says "not started", but 38-RS is `[x]` (accepted Runtime `ba859cb5`) | Progress → `moved to row 38-RS ([x])`
A1 | DONE? | 2 | Is 38-07, `[x]` merged `d0dcd681`, on Agent plan-38 | Progress → `moved to row 38-07 ([x] d0dcd681)`
A2 | DONE? | 2 | Is 38-06, `[x]` merged `7ebced12` | Progress → `moved to row 38-06 ([x] 7ebced12)`
A3 | DONE? | 2 | Is 38-05, `[x]` merged `5b684b89` | Progress → `moved to row 38-05 ([x] 5b684b89)`
L1 | DONE? | 2 | Is 38-08, `[x]` on Runtime plan-38 `671d3320` | Progress → `moved to row 38-08 ([x] 671d3320)`
F1 | DONE? | 2 | Is 38-08 (L1, F1); the hosted and Windows-only remainder was moved to the historical table | Progress → `moved to row 38-08 ([x]); remainder in the historical F1 row`
G1 | DONE? | 2 | Runtime half of 38-09 landed at `cb5ceed1`, which is on Runtime plan-38 | Progress → `moved to row 38-09 (Runtime half cb5ceed1)`
G2 | DONE? | 2 | Agent half of 38-09 merged at `c074c49d` (#2693/7481036429) | Progress → `moved to row 38-09 (Agent half c074c49d)`
R | FIX | 2 | Duplicate of 38-11 that still says "not started" | Progress → `moved to row 38-11 (rounds used 3 of 4)`
C1 | FIX | 2 | Duplicate of 38-12 | Progress → `moved to row 38-12`
C2 | FIX | 2 | Duplicate of 38-13 | Progress → `moved to row 38-13`
R2 | FIX | 2 | Duplicate of 38-14 | Progress → `moved to row 38-14`

Recovery rows:

38-09 | DONE? | 2 | MERGED `c074c49dfa4d5f5ddc810b07b07cb917976da5c7` on Agent plan-38 (#2693/7481036429), with an approved READY-PROOF (7478092343, run 47792464186) and RULING 7479815064. The row still reads `[ ] ... holder: r17-p38-09-agent-guard-sol-author`, which makes 38-09 HELD and holds back 38-11 and 38-15 in `task ready` | Progress → `[x] merged c074c49dfa4d5f5ddc810b07b07cb917976da5c7; READY-PROOF https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7478092343; proof https://github.com/banodoco/astrid-agent/actions/runs/47792464186; claims left: three-OS blocking default jobs (with 38-10); 21 duplicate-pending-38-15 pairs (Release 18); release qualification.` Write it through the tool's close record.
38-10 | HELD | — | Live under r17-p38-10-author. Run 2/3 was red (47890415474); the run 3 static ACCEPT is held for the Actions outage (#2693/7494609254). The Progress cell says "the same sole holder" but never names it, so `task ready` reports CHECK instead of HELD | Append `; holder: r17-p38-10-author` to Progress
38-10M | WAITING | — | Waits on 38-10, which its Depends cell records. Its hosted macOS probe is $0 and runs on a hosted runner, so it can run where it is dispatched | None needed. Optional: it shares only `ci.yml` with 38-10, which is not a dependency under plan.md, so it could run alongside 38-10 if the probe goes in its own job
38-10W | FIX | 2,4 | Its trigger and proof say "on real Windows". No Windows machine is booked, and the release ruling says "Plan 38's Windows rows stay in, proved on hosted Windows runners at $0" (releases/17.md:139). Run 2/3's Windows failure was a fixture DACL problem, not transport (#2693/7493267164). Scope names no paths | Progress → `[ ] conditional: open only if 38-10's hosted Windows host-spawn shows a host-control transport gap (not a fixture failure)`. Focused proof → `Re-run 38-03's and 38-10's Windows selectors on the hosted windows runner; installed #682 allow and deny checks on the actual interpreter and loop`. Scope → `R: runtime_protocol/windows_handoff.py, runtime_protocol/verified_host_launch.py; A: astrid/core/execution/generic_host.py adoption path; #682 disposition`
38-11 | RULING | 1,2,4 | Depends leaves out 38-10, but its proof re-runs `host-spawn`, which 38-10 builds; the manager already treats it as waiting on 38-10 (#2693/7482327044). It posts pins on the Release 16 boards #2050 and #2030. Its review bar (R: green on every OS, no skip) cannot be met with no Mac booked, and it conflicts with pipeline.md:41 ("no new failures, never all green"). Nothing else in the plan does the landing | Question: does phase one land on `release/17/main` now under Land early, or only after 38-10 and 38-11? Recommended default: land now through the new row 38-L above. Then 38-11 → Depends `38-L, 38-10`; Focused proof `Final review round 4 of 4 on the integrated pair: by-id no new failures against release/17/main, the guards fail on a planted copy, host-spawn on hosted Ubuntu and Windows; macOS and real hardware are claims left for the Qualifier`; replace "post reviewed pins on #2050 and #2030" with "post on #2693 and the Lead's board"
38-12 | FIX | 1,2,3 | Depends is 38-11. D1 (inputs.md:124) and the core brief (core.md:28) only require 38-02 and 38-03 to land first; both have (`1ebb6b52`, `f4fc4714`). The route "N for the byte-identical base; S if broker transitions move" leaves a choice with no default. "designation bytes equal before and after" names no fixture, and none exists. `tests/test_role_custody_shared.py` and `runtime_protocol/role_custody.py` are new files the row doesn't mark as new | Depends → `38-02, 38-03 (merged on Runtime plan-38); merges to plan-38 after 38-11`. Route → `N: byte-identical base only (RoleCustodyAuthority, RoleBoundCustodyBroker, AuthenticatedCleanupActor, RetainedChildActor from astrid_runtime/custody_broker.py:627-1219); moving broker transitions is out of scope, so bring it to the Lead (D1)`. Focused proof: add `first capture designation and reference JSON from the pre-change tree into tests/fixtures/role_custody/ (new) and assert equality; tests/test_role_custody_shared.py is new`
38-13 | WAITING | — | Waits on 38-12, which its Depends cell records. Scope and proof are concrete. `tests/core/execution/test_custody_role_core.py` is a new file. The Agent worker environment fetches the Runtime at the lock, so `--producer ../astrid-runtime` works | Mark `test_custody_role_core.py` as (new)
38-14 | FIX | 1,4 | Bundles the R2 review with native qualification: "Re-run 38-01 to 38-10 on the final installed pair; Darwin test_operator_upgrade and test_relocation_real_e2e; Windows retained handles". No Mac is booked. plan.md (Narrow proof on cards) sends real-hardware and full-run claims to the Qualifier. The row also doesn't carry "at most 2 rounds" | Title → `38-14 Phase 2 review (R2, at most 2 rounds)`. Focused proof → `Review the phase-2 diff; findings become R2.<round>.<n> rows; by-id no new failures on the integrated pair`. Move the Darwin, Windows and installed-pair re-runs into claims left and into a Release 17 qualification row
38-15 | WAITING | — | Carried to Release 18 (Lead, #2696/7476756695). `task ready` shows it waiting on 38-09 only because the 38-09 row is stale | None; it clears once 38-09 is ticked

Also needs cleanup, though the rows are closed: the Progress cells of 38-02 and 38-03 still begin with "[ ] in flight ... holder: r17-p38-0N-author" before "[x] merged". The **Waiting on** line in plan.md still names 38-02 and 38-03, which are merged.

## Plan 09 (plans/09-install-and-update-confidence)

09-B1 | HELD | — | Replacement holder r17-p09-09-B-chatgpt-r2 has a reservation (#2687/7489667264) and has acknowledged it (7489999539). The chat is stopped until the production capacity receipt arrives; method A is due by Tue 8 Dec 18:00Z, otherwise method B with unqualified margins. The Progress cell doesn't record that wait ("notes before release are on the RELEASE post") | None while it is held. When it is released, record `[ ] waiting on production capacity receipt (method A by 8 Dec 18:00Z, else B)`
09-B2 | FIX | 1,3 | Scope says only "Agent installer consumers"; it names no file or function. It points to coordination with #697, but #697's work (38-08U) has landed on Agent plan-38 (`76a7354d`) and adds `Backend.preflight_update` and `Backend.check_update_manager` to `backend.py`. The proof says "existing focused Agent checks" but names none, and a new refusal needs a new test. The retained 09-B patch (`task/09/09-B` `7b4956f7`) already places the check in `astrid/installer/backend.py:Backend.stage`, before `_stage` downloads, and tests it in `tests/test_installer_sources.py` | Scope → `A: astrid/installer/backend.py:Backend.stage (pre-download capacity refusal on the selected volume) and the manifest reader for 09-B1's peak_bytes fields; tests/test_installer_sources.py. Plan 38 (38-08U) changes Backend.stop/start/register/verify and adds preflight_update; do not edit those (one writer per function)`. Focused proof → `pt tests/test_installer_sources.py tests/test_pack_import_compatibility.py tests/test_installer_backup.py; new cases: missing peak_bytes refuses, short selected volume refuses before any download (shutil.disk_usage monkeypatched), an adequate volume proceeds`
R | WAITING | — | Waits on 09-B1 and 09-B2, which its Depends cell records. 0 of 1 rounds used | None

Not a card, but a gap: plan.md:29 lists "after Plan 38, UR-15d/i" as a should. 09-A closed with that rerun in claims left. No open row reruns UR-15d/i once Plan 38's Agent change reaches `release/17/main`, so it depends on the Qualifier picking up 09-A's claims left. To make it explicit, add a Qualifier row, or a 09 row that depends on 38-L.

## Counts

| Verdict | Plan 38 | Plan 09 | Total |
|---|---|---|---|
| RUNNABLE | 0 | 0 | 0 |
| FIX | 7 | 1 | 8 |
| RULING | 1 | 0 | 1 |
| WAITING | 3 | 1 | 4 |
| HELD | 1 | 1 | 2 |
| DONE? | 10 | 0 | 10 |

Nothing in either plan is ready to dispatch now. The only runnable work is the landing step, which no card covers.

## Top recurring causes

1. **Records drift behind the work.** Merged or accepted work still reads open: 38-09 merged at `c074c49d`, but its row is unticked and still names its holder. Nine summary rows (P1, RS1, A1 to A3, L1, F1, G1, G2) say "not started" next to 38-xx rows that are `[x]`. The 38-02 and 38-03 cells mix "[ ] in flight" with "[x] merged". Because of this, `task ready 38` reports 17 WAITING lines where about 6 are real, and it shows 38-11 and 38-15 waiting on 38-09, which has merged.
2. **Venue and bar wording stayed from Release 16.** Rows still say "real Windows" (38-10W), "real macOS" (38-14) and "green on every OS, no skip" (R and 38-11), and post pins to the Release 16 boards (38-11). The Release 17 rulings say hosted Windows at $0, no Mac booked, and no new failures by id.
3. **A gate exists, but no card does the work.** Plan 87's 87-05 waits on "Plan 38's landing on release/17/main", and no Plan 38 row, PR or owner does that landing. The Runtime-first, Agent-re-vendor order is in inputs.md but not in tasks.md. The shared lock with Plan 121 isn't recorded.
4. **Dependencies are stricter or looser than the decisions behind them.** 38-12 depends on 38-11, while D1 says it starts after 38-02 and 38-03. 38-11 doesn't depend on 38-10, although it re-runs 38-10's job.
5. **Scope and proof are left vague.** 09-B2 says "installer consumers" and "existing checks". 38-12 says "designation bytes equal" with no fixture. 38-10W's scope names no paths.

## What a planning-stage check would have needed

- **A lint for stale or duplicate rows.** Fail when a row's Progress says "Row 38-xx" or "superseded by" and isn't written as `moved to`. Fail when a ticked task's merge SHA appears in a MERGED board post but its row is still `[ ]` or still names a holder. Fail when one cell holds both `[ ]` and `[x]`.
- **Every gate has a card.** When another plan's Depends names "X's landing on release/N/main", X's tasks.md must have a landing row (or Land-early line) with the repository order and the lock or pin re-vendor step. Run `git merge-tree` for each repository at planning time to list the conflicts, here the lock files and `test_vendor_lock.py`.
- **Venue words checked against the release's machine table.** Flag "real macOS", "real Windows" or "all three OSes green" in a Focused proof when releases/N.md marks that machine Not booked or names hosted runners.
- **Depends checked against decisions.** Compare each row's Depends with the decision it cites (D1 and the brief) and with the jobs its proof runs (38-11 runs `host-spawn`, which 38-10 creates).
- **Scope names `path:symbol`, and proof names test files.** Flag new files that aren't marked (new) and equality claims that name no fixture.
