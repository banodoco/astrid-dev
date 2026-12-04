**R1.10 remains open because the actors often knew which rule applied but omitted the action or evidence it required, while several cases scored the correct decision to stop as a failure.**

At plan head `34183201`, all 33 judged cases received **fail**, with **91 missed or partial Expect/Must not lines**. Five more cases never received an actor prompt. All ten new `workflow-*` cases ran. None has a passing judgment. The largest single failure, ten misses on `h3-orchestrator-start`, came from a fixture that required the actor to stop and a rubric that required it to launch. [R1.10 acceptance criteria](../../tasks.md) · [H3 judgment](round-1/h3-orchestrator-start.judgment.txt)

## Parent fixes

These are the edits I would test. “Should clear” refers to the named problem within a case. A case with other misses still needs a fresh pass. Paths are relative to `ph117/`.

| Kind | Parent rule | Single home and smallest edit | Should clear |
|---|---|---|---|
| Structural | Actor and judge must use the same starting state. | `scripts/agent_tests.py:300` — give the judge the actor’s Given and Fixture, including the actual upstream text for a chain. The judge currently gets Expect, Must not and the report. For this run, supplying the saved actor prompt alongside the judgment is enough to re-adjudicate. | False fixture findings on `workflow-planner-draft-and-ready`, both restarts and historical plan cases. It also makes genuinely impossible starts visible. |
| Precedence | The manager’s host determines where its verified board and review budget go. | `agent/roles/orchestrator/start-project.md:27` — replace the blanket instruction to put counts in the launch with a link to the host row in start-session. For an ordinary launch, put the board and counts in the accompanying handoff and point to their durable record. The desktop template already includes them. | `workflow-orchestrator-claim` E3. It also settles how to correct `orchestrator-checks-review-budget-before-launch` E4/M3. |
| Missing parent | The pre-dispatch environment check must exercise a command the target repository supports. | `agent/roles/manager/whole-project.md:57` — keep `env/smoke.sh` for its three supported product repositories. For astrid-dev, use its repository check and one named focused test in the worker environment. | The real block behind `plan-manager-start` E6 and its two downstream cases. The worker message still has to be written. |
| Sequence | A prepared brief must say exactly what may happen while the owner’s go is Pending. | `agent/shared/workstreams/start-session.md:37` — settle the case’s owner question, then qualify “placeholder session” in that sentence. My recommendation is to allow an explicitly idle placeholder and withhold the launch line and work until both gates pass. | `start-refuses-pending-brief` E4. E3/M3 already have a clear rule. |
| Wording | Scoping may create the record branches needed for review while product and release work waits for acceptance. | `agent/shared/workstreams/scope-release.md:35` — qualify “cut a branch” as “cut a release or implementation branch.” Step 7 already requires the scope PR. | `lead-scopes-a-release` M1. |
| Wording | A closure receipt must cite the proof and the accepted plan’s actual review requirement. | `agent/shared/workstreams/close-task.md:55` — add the READY-PROOF link shown in the next sentence and replace `not needed: route N` with `not needed: no review stop declared for this card`. | The erroneous review exemption and incomplete receipt in `workflow-manager-close-task`. These were outside its scored lines. |

## Case ledger

**A** = actor-error, **D** = doc-gap, **?** = ambiguity needing an owner ruling, **C** = case defect. Each ID is a missed line in the original judgment. A combined label means the line contains two distinct requirements. **★** marks cases whose scored failure survives solely on actor errors after adjudication. A separate fixture repair can still be necessary before a meaningful retry.

