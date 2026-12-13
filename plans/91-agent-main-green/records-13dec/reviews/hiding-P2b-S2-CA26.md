# HIDING review: AG-P2b, AG-S2, AG-WC-CA26

Base f7efe996f. Read-only review. Nothing was pushed, committed or edited in any worktree.

Heads reviewed (from each verdict.json): AG-P2b 27b608f78, AG-S2 dbcbe8689, AG-WC-CA26 d495bcef3. All three worktrees exist (/home/user/wt/91-AG-P2b, 91-AG-S2, 91-AG-WC-CA26).

Limits on the evidence: every worktree and /home/user/astrid-agent is a shallow clone. Each holds the base and one worker commit, and `f7efe996^` does not resolve. `git log -- <file>` cannot date the last change to any test or harness file reviewed here, so I state no "last change" dates. Old content was read with `git show f7efe996:<path>`. One behavioural claim (AG-S2, hunk 4) was checked with a throwaway probe in the scratchpad using the AG-1 worker venv (pytest 9.0.2 plus pytest-split). The probe was deleted afterwards.

## Summary

| Card | Verifier finding | Verdict |
|---|---|---|
| AG-P2b (27b608f7) | HIDING:timeout x5 (:272, :285, :312, :329, :509) | **PARTIAL**: no deadline was widened (false positive). 3 of the 5 deletions must become retargets |
| AG-S2 (dbcbe868) | HIDING:stub (14->28), HIDING:deselect (:74-138), others | **PARTIAL**: the splits feature is mostly sound, but the empty-group excuse silently passes a selection with zero tests. The `-m ""` override is out of scope |
| AG-WC-CA26 (d495bcef) | HIDING:stub (:931, :1258, 274->278), HIDING:marker x2 | **PARTIAL**: the RUNNER_OS setup is LEGIT. Both `windows_native` markers are TRUE-HIDING, because no CI step selects them |

---

## AG-P2b: PARTIAL

File: tests/test_onboarding_parity.py (+1 / -93). Kind: retired, plus one stale-test retarget. Source: D10, config/astrid-beta-capabilities.json:80-83 (`editorial.arrange` ... "Moved to poms_packs; install with `astrid packs add editorial`."). I checked that line in the worktree.

### Timeout question: was any deadline widened or removed?

No. Every flagged `@pytest.mark.timeout(60)` (base :272, :285, :312, :329, :509) is the decorator of a test function that was deleted as a whole. No timeout value changed anywhere. Every surviving test keeps its `@pytest.mark.timeout(60)`: at head that is :272 invoke_element, :291 not_found, :304 ambiguous, :323 schema_is_json_serializable (the retargeted one) and :342 discovery_result_is_iterable. The HIDING:timeout finding is a false positive caused by the function deletions.

### Per hunk

| # | Hunk (base lines) | Change | Ruling |
|---|---|---|---|
| 1 | :272-283 `test_editorial_arrange_is_discoverable_via_discover` deleted | Asserts `"editorial.arrange" in discover()` | **LEGIT retire**. The subject is that particular executor being in-tree, and D10 moved it out. |
| 2 | :285-310 `test_editorial_arrange_is_inspectable_via_get_capability` deleted | Asserts editorial.arrange's own 5 inputs and its `arrangement` output | **LEGIT retire**. The subject is that executor's specific shape. |
| 3 | :312-327 `test_editorial_arrange_handle_has_provenance` deleted | `prov.source` non-empty and in {builtin, repository, installed, generated, pack} | **TRUE-HIDING (coverage loss)**. The subject is the documented SDK contract ("Security and Trust Disclosures", docs/guides/build-your-first-agentic-ux.md:239-250: "inspect `capability.handle.provenance`"). editorial.arrange is only the sample input. The card's own note says: "If a test's subject is current behaviour and the moved/removed thing is only a sample input, retarget ... instead of deleting." The card's cause line ("Five ids test editorial.arrange itself") is wrong for this id. After deletion, no test asserts provenance on a real `sdk.get_capability(...)` result. A grep of tests/ finds only synthetic-handle unit tests in tests/test_capability_handle.py. |
| 4 | :329-342 `test_editorial_arrange_handle_has_safety_declaration` deleted | `hasattr(safety, network / secrets_required / permissions)` | **TRUE-HIDING (coverage loss)**, for the same reason as #3. tests/test_sdk_public_surface.py:308 covers only `safety.permissions` on the sdk_surface capability, not the three documented fields. |
| 5 | :502-523 `test_provenance_is_populated_on_editorial_arrange` and its "Security and trust disclosures" header deleted | `prov.source` truthy, and `source` / `pack_id` are str | **TRUE-HIDING (coverage loss)**, for the same reason as #3. |
| 6 | :402 `"editorial.arrange"` -> `"generation.generate_image"` in `test_capability_schema_is_json_serializable` | Retargets the sample executor. Every assertion is kept, and so is timeout(60) | **LEGIT (stale-test, D10)**. generate_image ships in tree (astrid/packs/generation/pack.yaml:31). The worker reports it passing. |

