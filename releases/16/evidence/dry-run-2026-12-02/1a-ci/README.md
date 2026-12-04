# R16-Q-80 · Agent CI · 2 December 2026

**Row 1a CI verdict: failing.** Candidate `46832845697` has **three new primary failing IDs versus R15** in Darwin, Ubuntu shard 4, and Ubuntu shard 8. All three IDs also fail in the same-head control. The eight candidate shard results match that control by every parsed status and test ID. The whole-run control match fails on Darwin. Its audio MP4 test passes in the candidate after failing in the control, and the shared transition failure has a different diagnostic. Candidate Lanes `46849174114` has no verdict in this report.

## Inputs and job coverage

The Qualifier supplied the REST metadata and original job-log bodies for `banodoco/astrid-agent` in [raw2](/home/user/codex/q80/raw2). Each CI run has 16 jobs with 15 usable whole-job logs. Each `landing reference` job is skipped, and its apparent `.log` is an HTTP 404 `BlobNotFound` response body. Every scheduled pytest job has a complete result.

| Role | Run ID | Attempt | Event and branch | Head SHA | Action conclusion |
| --- | ---: | ---: | --- | --- | --- |
| Candidate | 46832845697 | 1 | `workflow_dispatch`, `release/16/main` | `b005b6a335dcf34f87555ad8d465157eddfd3b0b` | Failure |
| Control | 46789238588 | 1 | `push`, `release/16/main` | `b005b6a335dcf34f87555ad8d465157eddfd3b0b` | Failure |
| R15 | 45658943056 | 1 | `push`, `release/15/main` | `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5` | Failure |

| Job | Candidate ID | Control ID | R15 ID | Conclusion in all three | Pytest result |
| --- | ---: | ---: | ---: | --- | --- |
| Unit shard 1 / 8 | 143293957576 | 143147137837 | 139368290581 | Failure | Complete |
| Unit shard 2 / 8 | 143293957570 | 143147137908 | 139368290347 | Failure | Complete |
| Unit shard 3 / 8 | 143293957697 | 143147137793 | 139368290124 | Failure | Complete |
| Unit shard 4 / 8 | 143293957755 | 143147138036 | 139368290085 | Failure | Complete |
| Unit shard 5 / 8 | 143293957587 | 143147137864 | 139368290197 | Failure | Complete |
| Unit shard 6 / 8 | 143293957632 | 143147137924 | 139368290200 | Failure | Complete |
| Unit shard 7 / 8 | 143293957558 | 143147137910 | 139368290415 | Failure | Complete |
| Unit shard 8 / 8 | 143293959559 | 143147137854 | 139368290682 | Failure | Complete |
| `darwin native` | 143293957592 | 143147137728 | 139368290091 | Failure | Complete |
| `fast checks` | 143293957575 | 143147137801 | 139368289695 | Success | Complete, zero primary failures |
| `windows-native-and-installer` | 143293957337 | 143147137835 | 139368290499 | Success | Complete, zero primary failures |
| `unit` aggregate | 143348741804 | 143191688568 | 139430566315 | Failure | No pytest result |
| `boundary` | 143293957293 | 143147137912 | 139368290035 | Success | No pytest result |
| Release wheel / Python 3.11 | 143293957370 | 143147137779 | 139368289999 | Success | No pytest result |
| Release wheel / Python 3.12 | 143293957157 | 143147137310 | 139368290313 | Success | No pytest result |
| `landing reference` | 143293959391 | 143147140226 | 139368292192 | Skipped | No log or pytest result |

The run and job inventory (`run-job-inventory.tsv`, not kept in the repository) records status, conclusion, log coverage and SHA-256 for every job. The step inventory (`run-job-step-inventory.tsv`, not kept in the repository) records the name, status and conclusion of each supplied REST step. These step names, statuses and conclusions match across all three runs. Jobs without pytest results contribute no passing test IDs.

## New IDs and the control difference

| Candidate job | Exact test ID | R15 | Same-head control | Candidate evidence |
| --- | --- | --- | --- | --- |
| Darwin `143293957592` | `tests/integrations/test_r14_builtin_transitions.py::test_new_builtin_transition_choices_commit_and_visualize` | Passed | Failed with `UpgradeError: generic Astrid pack host has active child work; upgrade refused` | Failed when `rendering.timeline_visualize` exited 1 with `missing or invalid launch validation; explicit owned validation required`. Candidate log (`/home/user/codex/q80/raw2/cand/143293957592.darwin_native.log:3818`, not kept in the repository) |
| Ubuntu shard 4 `143293957755` | `tests/packs/h3_av/test_edit_inputs.py::test_existing_requests_compile_byte_identically_to_baseline[watermark-raw0]` | Passed | Failed with the same `compilation.json` hash mismatch | Failed the byte-identity assertion. Candidate log (`/home/user/codex/q80/raw2/cand/143293957755.unit_shard_4___8__ubuntu-latest_.log:13599`, not kept in the repository) |
| Ubuntu shard 8 `143293959559` | `tests/test_user_state_side_stores.py::test_tree_ratchet_holds` | No parsed result | Failed with the same side-store assertion | Failed the ratchet with three unclassified home/XDG side stores. Candidate log (`/home/user/codex/q80/raw2/cand/143293959559.unit_shard_8___8__ubuntu-latest_.log:24320`, not kept in the repository) |

