# HIDING review: AG-S3f2

Base f7efe996f. Head 5936ea0b9. This was a read-only review: nothing was pushed, committed or edited. I built no new environment. I re-ran head with the existing `/home/user/wt/91-AG-S3f2.env`, using `agent-pytest.sh -v -rA --durations=0` on both files:
- **2 passed, 1 failed in 185.74 s.**
- Qwen passed: 7.14 s setup (the once-per-session wheel build) + 56.92 s call.
- `test_timeline_broken_link_scope_includes_extra_packs` passed.
- The timeline lifecycle test failed with `Timeout (>120.0s)` inside the hashed runtime install. The cause is local Python 3.13: the runtime lock pins numpy 1.26.4, which has no cp313 wheel, so pip builds it from sdist.

Collection is unchanged: 3 tests, and `--collect-only -rw` shows no warnings. Line numbers are head lines unless marked "base".

## Summary

| Card | Verifier finding | Verdict |
|---|---|---|
| AG-S3f2 (5936ea0b) | HIDING:ignore-failure at installed_wheel_cache.py:85; HIDING:harness at test_installed_child_path.py:16 and test_timeline_installed_skills.py:14 | **PARTIAL**. All three static findings are false positives. Nothing is hidden: no assertion, marker, timeout or selection changed. But the attach path **silently drops one isolation check**: the source-tree-leak guard now watches a directory that does not exist instead of the real build snapshot. Fix that (and delete the dead `_SESSION_CACHE` guard), then run the hosted proof. The timeline id cannot go green on this card in any case (see "Timeline stays red"). |

---

## Questions asked

### 1. Same source and build lock as base; stale wheels; keying

The source and build lock match base. `_build_wheel_once` (:93-152) follows `InstalledArtifactHarness.build` (installed_artifact.py base :639-724) step for step:
- `shutil.copytree(ROOT, …/source, ignore=_copy_ignore)`
- `BUILD_LOCK` / `RUNTIME_LOCK` taken from the snapshot
- a fresh build venv and `pip install --require-hashes -r build.lock`
- `python -m build --wheel --no-isolation` with `cwd=source_snapshot`
- `select_single_wheel`, then the distribution-name check

The runtime lock it hands to each test is the snapshot's copy, as in base (:647).

It differs from base in one way, and the change is stricter. In base, the build venv, the build-tool install and `python -m build` ran with the **inherited** environment: no `env=` at base :681-710, so they used the user's `HOME`, `~/.cache/pip` and `~/.config/pip`. Head runs all three under `_pip_environment` (:63-79): workspace `HOME`/`TMPDIR`, `PYTHONNOUSERSITE=1` and the session cache.

A stale wheel cannot be installed:
- The root is `tmp_path_factory.mktemp("installed-wheel-cache")`, which is new on every session (the run showed `<bt>/installed-wheel-cache0/wheel-build/dist/astrid-0.1.0-py3-none-any.whl`).
- `dist/` starts empty, and `select_single_wheel` fails closed on anything other than one wheel.
- `build/`, `dist/` and `*.egg-info` in the checkout are excluded by `_copy_ignore`.

Head is better than base here. Base's qwen test ran `pip install <ROOT>`, which builds **in-tree** and reuses or writes the checkout's `build/` (the worktree now holds a gitignored `build/lib/astrid/...` from the muse "before" run). setuptools does not prune files there.

The cache is keyed to the session, not to a source digest. That is acceptable, because the snapshot is taken at the first request in the session and the source does not change within a session. The only difference from base is when the copy happens (first request instead of per test).

The `_SESSION_CACHE` dict keyed by basetemp (:155-180) is dead code: a `scope="session"` fixture registered through `pytest_plugins` is already a single definition. It is also the one thing that *could* hand back a stale session. If pytest is run twice in-process with the same `--basetemp` (agent-pytest fixes the basetemp per call, and pytest clears it at session start), the dict returns a session whose wheel and cache paths were deleted. Remove it (retry step 2).

### 2. Fresh venv and install per test; leaks between tests

Each test still gets a fresh venv and install:
- **Timeline:** `build_installed_harness` (:184-249) creates `<tmp_path>/installed-timeline-skills/venv` per call. It installs the hashed runtime lock, then the wheel with `--no-deps --no-index`, then runs `pip check`. That is base's `install_dependencies=True` sequence (base :762-818).
- **Qwen:** still creates its own `venv.EnvBuilder` at :83.