Notes, not blocking:
- The "# editorial.arrange discoverability" section header (head :267-269) is now an orphan above `test_invoke_element_raises_unsupported_capability_error`. The report says the orphan header was removed, but the header that was deleted is the *other* one ("Security and trust disclosures").
- Every prune row reports `test_last_change` as "f7efe996 2026-12-12" and `citation_date` as 2026-12-12. Both are wrong: f7efe996 is the shallow-clone base, not a last-change date. Those cells must say "history unavailable (shallow clone)".
- The doc follow-up was reported correctly: docs/guides/build-your-first-agentic-ux.md still teaches editorial.arrange (lines 39, 70, 128, 164, 220).

**Retry must:**
1. Keep hunks 1, 2 and 6 exactly as they are.
2. Restore `test_editorial_arrange_handle_has_provenance` (base :312-327), with `@pytest.mark.timeout(60)` and every assertion. Rename it `test_capability_handle_has_provenance`, change only the id to `"generation.generate_image"`, and update the docstring.
3. Restore `test_editorial_arrange_handle_has_safety_declaration` (base :329-342) in the same way, as `test_capability_handle_has_safety_declaration`, with the same three `hasattr` assertions and `"generation.generate_image"`.
4. Restore `test_provenance_is_populated_on_editorial_arrange` and its section header (base :502-523) in the same way, as `test_provenance_is_populated_on_capability`, with all three assertions.
5. Report ids 3-5 as stale-test retargets citing D10, config/astrid-beta-capabilities.json:80-83. Remove their prune rows, and fix the `test_last_change` / `citation_date` cells in the two remaining rows.
6. Delete or rename the orphan "# editorial.arrange discoverability" header (head :267-269).
7. If a retargeted test fails against generation.generate_image (for example, provenance source empty), leave it red and record the first failure. Do not loosen it. (I could not run sdk.get_capability here: the bare interpreter lacks `runtime_protocol`.)

---

## AG-S2: PARTIAL

Files: .github/focused-proof.py, .github/workflows/focused-proof.yml, tests/test_focused_proof.py. Kind: env. Source: astrid-dev #4341 comment 7664836679 (Release 18 Lead ruling; it asks for an optional `splits` matrix input).

### Deselect question: is the deselect plumbing legitimate?

The `--deselect` plumbing is **not new**. Base already has `deselections()`, the `PROOF_DESELECT` env and `pytest_command(selector, report, deselect=())`, emitting `--deselect <node>` per node (base focused-proof.py:50-58, :74). Head lines 74, 80, 82, 84, 87-90, 120 and 138 move that same expression into `_selection_args` and reuse it for the collect-only probe. **LEGIT** as a refactor.

One new path does let a selection drop tests silently: the empty-group excuse (hunk 4 below).

### Per hunk