The sole candidate/control outcome difference is `tests/packs/test_audio_render.py::AudioRenderTest::test_rendered_mp4_contains_audio_stream` in Darwin. Candidate passed. Control and R15 failed because rendering did not stabilize before the candidate reconciliation deadline. This is an improvement in the observed outcome and prevents exact whole-run parity. One same-head observation per run cannot establish reproducibility of the Darwin result. Candidate log (`/home/user/codex/q80/raw2/cand/143293957592.darwin_native.log:3803`, not kept in the repository) · Control log (`/home/user/codex/q80/raw2/control/143147137728.darwin_native.log:4539`, not kept in the repository) · R15 log (`/home/user/codex/q80/raw2/r15/139368290091.darwin_native.log:4610`, not kept in the repository)

## Primary failure-ID comparison

Primary means distinct `FAILED` or `ERROR` node IDs from each top-level pytest result, excluding `SUBFAILED` progress rows. The merge includes all 11 test-bearing jobs for each run. The two extra Linux/Windows test jobs contribute zero primary failing IDs. The Darwin failures retain the archive's `darwin:` prefix in the whole-run files. Stripping the prefix leaves all difference counts and normalized ID sets unchanged in these inputs.

| Scope | Candidate IDs | Control IDs | R15 IDs | vs control new / gone / preexisting | vs R15 new / gone / preexisting |
| --- | ---: | ---: | ---: | --- | --- |
| Shard 1 | 95 | 95 | 98 | 0 / 0 / 95 | 0 / 3 / 95 |
| Shard 2 | 131 | 131 | 134 | 0 / 0 / 131 | 1 / 4 / 130 |
| Shard 3 | 28 | 28 | 31 | 0 / 0 / 28 | 0 / 3 / 28 |
| Shard 4 | 47 | 47 | 51 | 0 / 0 / 47 | 1 / 5 / 46 |
| Shard 5 | 59 | 59 | 61 | 0 / 0 / 59 | 0 / 2 / 59 |
| Shard 6 | 235 | 235 | 255 | 0 / 0 / 235 | 0 / 20 / 235 |
| Shard 7 | 387 | 387 | 367 | 0 / 0 / 387 | 20 / 0 / 367 |
| Shard 8 | 75 | 75 | 80 | 0 / 0 / 75 | 1 / 6 / 74 |
| **Shards 1–8, deduplicated** | **1,057** | **1,057** | **1,077** | **0 / 0 / 1,057** | **2 / 22 / 1,055** |
| **All test jobs, deduplicated** | **1,070** | **1,071** | **1,090** | **0 / 1 / 1,070** | **3 / 23 / 1,067** |

The shard-local R15 differences include one still-failing ID that moves from shard 1 to 2 and 20 that move from shard 6 to 7. The merged comparison counts these as preexisting. Of the 23 gone R15 failure IDs, 21 passed in the candidate. Two `test_compile_generalized.py` LanPaint IDs have no parsed candidate outcome, so their disappearance carries no pass credit. All R15 gone IDs (`vs-r15/primary-by-id/all-test-jobs.gone.txt`, not kept in the repository) · Strict R15 fixes (`vs-r15/fixed.txt`, not kept in the repository)

Shard lists, non-shard test-job lists, and no-result lists are available for candidate (`by-id/cand`, not kept in the repository), control (`by-id/control`, not kept in the repository), and R15 (`by-id/r15`, not kept in the repository). Complete ID lists by scope and difference are in the R15 primary comparison (`vs-r15/primary-by-id`, not kept in the repository) and control primary comparison (`vs-control/primary-by-id`, not kept in the repository), including new, gone, and preexisting IDs.

## Strict comparison

The 11 jobs per run have parseable pytest result summaries. The shared comparator counts failed subtests and collapses result categories to pass or fail according to its own rules. This adds 33 distinct failed subtest keys to each run's primary failure total. The measured candidate and control each have 35,571 parsed Ubuntu shard IDs and 1,090 failing shard keys including subtests. The Lead's gate result against its own baseline is supplied context and was unverified independently here. Comparator documentation (`/home/user/astrid-dev/env/README.md:60`, not kept in the repository) · Per-job parsed parity (`pytest-job-parity.tsv`, not kept in the repository)

