# AG-WC-CA21 — verdict: the repository guards and ratchets

**Card:** AG-WC-CA21 (read-only verdict, route `N`), "repository guards and ratchets".
**Card asks:** for each guard, the drift it reports, its commit, and whether the fix is in code or a cited decision.
**Author:** `agent-green-orchestrator` (host `i-0f5ba4fcf5c3b74ef`), 19 Dec 2026, direct-worktree path.
**Base read:** `banodoco/astrid-agent` `release/18/plan-91` @ `40a40cc1e` (worktree `~/wt/91-AG-A3b`, env `~/wt/91-AG-A3b.env`).

## Verdict

**Seven ceiling ids across the four named files, all reproduced locally (`7 failed, 10 passed`). Five are stale guards about a facade/adapter that Plan 32's portable-generation refactor reshaped; the sixth is an unregistered exception class; the seventh — the core pack-boundary ratchet — is real architecture drift that needs a *recorded decision*, not a test edit. None is a lost product behaviour and none is a D5 retire.** The guards did their job: they are the drift alarm the lane wants pointed at this refactor.

| # | Guard file | Red ids | Drift | Kind | Fix |
| --- | --- | --- | --- | --- | --- |
| A | `tests/test_core_pack_boundary_guard.py` | 1 | ratchet *grew*: 15 new core→runpod couplings | architecture drift | **decision / code** |
| B | `tests/test_n1_permission_boundary_guard.py` | 1 | 34 raw uid/mode predicates outside `platform_helpers.py` | code | **code** |
| C | `tests/core/generation/test_public_route_guard.py` | 3 | `GenerationFacade` grew 11 lifecycle methods; `image`/`video` seams moved | stale guard | **stale-test** |
| D | `tests/packs/runpod/test_ratchet_invariants.py` | 2 | `RunPodPolicyMismatch` unregistered; `operate()` no longer AST-matchable | stale guard + registry | **stale-test** |

Reproduction (all four files, one env): `bash scripts/worker-env/agent-pytest.sh -q -rA tests/test_core_pack_boundary_guard.py tests/test_n1_permission_boundary_guard.py tests/core/generation/test_public_route_guard.py tests/packs/runpod/test_ratchet_invariants.py` → **7 failed, 10 passed**. The 7 failing ids are exactly the ceiling rows for these files (`ci/agent-ceiling.tsv`).

## Correction to the card (id count)

The card says "17 ids in 14 files". The sealed measurement gives **7 ids in 4 files**: `wave-c-cards.md` → `AG-C194 | 1 | tests/test_core_pack_boundary_guard.py | ci:C323`, `AG-C212 | 1 | tests/test_n1_permission_boundary_guard.py | ci:C360`, `AG-C52 | 3 | tests/core/generation/test_public_route_guard.py | ci:C114-C116`, `AG-C15 | 2 | tests/packs/runpod/test_ratchet_invariants.py | ci:C186-C187`. The other `*guard*`/`*ratchet*` files in the tree (`tests/test_skip_guard.py`, `tests/test_pack_action_census_ratchet.py`, `tests/test_thread_guard.py`, `tests/core/execution/test_execution_guards.py`, …) are green on the base and carry no ceiling row, so they are context, not card ids.

## Evidence

### A — core pack-boundary ratchet (`ci:C323`)

`tests/test_core_pack_boundary_guard.py::test_core_pack_boundary_ratchet_holds` runs `scripts/check_core_pack_boundary.py --check`, which diffs live findings against `scripts/reshape/baselines/core_pack_boundary.json`. The ratchet only shrinks (`check_core_pack_boundary.py:233`, "baseline only shrinks"); it reports **15 new couplings**:

```
astrid/core/cli/domain_tasks.py: pack_import 'astrid.packs.runpod' x1
astrid/core/execution/execution_contract_helpers.py: pack_name_literal 'runpod' x1
astrid/core/execution/machine_host.py: pack_name_literal 'runpod' x1
astrid/core/execution/target_provider.py: dynamic_pack_import 'astrid.packs.runpod.adapter' x2
astrid/core/execution/target_provider.py: dynamic_pack_import 'astrid.packs.runpod.machine' x1
astrid/core/execution/target_provider.py: pack_import 'astrid.packs' x1
astrid/core/execution/target_provider.py: pack_name_literal 'runpod' x1
astrid/core/generation/entries.py: pack_name_literal 'runpod' x1
astrid/core/generation/local_job.py: pack_name_literal 'runpod' x1
astrid/core/generation/placement.py: dynamic_pack_import 'astrid.packs.runpod.machine' x1
astrid/core/generation/placement.py: pack_name_literal 'runpod' x1
astrid/core/generation/placement.py: repo_pack_path 'packs/runpod' x1
astrid/core/generation/requirements.py: pack_name_literal 'runpod' x6
astrid/core/generation/requirements_apply_io.py: pack_name_literal 'runpod' x1
astrid/sdk/invocation.py: pack_name_literal 'runpod' x2
```

