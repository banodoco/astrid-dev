# Tasks — Start a run outside a lane

[Plan](plan.md) · [Inputs](inputs.md)

Draft task outline: do not dispatch until the critique and D1–D3 are recorded. All work is in astrid-dev. Re-check paths and anchors against `main` at dispatch.

**Task ids:** ORS-1 … ORS-5. **Critical path:** ORS-1 → ORS-2 ∥ ORS-3 ∥ ORS-4 → ORS-5 → R.

**Test inventory:** `scripts/test_records.py`, `scripts/test_checks.py`, `scripts/test_check_project_planning.py`, `scripts/test_agent_documents.py`; `python3 scripts/astrid_dev.py check`.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| ORS-1 One `Run start` field contract | X | scope/start | `templates/project/inputs.md` (`Run start` fields), `agent/shared/run-contract.md` ("Who answers for a run": point to the template), `docs/project-format.md` (outside-lane runs and the D2 landing rule) | `python3 scripts/astrid_dev.py check`; the template lists every field once, and the run contract names none of them itself | [ ] |
| ORS-2 One outside-lane start procedure | N | ORS-1 | `agent/shared/workstreams/start-session.md` (outside-lane preparation steps), `agent/roles/orchestrator.md` ("Path 1" step 3 and "The start message" become pointers), `agent/roles/manager/whole-project.md` (brief is `Run start`), `agent/shared/pipeline.md` (D2 landing rule) | `python3 -m pytest -q scripts/test_agent_documents.py`; `grep -rn "Send all of this" agent` prints nothing; `python3 scripts/astrid_dev.py check` | [ ] |
| ORS-3 `Run start` structure check | N | ORS-1 | `scripts/records.py`, `scripts/checks.py`, new fixtures under `scripts/fixtures/` | `python3 -m pytest -q scripts/test_records.py scripts/test_checks.py`: a fixture per missing field fails; `Pending`, a lane pointer and a complete line pass | [ ] |
| ORS-4 `run prepare <PP>` preflight | X | ORS-1 | new `scripts/run_prepare.py`, `scripts/astrid_dev.py` (subcommand), new `scripts/test_run_prepare.py` | `python3 -m pytest -q scripts/test_run_prepare.py` with fixture repositories for each blocker; `python3 scripts/astrid_dev.py run prepare 110` prints the report in plan.md Completion and exits nonzero | [ ] |
| ORS-5 Prepare Plan 110's run with the new path | N | ORS-2, ORS-3, ORS-4 | `plans/110-app-demo-primitive/inputs.md` (`Run start` only), with the owner's answers | The check passes on Plan 110's `Run start`; the three-part launch line is produced; the manager session's start check passes | [ ] |
| R Review rounds (at most one recommended, pending owner agreement) | S | all other tasks | read-only | Rounds per the [run contract](../../agent/shared/run-contract.md): findings become rows `R1.<n>` directly below, each with route, scope, dependencies and proof | [ ] |

### Load-bearing scope notes

**ORS-1.** The fields are: Go (the owner's words, date, link to where they were given), Covers (phase or task ids), Plan SHA (the astrid-dev commit the run starts from), Accountable (session id and manager route with a one-line reason), Workers (Codex or Claude, and the account check from `start-session.md` step 10), Release and landing (per repository: release branch, plan branch, or the D2 rule; or `astrid-dev-only`), May do alone, Needs the owner, Advisor (session id or none), Check-ins (cadence and end condition). A lane pointer keeps Plan 108's one-line form.

**ORS-2.** The preparation steps are, in order: run the preflight; ask the owner the open items in one round with recommendations; write `Run start` and merge it by the planning PR; create the manager session by the existing setup table with a placeholder prompt and record its id; give the owner the three-part launch line. Add no rule here that `start-session.md` already holds.

**ORS-4.** Read-only. Plan merged; commits touching each task's Scope paths since the Source identities SHAs (in each attached checkout, or reported as not checked); `Pending` owner decisions and Challenge; release placement from `releases/<N>.md` and branch existence with `git ls-remote`; reachability of each repository; other active plans' and lanes' task scopes naming the same paths. Exit nonzero on any blocker, and list warnings separately.

Do not close any vision gap, mark work done, add to a release, dispatch sessions or merge code based on this draft.
