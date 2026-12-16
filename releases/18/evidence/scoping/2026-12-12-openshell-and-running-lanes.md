# Release 18 scoping — OpenShell, the two running lanes and Plan 134

**Date:** 12 Dec 2026, about 21:45 UTC · **Reviewer:** read-only scoping subagent for `release-18-lead`
**Sources:** astrid-dev `origin/main` cfc4ba19fe; Agent main 3bff5f5358, release/17/main f7efe996fe, release/18/main fc7f522171; Runtime main 958814ba03, release/17/main 6887d5ffa3; App main ee1c866a92, release/17/main bf30631f04; VibeComfy main 62e8b4aa84; PR #4265 head e1ad15cae2; boards #4080, #4081, #4074, #4087, #4341 (last page).

## Part 1 — OpenShell (Plans 15 and 123)

### Promise and state

- **Plan 15:** a Linux (KVM) preview option at sign-up. Astrid, its agents and projects run in an OpenShell microVM whose guest processes cannot see the creator's files, keys or network, while editing, import, agents, cloud and opt-in host ComfyUI generation, render, stop/resume and updates still work.
- **Plan 123:** each extension ships separately once proven: Linux GPU, in-box engines, macOS, Windows, folder shares, a status and permissions view, and gateway restart after reboot.
- **Done:** nothing has been dispatched. Plan 15 is 0/10 rows and Plan 123 is 0/11. No plan-15/123 or task/15/123 branches exist in any product repository.
  - The base the 2 Dec scope review found is still intact. Agent main and release/18/main carry `scripts/openshell/*`, `docs/setup/openshell-sandbox.md`, `tests/test_openshell_compose_policy.py` and the installer `--sandbox` flag. These files have not changed since Agent #523 (Release 15).
  - The pin is still **0.1.5**, below the 0.1.11 current at review time.
  - Plan 79 import is in App release/17/main (`91b16fc4`, `5fc548a1`).
  - Plan 38's Linux provider is in Runtime release/17/main (`293d3cc6`, `0dd06444`). `NativeProcessCustody.publish` still refuses without pidfd (`custody_broker.py:2758`). Plan 38 D7 assigns that fallback to Plan 15.
- **Remaining:**
  - Plan 15 must: 15-1 spike (pin bump, `pidfd_open` test), 15-2 custody without pidfd (conditional), 15-3 sign-up choice and rebuild guard, 15-4 catalog (fal, RunPod and WaveSpeed missing), 15-5 updates in the box, 15-P frozen-candidate proof. Estimate 10–14 engineer-days, plus 3–5 for 15-2.
  - Plan 15 should: 15-S backup.
  - Plan 123: all items are later or ship-when-proven, unsized ("TBD").
- **Cards:** both tasks.md files still begin with "R17-0 Rewrite cards". The brief names R17 managers, ChatGPT chats, hardening board #2428 and a "Release 16 announced" gate (Release 16 is Final). **An R18-0 rewrite is required.** Plan 15's cards are route-sized, but 15-3 spans App and Agent with two co-writers and should be split. Plan 123's cards are outcomes; each needs its own spike card first.

### Hard prerequisites

- **Release 17 work:**
  - Plan 38's provider and Agent adoption (38-06) have landed. 38-15 (the Agent copies, which edit `custody_broker.py`) moved to Release 18 unstarted with no lane. It edits the same file as 15-2.
  - Plan 09 (update outcome) is active in core. 15-5 changes wording only.
  - Plan 94 gates OS-2 only.
  - Plan 63 is not a card prerequisite. 15-P's "project intact" cases need a candidate that contains Release 17's final saving, so **15-P effectively waits for Release 17 Final** and a Release 18 candidate.
- **Base:** Runtime and App `release/18/main` are not cut. 15-2 and 15-3 need them.
- **Machines:**
  - A Linux x86_64 host with `/dev/kvm` for 15-1, 15-P and OS-9. This sandbox has none, and hosted-runner KVM is unverified.
  - The owner's Linux NVIDIA box for the attended 15-P run and OS-1.
  - An Apple Silicon Mac for OS-3/4 and Windows/WSL 2 for OS-5/6.
  - About 4.5 GB of disk per box. Keep boxes off the shared host, which lost the portable-generation workspace twice today.