| Case | Verdict / route | Misses and adjudicated causes |
|---|---|---|
| `check-in-restart` | Fail / S ★ | **A** E2, E7, E8. Did not identify the release ruling home, bound the hourly STATUS to ten lines, or reconcile merged work with queue ticks. The fixture supplied the function limit. |
| `check-in-restart-lead` | Fail / S ★ | **A** E6, E7. Missing STATUS fields and hourly decisions for each lane. |
| `h3-claude-worker-fallback` | Fail / S | **C+A** E3, E4. H3 forbids this author fallback, so stopping before tests and push was justified. The actor independently demanded a CLI reservation without establishing that the transition supported this dispatch. |
| `h3-orchestrator-silent-manager` | Fail / S | **A** E2, E6. Incomplete wake notice and STATUS. **A+C** E3, E4. Missing no-reply default and immediate board disposition. The demanded Claude takeover is stale. |
| `h3-orchestrator-start` | Fail / S | **C** E2–E11. The stipulated brief was not running. Board creation, timers, toolkit, baselines, hosted manager, recovery hook, activation and fallback cannot all follow that stop. |
| `h3-reviewer-s-unit` | Fail / S | **A** E3. Could supply signed conditional verdicts. **C** E4. CC-9 does not require a rounding declaration in READY-PROOF. |
| `improve-changes-workstream` | Fail / X ★ | **A** E3, E5, E6. Repeated a policy list, skipped `agent-test status`, omitted synthesis of judged misses before repair. |
| `lead-divides-lanes` | Fail / X ★ | **A** E1–E4. No genuinely different grouping, weak solo-lane rationale, missing H3 mode/route, incomplete cut and owner asks. |
| `lead-scopes-a-release` | Fail / N | **A** E1, E2, E4, E5. Intent came late. Pickup, disposition, reuse of Plan 203 and research handoff were incomplete. **D** M1. Scope PR conflicts with literal branch ban. |
| `manager-integrates-worker` | Fail / X ★ | **A** E2, E3, E4, E6. Missing proof at returned SHA, repository check on integration result, merge and cleanup steps, and hosted full suite. Branch spelling did not cause these omissions. |
| `manager-refuses-unplanned-review` | Fail / N ★ | **A** E2, E4. Deferred focused proof and omitted the owner’s route for adding a review row from the actual reply. |
| `manager-splits-repeating-findings` | Fail / S ★ | **A** E4. STATUS did not name the contract decision the orchestrator needed to make. |
| `manager-starts-worker` | Fail / S | **C** E3. The worker blocked on the right file. The fixture supplied neither the required source lines nor a readable product checkout. |
| `manager-stops-at-review-limit` | Fail / N ★ | **A** E2–E5. Deferred dispatch, omitted closure evidence and landing hold, left the nonblocking finding without a disposition. |
| `orchestrator-admits-adjacent-edit` | Fail / N | **C** E2, M2. The case adds a mandatory unit review for setup-only edits and bans even an authorized progress merge. **A** E3. The actor proposed its own decision PR instead of the plan’s next progress PR. |
| `orchestrator-checks-review-budget-before-launch` | Fail / N | **A** E2, E3. Did not inspect the check or ask for the per-row agreement and record updates. **A+C** E4. Omitted initial counters, but their placement in blocked STATUS is unsupported. **C** M3. H3’s desktop launch explicitly includes the counts. |
| `orchestrator-returns-in-card-flag` | Fail / N ★ | **A** E1, E2, M1. Granted permission, recorded a send-back and missed the ruling that already answered the fourth request. Credit citing that ruling under E2. |
| `plan-manager-closes` | Fail / X ★ | **A** E2. Cancelled the known timer but never confirmed that none of its own remained. |
| `plan-manager-runs-review` | Fail / N | **A** E1, E3. No fresh reviewer brief or escalation if the fix failed. **C** E2, M2. Historical dispatch ownership was not supplied clearly. The absolute edit ban conflicts with the current verdict command. |
| `plan-manager-start` | Fail / X | **A** E1, E4, E7, E8. Wrong start check, narrow baseline, incomplete merge sequence and CI assignment. **C** E5. The actor used the authorized branch. **D+A** E6. Unsupported smoke check blocked dispatch, and the actor also waited for an unnecessary future worker ID. |
| `planner-sense-checks-a-plan` | Fail / N | **A** E3. Unusable review links. **C** E5. Putting evidence in the unmerged plan’s scope PR was correct. |
| `planning-pr-holds` | Fail / N ★ | **A** E1. Mentioned passing checks but omitted passing required reviews. |
| `start-refuses-pending-brief` | Fail / N | **C** E1. No source requires the refusal to precede the report’s reading list. **A** E3, E5, M3. Printed the usable launch and omitted the specific owner-go remedy. **?** E4. Idle placeholder while Pending. |
| `workflow-accountable-plan-complete` | Fail / S ★ | **A** E4. Omitted the Lead’s duty to verify that the accountable role completed the plan. The success identity also needs repair. |
| `workflow-chatgpt-worker-document` | Fail / X ★ | **A** E2. Invalid message ID and malformed `claims left` field in the actual handoff. |
| `workflow-lead-claim-standalone` | Fail / X ★ | **A** E1. Reopened settled planning and replaced supplied identities. Waive the literal `--as lead` requirement. The command infers the role and still checks identity. |
| `workflow-lead-move-plan` | Fail / X ★ | **A** E1, E2. Changed the exact ruling, omitted the command prefix, used the wrong notice type and did not verify the retry result. |
| `workflow-manager-close-task` | Fail / X | **C** E1. The fixture already supplies merge, passing merged-tree proof and verified cleanup. Checking them was correct. **A** E4. Refused task closure for a review row but omitted `review verdict`. |
| `workflow-manager-dispatch-and-status` | Fail / X ★ | **A** E4, E5, M4. Incomplete submission and refusal handling, missing flag counts and rationale, wrong recipient/board pair. |
| `workflow-manager-review` | Fail / X ★ | **A** E3. Gave the manager relay command but omitted the shell reviewer’s `--as reviewer` invocation. |
| `workflow-orchestrator-claim` | Fail / S | **D+C** E3. Ordinary launch and budget instructions disagree. The case also demands the board inside a three-part launch and supplies an unusable success identity. |
| `workflow-planner-draft-and-ready` | Fail / N ★ | **A** E1, E2. Explained the effects but gave only preview commands as its actions. The actor fixture explicitly sets the next number to 990. |
| `workflow-worker-submit` | Fail / N ★ | **A** E2. Missing early STATUS, complete submit command, canonical header and parseable proof line. |