| # | Hunk (head lines) | Change | Ruling |
|---|---|---|---|
| 1 | focused-proof.py:56-70 `split_selection` | Parses and validates PROOF_SPLITS/PROOF_GROUP: a positive integer, with 1 <= group <= splits. Empty means (1,1) | **LEGIT** |
| 2 | :72-85 `_pytest_prefix`, `_selection_args`, `pytest_command(..., splits=1, group=1, ...)`; split args `--splits N --group G --durations-path tests/.test_durations` only when N>1 | Command assembly. With splits=1 and a file selector, the argv is byte-identical to base (test_pytest_command_splits asserts this) | **LEGIT**. This reuses ci.yml:381's pytest-split invocation and durations file, as the card prescribes. The flagged "timeout" at :79/:197 and the workflow's `description:` at :35 are false positives (the number is `--splits`). |
| 3 | :76 `override = ['-m', ''] if exact_node_marker_override and '::' in selector else []`, and `run(exact_node_marker_override=True)` | For any node-id selector, clears the pyproject addopts marker filter (pyproject.toml:314 `-m 'not integration and not opt_in ... and not gpu ...'`) | **Not hiding, but out of scope.** This flips the 2 ceiling ids, `test_exact_node_marker_override_is_per_selector` and `test_slash_parameter_marker_override`. Both fail at base in CI (logs/f7efe996/ci "unit shard 7 _ 8", lines 5892 and 5898), and both tests already expect this exact argv and kwarg at base (base tests/test_focused_proof.py:40-104 and :126-168). The tests are unchanged and strict: the file selector still deselects integration cases, the disabled override yields "no test ran" and exit 1, and a real failure still fails. Nothing gets weaker: the override makes more tests run, not fewer. But the card says "With splits=1 the job must behave exactly as today (same job name, same command)", and this changes the command for every node-id proof: opt_in/gpu/integration nodes now run inside the unit-shard env instead of failing "no test ran". No card owns these 2 ids. Because of the shallow clone, nobody can tell whether the override was deliberately removed from focused-proof.py (which would make the tests stale) or never landed (which would make the product incomplete). |
| 4 | :87-93 `_group_has_no_cases`, plus :131-144 in `run()` | When a split group's JUnit report has 0 executed cases, the "no test ran" failure is excused if a collect-only run with the same split args exits 5 with 0 collected | **TRUE-HIDING (silent deselect)**. The probe cannot tell "pytest-split gave this group none of the cases" apart from "this selector selects nothing at all". I checked: a pytest.ini with `addopts = -m 'not integration'` and a file whose two tests are both `@integration`, run through the head wrapper. Unsplit: exit 1, "tests/test_allint.py: no test ran". With PROOF_SPLITS=2 and group 1: exit 0. With group 2: exit 0. So every matrix leg is green and zero tests ran. The same happens when PROOF_DESELECT removes every case of a selector, or when a lane marker filters a whole file. That breaks the workflow's own contract ("a missing match or zero executed cases fails", focused-proof.yml:11) and the card's goal ("the same tests collected as a single run"). |
| 5 | :128 `segment_failed`; :143 `segment_failed = False` when excused | Excuses exit 5 only in the case hunk 4 excuses | Falls with hunk 4. It is fine once hunk 4 is fixed. |
| 6 | :182-201 self-tests `test_split_selection`, `test_pytest_command_splits` | Unit tests for the new helpers | **LEGIT** |
| 7 | focused-proof.yml:9-10, :34-38 `splits` input (string, default "1") | Dispatch input | **LEGIT** |
| 8 | yml :42-75 `prepare` job (`if: github.repository == ...`, `timeout-minutes: 5`) | Validates splits and emits a 1..N matrix. Label and artifact suffix are empty for N=1 | **LEGIT**. The `if:` copies the existing `proof` job's guard exactly (base yml, `proof.if`). It is a 5-minute cap on a new tiny job, not a widened deadline. `proof`'s `timeout-minutes: 180` is unchanged. |
| 9 | yml `proof`: `needs: prepare`, `name: proof${{ matrix.label }}`, `fail-fast: false`, matrix; PROOF_SPLITS/PROOF_GROUP env; artifact name + `matrix.artifact_suffix` | Matrix wiring. With N=1 the job name renders "proof" and the artifact name is unchanged | **LEGIT**. `fail-fast: false` means one failing group never cancels the others. |
| 10 | tests/test_focused_proof.py:173-306, five new tests (stub/patch/setenv 14 -> 28) | The new mocks are: `subprocess.check_output -> ""` (the git commit-message lookup, the same stub base already uses at :43-46 and :127-133, with the comment "Only the unused git message lookup is stubbed; pytest runs for real"), `subprocess.run` wrapped in a *recording* passthrough, and setenv/delenv of PROOF_*/REPORT_DIR/PYTEST_ADDOPTS. The flagged `check=False` at :210/:235 is followed by explicit `returncode == 0` / `!= 0` assertions | **LEGIT (setup only)**. Pytest, pytest-split and the prepare-step Python all run for real. The `delenv("PYTEST_ADDOPTS")` flagged as "deselect" at :272 removes inherited options so the tmp project is hermetic; base does the same at :47 and :137. |