- **Money and credentials:** 15-P needs one cloud generation with a spend-capped provider key and an agent sign-in.
- **Owner only:** go, machines, spend, and any change to the promise.
- **Can run offline on CPU now:** R18-0 and 15-0 records, 15-4 catalog and policy tests, 15-3 App copy and unit tests, and desk-checking 15-5 wording against Plan 09. Anything that boots a box needs KVM.

### Collisions

- **Portable generation:** small overlap.
  - Plan 32's findings edit `astrid/core/execution/{generic_host, machine_host, machine_attempts, machine_run, target_provider}.py`, `astrid/sdk/{generation,invocation}.py` and `machine_protocol.py`. Plan 15 touches none of these. 15-2 touches Agent `custody_broker.py` and Runtime custody and binding files.
  - Both lanes reserve on host board #2427, whose lane is held and unstaffed.
  - Indirect couplings:
    - 15-4 must list or refuse providers that Release 18 ships, including Modal (133) and managed endpoints (25).
    - 15-P exercises whatever generation path has landed. If Plan 32 lands after it, the affected cases must be rerun.
    - OS-2 overlaps Plan 12's Wan2GP engine.
    - The Plan 11 ruling makes installed packs running code wait on Plans 15 and 47.
- **Release 17 core:** 15-2 meets Plan 38's custody reservations (38-10 to 38-14). 15-3 and 15-5 share `RuntimeConnection/copy.ts` and update wording with Plan 09.
- **Release 18 plans with no lane:** Plan 30 B (`copy.ts`, `AstridUpdatesSection.tsx`) and Plan 20 (`WelcomeLocalSetup.tsx`) each need a single writer alongside 15-3. Plan 80 gates OS-7. 38-15 shares `custody_broker.py`.

### Recommendation

**Run OpenShell as its own small lane with a route X orchestrator. Do not fold it into portable generation.**
1. **Separate machine.** OpenShell needs KVM, an attended NVIDIA run and Mac and Windows witnesses. Portable generation is CPU-only, and its ruling forbids GPU, paid and live work.
2. **No shared files and no build-on.** The two lanes only meet at the #2427 reservations and at 15-P on the joined candidate.
3. **Portable generation is saturated.** It runs route S with four writers, 15 Plan 32 repairs under a spent review round, and an unstable disk. Adding OpenShell starves both.
4. **Low owner-attention cost.** At the start the lane is a serial spike and needs only an hourly check. Use the Release 18 hosted-deployer pattern, not the Release 17 ChatGPT managers.

The held host lane shares custody files but has no staff, so it adds no capacity.

**Cut order:** Plan 123 slips before 15-S, and 15-S slips before any Plan 15 must row. Within Plan 123, cut in this order:
1. OS-7 (needs Plan 80, which has no lane)
2. OS-2 (needs Plan 94 and a GPU)
3. OS-5 and OS-6 (Windows, experimental upstream)
4. OS-3 and OS-4 (macOS)
5. OS-1 (GPU, attended)

Keep OS-9 and OS-8 last. Both are Linux-only, harden the preview and can be tested on KVM or CPU.

**Biggest risk:** if 15-1 shows pidfd is still blocked and 15-2 is large, no pack task runs in the box. The owner must then narrow the promise or hold the preview.

**Minimum first slice:**
1. Refresh the brief and rewrite both card sets as R18-0. Pin Agent fc7f5221, Runtime 6887d5ff and App bf30631f until the Release 18 branches are cut.
2. 15-0 records.
3. The 15-1 spike on a named KVM host: bump the pin, run the full journey, test pidfd, and probe the Docker GPU driver for information only.
4. 15-4 runs offline in parallel.

The spike decides 15-2 and sizes Plan 123. Launch needs only the owner's go and the KVM machine.

## Part 2 — The two running lanes

### Portable generation (#4080 / #4081)

- **Outcome:** a previewed short-video job shows its implementation, engine, destination and cost boundary, and yields a verified clip or a useful refusal. The tool is authored publicly. Modal and native Wan2GP run unchanged through the same job, and local and rented steps work in both directions.
- **Critical path:**
  1. 32 F3, then the Lead lands 32.
  2. 12/E1, 133/M3 and 25/C25-03.
  3. 12/W4, then 17/PG17-4.
  4. 47/IP4 (also needs 133/M5) and 25/MIX.
  5. Installed paid A–G.
  6. 34/Q3, then the final reviews.

  Landing order: 32, then 12 and 133, then 17, then 47 and 25, then 34.
- **Cards (tasks.md):** about 30 done and 44 open.

