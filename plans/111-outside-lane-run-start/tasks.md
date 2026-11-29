# Tasks — Start a run outside a lane

[Plan](plan.md) · [Inputs](inputs.md)

D1–D3 are decided and the run is recorded on `Run start`; the critique runs first. All work is in astrid-dev. Re-check paths and anchors against `main` at dispatch.

**Owner:** Hosted Codex manager; accountable session `session_011EzfVz36HWvaAAYCWA8ow8`. Owner-authorized astrid-dev-only run based on clean `98ee6e09bd6e4f7cf2ca04dcf74924cc2240ca69`; project branch `project/111-outside-lane-run-start`, final PR to `main` for host and owner.

**Ruling 28 November 2026:** For ORS-2, run preflight and settle owner decisions, create the idle manager session, record its ID in `Run start`, merge that record, and only then deliver the launch. The host accepted this ordering without a scope change ([decision](https://github.com/banodoco/astrid-dev/issues/2120#issuecomment-7247682916)).

**Task ids:** ORS-1 … ORS-7. **Critical path:** critique → ORS-1 → ORS-2 ∥ ORS-3 ∥ ORS-4 → ORS-5 → R; ORS-6 and ORS-7 run alongside.

**Test inventory:** `scripts/test_records.py`, `scripts/test_checks.py`, `scripts/test_check_project_planning.py`, `scripts/test_agent_documents.py`, `scripts/test_check_docs.py` (with the ledger fixtures under `scripts/fixtures/`); agent-test cases `improve-changes-workstream`, `runs-agent-tests-before-launch`, `h3-orchestrator-start`; `python3 scripts/astrid_dev.py check`.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| ORS-1 One `Run start` field contract | X | scope/start | `templates/project/inputs.md` (`Run start` fields), `agent/shared/run-contract.md` ("Who answers for a run": point to the template), `docs/project-format.md` (outside-lane runs and the D2 landing rule) | `python3 scripts/astrid_dev.py check`; the template lists every field once, and the run contract names none of them itself | [x] merge `0bf3377d`; merged-tree check passed; independent review found no blockers |
| ORS-2 One outside-lane start procedure | N | ORS-1 | `agent/shared/workstreams/start-session.md` (outside-lane preparation steps), `agent/roles/orchestrator.md` ("Path 1" step 3 and "The start message" become pointers), `agent/roles/manager/whole-project.md` (brief is `Run start`), `agent/shared/pipeline.md` (D2 landing rule) | `python3 -m pytest -q scripts/test_agent_documents.py`; `grep -rn "Send all of this" agent` prints nothing; `python3 scripts/astrid_dev.py check` | [x] merge `e5f1a8e4`; focused proof passed; independent review found no remaining blockers; covering agent tests pending |
| ORS-3 `Run start` structure check | N | ORS-1 | `scripts/records.py`, `scripts/checks.py`, new fixtures under `scripts/fixtures/` | `python3 -m pytest -q scripts/test_records.py scripts/test_checks.py`: a fixture per missing field fails; `Pending`, a lane pointer and a complete line pass | [ ] |
| ORS-4 `run prepare <PP>` preflight | X | ORS-1 | new `scripts/run_prepare.py`, `scripts/astrid_dev.py` (subcommand), new `scripts/test_run_prepare.py` | `python3 -m pytest -q scripts/test_run_prepare.py` with fixture repositories for each blocker; `python3 scripts/astrid_dev.py run prepare 110` prints the report in plan.md Completion and exits nonzero | [ ] |
| ORS-5 Prepare Plan 110's run with the new path | N | ORS-2, ORS-3, ORS-4 | `plans/110-app-demo-primitive/inputs.md` (`Run start` only), with the owner's answers | The check passes on Plan 110's `Run start`; the three-part launch line is produced; the manager session's start check passes | [ ] |
| ORS-6 Process friction becomes `meta` issues | N | scope/start | new `.github/ISSUE_TEMPLATE/meta.yml`; the `meta` label's description; `docs/contribution-workflow.md` (Issues); `agent/shared/workstreams/improve.md` (home table, steps 1 and 6, Audit); `agent/roles/orchestrator.md` ("Improve astrid-dev as you go"); `agent/guides/codex-in-claude-cloud/manager-brief.md`; `agent/shared/workstreams/green.md`; `agent/README.md`; `docs/ledger/README.md` (frozen archive); `scripts/check_docs.py` (ledger check refuses new entries) and its fixtures | `python3 scripts/astrid_dev.py check`; the ledger fixtures plus a new one adding an entry after the freeze, which must fail; `grep -rn "ledger entry\|process ledger" agent docs/contribution-workflow.md` shows only archive links; `python3 scripts/astrid_dev.py agent-test status` shows the three covering cases passing on a new run sheet | [ ] |
| ORS-7 A lower bar for holding planning PRs | N | scope/start | `agent/shared/workstreams/plan.md` (step 7), `docs/contribution-workflow.md` (planning auto-merge, if it repeats the rule) | `python3 scripts/astrid_dev.py check`; `python3 -m pytest -q scripts/test_auto_merge.py` unchanged and passing; the rule names the four cases that still hold a PR | [x] merge `d7205a64`; focused proof passed; planning agent case passed on validated retry |
| R Review rounds (one, accepted) | S | all other tasks | read-only | Rounds per the [run contract](../../agent/shared/run-contract.md): findings become rows `R1.<n>` directly below, each with route, scope, dependencies and proof | [ ] |

### Load-bearing scope notes

**ORS-1.** The fields are: Go (the owner's words, date, link to where they were given), Covers (phase or task ids), Plan SHA (the astrid-dev commit the run starts from), Accountable (session id and manager route with a one-line reason), Workers (Codex or Claude, and the account check from `start-session.md` step 10), Release and landing (per repository: release branch, plan branch, or the D2 rule; or `astrid-dev-only`), May do alone, Needs the owner, Advisor (session id or none), Check-ins (cadence and end condition). A lane pointer keeps Plan 108's one-line form.

**ORS-2.** The preparation steps are, in order: run the preflight; ask the owner the open items in one round with recommendations; write `Run start` and merge it by the planning PR; create the manager session by the existing setup table with a placeholder prompt and record its id; give the owner the three-part launch line. Add no rule here that `start-session.md` already holds.

**ORS-4.** Read-only. Plan merged; commits touching each task's Scope paths since the Source identities SHAs (in each attached checkout, or reported as not checked); `Pending` owner decisions and Challenge; release placement from `releases/<N>.md` and branch existence with `git ls-remote`; reachability of each repository; other active plans' and lanes' task scopes naming the same paths. Exit nonzero on any blocker, and list warnings separately.

**ORS-7.** Documentation only: `scripts/auto_merge.py` keeps honouring `Owner decision needed`, `hold` and draft. The rule changes when to use them: open decisions inside a queued plan, or a plan's own Pending lines, no longer hold its PR; only a PR that would itself accept a scope, grant run authority, place a plan in a release or change priority is held. `agent/shared/workstreams/plan.md` has no agent-test case today; add one if the improve workstream requires it.

**ORS-2 addition.** The launch line (or a hosted Codex manager's start message) is given only after the `Run start` PR has merged on `main`.

**ORS-6.** This changes what a check accepts, so it is its own announced change per [improve step 4](../../agent/shared/workstreams/improve.md#steps): list every pinned fixture and `scripts/fixtures/golden.txt` line it makes untrue. Existing entries stay as they are; `Resolved by:` may still be filled in on them. The `meta` form asks what happened, why, the source (plan, run or session) and a proposed fix; filing follows the existing search-first rule in the Issues section. Improve step 6 becomes "close or comment on the `meta` issue with the fix PR". Run the three covering agent tests and commit the run sheet.

The recorded Run start authorizes this astrid-dev-only run within its stated limits; do not infer authority to close a vision gap, change a release, or merge the project into main.