| Baseline | Parsed IDs baseline / candidate | Regression | No baseline | Preexisting | Fixed | Missing baseline passes | Strict exit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R15 | 33,456 / 35,654 | 2 | 1 | 1,100 | 21 | 24 | **1** |
| Same-head control | 35,654 / 35,654 | 0 | 0 | 1,103 | 1 | 0 | **0** |

Strict exit 0 against control allows fixes. The result establishes no candidate regressions, no new failing IDs without a baseline outcome, and no missing control passes under that parser. The exact outcome comparison still finds the Darwin audio change. The R15 comparator lists 24 baseline pass IDs without candidate pass/fail observations. Logs alone do not establish whether each was skipped, deselected, removed, renamed, or otherwise unobserved. R15 regression IDs (`vs-r15/regression.txt`, not kept in the repository) · R15 no-baseline ID (`vs-r15/no-baseline.txt`, not kept in the repository) · R15 missing IDs (`vs-r15/missing.txt`, not kept in the repository) · R15 preexisting IDs (`vs-r15/preexisting.txt`, not kept in the repository) · Control preexisting IDs (`vs-control/preexisting.txt`, not kept in the repository) · Control fixed ID (`vs-control/fixed.txt`, not kept in the repository)

## Failed jobs

Each Ubuntu job failed step 21, `Unit tests (default lane shard)`, after emitting its final pytest summary. All eight exited 1. The first traceback diagnostic in each candidate shard matches its same-head control after timestamp removal. The result IDs and statuses match per shard, including the parser's subtest keys. The 22 first-summary text differences on Ubuntu concern temporary paths, addresses, a generated ID or ordering in assertion messages. Traceback comparison is limited to the first diagnostic. Each R15 shard also fails step 21 and exits 1, with a different failure set in every corresponding shard.

| Candidate shard | First traceback diagnostic | Candidate pytest failed / errors | R15 same diagnostic? |
| --- | --- | --- | --- |
| 1 | `ModuleNotFoundError: No module named 'tests.test_verified_host_launch'` | 41 / 54 | Yes. Candidate log (`/home/user/codex/q80/raw2/cand/143293957576.unit_shard_1___8__ubuntu-latest_.log:7905`, not kept in the repository) |
| 2 | `AssertionError: Browser transaction tests require explicit pinned local Node/esbuild inputs: ASTRID_BUILD_TEST_NODE, ASTRID_BUILD_TEST_NODE_VERSION, ASTRID_BUILD_TEST_ESBUILD` | 80 / 51 | Yes. Candidate log (`/home/user/codex/q80/raw2/cand/143293957570.unit_shard_2___8__ubuntu-latest_.log:6816`, not kept in the repository) |
| 3 | `AssertionError: assert [{'dependenci... 1, ...}, ...] == [{'dependenci...rence:occ-0'}]` in the authentic fork ABI binding-set test | 28 / 0 | Yes. Candidate log (`/home/user/codex/q80/raw2/cand/143293957697.unit_shard_3___8__ubuntu-latest_.log:4229`, not kept in the repository) |
| 4 | `AssertionError` comparing the installed `runtime_protocol/timeline_commit_store.py` with the producer checkout path | 28 / 19 | Yes. Candidate log (`/home/user/codex/q80/raw2/cand/143293957755.unit_shard_4___8__ubuntu-latest_.log:4712`, not kept in the repository) |
| 5 | `KeyError: 'ASTRID_REMOTION_PROJECT_DIR'` | 26 / 33 | Yes. Candidate log (`/home/user/codex/q80/raw2/cand/143293957587.unit_shard_5___8__ubuntu-latest_.log:5147`, not kept in the repository) |
| 6 | `AssertionError` comparing Python `site-packages` with the `astrid-runtime` producer checkout | 259 / 9 | Yes. Candidate log (`/home/user/codex/q80/raw2/cand/143293957632.unit_shard_6___8__ubuntu-latest_.log:7614`, not kept in the repository) |
| 7 | `AssertionError` comparing the installed `runtime_protocol/timeline_commit_store.py` with the producer checkout path | 228 / 159 | Same path diagnostic under a different first test. Candidate log (`/home/user/codex/q80/raw2/cand/143293957558.unit_shard_7___8__ubuntu-latest_.log:8851`, not kept in the repository) |
| 8 | `KeyError: "unknown executor id 'understanding.audio_understand'"` | 74 / 1 | R15 starts with `fixture 'acknowledged_watchdog' not found`. Candidate log (`/home/user/codex/q80/raw2/cand/143293959559.unit_shard_8___8__ubuntu-latest_.log:6135`, not kept in the repository) |

