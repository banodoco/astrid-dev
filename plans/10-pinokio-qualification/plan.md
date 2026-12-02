# 10 — Pinokio qualification: engine controls, custody and fully-local

**Project:** Pinokio qualification

**Goal:** Safe Pinokio install, operation, update and recovery on supported systems, including recovery when Pinokio kills Astrid while busy.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 7–10 engineering days for must work, about two calendar weeks, plus about three hours on the owner’s machines; should work adds 3–5 days.

**Waiting on:** Release 16 freeze for shared journey files; announcement for RB-1 and hosted CI; Plan 38’s 38-02 and 38-03 for final Mac/Windows stray-process proofs and 38-06 for adapter edits. Agree paired recovery with Plan 09; Plan 30 reuses the KS-1 driver.

**Vision gaps:** [Platform reliability](../../vision/gaps/F-001-platform-reliability.md) (primary). [Supporting gap](../../vision/gaps/F-002-safe-user-control.md).

**Contributing:** [Astrid development skill](https://github.com/banodoco/astrid-dev/blob/257a80bab15f753f1164994ca024efd01a4205e0/agent/start.md).

In Pinokio on Windows, macOS and Linux, hosted or fully local, a creator can install, start, stop, update and uninstall Astrid without losing work. Astrid’s own Stop and Update refuse while busy and say why. If Pinokio quits or force-stops it anyway, work remains intact and the next Start recovers; interrupted updates leave a working pair; Uninstall keeps data unless the creator types DELETE.

## Goal and scope

**Must:** durable paired recovery for fully-local Update; deterministic kill-while-busy recovery through the real Linux engine; Linux hosted and fully-local qualification and Mac/Windows hosted rows on the Release 17 tuple; owner hand checks on Linux and Windows and a Mac fully-local Update. Record tested Pinokio versions and the engine’s inability to veto Stop or Quit. No separate custody provider: PIN-3 is dropped.

**Should:** Mac/Windows fully-local CI rows; run all steps after a failure with full logs; candidate-building script; shared Windows private-record helper; per-OS other-Runtime-unchanged check. Mac/Windows fully-local CI slips to Release 18 first.

**Later:** an upstream veto proposal through the owner’s contact, a hosted real Pinokio GUI row, and custody provider work. Engine-level veto is not an Astrid deliverable. Reuse Plan 07, Runtime and launcher work and Plan 29; preserve existing checks and do not claim simulated proof as native.

## Sequence and completion

PIN-0′ records and card rewrite first; PR-1 paired recovery and KS-1 real-engine kill witness can proceed in parallel. After Release 16 is announced, RB-1 and hosted Linux then Mac/Windows rows run. Batch owner sessions with Plans 09 and 30. Final Mac/Windows process proof waits for 38-02 and 38-03. The real Linux engine witness covers busy Stop and Quit, restart, intact data, no strays, free port and released lock, and an interrupted fully-local Update ending on a coherent pair. Hosted rows exercise actual busy refusal; owner checks cover Install, Start, busy Stop, busy Quit and reopen, Update and data-preserving Uninstall. Record limits and untested fully-local OSes.

Launcher changes land on `release/17/plan-10` in `astrid-pinokio`; Plan 31 records its exact SHA and `main` fast-forwards only at publication. The lane’s plan manager rewrites the cards to this scope first; see [tasks](tasks.md) and [scope review](evidence/2026-12-02-scope-review.md).

## Carried from Plan 07

This historical inventory is subject to the Release 17 must/should/later split above; the hosted GUI row is later work.

Plan 07 (Pinokio basic) closed on 7 Nov 2026 with hosted Linux, macOS and Windows rows passing all six steps on `main` (astrid-agent `709492fa`, App `915bfa84`, Runtime `f4c7a462`, launcher `d15c58b5`; run https://github.com/banodoco/astrid-agent/actions/runs/42421306190). These Plan 07 gaps are now part of this plan:

| Gap | Next step |
|---|---|
| The real Pinokio app is not exercised by the hosted rows: they run the launcher's own commands, not Pinokio's buttons or `pinokio.js` wiring | macOS: the owner tested the real Pinokio app by hand on 5 Nov 2026 and everything worked. Linux and Windows: not yet checked by hand. Add a hosted row that drives the Pinokio app itself |
| A process that ignores the graceful stop is left running after the refusal | Accepted fail-closed limitation; Plan 10 covers engine Stop/Quit |
| The "other Runtime unchanged" process check was dropped (it was macOS-only) | Add a per-OS check |
| A Windows Pinokio install made before the private-record fix keeps its inherited version records, so a stopped uninstall refuses (safely, keeping data) until one Update rewrites them | None needed while Pinokio has no users; recheck if any pre-fix install is reported |
| On fast runners the busy-stop task can finish before Stop lands; the row then sends Stop right after admission and accepts a clean stop, so a busy refusal is not exercised every run | Use a deterministic long-running test task |

## Test robustness

Getting the Windows Pinokio row to pass on 7 Nov 2026 took seven fix-and-rerun rounds. Each 20–40 minute run showed only the next failure, and early rounds had to guess the cause. These changes make one run show every failure, with its cause:

| Gap | Next step |
|---|---|
| A row stops at its first failed step, and its evidence was cut short: the receipt kept only the first 500 characters of an error, and Windows and macOS logs were not uploaded until added one by one | Run every step even after one fails, record each step's full error in the receipt, and always upload every Astrid log and install record for every OS |
| A test candidate is built by hand: repin, commit an App candidate, hash the manifest and install scripts, and start the run. The Release-1 workflow tests the Agent the App pins, not the Agent commit just landed, and forgetting that cost a run | One script that builds a candidate from the commits under test, starts the chosen rows and prints the run link, and refuses when the App does not pin the Agent being tested |
| Windows install records were written with inherited permissions that the Runtime's private read refuses, which caused three separate failures (installed packages, the selection record and version records) | One shared helper that writes every record the Runtime reads privately, plus a cross-repo test that each written record passes the Runtime's own Windows read |

## Read next

- [tasks.md](tasks.md): task index, routes, dependencies, focused checks, and completion evidence.
- [inputs.md](inputs.md): source identities, retained work, provenance, and evidence limits.
- [Project status and owner](../../README.md): queue authority.


## Historical Release 16 scope reconciliation (25 November 2026)

Superseded where it conflicts with the Release 17 scope above.

This is a proposed scoping amendment from [SYN-01](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md); scope, execution and publication remain subject to the existing independent reviews and owner decisions. Existing task progress, accepted decisions and historical evidence remain unchanged. Where historical sequencing differs, the following describes the proposed R16 task-level sequencing; it does not change existing delivery authority.

retain actual native engine hosted/local journeys on all three OS. Reuse current launcher and delivered setup; separate human-owned discovered ComfyUI from launcher-owned children. Do not call a descriptor or simulator native engine proof.