**Commit:** the newly-coupled files are Plan 32's machine-host set (`target_provider.py`, `machine_host.py`, `astrid/sdk/invocation.py`, `placement.py`) — GitHub history: `astrid/core/execution/target_provider.py` last moved by `aa37d8ab95` "R1.1 (32)" and `dae6a80c67` "R18-3 (32)" (both 12 Dec 2026). The baseline itself was last held by `cb5de6f235` "Hold boundary baseline under owner neutrality ruling" (12 Nov 2026). The baseline's own `note` fields already cite the **owner ruling 12 Nov 2026**: "core neutrality is an aspiration; no early generalisation while there is one provider and one engine. M11: a neutral machine interface when a second provider arrives."

**Kind — decision, not a test edit.** The ratchet is an anti-regression guard, so the fix is *not* to add the 15 rows by hand: either Plan 32 routes these calls through the neutral machine interface (a **code** change inside Plan 32's scope), or the owner/Lead records a decision to extend the baseline for the interim. The pre-existing baseline rows were admitted only under the 12 Nov owner ruling, so a further extension is the same class of decision. **Route:** Plan 32 (portable generation) owner, via the Lead.

### B — N1 permission boundary (`ci:C360`)

`test_production_uses_platform_boundary_for_permission_decisions` scans `astrid/**/*.py` for file-permission predicates (`S_IMODE`, `0o777` masks, and uid comparisons that are not the `(st_dev, st_ino, st_uid)` identity tuple) outside `astrid/core/execution/platform_helpers.py`. It finds **34 sites**:

```
astrid/sdk/storage_ownership.py: current-uid
astrid/core/engine_cli.py: current-uid (x2)
astrid/installer/backend.py: current-uid (x7)
astrid/installer/boundary_registration.py: current-uid, s-imode
astrid/packs/runpod/release_control.py: current-uid
astrid/packs/runpod/engine_snapshot.py: current-uid, s-imode
astrid/packs/rendering/rendering/renderers/remotion/root_preparation.py: current-uid
astrid/core/generation/engine_custody.py: current-uid
astrid/core/generation/engine_endpoint.py: current-uid, s-imode (x2 each)
astrid/core/generation/engine_readiness.py: current-uid, s-imode (x2 each)
astrid/core/pack/release_manifest.py: current-uid
astrid/core/pack/cli_manage.py: current-uid (x2)
astrid/core/execution/_child_import_receipt.py: s-imode
astrid/core/execution/generic_host.py: current-uid (x3), s-imode (x2)
```

Example: `astrid/sdk/storage_ownership.py:158` — `metadata.st_uid != os.getuid()`. The guard's own header names the boundary module it wants these to use (`platform_helpers.py`).

**Kind — code.** The guard has no baseline and no whitelist: it demands zero direct predicates, so the intended fix is to migrate the call sites onto the platform-boundary helper (or, if a site is genuinely outside the boundary's reach, to narrow the guard by a recorded decision). `platform_helpers.py` was last touched `5d841e3055` (6 Nov 2026); `storage_ownership.py` `117d757f53` (17 Nov 2026) — both predate the Release 18 base, so this is an unmet migration, not a fresh regression. **Route:** a `code` fix card (single boundary migration), owner of `platform_helpers.py`'s callers.

### C — public generation route guard (`ci:C114-C116`)

`tests/core/generation/test_public_route_guard.py` parses `astrid/sdk/generation.py` and asserts the `GenerationFacade`'s public methods equal `_PUBLIC_GENERATION_METHODS = {audio, image, video, workflow}` and that each routes through its registered central call. Three failures:

- `test_public_generation_routes_use_the_registered_central_paths`: `added=['claim','defaults','describe','generate','keep','launch','list','release','set_default','targets','unset_default']`, `missing=[]`.
- `test_route_guard_rejects_a_planted_public_bypass`: 4 errors — the method-set mismatch plus `video does not use its registered central route: expected=['generation.generate_video'], found=[]`.
- `test_route_guard_rejects_a_registered_method_that_skips_its_route`: `IndexError` at `_calls(image_method, "_invoke")[0]` — the `image` method no longer calls `_invoke`.

`GenerationFacade` (`astrid/sdk/generation.py:1466`) now exposes the generation verbs *and* a machine-lifecycle surface (`launch`, `list`, `targets`, `claim`, `keep`, `release`, `defaults`, `set_default`, `unset_default`, `describe`, `generate`). The guard's expected set and its `_invoke`/route seams were written before that surface existed.

**Commit:** `astrid/sdk/generation.py` was reshaped by Plan 32's R-series on 12–13 Dec (`99704b1bfe` "R18-2 (32)", `53ca3b93fc` "R18-6 (32)", `f8de58eb3b` "R1.8 (32)", `b3c4258b3a` "R1.15 (32)") and by `74bc53fecd` "Land Plan 116 on release/17/main (#797)" (14 Dec).

**Kind — stale guard.** `_PROVIDER_CALL_MIGRATIONS` (a whitelist of not-yet-migrated call sites) shows this file is a *ratchet*, not a behaviour test: the product change is deliberate and the guard simply has not caught up. Fix: extend `_PUBLIC_GENERATION_METHODS`/the seam expectations to the current facade, citing the Plan 32/116 commits; the guard stays a ratchet (new bypasses still fail).

### D — RunPod ratchet invariants (`ci:C186-C187`)

- `test_every_runpod_exception_name_is_receipt_safe_or_explicitly_excluded`: `unclassified RunPod exception class names: ['RunPodPolicyMismatch']`. `RunPodPolicyMismatch` is defined at `astrid/packs/runpod/reuse_policy.py:10` (first seen `1c08bd3c47` 14 Nov 2026, "RunPod reuse policy: ls and release are never blocked; paid paths fail closed") and re-exported in `adapter.py:20`, but it is absent from `astrid/packs/runpod/failure_diagnostics.py:103`'s `EXCEPTIONS` / the exclusion set.
- `test_runpod_host_target_operations_match_manifest_metadata`: `declared == operations` fails — `declared={'claim','keep','release','setup','ls','status'}` but the AST scan of `adapter.operate()` yields `operations=set()`. The adapter (`adapter.py:289`) now dispatches with an `if operation == "setup": … elif operation == "keep": …` chain, so the guard's extractor (looking for an `operation not in {…}` comparison) finds nothing.

**Commit:** `astrid/packs/runpod/adapter.py` last moved by `dae6a80c67` "R18-3 (32)" (12 Dec 2026) — the same portable-generation refactor.

**Kind — stale guard.** Both are the guard failing to follow a deliberate refactor: the extractor must read the new dispatch shape, and the new exception class must be classified as receipt-safe or explicitly excluded. Fix: update the extractor and register `RunPodPolicyMismatch`.

## Caveat recorded (dating the drift)

The worker checkout is a **shallow** `[blob:none]` clone (`git rev-parse --is-shallow-repository` → `true`), so `git log -S` cannot date a line. Commit hashes above come from the GitHub commits API by path. Note the `stale-test` trap `tasks.md` Triage rule 2 names: the release head is built from squash-merges (e.g. `20a90665a` "Land Plan 32 (#801)"), so a single commit rewrote many lines at once and does not "state the new behaviour and postdate the test's last change". The kinds here are therefore decided by the **product contract** (the facade/adapter/registry that exists) and the guards' own ratchet design, not by a date — as AG-WC-CA34 also recorded.

## Disposition

- **C, D — `stale-test`.** A fix card updates the guard expectations to the current facade/adapter and registers the new exception, citing the Plan 32 R-series and Plan 116. Ratchets stay ratchets (a new bypass still fails).
- **A — `decision`.** The core pack-boundary ratchet extension needs a recorded interim decision (the 12 Nov 2026 owner ruling is the precedent) or a Plan 32 code change routing the 15 call sites through the neutral machine interface. Route to the Lead/Plan 32 owner; do not hand-edit the baseline.
- **B — `code`.** One boundary-migration card moves the 34 predicate sites onto `astrid/core/execution/platform_helpers.py`.
- This card is read-only: no test, product or ceiling file is changed here. The 7 ids leave the ceiling only when their fix cards land and a hosted batch shows them absent with covering tests passing.

## Reused decisions

D5 (retire only behaviour outside the support line, with citation — not used here: nothing is retired); Triage rules 0–2 (`plans/91-agent-main-green/tasks.md`); green §3B prune order; owner ruling 12 Nov 2026 (core neutrality as an aspiration) as cited in `core_pack_boundary.json`.