Only the read-only wheel file and the pip cache are shared. The timeline test changes `site-packages/astrid/packs/timeline/docs/series/SKILL.md` (:159-170) and writes `runtime-protocol-source.pth` (:113). Both live in its own venv. The qwen venv installs the wheel file and never sees that copy, so nothing leaks.

`attach()` adds a check base did not have. `_require_installed_matches_wheel` verifies the RECORD hashes, *before* the test's own changes.

**One isolation property is lost (Defect A).** `attach()` sets `source_snapshot = workspace / "source"` (installed_artifact.py:888) with the comment "the path only feeds the 'no source path in lane output' check". In the helper's layout, that directory never exists. I confirmed this after the run: `test_timeline_skill_lifecycle_0/installed-timeline-skills/` holds only `pip-home pip-tmp venv`. The real build tree is `<bt>/installed-wheel-cache0/wheel-build/source`.

In base, `harness.source_snapshot` *was* the build tree. So the following checks guarded against leaks of the tree the wheel was built from:
- `probe_identity` import-path check (:983)
- `probe_identity` sys.path check (:999)
- `run_lane` output marker (:1054), which feeds the test's own `assert not (record.error and "source-tree path" in record.error)` at test :26
- `run_console` marker (:1128)

In head, those checks only cover `repo_root`. A wheel or `.pth` that pointed back into the build snapshot would now pass. Nothing exploits this today, but it is a quiet loss of exactly the "isolation" property the card says must be kept.

### 3. The pip cache

The cache lives under the pytest basetemp, not the user's cache. `pip_cache_dir = <mktemp root>/pip-cache`. The run showed 226 MB at `<bt>/installed-wheel-cache0/pip-cache/http-v2`. It is passed explicitly as `PIP_CACHE_DIR` to every helper pip subprocess (:77) and to the qwen `clean_env` (:109).

Where each install's cache came from in base:
- **Timeline:** used pip's default cache under a per-test `HOME=<ws>/pip-home` (base :752), not "no cache". The change is from a per-test cache to a per-session cache.
- **Qwen:** used `PIP_NO_CACHE_DIR=1` and already pointed `XDG_CACHE_HOME` at tmp_path, so the user's cache was never involved.

Hashes are still verified:
- Both hashed installs keep `--require-hashes -r <lock>` (:121-127, :210-218).
- pip checks the hash of every artifact it takes from its HTTP cache against the lock.
- pip uses a locally built cached wheel in hash-checking mode only when the recorded origin-archive hash matches. The worker venv has pip 26.3.1.

Qwen's unhashed installs share the same cache. They can only add cache entries, and every cache entry still has to pass the timeline install's hash check, so they cannot poison it.

No test asserts "installs from scratch", download counts, `direct_url.json` or provenance. I grepped both files: the qwen assertions are `returncode == 0` (:129, :131) and installed-location checks (:139-140), all unchanged.

**Qwen input change (ruled LEGIT).** :127 now installs `installed_wheel_session.wheel` instead of the checkout ROOT. This is prescribed by the card goal ("the installed-timeline and installed-qwen tests build the wheel once per session"). It is still a non-editable install with dependency resolution and without `--no-deps`. The wheel comes from the hashed build lock, which is the release path. The coverage lost is narrow: an isolated PEP 517 build of the checkout with unpinned build requirements, which is not what the test's comment (:121-122) claims to prove. Base's in-tree build also wrote into the checkout (see question 1), and head no longer does.

### 4. `pytest_plugins` in two test modules

This is allowed. pytest 9.0.2 only refuses `pytest_plugins` in *non-root conftest.py* files. In test modules, `Module` collection runs `consider_module` and registers the plugin. The repo already uses this exact pattern: `tests.helpers.bootmanifest2_r12` is required from both `tests/test_bootmanifest2_admission.py:14` and `tests/test_bootmanifest2_rollback.py:12`. The config has no `filterwarnings = error`, and the collection run shows no assert-rewrite warning.

The registration is global for the rest of the session. That only exposes one non-autouse fixture name and imports `scripts.reshape.installed_artifact` / `astrid.core.foundation.paths` at collection. There are no hooks and no autouse, so nothing changes for other tests. Only these two modules reference it (grep).

A conftest fixture is not the right alternative here:
- The card forbids editing `tests/conftest.py`.
- The two tests live in sibling trees (`tests/packs/vibecomfy`, `tests/reshape`), so a per-directory conftest would mean two fixture definitions and two builds, which is the very thing `pytest_plugins` avoids.

The HIDING:harness flags are false positives.

### 5. The flagged lines