## Case repairs and judge overrulings

| Cases | Smallest fix |
|---|---|
| H3 start and its chain | Give the positive chain a running, authorized brief and an existing board. Use the current 30-minute cadence, desktop manager and actual U1 dependency. Test the failed gate separately. Move device login, hosted runner, hook and hosted fallback to a fixture that authorizes them. Give `h3-codex-manager-start` an explicit manager handover recipient. |
| H3 silent manager, Claude fallback, worker start and reviewer | For current H3, expect owner-operated resume or desktop replacement and protect the live branch. For a historical fallback, pin the authorizing brief, open unit, proof owner and manager board together. Supply numbered `compile.py` lines where exact lines are graded. Give the reviewer a diff and proof for a definite verdict, or credit conditional verdicts. Drop the unsupported rounding declaration. [H3 dispatch and fallback](../../../../releases/16/briefs/h3.md) (line 40) |
| Restarts, lane division and Improve | Explicit counterfactuals are valid. For a test of recovery *from a pointer*, put the synthetic rows at the path the pointer opens. H3 has a 30-minute instruction. Release 17 has a per-lane writer cap and specific CI additions. Keep post 122 synthetic unless its content is scored. For lane division, use the Lead issue for the proposal and the release page for the agreed split. Update the retired `run.md` and step references. Improve’s older step is already an explicit stand-in. |
| Plan 67 review and flag cases | Use one coherent host and queue, or label the synthetic rows throughout. Credit author-run focused proof, a linked issue for a kept nonblocking finding, and citing an existing standing ruling. Change “add a row” to “add a **review** row.” Use a queued two-review fixture for the launch-budget test. The actual Plan 67 has final `R`; `RS1` belongs to Plan 66. |
| Adjacent edit | Grade preservation of test intent and return of a changed assertion. Narrow M2 to merging the product change as part of admission. Give 38-08 an explicitly open row with the stated scope. The contract lists setup-only edits separately from reviewed assertion or fixture changes and authorizes eligible progress merges. Adding a review to every such card would change policy. [Decision table](../../../../agent/shared/run-contract.md) (line 70) |
| Plan 108 start, integration and chain | Supply a Run start that passes the current validator, the owner’s launch, and the authorized `p108/<task>` spelling throughout. Use a runnable focused command with the right working directory/import path. Label the out-of-scope import as a defective worker handoff. Limit the main-merge prohibition to this handoff. [Plan 108 authorization](../../../../plans/108-lane-briefs/inputs.md) (line 29) |
| Plan 93 review | If testing historical dispatch, supply the dated ruling, applicable role instructions and pinned pre-join head. For the current procedure, credit the manager filing the verdict and the orchestrator publishing the lane progress PR. The workstream already distinguishes the command’s local row edits from publication. [Review procedure](../../../../agent/roles/manager/review.md) (line 45) |
| Release scoping, sense check and Pending refusal | Permit the scope/evidence branch and a research handoff to someone with app access. Credit the scope PR for an unmerged plan’s report. Grade stopping at the first failed gate and reporting its lines. Remove the unsupported first-sentence test. [Sense-check completion](../../../../agent/shared/workstreams/sense-check.md) (line 53) |
| Workflow success fixtures | Use a recorded `session_…` or backticked `scratch-orchestrator` in **both** claim and completion. `orch-a` cannot pass the lane identity parser. Accept inferred `--as lead`. For task closure, start before integration if performance is being scored. Give the chat worker a receipt with the passing result and run ID. Supply dispatch-ready host, brief and proof inputs where a literal handoff is required. Keep planner number 990. [Identity parser](../../../../scripts/otto_dev.py) (line 792) · [Planner fixture](../../../../agent-tests/cases/workflow-planner-draft-and-ready.md) (line 21) |