Pytest's failed and errors totals in this table are the final-line totals. Shard 6 has 235 distinct primary IDs because its 259 failed results include 33 failed subtests. All shards finished their test step, and the job metadata and final log lines give no job-level timeout, cancellation, or runner interruption as the failure cause. Logged setup, fixture and subprocess problems surfaced as pytest outcomes, including producer-path and environment assertions. Candidate shard 2 records a Node subprocess timeout in test output. Shard 7 records simulated PowerShell timeout exceptions in Scheduled Task preflight tests. R15 Darwin records a 120-second pytest timeout on the managed-media visualization test.

- **Darwin native.** All three fail step 19, `Darwin native, Remotion and browser tests`, with exit 1. The first candidate and control traceback starts `AssertionError: --at 'shot-1': the layer shot-1, 0.00–1.00 s` in the managed-media visualization test. R15 fails that ID with `Failed: Timeout (>120.0s) from pytest-timeout.` The candidate has 13 primary failures, control 14, and R15 13. The control and R15 sets differ from the candidate for the reasons in the new IDs and control difference section. Candidate log (`/home/user/codex/q80/raw2/cand/143293957592.darwin_native.log:1357`, not kept in the repository) · Control log (`/home/user/codex/q80/raw2/control/143147137728.darwin_native.log:1428`, not kept in the repository) · R15 log (`/home/user/codex/q80/raw2/r15/139368290091.darwin_native.log:1756`, not kept in the repository)
- **Unit aggregate.** All three fail identically at step 2, `Require all unit shards and fast checks to pass`, with `unit requires successful dependencies: fast checks=success, unit shards=failure` followed by exit 1. This job has no independent pytest IDs. Candidate log (`/home/user/codex/q80/raw2/cand/143348741804.unit.log:44`, not kept in the repository) · Control log (`/home/user/codex/q80/raw2/control/143191688568.unit.log:44`, not kept in the repository) · R15 log (`/home/user/codex/q80/raw2/r15/139430566315.unit.log:44`, not kept in the repository)

The [failure excerpts](candidate-failure-evidence.md) identify the line numbers and comparable failure evidence in all three runs. The parsed job parity table (`pytest-job-parity.tsv`, not kept in the repository) counts status/ID differences and changes in first failure summary lines. It does not compare every traceback line. Underlying causes beyond the emitted diagnostics remain unverified.

## Commands, exit codes, and limits

Commands ran from `/home/user/codex/q80`.

```bash
python3 extract-by-id.py --input-root raw2 cand control r15
cmp out/by-id/r15/merged-all-test-jobs.txt \
  /home/user/astrid-dev/releases/15/evidence/qualification-cc1d48f0/by-id/ci-dc45-primary-ids.txt

CANDIDATE_COMPLETE_LOGS=$(rg -l 'short test summary info =+' raw2/cand -g '*.log' | sort | paste -sd, -)
R15_COMPLETE_LOGS=$(rg -l 'short test summary info =+' raw2/r15 -g '*.log' | sort | paste -sd, -)
CONTROL_COMPLETE_LOGS=$(rg -l 'short test summary info =+' raw2/control -g '*.log' | sort | paste -sd, -)
python3 -I /home/user/astrid-dev/env/baseline-diff.py \
  --baseline "r15=$R15_COMPLETE_LOGS" --candidate "$CANDIDATE_COMPLETE_LOGS" \
  --strict --out out/vs-r15
python3 -I /home/user/astrid-dev/env/baseline-diff.py \
  --baseline "control=$CONTROL_COMPLETE_LOGS" --candidate "$CANDIDATE_COMPLETE_LOGS" \
  --strict --out out/vs-control
```

Extraction and `cmp` both exited **0**. The supplied R15 logs yield a byte-for-byte match to the archived primary set. The Python set comparison and parsed per-job parity check both exited **0**. The set comparison took candidate minus baseline for new IDs, baseline minus candidate for gone IDs, and their intersection for preexisting IDs. These lists do not identify former passes or missing tests without strict outcomes. Extraction notes (`../extraction-notes.md`, not kept in the repository) · R15 expanded command (`vs-r15/command.txt`, not kept in the repository) · Control expanded command (`vs-control/command.txt`, not kept in the repository)

Before the local handoff, the run and job-list GETs against the correct repository exited **4** because this session had no existing GitHub CLI authentication. A helper had first run `gh auth status` and tried an incorrect repository path, yielding no data. The previous attempts are retained in out/raw (`raw`, not kept in the repository). The final comparison uses only the supplied local copies and the local archive consistency check. No GitHub command ran after handoff, and there were no writes, reruns, dispatches, pods, or credential use during this assignment. The Lanes half remains unjudged.