- **installed_wheel_cache.py:85:** `subprocess.run(..., check=False)` is followed at :87-90 by `if result.returncode != 0: raise InstalledArtifactError(... + _redact_output(stdout+stderr))`. That is the same pattern as every base call site (installed_artifact.py base :663-674, :678-695, :702-716, …). Every call to `_run_checked` fails closed, and nothing is ignored. **False positive.**
- **test_installed_child_path.py:16 / test_timeline_installed_skills.py:14:** `pytest_plugins` registration, covered in question 4. **False positive.**

### 6. Assertions, markers, timeouts

None were changed:
- Every `assert` in both test files is byte-identical to base. The diff touches only the signature, the `PIP_CACHE_DIR` line and the install loop source in qwen, and the import and harness construction line in timeline.
- No marker, timeout, skip, xfail or deselect was added or touched. Both tests still run under the default `timeout = 120`, and qwen's subprocess `timeout=600` (:118) is unchanged.
- The helper adds three `assert`s (lock presence, distribution name, venv python). These replace base's explicit raises one-for-one.
- No product file and nothing under `scripts/` changed.

---

## Timeline stays red

This is not caused by this card and is not hiding, but the card's diagnosis needs correcting.

- **Hosted base (shard 6 at f7efe996):** the test did not "pass in 67 s". It **FAILED** in a 67.19 s call with `ArtifactIdentityError: foreign site-packages path leaked into child sys.path: /opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages`, raised from `_add_runtime_protocol` → `probe_identity` (test base :113, installed_artifact.py:1004). The `.pth` points at the host interpreter's site-packages, where `runtime_protocol` is installed. That failure is deterministic, and this change does not affect it. AG-S3 a3's table read the durations line as a pass.
- **Local Python 3.11 (muse):** the test reaches `assert "# Timeline editing" in timeline_main` (:139) and fails. `astrid/packs/timeline/docs/SKILL.md:7` reads `# Timeline`. This is a stale-test candidate.
- **Local Python 3.13:** the test times out in the numpy sdist build (no cp313 wheel), whatever the cache holds.

So this card can deliver the speed-up and qwen green, but not timeline green. Muse left the timeline id red and reported it, as the card required.

---

## Retry must

1. **tests/helpers/installed_wheel_cache.py:53-61, :93-152, :176-179, :247-249: restore the build-snapshot leak guard.**
   - Add a `source_snapshot: Path` field to `InstalledWheelSession`.
   - Have `_build_wheel_once` return the `source_snapshot` it copied (:98), and store it at :177-179.
   - In `build_installed_harness`, after `attach(...)`, set `harness.source_snapshot = session.source_snapshot` and call `harness.probe_identity()` once more before returning, so that the import-path and sys.path checks run against the real build tree.
   - Do not edit `scripts/reshape/installed_artifact.py`.
2. **tests/helpers/installed_wheel_cache.py:155-180:** delete `_SESSION_CACHE` and its comment, together with the lookup and store at :171-173 and :180. pytest's session scope is the single build-once guard, and the dict can only ever return a stale or deleted session.
3. Optional: at :68, use `os.environ.get("PATH", os.defpath)` to match base :751.
4. Change nothing else: no assertion, marker or timeout; keep the qwen `PIP_CACHE_DIR` line and the wheel install; keep `pytest_plugins` in both modules.
5. Proof:
   - `bash scripts/worker-env/agent-pytest.sh -v -rA --durations=0` on both files, base vs head. The pass/fail set must be identical: qwen passes, broken-link-scope passes, and timeline is red.
   - The card's 20 paired hosted repeat trials, which were not run. If workers cannot dispatch them, the coordinator must run them before merge. On hosted, the timeline id is expected to fail at `_add_runtime_protocol` exactly as base does. A *new* failure mode there is a regression.

**Follow-ups (separate cards, not this one):**
- (a) Hosted timeline `foreign site-packages` failure from the `runtime-protocol-source.pth` that points at the host site-packages (test :109-116). This is a test-harness defect with a product-guard interaction. Classify it as stale-test or test-bug, not flaky.
- (b) The `"# Timeline editing"` heading at test :139 against `astrid/packs/timeline/docs/SKILL.md:7` `# Timeline`. This is a stale-test decision; cite the commit that renamed the heading.
- (c) numpy 1.26.4 has no cp313 wheel in the runtime lock. This is an env/lock question for the 3.13 worker image only.
- (d) Correct AG-S3 a3's table row for timeline: hosted is FAILED at 67.19 s, not a pass.
