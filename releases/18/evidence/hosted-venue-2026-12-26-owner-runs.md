# R18 Hosted-Venue Verification — Owner-dispatched frozen-SHA runs (`2026-12-26T15:2xZ`)

Authority: Owner `@peteromallet` REQUEST [`#5722#issuecomment-8096184714`](https://github.com/banodoco/astrid-dev/issues/5722#issuecomment-8096184714) (reply_to `8096064338`, the `$0` disposable-venue audit on `#6098`).
Qualifier: `astrid-r18-qualifier` (`i-0b88ff94b46aa7da6`). Every run is on the frozen tuple — Agent `db6f9b3532d120a35468609df3f115cf074de4bb`, App `0e1c9370721f1e6af183d425b7bd72c14b44e0b8`, Runtime `ee56b544d1cee829fd08758c72971372826c29fa`, Pinokio `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb`, VibeComfy installed pin `d9cdf4dd75` / cut `56b514392f`. Zero dispatches by the Qualifier, zero ref edits, `$0` spend.

## A. The six owner-dispatched runs

| # | Row | Repo / workflow | Run | Verdict |
| --- | --- | --- | --- | --- |
| 1 | Windows task host journey (two shells) | astrid-agent `windows-journey.yml` | `51965779660` (jobs `pwsh.exe` + `powershell.exe`) | **PASS** |
| 2 | Windows fresh install guard (long paths on/off) | astrid-agent `windows-install-guard.yml` | `51965789419` (2 jobs) | **PASS** |
| 3 | Windows `direct-windows` fresh install | astrid-agent `journey.yml` | `51965874160` | **PASS** (incl. `Journey evidence (exact tuple)`) |
| 4 | macOS `direct-macos-fresh` fresh install | astrid-agent `journey.yml` | `51965851274` | **FAIL** |
| 5 | macOS `direct-macos` (`r0-handoff-then-update`) | astrid-agent `journey.yml` | `51965862001` | **FAIL** |
| 6 | Linux Agent-writes-open-in-App | astrid-agent `row4-agent-writes-open.yml` | `51965802368` | **PASS** (`134 passed`) — **App source checkout, not an installed App binary** |

### A.4 — first failing step (macOS fresh, run `51965851274`)

Step **"Run the matrix-owned lifecycle driver"** (`direct-macos-fresh`, install leg). Installer
`VerificationError: Astrid's task host didn't finish starting in time; see the log for the cause. state=starting, reason=none, last_exit=None`
(`astrid/installer/backend.py:2063`, `service_failure(crashed=False)`).

The task host *did* register — `{"event":"registered","executor_id":"astrid-pack-host","pid":5413,"capabilities":51,...}` plus `ready_written` — but readiness was never confirmed.
`service-pack-host.log` tail additionally logs `generic host recovery skipped unsafe legacy root /var/folders/…/T: … refused at /var: not a non-symlink directory; …` and `machine reaper not bound for modal (ValueError)`.
Artifact: `journey-receipt-direct-macos-fresh` (`17919027693`); files `evidence/fresh-install/install-bootstrap.log` + `install.log`.

### A.5 — first failing step (macOS r0-handoff, run `51965862001`)

Step **"Run the matrix-owned lifecycle driver"** (`direct-macos`, `r0-handoff-then-update` leg). The Release 9 handoff **passed** (`checks.handed_off_start = pass`); the candidate `install --update` then failed at
`_run_update_transaction` → `stop(old)` →
`Runtime native cleanup refused: native Darwin Runtime owner authority unavailable: [Errno 2] No such file or directory: '/private/tmp/astrid-owner-<hash>'`
(`astrid_runtime/runtime_boundary.py:1411`, darwin `retain_owner_peer`); the product rollback failed with the identical error.
Artifact: `journey-receipt-direct-macos` (`17918837254`).

## B. The four previously-missed passing evidence groups (audit §1) — reconciled, job-level PASS

| Platform | Repo @ SHA | Workflow / job | Run / job | Verdict |
| --- | --- | --- | --- | --- |
| Windows | astrid-agent@db6f9b3532 | `chat.yml` `windows-launchers` | `51337783293` / `158688365545` | **PASS** |
| Windows | astrid-agent@db6f9b3532 | `windows-runtime-retention.yml` | `51337793564` / `158601075142` | **PASS** |
| macOS | astrid-app@0e1c937072 | `test.yml` `release-tooling-macos` | `51501576693` / `159161183081` | **PASS** |
| Windows | VibeComfy@d9cdf4dd75 & 56b514392f | `ci.yml` `workflow bundle imports (windows-latest)` | `50579471598` / `156069173366` & `50815655566` / `156824848283` | **PASS** (run-level red on unrelated Linux `test` / `browser-boot`; `workflow-loading-compatibility` is `if: pull_request` → skipped on push) |

## C. Attribution and remaining gap

- **Not an R18 whole-run regression** by the bar's definition (whole run to whole run vs R17 served): R17 `journey.yml` (`49932440503`) **skipped** its direct rows, and no macOS install/update venue has ever executed on R17 or R18 (audit §3: `update_rollback` is `runs-on: ubuntu-24.04`). There is **no baseline to regress from**.
- **But the macOS install-journey row is no longer merely "unqualified" — it executed and FAILED.** That is worse than the prior disposition and must be named in the release notes.
- **Both failures are darwin-only code paths** (`native_owner_peer` / owner-authority under `/private/tmp`, and the launchd/service-manager readiness gate) across two independent legs, so this is not a run-to-run flake.
- **Artifact that would clear it:** a green macOS `direct-macos-fresh` + `direct-macos` run on the frozen tuple, **or** an Owner/Lead ruling that the macOS install-journey row is off-gate with both failures named in the release notes ([`release-qualification.md#os-coverage`](../../../agent/shared/workstreams/release-qualification.md#os-coverage-of-the-tier-1-bar)). Root cause is the `astrid_runtime` darwin owner-authority `/private/tmp` path (Runtime `fixes` owner), unless proven a runner `/tmp`-env harness artifact.
- **Owner re-dispatch (`15:21Z`) — reproduced:** the `direct-macos` r0-handoff re-run `51967481168` failed **again** with the identical error (`Candidate install --update exited 1 … native Darwin Runtime owner authority unavailable`, `15:28:55Z`) → **deterministic, not a flake**. The `direct-macos-fresh` re-run `51967469616` was still in progress at report time.

## D. Source vs installed App (preserved)

Run 6 exercises the App **source checkout** (`npm ci`) over `30` `opens-in-App` ops — **not an installed App binary**. The Tier-1 row "Agent writes open in the App" on an installed build stays **`unrun / held`**.

## E. R17 → R18 update/rollback kept distinct

Rows A.4 / A.5 are **fresh-install** and **R9-handoff-then-update** legs — **not** the R17 → R18 update/rollback journey (Ubuntu-only `journey.yml` `update_rollback`, already **PASS ×2** `51871278960` / `51871289382` on the frozen tuple). The R17 → R18 update/rollback gate is unchanged and green.
