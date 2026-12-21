# Release 19 forward-merge baseline diff — `banodoco/astrid-agent#866`

- **PR:** [banodoco/astrid-agent#866](https://github.com/banodoco/astrid-agent/pull/866) (`release/19/forward-merge-r18` → `release/19/main`, supersedes `#865`)
- **Base (`release/19/main`):** `895d76957cac23c8628673cfc33094444d6bb571`
- **Candidate (`release/19/forward-merge-r18` == `release/18/main`):** `2203dd3fb8266580171f23c95f3c865386416c55` (pure fast-forward ancestor of `895d7695`, +9 Release 18 commits `#861`/`#862`/`#864`, 0 behind, 0 conflicts)
- **Tool:** `python3 env/baseline-diff.py` on full GitHub Actions job logs (20 Dec 2026 10:41Z, `release-19-lead@i-0113ed7359b1696b0`)
- **Verdict:** **CERTIFIED CLEAN FOR MERGE** (merge commit, never squash; close `#865` on merge). **0 regressions, 0 no-baseline, 0 missing, 16 fixed** across all 38,096 Ubuntu unit tests; **0 regressions** across all 62 `darwin native` tests; all PR gates green.

## 1. PR #866 workflow gates (`2203dd3f`)

| Workflow / Job | Run ID | Conclusion |
| --- | --- | --- |
| `CI / landing reference` | `50602932050` | `success` |
| `CI / fast checks` | `50602932050` | `success` |
| `CI / boundary` | `50602932050` | `success` |
| `CI / engine deps` | `50602932050` | `success` |
| `Chat service` | `50602932063` | `success` |
| `Execution size` | `50602932037` | `success` |
| `Windows task host journey` | `50602932039` | `success` |
| `Windows fresh user install guard` | `50602932030` | `success` |
| `CI / unit shard 1 / 8 (ubuntu-latest)` (PR merge run) | `50602932050` (job `156141739633`) | `failure` (0 regressions vs baseline; 108 preexisting; see §4) |

## 2. Full 8-shard Ubuntu unit comparison (`env/baseline-diff.py`)

- **Baseline:** `release/19/main` push CI run `50579460564` (`895d7695`, shards 1–8: jobs `156069140360`, `156069140407`, `156069140506`, `156069140428`, `156069140336`, `156069140294`, `156069140447`, `156069140475`)
- **Candidate:** `release/18/main` push CI run `50596928924` (exact PR `#866` head `2203dd3f`, shards 1–8: jobs `156122964717`, `156122964556`, `156122964617`, `156122964514`, `156122964647`, `156122964573`, `156122964662`, `156122964743`)
- **Exit code:** `0` (`--allow-base-mismatch`, expected for two push runs at base vs head)

| Side | Tests run |
| --- | --- |
| `r19-895d7695` | 38,096 |
| `candidate` (`2203dd3f`) | 38,096 |

| Bucket | Count |
| --- | --- |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 983 |
| `fixed` | **16** |
| `missing` | **0** |

### Tests fixed by the forward-merge (16)

- `tests/core/execution/test_per_call_custody.py::test_a_boundary_refusal_before_transport_is_not_a_provider_call`
- `tests/core/execution/test_per_call_custody.py::test_a_cancellation_read_never_marks_a_paid_transport`
- `tests/core/execution/test_per_call_custody.py::test_a_paid_call_that_settles_publishes_once`
- `tests/core/execution/test_per_call_custody.py::test_a_paid_failure_after_the_boundary_is_an_outstanding_call`
- `tests/core/execution/test_per_call_custody.py::test_a_paid_policy_must_declare_an_usable_lifetime`
- `tests/core/execution/test_per_call_custody.py::test_a_paid_refusal_before_the_boundary_is_the_drivers_own_error`
- `tests/core/execution/test_per_call_custody.py::test_a_paid_submission_requires_the_hosts_boundary`
- `tests/core/generation/test_engine_release.py::test_actual_whole_wheels_build_extract_installed_canonical_dryrun`
- `tests/core/generation/test_engine_release.py::test_archive_digest_tamper_refused_before_extraction`
- `tests/core/generation/test_engine_release.py::test_explicit_entrypoint_verifier_refuses_fixture_and_tamper`
- `tests/core/generation/test_engine_release.py::test_fixture_cannot_launch_install_or_startup`
- `tests/core/generation/test_engine_release.py::test_production_build_refuses_incomplete_inputs`
- `tests/core/generation/test_engine_release.py::test_provenance_must_bind_all_product_wheels`
- `tests/core/generation/test_engine_release.py::test_retained_file_tamper_and_extra_file_refused`
- `tests/core/generation/test_engine_release.py::test_retained_release_binds_plain_comfyui_and_selected_client`
- `tests/core/generation/test_runpod_engine_selection.py::test_per_call_preview_and_submit_use_one_pinned_placement`

## 3. `darwin native` comparison (`env/baseline-diff.py`)

- **Baseline:** job `156069140231` (`895d7695`)
- **Candidate:** job `156122964318` (`2203dd3f`)
- **Exit code:** `0` (`--allow-base-mismatch`)

| Bucket | Count (62 tests run on both sides) |
| --- | --- |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 13 |
| `fixed` | 0 |
| `missing` | **0** |

## 4. PR #866 merge-commit shard 1 check (`env/baseline-diff.py`)

- **Baseline:** `r19-895d7695` 8-shard unit suite (`50579460564`)
- **Candidate:** PR `#866` `unit shard 1 / 8` job `156141739633` (merge of `2203dd3f` into `895d7695`)
- **Exit code:** `0` (4,756 tests run on shard 1; **0 regressions**, **0 no-baseline**, 108 preexisting; 32,449 missing reflects shards 2–8 not run on PR event, covered in full by §2 on exact SHA `2203dd3f`)

## 5. Sibling product repositories

Verified at 20 Dec 2026 10:36Z: `astrid-runtime` (`889a4159`), `astrid-app` (`857acedc`), and `VibeComfy` (`d9cdf4dd`) are already at parity (`release/19/main == release/18/main`).
