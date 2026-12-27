# Release 18 decision log

## Owner Option A `PUBLISH GO`, Scope/Exclusions, Known Ledger and Closure Dispositions (27 December 2026 at 18:46 UTC)

The owner [granted exact-SHA `PUBLISH GO`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127783753) for Release 18 (`0.1.2`, patch) on `#6098`, answering Binding Lead Ruling `R360.1` ([`#6098/8125877006`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8125877006)) and the corrected promotion preflight ([`#6098/8095017526`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8095017526)). This supersedes the older frozen preflight tuple (`Runtime ee56b544d1` / `Agent db6f9b3532` / `App 0e1c937072`).

### 1. Approved Option A Production Tuple and Promotion Path Waiver

| Component | Approved SHA | Promotion Action (dependency order) |
| --- | --- | --- |
| `banodoco/astrid-runtime` | [`319f9492eb8ce8237cd335e706cad25509489fe3`](https://github.com/banodoco/astrid-runtime/commit/319f9492eb8ce8237cd335e706cad25509489fe3) | 1st — `--merge` PR into `main` (`8ec76ce0b7812fcdd06ea9c0bd37040f74d5a896`) |
| `banodoco/VibeComfy` (installed pin, **V1**) | [`d9cdf4dd753df61619ce420feb77793715e5018b`](https://github.com/banodoco/VibeComfy/commit/d9cdf4dd753df61619ce420feb77793715e5018b) | 2nd — `--merge` PR `d9cdf4dd75` → `main` (`8251cd13aaf166b87e9e3ab0c4916f360960a9b1`, tree-identical to installed pin; unpinned `release/18/main@56b514392f` deferred to R19) |
| `banodoco/runpod-lifecycle` (installed pin) | `f96b87bf6f685acba8b2874c79c24f6f80afb066` (`0.3.1.dev0`) | Pin only (in `pins.json` / `install-manifest.json`) |
| `banodoco/astrid-agent` | [`3e5ee204d16b82057cf71b2476a3193448f96b43`](https://github.com/banodoco/astrid-agent/commit/3e5ee204d16b82057cf71b2476a3193448f96b43) | 3rd — `--merge` PR into `main` (`4b85af52990e4655ff3bbabf8df1b1ce4559f289`) |
| `banodoco/astrid-app` | [`787d6f0ca109762384a478ea66fac0c8ac219dfb`](https://github.com/banodoco/astrid-app/commit/787d6f0ca109762384a478ea66fac0c8ac219dfb) (+1 Final generated-copy `public/install-manifest.json` commit) | 4th (last) — `--merge` PR of landed manifest commit into `main` (`c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c`); triggers Railway `Reigh / production` |
| `banodoco/astrid-pinokio` | `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` | Already on `main` (unbranched) |

- **Explicit Release 18 waiver:** `release.md#promote-or-publish` step 3/4 literal fast-forward wording is waived for Release 18 in favour of history-preserving `--merge` PRs into `main` (matching Release 17 precedent `#176`/`#842`/`#467`/`#242`), preserving `protect-main` and zero pin cascade.
- **Authorized publisher:** `@peteromallet` executes the final merge/publish and Railway production verification; `release-18-lead` prepares the records, release notes, and [promotion runbook](promotion-runbook.md) and runs read-only verification.

### 2. Formal Lead and Owner Disposition of `Agent #1126` and `App #584` (Condition 1 Cleared)

- **`banodoco/astrid-agent#1126` (`9346c511fe`, CI `52064437191` PASS)** and **`banodoco/astrid-app#584` (`121e343851`)** are formally **ACCEPTED** as test-only review proof (`0` production files touched) **without moving production SHAs or repinning** (`R360.1` §1, `R360.2` [`#4423/8127711037`](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-8127711037) / [`#5722/8127711811`](https://github.com/banodoco/astrid-dev/issues/5722#issuecomment-8127711811), Owner GO [`#6098/8127783753`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127783753) §1 & §5.1).
- Independent code review ([`#6098/8127282219`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127282219)) cleared all three repos' production code (`Runtime` ACCEPT, `App` ACCEPT, `Agent` 0 blocking production defects). The sole Agent finding — two checked-in stale Runtime pin literals (`dd5a71d1` vs `319f9492`) in `tests/test_vendor_lock.py:76` and `tests/test_windows_path_budget.py:23/:125` while `runtime.lock.json` and `astrid/resources/runtime.lock.json` already pin `319f9492eb` — is test-only, already proved fixed verbatim by `Agent #1126`, and accepted on the Release 18 Known Ledger below. Three non-blocking observations carry to Release 19.

### 3. Modal L40S GPU Gate Carry-Forward (`$0` Additional Spend)

Under the [release GPU gate fallback](../../agent/shared/workstreams/release.md#state-the-claim-and-select-evidence), the frozen Phase-1 Modal L40S GPU qualification (`9/9` default slots PASS, `$0.28631865 / $50.00`, `0` active containers, [`2026-12-26-db6f9b3532-phase1-default-slots.md`](evidence/gpu-validation/2026-12-26-db6f9b3532-phase1-default-slots.md)) carries forward onto `astrid-agent@3e5ee204d1`: the path diff `db6f9b3532..3e5ee204d1` touches zero files under `astrid/packs/` and leaves `VibeComfy@d9cdf4dd75` and `runpod-lifecycle@f96b87bf6f` byte-identical.

### 4. Known Ledger Accepted for Release 18 Only (Carried to Release 19)

Accepted by `@peteromallet` in [`#6098/8127783753`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127783753) §4 for **Release 18 only** (non-harm; zero blocking data-loss, install/update breakage, or wrong-output defects):

1. **`38` Tier-B CI regressions** on `astrid-agent` (`#5752`, `#5834`) — non-harm, `0` Tier-A.
2. **2 Option A test-only stale Runtime pin assertions** on `astrid-agent@3e5ee204d1` (`tests/test_vendor_lock.py::test_one_root_lock_covers_all_known_runtime_paths` `:76`, `tests/test_windows_path_budget.py::test_installed_runtime_wheel_and_source_paths_stay_within_budget` `:23/:125`) — paired with accepted test-only proof `astrid-agent#1126@9346c511fe` (`52064437191` PASS); `runtime.lock.json` pins `319f9492eb`.
3. **`F-A`** — `h3_av` / `Steerable-Motion` node provenance mis-declaration (`R316.1`; graph execution unaffected).
4. **`three-products` `:1582`** — inherited from served Release 17 (`0` new, OFF-GATE `R334.1`/`R351.1`).
5. **`M-1..M-3`** — `modal_worker.py` packaging defects (`banodoco/astrid-dev#6120`, NON-HARM / Tier-2 because `--placement modal` is fail-closed on Release 18; `R354.1`).
6. **`astrid-runtime`** 1 waived expired xfail (`test_skip_registry.py`); **`VibeComfy@56b51439`** 2 pre-pytest gate debts (`strict-ready`, `canonical-parity`, deferred to R19).

### 5. Explicit Release-Note Exclusions (Unqualified Surfaces)

Approved to ship with explicit exclusions in [Release 18 release notes](release-notes.md):

1. **macOS and Windows served R17→R18 rollback:** Ubuntu 24.04 served install/update/rollback/re-update (`journey.yml` PASS ×2) is qualified; real macOS and Windows served rollback journeys remain unqualified on Release 18 (hosted `darwin native` + `windows-runtime-retention.yml` + paired `windows-install-guard.yml` 2/2 passed on exact Option A tuple).
2. **Non-Ubuntu-24.04 older-Linux systemd:** Ubuntu 24.04 only is qualified on Release 18; Ubuntu 22.04 / Debian 12 / Plan 30 UR-15 carry to Release 19.
3. **Installed-App binary boundary ("Agent writes open in App" / Q5–Q6 sub-rows):** Unqualified on installed App binary (App E2E `0` new regressions; `direct-journey.yml` 5/5 PASS; TF-4 and Remotion half of TF-3 unsupported on frozen R18 and carried under Plan 138 Option (b)).

### 6. Closure Dispositions and Post-Deploy Check

- **`#6179` 13-plan split (approved):** **5 Carry** (`67, 87, 90, 116, 121` → Release 19 `active`, held) + **Plan 34 D2** (`paused` on R18, `$0` R19 evidence planning only per `#6098/8109847425`) + **7 Pause** (`66, 79, 93, 94, 118, 124, 127` → `paused` with named custodians and restart conditions; Plans `125, 126, 138` already carried in `#6253`). See [2026-12-27-approved-13-plan-split.md](evidence/2026-12-27-approved-13-plan-split.md).
- **Plan 138 Option (b) & Plan 34 D2:** Confirmed.
- **Plan 29 post-publish real-install owner check:** Runs **post-deploy** (non-blocking for publication).

### 7. Condition 2 CLEARED — Independent Qualifier `ACCEPT` Verdict (`20:13Z`)

All pre-publication gates in [`#6098/8127783753`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127783753) §5 are now **CLEARED**; `astrid-r18-qualifier` transitioned its verdict from **`HOLD` → `ACCEPT`** ([`#6098/8129448585`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8129448585), [`#5722/8129447427`](https://github.com/banodoco/astrid-dev/issues/5722#issuecomment-8129447427), folded into `releases/18/checks.md` §4.38 at `#5728@529d6e55`):

- **All 6/6 `Lanes 52146846097` (`3e5ee204d1`) jobs + `darwin native` att.2 (`52048626630/161248303190`) independently verified `regression=0` (product regressions) vs frozen `51337783123` (`db6f9b3532`) / `51439994240`:**
  - `installed wheel` (`161248379883`): `3/3` pass (`3 passed, 56 deselected`, 0 errors).
  - `opt-in` (`161248380168` vs `158715607185`): `31/31`, `regression=0, no-baseline=0, preexisting=12`.
  - `integration shard 1/4` (`161248379976` vs `158715607614`): `573/573`, `regression=0, no-baseline=0, preexisting=39`.
  - `integration shard 2/4` (`161248380054` vs `158715607619`): `573/573`, `regression=0, no-baseline=0, preexisting=427`.
  - `integration shard 3/4` (`161248380039` vs `158715607847`): `572/572`, `regression=0, no-baseline=0, preexisting=237` (exit `0`).
  - `integration shard 4/4` (`161248380185` vs `158715607814`): `572/572`, `regression=1, no-baseline=0, preexisting=135` — sole ID `tests/stage1/test_capability_parity_gate_luna.py::test_every_ready_capability_has_a_passing_family_proof` (`Timeout (>120.0s)` at `118.92s` vs `102.92s` baseline; `0/10` changed files in `db6f9b3532..3e5ee204d1` touch `stage1` or capability proofs) **ruled ACCEPTED as the recorded R17/R18 `#4881` 2-vCPU 120s runner-load timing artifact (`0` product regressions, `$0`) under Binding Ruling `R360.4`** ([`#5722/8129334668`](https://github.com/banodoco/astrid-dev/issues/5722#issuecomment-8129334668)).
  - `darwin native` att.2 (`52048626630/161248303190` vs `51439994240/158954553201`, `67` vs `63` tests): `regression=0, no-baseline=0, preexisting=15`; `tests/packs/test_text_card_render.py::TextCardRenderTest::test_text_card_render_smoke` **PASSED**.
- **Zero unresolved qualification gates remain.** `releases/18.md` is finalized in `#6318` ready for `@peteromallet`'s single `APPROVED` review & merge (alongside `#5728@529d6e55`).
