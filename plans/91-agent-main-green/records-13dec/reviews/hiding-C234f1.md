# HIDING review: AG-C234f1 (Plan 91, CI-green lane)

Base f7efe996f, head bf95c2464. One file changed: tests/core/rendering/test_remotion_runtime.py (+61/-78). This was a read-only review. Nothing was pushed, committed or edited in the repo.

History was read in the full blobless clone (/tmp/claude-0/s/347072209355/scratchpad/r4/full). Experiments ran from scratch test files (/tmp/claude-0/s/347072209355/scratchpad/c234/) against the worktree, using the worker env.

## Verdict: PARTIAL

| Area | Verifier flag | Ruling |
|---|---|---|
| missing_home win32 wrapper (:494-529) | HIDING:env-default (0 -> 1) | **PARTIAL**. It supplies setup for the projection, and every path restores state. It drops implicit coverage of the HOME->USERPROFILE admission fallback, and it writes raw globals where `monkeypatch.context()` does the same job. Fix R1. |
| foreign origin `setenv` (:352-362) | none | **LEGIT**. This is the real input the current gate reads, not a bypass. |
| `timeout=5` (:469) | HIDING:timeout | **FALSE POSITIVE**. Same value as the removed `_probe_schema`, and nothing is widened. The call itself must still be retargeted (R2). |
| redundant deletions (2) | n/a | **LEGIT**. Both siblings pass at head. The prune TSV dates are wrong and one covering test is missing from it (R3). |
| 10 retargets | n/a | 8 LEGIT. missing_home is PARTIAL (R1). schema_probe is PARTIAL (R2): its new form is tautological. |
| 12 ids at head | n/a | 10 PASSED, 2 deleted. Whole file: 45 passed. Adapter file: 142 passed, 1 deselected (an addopts deselect that was already there; this diff does not touch it). Collect-only on the touched file and both importers: clean (50). |

---

## 1. Environment hunk: test_missing_home_preserves_windows_probe_environment (head :494-529)

**What it does.** It wraps `runtime._probe_environment` (monkeypatched, so teardown restores it). Only during that call does it pop HOME, set USERPROFILE / SYSTEMROOT / NODE_OPTIONS / PYTHONPATH, and set `sys.platform = "win32"`. A `finally` block restores everything.

**Restoration.** Every path is restored. The `try` covers `original_projection`, which is the only call that can realistically raise. The `pop`, `update` and assignment before the `try` operate on a plain dict and cannot fail. The `os.environ` it touches is not the real process environment either: `parent_installed_runtime` -> `_activate_server_environment` (:45-51) has already done `monkeypatch.setattr(os, "environ", values)`. The writes therefore land in a fixture-owned dict, which monkeypatch replaces at teardown. A scratch run confirmed that after the call HOME is back, USERPROFILE is absent and `sys.platform` is not win32. `monkeypatch` is therefore not required for correctness. It is still the idiomatic form, and with it the file contains no raw `os.environ`/`sys.platform` writes, which is what tripped `HIDING:env-default`.

**Is the global-win32 form even possible any more?** No. This was checked by experiment. The card's prescription was to patch `_local_schema._windows_schema_path_is_safe` to True and keep the global mock. That still fails, with `ctypes.WinDLL` raised from `owned_by_current_user` on the launch-artifact reference (remotion_runtime.py:1303 -> runtime_protocol/platform.py:121 -> windows_security). Past that point the launch artifact's closure check, `'platform': sys.platform` -> "consumer interpreter installation differs" (:1334-1336), refuses any platform other than the one that recorded it. Both checks arrive with **7c4e6e295** (26 Oct 21:15; absent at `7c4e6e295^1`, present at `7c4e6e295` :1184/:1207). The test's lines are from 749b32e09 (26 Oct 05:19). A product change that postdates the lines does exist, but it is 7c4e6e295, not only e09356558 as the card says. On a Linux-recorded launch artifact, only a projection-scoped simulation can pass without stubbing a security gate. The narrowing is therefore justified, and it stubs no gate.

**What is lost.** At base, `status.available` was asserted with HOME absent on "win32", which drove `probe_context`'s Windows fallback (remotion_runtime.py:324-327: `if sys.platform == "win32" and not home: home = USERPROFILE`). At head, `probe_context` sees HOME present and platform linux; I confirmed this with a spy. Nothing else in tests/ exercises that branch. `test_clean_probe_home_refuses_before_launch` covers only the POSIX refusal. In addition, the `for ... in calls` loop passes vacuously if `calls` is empty (this was also true at base).