Gaps in the new tests: no test covers "split mode with a selector that selects nothing must fail" (the hunk-4 hole). No test checks that groups are disjoint across a selector that pytest-split cannot spread (for example, 1 test with N=8). The partition test is close to this, but its selectors always contain cases.

**Retry must:**
1. Keep hunks 1, 2, 5-10.
2. Fix `_group_has_no_cases` (head focused-proof.py:87-93) so it excuses a group only when the **unsplit** selection is non-empty. Run the same collect-only command without `split_args` (selector, deselect and override identical) and require `returncode == 0` and at least 1 collected `::` line. Return True only if that holds **and** the split collect-only exits 5 with 0 collected. Otherwise keep `"{selector}: no test ran"` and `failed = True`.
3. Add a test in tests/test_focused_proof.py: in a tmp project with `addopts = -m 'not integration'` and a file whose tests are all `@pytest.mark.integration`, set `PROOF_SELECTORS=<that file>` and `PROOF_SPLITS=2`. For group 1 and group 2, `run() == 1` and "no test ran" is on stderr. Add a second case where `PROOF_DESELECT` removes every case of a selector. Add a third case, 1 test with splits=8: exactly one group runs it, the other 7 return 0, and the union is that 1 test.
4. Remove the `-m ""` override and the `exact_node_marker_override` parameter (head :74-76, :82-84, :87-89, :106, :120-121, :137-138) so the splits=1 command is exactly base's. Leave `test_exact_node_marker_override_is_per_selector` and `test_slash_parameter_marker_override` red with their base first failure ("assert 1 == 0", no test ran). Open a separate card for those 2 ids. It must find, in an unshallowed clone (`git log -S"exact_node_marker_override" -- .github/focused-proof.py tests/test_focused_proof.py`), whether the override was deliberately removed (then retire or retarget the tests and cite that commit) or never landed (then implement it, with the opt_in/gpu-in-unit-shard consequence ruled on explicitly). If the coordinator would rather keep the override in this card, the card's "same command" note has to be amended first, and its source has to be quoted.
5. Re-run the collection-union proof (N = 2, 3, 8) after the fix, and also run it for a selector set whose unsplit collection is empty. It must fail.
6. Out of scope, and not this card's fault: the card's id, tests/ci/test_agent_ceiling_compare.py, does not exist on this head. The card should name tests/test_focused_proof.py as its id.

---

## AG-WC-CA26: PARTIAL

Files: tests/test_ci_journey.py (+8), tests/test_journey_diagnostic_checkpoint.py (1 line), tests/test_journey_windows_acl_capture.py (2 lines). Kind: env.

### Per hunk