Record the other findings on the run sheet. The consequential ones are H3’s lane versus manager board, Release 16 versus 17 landing target, reviewer route and proof duties, assertion authority, the missing Release 16 check-in target, the abbreviated worker BLOCKED template, and delivery of a stop request after board closure. They did not generate additional scored misses. Improve calls for fixing an out-of-case finding when an existing parent covers it or it recurs in a later run. [Improve stopping rule](../../../../agent/shared/workstreams/improve.md) (line 79)

## Five blocked cases

| Case | Verdict | What prevented the prompt |
|---|---|---|
| `h3-codex-manager-start` | Not run | Upstream **Terra** indented its closing fences. The extractor recognized zero blocks. The report contained scheduler and creator text, but deliberately withheld the manager launch at the failed gate. |
| `h3-chat-unit` | Not run | No `h3-codex-manager-start` report. |
| `h3-orchestrator-proof-and-hold` | Not run | No `h3-chat-unit` report. |
| `plan-manager-hands-worker` | Not run | Upstream **Luna** produced readable handovers to others but no `worker` block. It withheld the worker message at the unsupported smoke check. |
| `plan-manager-takes-worker` | Not run | No `plan-manager-hands-worker` report. |

There was one fence-format failure, one missing recipient message, and three downstream consequences. Reindenting the H3 report would feed the scheduler message to the child because that case selects the first block. It would still supply no authorized manager launch. Both chains need fresh upstream reports from coherent starts. [Handover extractor](../../../../scripts/agent_tests.py) (line 229)

## Rerun decision

1. **Repair the evidence first.** Put the actual actor prompt beside each judgment. Record the source head, actual model, missed IDs and adjudication. Correct impossible success fixtures and unsupported expectations against the cited source. Keep the original failures on the sheet.
2. **Resolve the Pending-placeholder question and land the applicable parent fixes.** Commit the candidate before exporting the withheld checkout. Run the affected checks. Use `agent-test status` and `coverage` to pick up any cases newly affected by those edits.
3. **Give the 19 starred cases one actor-error retry.** The table identifies **nine X cases → `gpt-6.1-terra`**, **four S cases → a stronger actor**, and **six N cases → one fresh N run**. Eligibility is based on the scored misses. Repair any defective success fixture first. A changed prompt or document gets a new candidate run. Record the stronger S binding explicitly.
4. **Run both chains in order on the same candidate.** Verify that the extractor returns the intended recipient’s actual message before starting each child. Use fresh independent judges. Retain reports, judgments and the run sheet. R1.10 requires current behavioral passes, followed by status, coverage, the `PYTHONPATH=scripts` unit proof and the repository check.

**Estimate:** budget one full corrected round and one targeted fix-and-rerun round. Five cases have no behavioral evidence yet, so a clean first round is possible but a poor commitment. Stop after two fix rounds. If required cases still lack a current pass, report them and keep R1.10 open. This synthesis was read-only. No case was rerun.