The four asserted projection properties are unchanged and are exercised through the real status -> `_probe_node` -> `_owned_probe` path. That part is legitimate setup.

## 2. `monkeypatch.setenv(runtime.TIMELINE_SCHEMA_PYTHONPATH_ENV, origin)` (head :358)

**LEGIT.** The defect is injected through the configured env var that the current gate reads: `remotion_runtime_status` -> absolute-path check (:1553-1558) -> `_local_schema.verified_schema_path` (`configured != str(expected)` -> "origin differs", _local_schema.py:161-162). No gate is mocked. The old test used a `_owned_probe` mock that returned a probe-reported origin. Since 7c4e6e295, direct status runs no schema subprocess, so that mock was never reached (`assert not True` at base :374). Under the current design the configured path is the origin.

The assertions are per param and are as strict as the old single substring: relative -> "must be an absolute path"; absolute foreign -> "origin differs". `bad[schema_origin]` (:579-582) uses the same injection as the passing launch-bound sibling `test_bad_launch_binding_disables_remotion_before_render_but_keeps_plain_work[schema]` (:94-95). All of its refusal assertions are unchanged (plain ready, render not ready, `reason == status.reason`, render refused with reason).

## 3. `timeout=5` at head :469

**False positive.** The removed `_probe_schema` called `_owned_probe(..., timeout=_NODE_PROBE_TIMEOUT_SECONDS)`, and that constant is 5 (checked at 749b32e09, cda3074d0 and 7c4e6e295^1, remotion_runtime.py:30). The product's schema probes still use `timeout=5` (head remotion_runtime.py:1104, :1135). The file already uses this value: fixture `timeout == 5` (:33), `_owned_probe(..., timeout=5)` (:183), and `subprocess.run(..., timeout=5)` (:557). `communicate` is mocked to raise `TimeoutExpired` immediately, so the value has no effect on the outcome. Nothing is widened. The call it sits in is a separate problem (R2).

## 4. Redundant deletions

| Deleted (base) | Sibling (head) | Covers? | Head |
|---|---|---|---|
| `test_status_uses_explicit_server_environment` (base :305-322; lines from cda3074d0 26 Oct + 97cf9fb4c 1 Nov) | `test_status_uses_explicit_server_environment_and_launch_reference` (:55-70; 7c4e6e295/283e13c1b, 26 Oct) | Yes for the same ambient-foreign setenvs, `available`, `project_dir`, and `node_executable`, plus cli, version and an exact call count. The base's one extra assertion, `calls[0][1]["env"]["PATH"] == os.defpath` (probe env projected from the explicit env, not the ambient one), is covered by `tests/core/rendering/test_remotion_host_regressions.py::test_admission_reprobes_node_after_successful_launch` (:389-417, `calls[0] == (..., runtime._probe_environment(env), 5)` through `environment=`). | PASSED (sibling); 5 passed (host_regressions) |
| `test_filmstrip_backend_requires_schema_origin_before_registry_or_render` (base :376-404; a35f87500 26 Oct + 97cf9fb4c) | `test_direct_backend_validates_schema_before_registry_or_render` (:203-221; 7c4e6e295 + cda3074d0) | Yes. Same entry point (`capture_remotion_frames`), the foreign schema raises `FileNotFoundError` before registry regeneration, and `launched == []`. | PASSED |

Neither deleted name contains refuse/refusal/retired/absent/rejects. No fixture or helper was removed. The deletion is legitimate, but the prune TSV is wrong. It gives `citation_date` and `test_last_change` as `2026-12-12`, which is the shallow-clone date. See R3.

## 5. The 10 retargets