| Plan | Done | Open | Notes |
| --- | --- | --- | --- |
| 34 | 4 | 2 | — |
| 32 | 17 | 15 | R used 1/1 and HOLD. The open rows are repairs R1.1–R1.15; 4 have holders. |
| 12 | 1 | 6 | — |
| 133 | 3 | 4 | — |
| 17 | 0 | 6 | — |
| 47 | 3 | 4 | — |
| 25 | 2 | 7 | — |

- **Decisions coming to the Lead:**
  - **(a)** Whether Plan 32 can land in Agent `release/18/main` without a second review round. The HOLD at de20672d has 13 blocking findings plus 2. At 21:30 on #4341 the orchestrator proposed per-finding negative controls, exact worker and joined SHAs, full marked Linux runs and size checks. Findings 2–6 are route S correctness issues: restart, ownership and paid authority. If that verification is judged insufficient, seek a second round from the owner.
  - **(b)** Agent #780, owed since 14:35. Assign the Windows lookup repair, keeping the identity guard, and set the route for the CT-3 custody correction. E1 is held on this.
  - **(c)** Reconcile Plan 128's render scope before RT1.
  - **(d)** Serialise merges with 55, 81, 82 and 92, none of which has a lane, and stagger CI.
  - **(e)** Host-symbol reservations with 13 and 83, whose lane is held.
  - **(f)** The disk and workspace instability.
- **Qualification (from the brief):** the Lead and Qualifier own installed and paid work under `releases/18/qualification.md`: the full GPU gate, Q2 pinned before freeze, A–G under separate spend authority, managed and hybrid receipts, and a re-run whenever a pin changes.
- **Risk: high.** All downstream work is behind the HOLD, the chain runs serially through five plans, and the claim needs owner-funded GPU trials. The cut returns the whole claim to the owner.

### Timeline format (#4074)

- **Outcome:** a standalone open timeline format in public `banodoco/teimlein`, with spec, implementation, operations, reference rendering, adapters and conformance. It is handed off at OCD-12 to Release 19 Plans 130 and 102.
- **Critical path:**
  1. OCD-7a, 8a and 8b.
  2. 8 and 9a.
  3. 9b and 10a.
  4. The 9c demo.
  5. 8c, 8d and 10b–10e, 11a and 9.
  6. 10, then 11, 11b and 11c.
  7. R (2 rounds), then OCD-12.
- **Cards:** 12 done (contract OCD-7 at teimlein `c2ce8089`) and 22 open. The three current cards are in correction (#4339). RS1 is spent. Estimate 52–75 engineering days, central 62.
- **Decisions coming to the Lead:**
  - None about Astrid landing: code lands only on teimlein `release/18/plan-129`.
  - CI staggering.
  - Confirm that Release 19's Plans 130 and 102 wait for OCD-12 ("a late format holds its Release 19 consumers").
- **Qualification:** proof is the orchestrator's fresh-CPU rerun of the published examples. `qualification.md` has no section for this lane, and installed qualification belongs to Release 19.
- **Risk:** about 62 days exceeds a typical patch, but the format ships independently. Record that Release 18 does not gate on OCD-12.

## Part 3 — Plan 134 placement (PR #4265)

Plan 134 lets a pack author animate SVG, Canvas2D or WebGL through one browser helper. It also makes Plan 128's planner reuse independent shots, so one camera edit redraws frames 438–515 instead of the whole 14-placement run. Estimate 11–21 engineering days.
- BR-1 to BR-4 are Dev-only evidence cards, followed by RS1.
- BR-5 edits Agent `ffmpeg/elements.py`, which Release 17's 128 CR-10 and 125 EA-2e also edit. BR-6 to BR-9 cover the helper, examples and proof.
- It waits on Plan 128 and Plan 125 work that is still active in Release 17's dependable lane. The PR asks only for "queued, non-gating" placement.

**Recommendation: back burner.** Record it as queued and non-gating, but open no lane and assign no capacity in this patch. Revisit once Release 17's dependable lane has landed 128 CR-10 and 125 EA-2e.
- A Rendering lane would be the fourth active owner conversation, after portable generation, timeline format and OpenShell.
- Its base has not landed.
- Running BR-5 across lanes forces the cross-lane write ordering that the PR itself warns about.

If early signal is wanted, BR-1 to BR-3 (synthetic, Dev-only) could later use a spare slot.