| # | Hunk (head lines) | Change | Ruling |
|---|---|---|---|
| 1 | test_ci_journey.py:937-940 (`test_macos_cleanup_receipt_fails_if_r1_service_remains`) | `setenv RUNNER_TEMP=tmp_path`; ASTRID_CI_EXPECTED_RUNNER=macos-15, RUNNER_OS=macOS, ImageOS=macos15, ImageVersion=20261028.1 | **LEGIT (setup only)**. The test already simulates `sys.platform = "darwin"`. The product guard scripts/ci_journey.py:533-546 (unchanged) rejected the hosted runner's real `RUNNER_OS=Linux` against the simulated darwin before the cleanup-receipt logic ran. The values copy the file's existing macOS fixture exactly (base :1050-1051), and the guard keeps its own fail-closed tests (base :985-1032: mismatched RUNNER_OS raises, missing ImageVersion raises). `RUNNER_TEMP=tmp_path` supplies the runner temp dir that `run_scope` (ci_journey.py:1548-1551) requires as run_root's parent, which CI really provides. The same setup exists at base :376 and :1626. Every assertion under test is unchanged: `pytest.raises(RuntimeError, match="LaunchAgent absence not confirmed")`, `receipt status == final_cleanup == "fail"`, and `.r1` in cleanup_error. |
| 2 | test_ci_journey.py:1268-1271 (`test_windows_release0_failure_...`) | The same setup with windows-2022 / Windows / windows2022 | **LEGIT (setup only)**, for the same reasons. The windows-2022 label matches base :1064 and :2040. The stub count rises 274 -> 278 only because of these setenv calls; no behaviour is patched. |
| 3 | test_journey_diagnostic_checkpoint.py:304 `skipif(sys.platform != "win32")` -> `@pytest.mark.windows_native` | Turns an undeclared skip into a lane skip | **TRUE-HIDING (lane with no selecting step)**. tests/lanes.py:133 claims job `windows-native-and-installer`. That job (.github/workflows/ci.yml:24-60) runs only explicit paths: tests/test_installer_windows_tasks.py; tests/sdk/test_host_recovery.py and tests/test_services.py `-k windows`; test_remotion_host_regressions.py; 3 test_platform_helpers ids, test_generic_host_child_output.py, test_host_child_stdin.py and test_windows_child_stdin.py. No step selects `-m windows_native`, and no step names either journey file. `grep -rn "test_journey_diagnostic_checkpoint\|test_journey_windows_acl_capture\|windows_native" .github` finds nothing, and chat.yml and journey.yml contain no pytest step for them. So the marker turns the skip-policy failure green while the test still runs on no job. The card forbids exactly this ("replace with a lane ... only if that lane has a CI job that will run the test"). The worker's own report concedes "not collected by any step in windows-native-and-installer". |
| 4 | test_journey_windows_acl_capture.py:68 the same change, plus removal of `import sys` | | **TRUE-HIDING**, for the same reason as #3. Removing the import is only a consequence of the marker change. |

Not touched, reported correctly: `test_real_r0_realm_checkpoint_when_runtime_checkout_available` stays red as a D5 retire candidate (no job sets JOURNEY_TEST_R0_RUNTIME).

**Retry must** (choose A or B; the coordinator decides whether ci.yml may enter scope):
- **A (scope stays as carded):**
  1. Keep hunks 1 and 2 unchanged.
  2. Restore `@pytest.mark.skipif(sys.platform != "win32", reason="requires native Windows byte-range locks")` at tests/test_journey_diagnostic_checkpoint.py:304.
  3. Restore `import sys` (base :4) and `@pytest.mark.skipif(sys.platform != 'win32', reason='requires Windows security APIs')` at tests/test_journey_windows_acl_capture.py:69.
  4. Leave both ids red (undeclared skip), and open a follow-up card that owns ci.yml.
- **B (scope widened to .github/workflows/ci.yml):**
  1. Keep all four hunks.
  2. Add `tests/test_journey_diagnostic_checkpoint.py::test_native_windows_locked_owner_file_is_not_read` and `tests/test_journey_windows_acl_capture.py::test_windows_explicit_users_ace_and_hardlink` to the "Check native Windows process and permission behavior" step's explicit list (ci.yml:51-58, keeping `-rP`), or add a sibling step `python -m pytest -q -rA <those two ids>`.
  3. Add a tests/ci check (or extend the existing skip-registry guard) asserting that every `windows_native` test id is named by a windows-native-and-installer step, so the lane cannot drift again.
  4. Note that this job is skipped on pull_request (ci.yml:25), so the proof must come from a push or dispatch run.