| Id | Old -> new | Strictness | Source | Ruling |
|---|---|---|---|---|
| bad[package] :578 | unlink `timeline-schema/package.json` -> `timeline-composition/package.json` | All assertions unchanged | `_REQUIRED_PACKAGES` drops timeline-schema at 7c4e6e295 (`^1` :33 has it; `7c4e6e295` :48 does not) | LEGIT |
| bad[schema_origin] :579-582 | `_owned_probe` origin mock -> configured foreign path | Unchanged | 7c4e6e295 (no direct schema subprocess; `verified_schema_path`) | LEGIT |
| direct_status :295-309 | `calls[1][0][:5] == python -I` -> `len(calls) == 1`; `not list(artifacts)` -> set unchanged vs before | Exact count is stricter. The artifact check holds the same claim (status writes none). The launch fixture's artifact already exists under `project.parent`; scratch-verified non-empty, so the old `not list(...)` could never hold | 7c4e6e295 (status runs only the Node probe, :1382-1386) | LEGIT |
| foreign x2 :352-362 | see section 2 | Per-param message | 7c4e6e295 | LEGIT |
| installed_bundle :611 | `path.parent.mkdir(...)` before write | Assertion unchanged; matches sibling :257 | `_registry_output_paths` -> `project_dir/src` at 7c4e6e295 (`^2` :328-331) | LEGIT |
| missing_home :494-529 | see section 1 | Projection asserts kept; admission fallback dropped | 7c4e6e295 (:1303/:1334), e09356558 | **PARTIAL -> R1** |
| real_isolated :552-559 | argv `[root, schema]` -> `[schema, REPO_ROOT, "source"]`; `is_relative_to(root/pkg)` -> `stdout == str(schema)` | Equality is stricter | 7c4e6e295 (probe argv schema/root/mode, `_SCHEMA_PROBE` :58-98) | LEGIT. Optional: use `runtime._schema_probe_source()` and assert `json.loads(stdout)["origin"] == str(schema)`, as product :1110 does. `_SCHEMA_PROBE` is only the template; the product never runs it as is. |
| real_owned_cleanup :442 | match "prior Remotion probe" -> "trusted Remotion probe cleanup is unproved" | `repeated.value.process is child` kept | "prior Remotion probe child custody is unresolved" exists at `7c4e6e295^1` :335 and is gone at 7c4e6e295. Custody now re-raises the stored fatal (:1517-1518), minted at :274-275 | LEGIT. Optional: `assert repeated.value is caught.value.__cause__`. |
| schema_probe :449-472 | `runtime._probe_schema(schema)` -> `runtime._owned_probe([python ... _SCHEMA_PROBE, schema, REPO_ROOT, "source"], ...)` | Assertions kept, but the subject is gone | `_probe_schema` is absent from 7c4e6e295 on (present at `^1` and at `97cf9fb4c^1`). Base :507 is blamed to 97cf9fb4c itself, a merge-resolution miss | **PARTIAL -> R2**. `_owned_probe` never reads argv contents, so this is the same call as the sibling `test_unresolved_probe_custody_is_fatal_to_launch_and_host_preflight` (:182-185) and exercises no schema-probe code. The schema probe that exists now is in `prepare_remotion_validation` -> `validate_context` (:1101-1104), wrapped by :1236-1255. |

**Retarget vs retire.** 97cf9fb4c kept these tests as "parent" tests and took the launch-bound product. All 10 claims (bad runtime refuses render, direct status bounded, foreign schema unavailable, stale registry refused, Windows projection, real probe origin, cleanup fatal x2) still hold in the current product. Retargeting is correct, and none should be retired.

## 6. The card's 12 ids at head (`agent-pytest.sh -q -rA`)

| Id | Head |
|---|---|
| test_bad_runtime_refuses_render_with_preflight_reason_and_host_keeps_other_work[package] | PASSED |
| ...[schema_origin] | PASSED |
| test_direct_status_runs_bounded_node_and_isolated_schema_checks | PASSED |
| test_filmstrip_backend_requires_schema_origin_before_registry_or_render | deleted (not found; redundant) |
| test_foreign_schema_origin_is_unavailable[/foreign/banodoco_timeline_schema/__init__.py] | PASSED |
| test_foreign_schema_origin_is_unavailable[relative/__init__.py] | PASSED |
| test_installed_bundle_refuses_stale_provisioned_registry | PASSED |
| test_missing_home_preserves_windows_probe_environment | PASSED |
| test_real_isolated_schema_probe_uses_configured_origin | PASSED |
| test_real_owned_probe_cleanup_failure_is_fatal_through_host_preflight | PASSED |
| test_schema_probe_preserves_real_owned_cleanup_failure | PASSED |
| test_status_uses_explicit_server_environment | deleted (not found; redundant) |
| siblings :55 and :203 | PASSED, PASSED |

Whole file: 45 passed. tests/packs/rendering/test_render_export_task_adapter.py: 142 passed, 1 deselected.

---

**Retry must** (tests/core/rendering/test_remotion_runtime.py only; leave every other hunk as it is):

