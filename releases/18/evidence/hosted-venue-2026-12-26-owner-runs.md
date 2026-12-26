# R18 Hosted-Venue Verification — Owner-dispatched frozen-SHA runs (`2026-12-26T15:2xZ`)

Authority: Owner `@peteromallet` REQUEST [`#5722#issuecomment-8096184714`](https://github.com/banodoco/astrid-dev/issues/5722#issuecomment-8096184714) (reply_to `8096064338`, the `$0` disposable-venue audit on `#6098`).
Qualifier: `astrid-r18-qualifier` (`i-0b88ff94b46aa7da6`). Each §A run is on the frozen R18 tuple — Agent `db6f9b3532d120a35468609df3f115cf074de4bb`, App `0e1c9370721f1e6af183d425b7bd72c14b44e0b8`, Runtime `ee56b544d1cee829fd08758c72971372826c29fa`, Pinokio `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb`, VibeComfy installed pin `d9cdf4dd75` / cut `56b514392f`. **§C additionally reports matched Release 17 controls, which are NOT R18 reruns** (served R17 manifest `36c94a41850d…`; Agent `4bb39aa88ff5`, App `c53bbbb7869a`, Runtime `759fa41ed83e`) and are kept out of the R18 rerun count. Zero dispatches by the Qualifier, zero ref edits, `$0` spend.

## A. The six owner-dispatched runs

| # | Row | Repo / workflow | Run | Verdict |
| --- | --- | --- | --- | --- |
| 1 | Windows task host journey (two shells) | astrid-agent `windows-journey.yml` | `51965779660` (jobs `pwsh.exe` + `powershell.exe`) | **PASS** |
| 2 | Windows fresh install guard (long paths on/off) | astrid-agent `windows-install-guard.yml` | `51965789419` (2 jobs) | **PASS** |
| 3 | Windows `direct-windows` fresh install | astrid-agent `journey.yml` | `51965874160`; aggregate gate job `160674493499` (`Journey evidence (exact tuple)`, `## Journey evidence: PASS`, `15:22:16Z`) | **PASS** |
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

## C. Attribution — R17 controls prove the macOS failures are INHERITED, not an R18 regression

The owner dispatched matched **Release 17 controls** on the same R18 workflow, pinned to the served R17 manifest `36c94a41850d…` (app `c53bbbb7869a`, agent `4bb39aa88ff5`, runtime `759fa41ed83e`): `direct-macos-fresh` `51967469616` and `direct-macos` (`r0-handoff-then-update`) `51967481168`. **Both controls FAILED at the same stages as the R18 candidate:**

| Leg | R18 candidate | R17 control | Comparison |
| --- | --- | --- | --- |
| `direct-macos-fresh` | `51965851274` ❌ | `51967469616` ❌ | `install-bootstrap.log` **byte-identical except `Release 17`→`Release 18`**; `journey-result.json` `status:"fail"` + `error:"RuntimeError: install-bootstrap.log: exit 1…"` **identical**; `install.log` differs only in SHAs / temp paths / timings |
| `direct-macos` (R9 handoff → update) | `51965862001` ❌ | `51967481168` ❌ | driver message **byte-identical**: `RuntimeError: Candidate install --update exited 1 from the handed-off Release 9 install` |

- **Finding: the macOS install-journey failures are INHERITED.** The served Release 17 product fails the same two legs, at the same stages, with the same messages, on the same harness. **Not an R18 regression** — no R18 product change introduced it. It is a pre-existing red in the macOS install path (fresh bootstrap task-host startup; darwin owner-authority cleanup under `/private/tmp`).
- **By the bar's rule** ("new failures by test id against Release 17's own runs") there is **no new failure** — R17 is itself red here. The row read `unrun` only because R17's `journey.yml` (`49932440503`) **skipped** its direct rows: the red was latent, not absent.
- **Residual limit:** the control pins the R17 *product* (manifest) but runs the R18 *workflow*, so it excludes any R18 product change but cannot separate product from harness. Discriminating product-vs-harness needs an R17-workflow run, which never exists (R17 skipped the rows).
- **Disposition this supports:** record the macOS install journey as an **inherited red / named limit** (fix at its roots in a green-mains plan), **not** as a freeze-reopening R18 regression. The Lead decides; the Qualifier does not accept failures.
- **Artifact that would clear it:** a green macOS `direct-macos-fresh` + `direct-macos` on the frozen tuple.

### C.1 — Verified source root cause (frozen `astrid-runtime@ee56b544d1`)

Read-only source review at the frozen Runtime SHA, corroborating the Lead's verified attribution (`#6098/8096774225` §1). Zero reruns, zero frozen-branch edits.

- **Failure #1 — `direct-macos-fresh` (task host never leaves `starting`).** `astrid-runtime:runtime_protocol/services.py:1204` gates the `pack-host` `state="running"` transition on `owner.phase == "running"` (`bound = not darwin_host or owner.phase == "running"`). `_DarwinHost.event()` advances `phase` to `"running"` only on a `"bind"` message (`services.py:337-339`), sent over the `ASTRID_RUNTIME_CUSTODY_SERVICE_LAUNCH_FD` passed to Darwin `pack-host` at `services.py:1110-1143`. Product `astrid-agent` never reads that FD or sends `"bind"`, so `phase` stays `"starting"` → readiness timeout (`services.py:1209-1211`) → `_DarwinHost.drain()` raises `"Darwin foreground drain is unavailable or spent"` (`services.py:399-400`, `self.phase != "reaped"`) → Runtime exits `1` → `launchd` respawns. The registration / ready-file path (`astrid/installer/backend.py#L387-L402`, ready file written) is therefore separate from, and cannot satisfy, the missing bind handshake.
- **Failure #2 — `direct-macos` (`r0-handoff-then-update`, missing native owner authority).** `astrid-runtime:astrid_runtime/runtime_boundary.py:1381-1394` maps `OwnerPeerAbsent` → `retain_legacy_service_owner(...)` **on Linux only**; the Darwin branch (`:1395-1397`) calls `retain_owner_peer(...)` with no legacy fallback. An unbound Darwin rendezvous (`_address` → `<handoff_socket_parent>/astrid-owner-<sha256(instance_id)>/s`, `native_owner_peer.py:31-45`) raises `FileNotFoundError` in `_retain_darwin_owner_peer` (`native_owner_peer.py:257-294`; `:291-293` wraps `OSError` as `ProcessBindingError("native Darwin Runtime owner authority unavailable: …")`), which `runtime_boundary.py:1410-1411` re-raises as `BootstrapError("Runtime native cleanup refused: …")` — the exact `stop(old)` failure on both legs.
- **Both code paths are byte-unchanged `759fa41ed8..ee56b544d1`**, so no R18 product change causes either failure — consistent with the R17 controls failing identically (§C).

## D. Source vs installed App (preserved)

Run 6 exercises the App **source checkout** (`npm ci`) over `30` `opens-in-App` ops — **not an installed App binary**. The Tier-1 row "Agent writes open in the App" on an installed build stays **`unrun / held`**.

## E. R17 → R18 update/rollback kept distinct

Rows A.4 / A.5 are **fresh-install** and **R9-handoff-then-update** legs — **not** the R17 → R18 update/rollback journey. **The R17 → R18 update & rollback gate is explicitly UNQUALIFIED for Windows and macOS** (never executed on any venue, R17 or R18): the only green R17 → R18 update/rollback receipt is the Ubuntu-only `journey.yml` `update_rollback` — **PASS ×2** (`51871278960` / `51871289382`) on the frozen tuple — and is **scoped to Linux only**.

## F. Diff boundaries

Produced solely by `astrid-r18-qualifier` on branch `qual/r18-checks`. It is **independent of the proposal-only `#6179`** (`records/18/proposal-16-plan-split-review` — Release 18 pre-Final 16-plan split review) and touches no file, branch or thread of it; the two are kept strictly separate. Nothing here is merged, and no frozen release branch is edited.
