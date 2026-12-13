# Inputs — Agent main green

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — Hannah asked on 23 November 2026, in session https://claude.ai/code/session_011EzfW1C63rxLXsL6TkHHVV, for a project focused only on getting the Agent to green, broken off from Plan 39 (All three mains green). On 24 November, in the same session, Hannah asked for it to be:
- built on `release/15/main`;
- given a strategy for the long tail that holds up;
- aligned with the planning skill's routes;
- run with up to five workers at a time;
- made ready to run, then pushed to astrid-dev;
- cleaned aggressively: "we can probably aggressively clean tbh … theres likely a lot of cruft … be thoughtful but bold", with no users yet ("we have no users rn").

The end state is Plan 39's, for one repository: every Agent workflow green and kept green. Where it lands and when it starts are D1 and the owner's go.

**Prior art:**
- [Plan 39](../39-green-mains/plan.md), its [triage](../39-green-mains/evidence/release-14-record/inputs.md#agent-ci-lanes-windows-task-host-journey), its [handover](../39-green-mains/evidence/release-14-record/handover.md) and its [Release 15 ceiling](../39-green-mains/evidence/release-14-record/tasks.md#release-15-ceiling). Each Agent row's cause and kind were traced from Plan 39's tasks, evidence and the Release 14 packets; the map is in [tasks](tasks.md#taken-from-plan-39).
- The [Release 14 run board](../../releases/14/run.md): rulings 6a, 10 and 13. K2/K3 never passed on an unchanged tree (ruling 10). `release/14/plan-39` (head `2ef74155` on 24 November) was not merged. The [Release 14 brief](../../releases/14.md): Release 14 published on "no new red against Release 13", and its committed inherited-red list (`releases/14/evidence/inherited-red.json`) is empty.
- The [Release 15 hosted baseline](../../releases/15/evidence/agent-ci-baseline-8807f820/README.md): the unit and macOS failing IDs at `8807f820`, compared by hand with every Release 15 lane, and the groups that move between runs of unchanged code. It does not cover the integration or opt-in lanes, so their failures are compared with nothing: 36 integration IDs are new on `release/15/main` since Release 14.
- **The workflows as they are** (`release/15/main` at `a09ea669`):
  - **CI on a pull request** runs only fast checks, unit shard 1 and boundary (`ci.yml:9-13`, `:248`).
  - **Lanes** has no pull-request trigger (`lanes.yml:6-16`), and pushes to plan branches start nothing.
  - **The unit shards** install the Runtime non-editable through `scripts/ci_install_runtime.py` (`ci.yml:341-342`); `darwin native` installs it editable from its checkout (`:473-474`).
  - **The timeline config schema** is vendored from the Runtime and checked by `boundary` (`runtime.lock.json:3-5`, `ci.yml:594-622`).
  - **`env/baseline-diff.py`** already sorts `-rA` logs into regression, preexisting, fixed and missing.
- **This plan's measurement** ([evidence](evidence/README.md)):
  - **Release 18 (current):** Phase 0 read every CI and Lanes job of [CI 49029954194](https://github.com/banodoco/astrid-agent/actions/runs/49029954194) and [Lanes 49029979782](https://github.com/banodoco/astrid-agent/actions/runs/49029979782) on `f7efe996` to its result line: 1,930 (job family, id) pairs, sealed as the ceiling ([evidence](evidence/release-18-f7efe996/README.md)). The bullets below are the 23 November planning measurement at `b324d7c1`.
  - **Runs read:** the full logs of [CI 45183456598](https://github.com/banodoco/astrid-agent/actions/runs/45183456598) and [Lanes 45183456544](https://github.com/banodoco/astrid-agent/actions/runs/45183456544) at `b324d7c1`, the latest `release/15/main` head with both runs complete. For comparison, Agent `main` at `c0ad6b54` ([CI 45028846987](https://github.com/banodoco/astrid-agent/actions/runs/45028846987), [Lanes 45028847122](https://github.com/banodoco/astrid-agent/actions/runs/45028847122)).
  - **Grouping:** `evidence/cluster_failures.py` groups every failing ID by the frame that raised it. CI has 1,087 distinct (job, id) pairs in 437 clusters, and Lanes has 787 in 104. 1,070 of the CI IDs fail on both branches.
- **The triage:** seven read-only agents (Claude Haiku), one per batch of clusters, each read the traceback, the test and the code, and gave a kind, a cause, a size and the clusters that share it:
  - **The largest integration refusal** (282 IDs) is the commit-time reader check added in `86031e92` ("Check every timeline commit with the readers' eyes", 17 November). It is tripped by fixtures that leave out `output.resolution` and by clip-level namespaced data. Verified here: `86031e92` is in both branches, and `tests/editing_conformance/test_occurrence_hold_current_runtime.py:166` writes a clip-level `opaque`.
  - **The next 90 integration IDs** are the same check refusing a rational `fps` (`{numerator, denominator}`). The commit bundle allows it; the vendored config schema doesn't.
  - **The middle clusters** (about 230 IDs in 68 clusters) hold about 40 distinct causes. Over everything triaged, the kinds were about: env 30%, stale test 25%, unknown 30%, product bug 10%, retired 5%.
  - **One-test clusters:** in a random sample of 40 of the 343, 22% were a known cause, 58% shared a cause with others in their file, and 20% were unique. By extrapolation those 343 hold about 80–110 causes, mostly under half a day each.
  - In all, about **150 distinct causes**, not the 30 the first estimate assumed.
- **Negative findings:**
  - `git log -S` and per-file history mostly return three squash merges (`fb730f78`, `998ca937`, `6564b580`), each touching about 4,000 files. So a stale-test card quotes a stated source instead ([rule 3](tasks.md#triage-rules)).
  - 21 of the last 28 CI and Lanes runs on `release/15/main` were cancelled after starting, though the workflows don't cancel runs on that branch. The cause is not yet known (AG-0).
  - The worker environment can't reproduce the env causes: Python 3.13, shallow fetches, and none of Node, Remotion, Pinokio or ComfyUI.

**Approach:** Plan 39's approach, for one repository, with the triage made explicit and the gate built on what exists:
- Seal what is red, keyed by job and test ID.
- Compare every merged batch with it, using `env/baseline-diff.py` and hosted card runs.
- Fix by cause under one set of rules, and keep it green.
- Phase it so the first one and a half weeks carry most of the value: the gate, and the ten cards that hold about 1,000 IDs.
- Generate the long tail's cards from the evidence, so a re-measure re-cards it without hand work.

Splitting it off from Plan 39 lets the Agent reach green without the Runtime's and the App's work. It also gives the Agent one manager, which Plan 39's handover found Release 14 lacked.

Rejected:
- **Leaving the Agent in Plan 39.** That plan is in no Release 15 lane and has no owner.
- **Porting Release 14's K2/K3 comparator.** It never passed on an unchanged tree, and the existing diff script does the job.
- **A gate on pull requests only.** Pull requests don't run the jobs that fail.
- **A "known failures" baseline that never falls.** It keeps red as normal.
- **Quarantining the long tail.** The cap is ten (Plan 39's D9), and the tail is hundreds.
- **One card per test ID, or per cluster.** Most one-test clusters share a cause with their neighbours, so cards go per file, batched by area.
- **Landing outside a release.** Product work lands through the release branch, now `release/18/main` ([project format](../../docs/project-format.md)).

**Challenge:** Reviewed — an independent critique by a fresh high-judgment agent with no stake in the draft, and two ambiguity passes, all on 24 November 2026 in session https://claude.ai/code/session_011EzfW1C63rxLXsL6TkHHVV, checking claims against `release/15/main` at `a09ea669`. Five must-fix findings changed the gate, the cancellation diagnosis, the frame-rate contract, the reader-check card and the safety-net source. The findings and what changed are in [critique.md](evidence/critique.md).

**Proof and limits:**
- **Proof:** each workflow named in [plan.md](plan.md#outcome-and-scope) is green in three dispatched full runs on one frozen plan head on three nights, and once on `release/18/main` after landing. The comparison fails a batch that adds one red test or loses one ID. The quarantine guard fails on an expired entry or a strict xfail that passes.
- **Limits:**
  - one run per workflow, so a difference of a few IDs can't be told from flakiness. AG-0 re-measures on the head it cuts from;
  - the kinds and causes are an agent triage from logs and code, without running tests. Rule 1 (reproduce first) and rule 2 (name the kind with evidence) confirm each one on the card;
  - the Wave C estimate rests on a 40-test sample (about ±20%), and RS1 re-estimates it;
  - GitHub-hosted runners only; branch protection is the owner's setting.

**Review rounds:** RS1, at most 1 round, on the gate (AG-1), the clip-data decision (AG-A8) and the frame-rate contract (AG-A9). Every later card relies on these: a late finding in the gate would mean re-proving every landed card, and one in either contract would mean redoing the fixtures. Final R, at most 2 rounds. Both are done by the high-judgment review role. The owner confirms. In Release 18, RS1 is split within its one round ([Lead ruling 2](#lead-rulings)).

**Run start:** Lane [agent-green](../../releases/18/briefs/agent-green.md): the brief records the owner's go, authority and limits. The accountable agent is `agent-green-orchestrator` (session https://claude.ai/code/session_011EzfW1Q39aQizUKk6oj8ba), reporting to the Release 18 Lead on [#4341](https://github.com/banodoco/astrid-dev/issues/4341); its board is [#4418](https://github.com/banodoco/astrid-dev/issues/4418). The run launched on 13 Dec 2026 at 02:08 UTC (D19, D20).

**History:** Hannah authorised a Release 16 run on 24 November 2026 (session https://claude.ai/code/session_011EzfW1yUojAfWkGcaZNRph). It ran AG-0, cut `release/16/plan-91` at `514499de` and was stopped on mailbox #1826. That authorisation, its packets and its mailbox names are inactive.

## Owner decisions

One entry per decision, each with its date and source. On 24 November 2026, in this plan's session, Hannah answered D12 and agreed in conversation with the other recommendations below. On the same day, in the run's launch message (session https://claude.ai/code/session_011EzfW1yUojAfWkGcaZNRph), she confirmed D1 and D3–D15 as recommended, so every row below is decided. D2 and D12 were decided earlier. D1–D15 apply to Release 18 as written; where a Release 18 decision or ruling differs, it wins ([Lead rulings](#lead-rulings) 5).

- **D1 — Which release the plan lands in.** Decided (24 November 2026): Release 16 (Hannah, in the Release 15 Lead's session `session_011EzfW1gtAhRQwk8pgJMzhG`, 10:29 UTC). She chose "Move Plan 91 to Release 16" over landing a Phase 1 slice before Release 15's freeze (about 26 November): the plan runs now at the same pace and targets `release/16/main` from the start. This replaces her launch-message confirmation of Release 15 earlier the same day. It remains its own lane: one manager and five worker slots.
- **D2 — Whether Plan 39 is narrowed to the Runtime and the App.** Decided (23 November 2026): yes (Hannah, this plan's session). The Agent rows of Plan 39 move here; Plan 39 keeps the Runtime, the App and the cross-repository pieces.
- **D3 — The custody and host-spawn tests Plan 38 owns.** Decided (24 November 2026): as recommended (Hannah, launch message). AG-A1 makes them run. Any that still fail stay on the ceiling with Plan 38 as owner, outside Plan 39's D9 cap of ten, because Plan 38 is unowned and in the draft Release 16. The owner accepts each entry when it is filed.
- **D4 — The Agent's required checks.** Decided (24 November 2026): as recommended (Hannah, launch message). **On pull requests** into `release/16/main`: `fast checks`, `unit` and `boundary`, the only jobs that run there; a skipped job counts as passing, so requiring the others protects nothing. **For the release:** the full comparison of CI and Lanes against the ceiling, on the batch runs and on the release head, plus `Chat service`, `Windows task host journey` and `Windows runtime retention`. Turn them on once AG-1's comparison passes on an unchanged tree.
- **D5 — When a failing test may be deleted rather than fixed.** Decided (24 November 2026): as recommended (Hannah, launch message). **The support line:** with no users yet, only current behaviour, and updating from the previous published release, is supported. A test of anything older is **retired**: older formats, the R0 and R1 install boundaries, tests that rebuild a historical commit's state, moved packs. It is deleted, citing the retiring change or this line. Where a user could still reach the old path today (an API route, a command, a file the App opens), a test asserts that it refuses, as with `410 retired_route`. A **redundant** test is deleted, naming the passing test that covers the same behaviour. A test of something users do today is never deleted for being hard to fix. Every deletion is listed in its PR and read by an `X` reviewer. AG-P1 and AG-P2 apply this first, to the [prune candidates](evidence/release-15-b324d7c1/prune-candidates.md), and every card applies it to what they missed.
- **D6 — Product bugs too large for this plan.** Decided (24 November 2026): as recommended (Hannah, launch message). A fix of a day or less is a card here. A larger one needs an `X` check that the test shows a real defect, an issue, and the owner's acceptance when it is filed. It then stays visibly red on the ceiling rather than being quarantined, which keeps Plan 39's D9 cap for real quarantines.
- **D7 — When the comparison starts protecting other lanes.** Decided (24 November 2026): as recommended (Hannah, launch message). From AG-1. Every batch run and every completed `release/15/main` and `release/16/main` run is compared, so other lanes see new red within one full run. It doesn't run on each pull request, because pull requests don't run the failing jobs.
- **D8 — Whether a timeline's `fps` may be rational, `{numerator, denominator}`.** Decided (24 November 2026): as recommended (Hannah, launch message). AG-A9 (route S) first finds whether any production writer emits one. **If none does:** the fixtures write a number. **If one does:** the Runtime's contract schema accepts it, by a Runtime PR and release. The Agent's vendored copy follows by a pin bump, after Plan 77's pin moves. That needs the owner's go, because it moves a Runtime release.
- **D9 — Whether the Release 15 Lead compares integration and opt-in results by ID before this plan starts.** Decided (24 November 2026): as recommended (Hannah, launch message). Yes. [lanes-failing-ids.tsv](evidence/release-15-b324d7c1/lanes-failing-ids.tsv) is the integration counterpart of the existing unit baseline. Using it now stops more new integration red landing unnoticed (36 IDs already have).
- **D10 — The first-party packs the tests expect that moved to poms_packs (iteration, youtube, and the executors `understanding.audio_understand`, `video_editing.hype`, `editorial.transcribe`, `editorial.arrange`).** Decided (24 November 2026): as recommended (Hannah, launch message). Retire those tests in the Agent (drop them from `PORTFOLIO_PACK_IDS` and the discovery fixtures), under D5, citing `config/astrid-beta-capabilities.json`, which records the move. The packs are tested in their own repository. AG-P1 and AG-P2 do it.
- **D11 — Which timeline-composition package the rendering tests pin.** Decided (24 November 2026): as recommended (Hannah, launch message). The test reads the chunk from the package `remotion/package.json` pins (0.0.19), not a hard-coded chunk name from another build. Pin a different build only if that is the one that ships.
- **D12 — The authentic legacy archive (44 integration IDs).** Decided (24 November 2026): restoring projects from before Release 12 is not needed ("we have no users rn"), so the tests are retired under D5 (Hannah, this plan's session). AG-P2 deletes them, citing this decision; the old AG-A4 card is gone.
- **D13 — Clip-level namespaced data and the reader check.** Decided (24 November 2026): as recommended (Hannah, launch message). Keep the data. `test_commit_runtime_opaque_items.py` promises that unknown namespaced values survive a commit, so the reader check is too strict, and AG-A8 (route S) fixes it unless it finds a recorded decision retiring that data. RS1 reviews the fix.
- **D14 — Product deadlines the moving tests depend on: the 2-second readiness probe and the macOS render reconciliation budget of about 1.2 seconds.** Decided (24 November 2026): as recommended (Hannah, launch message). Fix the tests' own fakes first (the Release 15 baseline shows the readiness fake takes 1.7–1.9 s to answer). Change a product deadline only with the owner's go, and with a measurement showing the deadline, not the fake, is wrong.
- **D15 — How the end is proved, given that `release/15/main` keeps moving and its runs get cancelled.** Decided (24 November 2026): as recommended (Hannah, launch message). Three green dispatched runs on one frozen head of `release/16/plan-91` (merged up with its base) on three nights. Then one green run on `release/16/main` after landing. No freeze of the release branch itself.
- **D16 — STOP on #1826.** Decided (30 Nov 2026): the owner lifts the STOP on astrid-dev#1826; the green lane resumes astrid-agent#618 (AG-1). (owner, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9))
- **D17 — Fifth lane in Release 18, on Claude.** Decided (12 Dec 2026): "Yes, fifth lane now" (owner, [Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)). Asked whether Plan 91 (get Agent's test suite green, about 1,874 failures in ~150 causes) should come back into Release 18 as a fifth lane run on Claude — Opus re-measures and categorises and reviews every batch for cheating, Sonnet workers fix ordinary causes and Opus the hard ones, skipping files Release 17's open plans touch until it freezes, and lifting the old stop on #1826 — the owner answered, verbatim: "Yes, fifth lane now". It overrides the run contract's Codex-first default for this lane only. Claude workers are primary: Sonnet for `N`, Opus for `X` and `S`, an Opus orchestrator, and an independent Opus reviewer per batch. The plan lands only in astrid-agent `release/18/plan-91`, then `release/18/main`, never `release/17/*`. It bases on Release 17's Agent release-branch head `f7efe996fec5c32a7d6be3f73211ed6a4362282d`, merging forward and preserving `release/16/plan-91` at `514499debc902643a03aee3f0ed68b710c5d3ead` and draft astrid-agent#618. Workers iterate with local pytest in their own containers. Hosted CI only confirms batches by test id, and pauses while a Release 17 landing or qualification run is queued. Files touched by Release 17's open Plans 38, 121, 63, 09, 94 and 122, and by the dependable and H3 lanes' Agent work, wait for Release 17's freeze. Harm-class product bugs found go to the Release 17 Lead first; other product bugs go to Release 18's sweep (Plan 135) as issues. The [triage rules'](tasks.md#triage-rules) anti-hiding bar is unchanged: no loosened assertion, skip, widened deadline, stub input or growing baseline. The [agent-green brief](../../releases/18/briefs/agent-green.md) holds the phases and limits.
- **D18 — Routes.** Decided (12 Dec 2026): replaces the Sonnet and Opus worker split above (owner, [Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)). The orchestrator is a Claude Code Opus session; Opus always uses Muse Ember 1.1 for the heavy lifting on `N` cards (free until 16 Dec 2026 07:59 UTC, no fallback), GLM-5.4 on Modal for `X` and fresh Opus subagents for `S`, only where a card can't be made `N`. GLM spend across Release 18's Claude-hosted lanes is capped at $1,000. The [agent-green brief](../../releases/18/briefs/agent-green.md#how-it-runs) holds the details.
- **D19 — Launch go.** Decided (12 Dec 2026): "Drive the agent-green lane (Plan 91) as far and as fast as you can without asking me." (owner, verbatim, in the [orchestrator session](https://claude.ai/code/session_011EzfW1Q39aQizUKk6oj8ba); recorded in the [brief's Go line](../../releases/18/briefs/agent-green.md) by PR #4417). The run launched on 13 Dec 2026 at 02:08 UTC. Without asking, the orchestrator may do what the brief's Go line lists; what stays the owner's is listed there too.
- **D20 — Release 18 standing permission.** Decided (13 Dec 2026): standing permission to the Release 18 Lead to do whatever the release needs (owner, [Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV); recorded by `release-18-lead`). It covers the [agent-green brief](../../releases/18/briefs/agent-green.md) as written: its routes, limits, Muse window, GLM ceiling and the Early start and Harm fixes rulings. Files that Release 17's open plans touch wait for its freeze.

## Lead rulings

Release 18 Lead rulings for this plan; not owner decisions.

- **Release names (Lead, 12 Dec 2026):** D1's release, and the `release/16/*` names in D4, D7 and D15, now read as Release 18 and `release/18/*`; this is the Lead's reading, not an owner decision.
- **Seven pre-launch decisions** (Lead, 13 Dec 2026, under the owner's standing permission, D20; DECISION [#4341 7663508881](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7663508881)):
  1. **Author early, land after the gate.** Muse may author fixes on `task/91/*` before AG-1's injected-failure gate and before RS1. Nothing merges into `release/18/plan-91` until AG-1 passes for that range. Then each fix re-runs its focused proof on the joined tree.
  2. **Wave C now, with RS1 split.** Wave C rows not touching D13 or D8 get their verdict first and may be authored now. Rows that depend on D13 or D8 may be authored too, but wait for their own RS1 verdict before any merge. A split adds no review round.
  3. **Escalation.** Every card starts at `N`. `N` to `X` after two failed `N` attempts, or a written reason on the card; `X` is one GLM attempt through `scripts/glm_runner.py`. `X` to `S` after a failed `X` attempt. The board records each step with its reason. Opus reviews every batch in any case.
  4. **GLM:** USD 333 for this lane, with its own ledger, `--ceiling 333 --reserve 10`, and a ledger line on the board after each attempt.
  5. **D1–D15** apply to Release 18 as written. Where a Release 18 ruling differs (base, CI priority, routes), the ruling wins.
  6. **Workers:** 4 at once; up to 6 once memory and disk show headroom on the board. Release 17's CI comes first, and at most two Agent CI runs run at once across Release 18.
  7. **Muse diagnosis cards** are approved as read-only `N` cards: a cause and an evidence note, no product writes.

  `ci.yml` and the ceiling file stay with Plans 63 and 38 until the split is agreed with Release 17 core on #2686; until then AG-1, AG-A1 and AG-A2 may be authored but don't merge.

## D5 for worker prompts

`tools/card_prompt.py` copies this row into every worker prompt. It is D5 above, word for word; change both together.

| # | Decision | Recommendation |
| --- | --- | --- |
| D5 | When a failing test may be deleted rather than fixed | **Decided (Hannah, 24 November 2026, launch message):** as recommended. **The support line:** with no users yet, only current behaviour, and updating from the previous published release, is supported. A test of anything older is **retired**: older formats, the R0 and R1 install boundaries, tests that rebuild a historical commit's state, moved packs. It is deleted, citing the retiring change or this line. Where a user could still reach the old path today (an API route, a command, a file the App opens), a test asserts that it refuses, as with `410 retired_route`. A **redundant** test is deleted, naming the passing test that covers the same behaviour. A test of something users do today is never deleted for being hard to fix. Every deletion is listed in its PR and read by an `X` reviewer. AG-P1 and AG-P2 apply this first, to the [prune candidates](evidence/release-15-b324d7c1/prune-candidates.md), and every card applies it to what they missed. |

## Source identities

- **Release 18 base:** astrid-agent `release/18/main` = `release/18/plan-91` = `f7efe996fec5c32a7d6be3f73211ed6a4362282d` (Release 17's Agent head, 13 Dec 2026), landing in `release/18/main`. Phase 0 measured here ([evidence](evidence/release-18-f7efe996/README.md)).
- **Overlaps:** no card stacks on another plan's branch. The [held-file list](tasks.md#free-and-held) records each file Release 17's open plans or other Release 18 lanes hold, with its exit, refreshed before each batch.
- **Kept, not built on:** astrid-agent `release/16/plan-91` at `514499debc902643a03aee3f0ed68b710c5d3ead` (AG-0's cut) and draft astrid-agent#618 (AG-1's first draft; its comparator and ceiling are retired).
- **Planning references:** astrid-agent `release/15/main` at `b324d7c1` (the planning measurement), `main` at `c0ad6b54aadd21630d98bb5039613e37efe92a8f` (Release 14, for comparison) and `release/14/plan-39` at `2ef74155a1a984101408b19b4e1e4fd274f3178e` (reference only; nothing is ported).
- **astrid-dev:** this plan's records land on `main`. AG-1d changes `env/baseline-diff.py` and AG-A1d changes `env/agent-setup.sh`.

## References

- [Plan 39](../39-green-mains/plan.md), its [handover](../39-green-mains/evidence/release-14-record/handover.md) and its [owner decisions](../39-green-mains/evidence/release-14-record/inputs.md#owner-decisions) D3, D9 and D10, which this plan keeps.
- [Release 14 run board](../../releases/14/run.md) rulings 6a, 10 and 13; [Release 15 run board](../../releases/15/run.md).
- [Evidence](evidence/README.md): the measurement, the clusters, the card ownership, the Wave C cards and the [critique](evidence/critique.md).
