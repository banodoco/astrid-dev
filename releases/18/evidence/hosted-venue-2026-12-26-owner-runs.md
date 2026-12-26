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

### C.2 — Hosted macOS native-primitives control, test boundary & remaining CI results (`astrid-runtime` CI `51976797500` vs Dec 22 `51163960425`)

Authority: Owner `@peteromallet` NOTE [`#6098/8098130292`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8098130292) (`2026-12-26T16:45:14Z`). On `2026-12-26T16:40:05Z`, the owner dispatched `banodoco/astrid-runtime` `CI` run [`51976797500`](https://github.com/banodoco/astrid-runtime/actions/runs/51976797500) (`workflow_dispatch`, ref `release/18/main` @ frozen `ee56b544d1cee829fd08758c72971372826c29fa`). Independently verified by Qualifier via `gh api` against Dec 22 push run [`51163960425`](https://github.com/banodoco/astrid-runtime/actions/runs/51163960425) on the exact same revision (`$0`, zero dispatches by Qualifier, zero frozen-branch edits):

- **`darwin-native` ([`160703921820`](https://github.com/banodoco/astrid-runtime/actions/runs/51976797500/job/160703921820), `16:43:54Z`):** **`completed/success`** — `python -m pytest -q -m darwin_native` → **`61 passed, 11886 deselected, 1 warning in 135.46s`** on runner image `macos-26-arm64` `20261215.0569.1` (identical image and counts to Dec 22 `158016208718`: `61 passed, 11886 deselected, 1 warning in 139.12s`).
- **Actual test boundary (recorded explicitly):** `darwin-native` proves only that the hosted `macos-latest` (`macos-26-arm64`) runner executes Runtime's native Darwin primitives (`_DarwinHost` `"bind"` custody and `/private/tmp/astrid-owner-*` Mach peer retain) when a conforming test peer exercises them. **The native suite does NOT exercise the whole installer, `astrid-agent` `pack-host`, or the `journey.yml` end-to-end user journeys.** Both macOS installer failures (`51965851274` `direct-macos-fresh`, `51965862001` `direct-macos` R9 handoff → update) **remain OPEN** until the user journeys pass or an explicit release decision covers them.
- **`portability-lifecycle (macos-latest)` (`160703921687`, `16:41:38Z`, `macos-26-arm64` `20261215.0569.1`):** `completed/failure` — **`8 failed, 620 passed, 59 skipped in 36.63s`**. Exact **8/8** set equality with Dec 22 `158016208684` (`8 failed, 620 passed, 59 skipped`) and committed R17→R18 `releases/18/evidence/baseline-diff/astrid-runtime/macos-portability/preexisting.txt` (`0` new):
  1. `tests/test_portable_lifecycle.py::test_installed_foreground_runtime_owns_discovery_door_and_stops_cleanly`
  2. `tests/test_portable_lifecycle.py::test_installed_foreground_use_down_then_up_again`
  3. `tests/test_portable_lifecycle.py::test_installed_up_reports_occupied_browser_door_without_claiming_owner`
  4. `tests/test_portable_lifecycle.py::test_installed_up_wait_and_down_stop_the_exact_discovered_owner`
  5. `tests/test_portable_lifecycle.py::test_real_post_worker_finishes_after_runtime_daemon_process_is_killed`
  6. `tests/test_profile_services.py::test_installed_run_and_up_supervise_declared_service_and_report_status[run]`
  7. `tests/test_profile_services.py::test_installed_run_and_up_supervise_declared_service_and_report_status[up]`
  8. `tests/test_profile_services.py::test_service_child_receives_node_environment_without_import_or_custody_overrides` (macOS-only delta vs Ubuntu)
- **`portability-lifecycle (ubuntu-latest)` (`160703921767`, `16:42:01Z`, `ubuntu-26.04` `20261214.36.1`):** `completed/failure` — **`7 failed, 634 passed, 46 skipped in 54.94s`**. Exact **7/7** set equality with Dec 22 `158016208528` (`7 failed, 634 passed, 46 skipped`) and committed R17→R18 `releases/18/evidence/baseline-diff/astrid-runtime/ubuntu-portability/preexisting.txt` (`0` new) — items 1–7 above.
- **Final job results — `51976797500` `completed/failure` at `17:06:02Z`, all 13 jobs terminal (`7 success`, `5 failure`, `1 skipped`), diffed `0` new / `0` gone vs Dec 22 `51163960425` on the same frozen revision `ee56b544d1cee829fd08758c72971372826c29fa`** (`env/baseline-diff.py`, exit `0`; candidate and baseline result lines byte-identical apart from timing):
  1. **`unit (macos-latest)` ([`160703921488`](https://github.com/banodoco/astrid-runtime/actions/runs/51976797500/job/160703921488), `17:06:02Z`, `macos-26-arm64`):** `completed/failure` — **`110 failed, 10455 passed, 260 skipped, 13 xfailed, 367 errors, 68 subtests passed in 1434.37s`**. Diff vs Dec 22 `158016208184` (`…1316.40s`): **`preexisting=477`**, `regression=0`, `no-baseline=0`, `fixed=0`, `missing=0` — **`477/477`, `0` new, `0` gone**.
  2. **`unit (ubuntu-latest)` ([`160703921747`](https://github.com/banodoco/astrid-runtime/actions/runs/51976797500/job/160703921747), `17:03:12Z`, `ubuntu-26.04`):** `completed/failure` — **`106 failed, 10666 passed, 52 skipped, 14 xfailed, 367 errors, 68 subtests passed in 1292.18s`**. Diff vs Dec 22 `158016208595` (`…1031.97s`): **`preexisting=473`**, `regression=0`, `no-baseline=0`, `fixed=0`, `missing=0` — **`473/473`, `0` new, `0` gone**.
  3. **`sandbox-process-control` ([`160703921783`](https://github.com/banodoco/astrid-runtime/actions/runs/51976797500/job/160703921783), `17:05:35Z`, `ubuntu-26.04`):** `completed/failure` — **`117 failed, 10501 passed, 52 skipped, 13 xfailed, 367 errors, 68 subtests passed in 1362.50s`**. Diff vs Dec 22 `158016208748` (`…1369.05s`): **`preexisting=484`**, `regression=0`, `no-baseline=0`, `fixed=0`, `missing=0` — **`484/484`, `0` new, `0` gone**.
  - The run's `failure` conclusion is wholly the inherited red baseline (the three unit reds above and both `portability-lifecycle` reds all carry `0` new ids vs Dec 22); no R18 product change is implicated. See §E for the still-open R17→R18 update/rollback gate.
  - Completed `success` (`6/6` non-`darwin-native`, matching Dec 22): `boundary` (`160703921889`), `host-spawn (macos-latest)` (`160703921861`), `host-spawn (ubuntu-latest)` (`160703921833`), `host-spawn (windows-latest)` (`160703921876`), `typescript-client` (`160703921870`), `windows-realm-publication` (`160703921825`); `landing reference` (`160703923815`) `skipped`.

### C.3 — Darwin repair-candidate Stage 1 by-ID diff (`astrid-runtime` CI `51989591766` @ `cand/r18-darwin-runtime@fc698e3718` vs frozen `51976797500`)

Authority: R18 Release Lead REQUEST [`#5722/8100338066`](https://github.com/banodoco/astrid-dev/issues/5722#issuecomment-8100338066) + `#5722/8100366693` (owner-reopened freeze, the two bounded macOS installer repairs). Owner dispatched `banodoco/astrid-runtime` `CI` run [`51989591766`](https://github.com/banodoco/astrid-runtime/actions/runs/51989591766) (`workflow_dispatch`, ref `cand/r18-darwin-runtime` @ `fc698e371834945baf1e2fdfa4f1668c5af70507`, Agent override `0117f19562`). Independently verified by the Qualifier (`gh api` job logs + `env/baseline-diff.py --allow-base-mismatch`; `$0`, zero dispatches/reruns by the Qualifier, zero frozen-branch edits). Candidate tested commit `fc698e3718` = frozen `ee56b544d1` **+1** darwin-repair commit, so the cross-base diff is the meaningful one.

- **`unit (macos-latest)`** (`160744488739` vs frozen `160703921488`, `ee56b544d1`): candidate `97 failed, 10507 passed, 260 skipped, 13 xfailed, 367 errors`; base `110 failed, 10455 passed`. **`regression=0`, `no-baseline=0`, `preexisting=464`, `fixed=13`, `missing=0`** — `0` new (`baseline-diff.py` exit `0`).
- **`unit (ubuntu-latest)`** (`160744488741` vs frozen `160703921747`): **`regression=0`, `no-baseline=0`, `preexisting=460`, `fixed=13`, `missing=0`** — `0` new.
- **`sandbox-process-control`** (`160744488952` vs frozen `160703921783`): candidate `110 failed, 10547 passed, 52 skipped, 13 xfailed, 367 errors`; base `117 failed, 10501 passed`. **`regression=0`, `no-baseline=6`, `preexisting=471`, `fixed=13`, `missing=0`** — **6 NEW failures (gate).**
- **Gate detail (6 new IDs, all candidate-added, file `tests/test_darwin_legacy_owner_fallback.py`):** `test_an_unbound_darwin_host_is_withdrawn_and_reaped_not_refused`, `test_withdrawal_escalates_to_kill_for_a_host_that_ignores_term`, `test_a_settled_darwin_attempt_still_refuses_a_second_drain`, `test_a_child_whose_incarnation_is_unprovable_is_never_signalled`, `test_withdraw_refuses_a_host_that_already_bound`, `test_the_supervisor_withdraws_an_unbound_darwin_host`. Each calls `services._DarwinHost.retain()` → `process_binding.retain_child` → `_linux_call("retain_child")` → **`LinuxBindingError: linux retained child pidfd is unavailable`**; the job runs `tests/seccomp/run-suite.sh` under `tests/seccomp/openshell-like.json`, which **denies `pidfd_open` (ENOSYS) by design** and deselects `-m "... and not needs_real_pidfd"`. These 6 need a real pidfd but carry **no `needs_real_pidfd` marker**. All 39 file tests **PASS** on both `unit (macos-latest)` and `unit (ubuntu-latest)` on `fc698e3718`; the file is absent from both frozen-base logs (`0` occurrences) → no baseline, not inherited. **Artifact that clears it:** a `sandbox-process-control` re-run on a candidate whose unbound-host tests are marked `needs_real_pidfd` (or otherwise gated) showing `0` new — or the Lead's disposition/waiver.
- **Stage 2 (both macOS `journey.yml` rows) unblocked only on a self-consistent tuple:** `cand/r18-darwin-app@58effe95ec` now exists (`0e1c937072` +1, `public/install-manifest.json`), pinning `agent 27b628d430` / `runtime fc698e3718`; but the `cand/r18-darwin-agent` head is `178eae77ab` (`27b628d4` + agent runtime-pin bump). Manifest and agent head must agree before `journey.yml` is dispatched.

### C.4 — Darwin repair-candidate Stage 2 by-ID verify (`astrid-runtime` #196 CI `51993896230` @ `41773d26`) + Agent stage-2 diagnostics

Authority: R18 Release Lead RULING [`#5722/8101298725`](https://github.com/banodoco/astrid-dev/issues/5722#issuecomment-8101298725). Owner PR [`banodoco/astrid-runtime#196`](https://github.com/banodoco/astrid-runtime/pull/196) (draft/open, base `cand/r18-darwin-runtime@fc698e3718`, `+36/-0` in **1 file** — test-only). Read-only `gh api` GET + `env/baseline-diff.py --allow-base-mismatch`; `$0`, zero dispatches/reruns by the Qualifier, zero frozen-branch edits.

- **Two attempts exist on run `51993896230`; the cited job is attempt 1 and the run's current attempt is 2.**
- **attempt 1 — `sandbox-process-control` [`160758197204`](https://github.com/banodoco/astrid-runtime/actions/runs/51993896230/job/160758197204)** vs frozen `160703921783`: `11032` vs `10998` tests; **`regression=1`**, `no-baseline=0`, `preexisting=484`, `fixed=0`, `missing=0` — the red is `tests/test_fail_closed_g28.py::test_existing_server_poll_terminalizes_without_client_reads`. (Reproduces the Lead's numbers exactly.)
- **attempt 2 — `sandbox-process-control` [`160769288508`](https://github.com/banodoco/astrid-runtime/actions/runs/51993896230/job/160769288508)**: **`regression=0`**, same `11032`, `preexisting=484`. The single red does **not** reproduce on the identical head + identical fixture (`FAILED` attempt 1 → `PASSED` attempt 2, same node id) ⇒ **timing flake, attributed and cleared.** The Stage-1 sandbox gate (6 new `ENOSYS` IDs at `fc698e3718`, §C.3) is **closed by #196**.
- **Same-fixture check:** both job logs show `AGENT_OVERRIDE` empty and `AGENT_SHA=dba4fb42f2af9e47b45b389d84fdaff133cadb01` for candidate **and** frozen baseline — identical default `tests/astrid-agent.pin`.
- **`unit (ubuntu-latest)` [`160758197268`](https://github.com/banodoco/astrid-runtime/actions/runs/51993896230/job/160758197268)** (twin `160769290214`, log md5 identical `31c9079d993b8ba05aeb8d7c4838306a`): `11193` vs `11153`; **`regression=0`, `no-baseline=0`, `preexisting=473`**.
- **`unit (macos-latest)` [`160758197394`](https://github.com/banodoco/astrid-runtime/actions/runs/51993896230/job/160758197394)** (twin `160769330086`, md5 identical `1df851154d7e1f8a61d8f7263e66bb12`): `10984` vs `10945`; **`regression=0`, `no-baseline=0`, `preexisting=477`**.
- **6 `ENOSYS` new-test reds cleared:** `tests/test_darwin_legacy_owner_fallback.py` **34/34 PASSED** on the candidate, `0` on the baseline (file new in #196).
- **Limit:** cross-base diff — `STALE BASE: candidate merged into fc698e371834, baseline ran on ee56b544d1ce` (run as `--allow-base-mismatch`). A strict same-base comparison is unavailable because #196's base is the repair branch, not frozen `ee56b544d1`; the frozen red set is carried from §C.2.
- **Agent stage-2 diagnostics — `banodoco/astrid-agent` @ `e781b4ff`**, all on the exact Owner tuple `app=37a007cce4 / agent=e781b4fff9 / runtime=fc698e3718 / pinokio=1e4c1e77f0` (from `journey-result.json.candidate_checkouts`; `source-binding.json` locks `0fada19befac…`). Exact SHA bindings ✓, receipt integrity ✓, cleanup ✓:
  - `direct-macos-fresh` [`51994843015`](https://github.com/banodoco/astrid-agent/actions/runs/51994843015) / job `160761268076` / artifact `17930696660` (present): `status:"fail"`, `final_cleanup:"pass"`, `error:"RuntimeError: install-bootstrap.log: exit 1"`. Cause: `pack-host` service `state=failed, reason=cleanup_failed`; `service-pack-host.log` traceback `_start_darwin_custody_peer → peer.bind() → _await_ack("bind") → receive() → PackHostBootstrapError: Runtime custody exchange lost or oversized` + runtime logs `foreground drain is unavailable or spent`; `failure_diagnostics.before-cleanup.service_manager.error="manager command exited 113"`. Cleanup `{"clean": true, "problems": []}` ✓.
  - `direct-macos` (`r0-handoff-then-update`) [`51994853833`](https://github.com/banodoco/astrid-agent/actions/runs/51994853833) / job `160761320760` / artifact `17929648444` (present): `status:"fail"`, handoff `phase:"complete"` release 9, `error:"RuntimeError: Candidate install --update exited 1 from the handed-off Release 9 install"`; `update.exit_code=1` — `Runtime native cleanup refused: …legacy ownership was not proven: launchd could not describe gui/501/haus.astrid.runtime` (exit 113). `final_cleanup:"retained-after-upgrade-refusal"` = product's own upgrade-uninstall refusal (`exit_code=1`, both data roots kept), not a harness leak.
  - `Focused proof` [`51994739257`](https://github.com/banodoco/astrid-agent/actions/runs/51994739257) / job `160760869900` / artifact `17931130091`: proof-1 **25**/1 fail `test_darwin_custody_peer.py::test_start_binds_the_published_registration_and_defers_serving` (`AssertionError: custody channel closed before the expectation was met; assert b''`); proof-2 `82`/0, proof-3 `16`/0, proof-4 `5`/0 (`source-binding.json`: agent `e781b4ff` tree `6c29ae41`, runtime `fc698e3718` tree `1d623ef1`).

## D. Source vs installed App (preserved)

Run 6 exercises the App **source checkout** (`npm ci`) over `30` `opens-in-App` ops — **not an installed App binary**. The Tier-1 row "Agent writes open in the App" on an installed build stays **`unrun / held`**.

## E. R17 → R18 update/rollback kept distinct

Rows A.4 / A.5 are **fresh-install** and **R9-handoff-then-update** legs — **not** the R17 → R18 update/rollback journey. **The R17 → R18 update & rollback gate is explicitly UNQUALIFIED for Windows and macOS** (never executed on any venue, R17 or R18): the only green R17 → R18 update/rollback receipt is the Ubuntu-only `journey.yml` `update_rollback` — **PASS ×2** (`51871278960` / `51871289382`) on the frozen tuple — and is **scoped to Linux only**.

## F. Diff boundaries

Produced solely by `astrid-r18-qualifier` on branch `qual/r18-checks`. It is **independent of the proposal-only `#6179`** (`records/18/proposal-16-plan-split-review` — Release 18 pre-Final 16-plan split review) and touches no file, branch or thread of it; the two are kept strictly separate. Nothing here is merged, and no frozen release branch is edited.

## G. Repin rerun matrix (explicit)

The candidate is a *tuple*; a repin of any of Runtime/Agent/App changes the tuple and **invalidates every row whose evidence is bound to the old SHA**. Rows that must rerun, by repinned repo (Authority: RULING [`#5722/8101298725`](https://github.com/banodoco/astrid-dev/issues/5722#issuecomment-8101298725) §3).

| Repin | Rows invalidated — must rerun |
| --- | --- |
| **Runtime** | `astrid-runtime` `ci.yml` all 12 jobs (`unit` macos+ubuntu, `portability-lifecycle` macos+ubuntu, `sandbox-process-control`, `boundary`, `darwin-native`, `host-spawn` ×3, `windows-realm-publication`, `typescript-client`); `astrid-agent` `journey.yml` **both** macOS rows (Runtime pinned into the install); App `manifest-pin` check (`public/install-manifest.json` pins Runtime); Windows runtime-retention / install-guard / task-host rows |
| **Agent** | `astrid-agent` `ci.yml` (incl. `darwin-native`), `execution-size`, `fast checks`; `astrid-agent` `journey.yml` macOS rows; `journey.yml` Windows `direct-windows`; Windows task-host + runtime-retention rows; App `manifest-pin` check (pins Agent) |
| **App** | `astrid-app` `Tests` / `Lanes` / `manifest-pin` check; **all** `journey.yml` rows (fresh + handoff + update_rollback); the installed bootstrap bytes + `manifest_sha256` (`public/install`, `install.sh`, `install.ps1`) |
| **any of the three** | Linux `update_rollback` + Linux fresh install; the whole run-to-run Tier-1 by-id diff on the new tuple |
| **R17→R18 update & rollback (macOS, Windows)** | stays **UNQUALIFIED** unless separately executed — no repin cures it; the only green receipt is the Ubuntu-only `journey.yml` `update_rollback` (`51871278960` / `51871289382`), scoped to Linux (§E) |