**R1. :494-529 missing_home.** Replace the wrapper body with a scoped monkeypatch, require a probe call, and add the win32 HOME-fallback admission check that base got from `status.available`. Then change the comment to cite 7c4e6e295 (launch artifact owner check, remotion_runtime.py:1303, and closure platform check, :1334) together with e09356558. Scratch-verified to pass:
```python
    original_projection = runtime._probe_environment

    def win32_projection(environment=None):
        with monkeypatch.context() as scoped:
            scoped.delenv("HOME", raising=False)
            scoped.setenv("USERPROFILE", str(parent_installed_runtime.project.parent))
            scoped.setenv("SYSTEMROOT", r"C:\Windows")
            scoped.setenv("NODE_OPTIONS", "--require task-controlled.js")
            scoped.setenv("PYTHONPATH", "/task-controlled")
            scoped.setattr(runtime.sys, "platform", "win32")
            return original_projection(environment)

    monkeypatch.setattr(runtime, "_probe_environment", win32_projection)
    status = runtime.remotion_runtime_status(require_explicit_project=True)
    assert status.available, status.reason
    assert len(parent_installed_runtime.calls) == 1
    for _, kwargs in parent_installed_runtime.calls:
        ...  # the four existing assertions, unchanged
    # The launch artifact pins the recording platform, so admission's
    # HOME->USERPROFILE fallback (remotion_runtime.py:324) is checked directly.
    with monkeypatch.context() as scoped:
        scoped.setattr(runtime.sys, "platform", "win32")
        home = str(parent_installed_runtime.project.parent)
        runtime.probe_context(environment={"USERPROFILE": home}, python_executable=sys.executable)
        with pytest.raises(runtime.RemotionValidationError, match="absolute HOME"):
            runtime.probe_context(environment={"USERPROFILE": "relative"}, python_executable=sys.executable)
```
The file must have no raw `os.environ[...] =`, `os.environ.pop/update` or `sys.platform =` left.

**R2. :449-472 schema_probe.** Drive the product schema probe in `prepare_remotion_validation` (remotion_runtime.py:1101-1104) rather than a bare `_owned_probe` call. Keep the custody reset, `child`, the `communicate` -> `TimeoutExpired` mock and the `terminate_group` -> `cleanup` mock. Replace :463-470 with the following (scratch-verified to pass):
```python
    real_probe, seen = parent_installed_runtime.original_probe, []
    monkeypatch.setattr(runtime, "_UNRESOLVED_VALIDATION_PROBES", [])

    def owned(argv, **kwargs):
        seen.append(argv)
        if argv[-1] == "--version":  # the fixture's Node is not executable
            return subprocess.CompletedProcess(argv, 0, "v20.19.4\n", ""), {}
        return real_probe(argv, **kwargs)

    monkeypatch.setattr(runtime, "_owned_probe", owned)
    env = dict(parent_installed_runtime.environment)
    with pytest.raises(runtime.RemotionProbeCleanupError, match="cleanup is unproved") as caught:
        runtime.prepare_remotion_validation(
            artifact_directory=tmp_path / "validation", host_environment=env,
            python_executable=sys.executable, launch_id="e" * 32, contexts={"host": env})
    assert seen[-1][:5] == [sys.executable, "-X", "utf8", "-I", "-c"]
```
Add `tmp_path` to the signature. Keep `assert caught.value.process is child` and `assert caught.value.cleanup_error is cleanup`. Cite 7c4e6e295 in a comment (`_probe_schema` removed; schema probe inside launch validation). The `timeout=5` literal at :469 then goes away.

**R3. Prune TSV in final.md, no code change.**
- status row: `test_last_change` = `97cf9fb4c 2026-11-01` (blame: cda3074d0 2026-10-26 plus 97cf9fb4c). `citation_date` = `2026-10-26` (sibling :55 is from 7c4e6e295/283e13c1b). Add a second covering test for the probe-env PATH assertion: `tests/core/rendering/test_remotion_host_regressions.py::test_admission_reprobes_node_after_successful_launch` (PASSED at head).
- filmstrip row: `test_last_change` = `97cf9fb4c 2026-11-01` (blame: a35f87500 2026-10-26 plus 97cf9fb4c). `citation_date` = `2026-10-26` (sibling :203 is from 7c4e6e295 plus cda3074d0).

**Leave unchanged.** bad[package], bad[schema_origin], direct_status, foreign x2, installed_bundle, real_isolated and real_owned_cleanup (the optional tightenings above are not required), and both deletions.

**Proof for the retry.** The card's 12 ids with `-v -rA` (10 PASSED, 2 not found as deleted), the whole file, tests/packs/rendering/test_render_export_task_adapter.py, `--collect-only` on the touched file and both importers, and the static scan (expect `env-default` 0 and no new timeout literal).
