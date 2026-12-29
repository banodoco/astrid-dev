# RF.1 harness preparation (prep, not proof)

**Owner:** `molten-workspace-orchestrator` — Lead ruling `R19-MW-RF1-HARNESS-OWNER`
([#5141/8149396065](https://github.com/banodoco/astrid-dev/issues/5141#issuecomment-8149396065), 28 Dec 2026).
**Covers:** row `78/RF.1`, and the `D2` and `24/R1.28` rows the witness re-runs.
**Executes nothing here.** This directory turns the machine-local freeze-day proof
(`/root/codex/le4/…`) into repo-resident artifacts so the
[witness run-sheet](../../../../releases/19/evidence/molten-witness-run-sheet.md)
runs turnkey on the freeze-day re-pinned tuple.

## What this is

The run-sheet's step `A.0`–`A.5` commands were machine-local and are not in the
repo. This directory re-creates them as runnable artifacts. Every value the
committed evidence does not fix is marked `PIN AT FREEZE` with its source, so
nothing here reads as a verified result. Reconstructing a value from a committed
source does not make it observed on the freeze-day tuple.

## Run-sheet row → artifact

| Run-sheet row | Artifact | State |
| --- | --- | --- |
| A.0a isolated install | [`install.sh`](install.sh) | stub — `PIN AT FREEZE` (machine-local `/root/codex/le4/run9/env.sh`) |
| A.0b pack add | [`install.sh`](install.sh) | parameters pinned from run-sheet A.0b / `LE-2(b)` |
| A.1/A.2/A.4 capture (`/capture?phase=before\|after`) | [`capture-controller.mjs`](capture-controller.mjs) | route + fixed sample list reconstructed from [report-small.md §"Visual retakes"](../live-proof-final/report-small.md) |
| A.1/A.2/A.3 chat + SDK acceptance | [`acceptance-route.sh`](acceptance-route.sh) | runner; invocation `PIN AT FREEZE` (run9 `w1-online.sh`) |
| A.2/A.3 pack-host pause | [`window.sh`](window.sh) | reconstructed from [report-small.md §"Pause windows"](../live-proof-final/report-small.md) |
| A.1 prompt | [`prompt/le4-prompt.txt`](prompt/le4-prompt.txt) | verbatim |
| A.1/A.3 fixtures | [`fixture-specs/`](fixture-specs/README.md) | 4-clip seed + 40-clip moderate + 136-clip heavy specs |

## Pins to set at freeze

- `RF1_APP`, `RF1_AGENT`, `RF1_RUNTIME` — the exact `release/19/main` heads
  ([run-sheet §"Pinned R19 tuple"](../../../../releases/19/evidence/molten-witness-run-sheet.md)).
- `RF1_PACK_PID` — the pack-host PID for the pause window (report-small.md
  §"Files, PIDs, ports"; recorded as `554`).

## Decisions outstanding (owner / Lead)

1. **Pack-host pause window — superseded on the pinned tuple.** The run9 wrapper
   was denied by the permission system before any window ran (report-small.md,
   §"Open items" item 1). On the pinned R19 tuple the Runtime `fb305cc0` carries
   the Plan 77 SV-2 `head_busy` fence, so a long read no longer needs a pack-host
   pause: run-sheet A.2 runs the negatives **on the fixed Runtime**, not inside a
   window. A permission rule is needed only if a freeze-day step still wants a
   window the fixed Runtime does not cover.
2. **11.0 s capture route — declared.** `capture-controller.mjs`
   (`AFTER_SAMPLES_RF1`) adds the 11.0 s sample and a `/seek?t=<seconds>` route on
   the same page; run-sheet A.4 reconciles it with the run9 controller at freeze.
3. **Chat-agent run.** Recorded `re-run when Codex returns`, not substituted
   (run-sheet A.5).

## What this does not do

It does not execute the proof, does not mutate `release/19/main`, does not
touch `plans/24-liquid-workspace` or the Runtime, and spends nothing. It is
`$0` CPU-only prep under the lane's `R19-MW-COMPLETE-PENDING-FREEZE` standing
ruling.

Signed: molten-workspace-orchestrator
