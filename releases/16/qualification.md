# Release 16 — qualification bar

**Proposed by** the Release 16 Lead (the planning session `session_011EzfW1gtAhRQwk8pgJMzhG`) on 28 November 2026, from [Release 15's bar](../15/qualification.md) and the [workstream](../../agent/shared/workstreams/release-qualification.md). The owner asked for it to be written on 28 November. **It binds once the owner agrees it;** until then it is the Qualifier's working bar. Run by the Release 16 Qualifier (mailbox `r16-qualifier`) on its own board, `board: release 16 qualification`; the owner gave the go to launch it on 29 November 2026.

The Qualifier finds, measures, records and reports. **It never decides that a failure is acceptable:** acceptance is the Lead's recommendation and the owner's call. The owner reserves publishing, paid runs, GPU use, her machine, install and media, and changes to this bar.

**Scope this bar follows** ([releases/16.md](../16.md), [dependable brief](briefs/dependable.md), [H3 brief](briefs/h3.md)): CPU and Linux; Desktop, Windows and macOS are marked unqualified in the release notes and their real-machine cells are Release 17. The release's promises are Plans 93, 94, 38, 79 and 31 in the dependable lane and Plans 66, 68, 70 and 67 in the H3 lane.

## The bar

### Tier 1 — blocks shipping

1. **No new failures against Release 15,** by test id, whole run to whole run (never one shard against one shard), from full job logs, in every repository. A missing id is red until explained.
2. **Each Release 16 promise works on a real installed build of the frozen candidate, on Linux:**
   - **Existing ComfyUI** (Plans 93, 94): an existing Git ComfyUI install is found, checked before it is called ready, and set up; a failed setup recovers.
   - **One process identity** (Plan 38): the Agent and the Runtime agree on the Runtime they run, and Stop and Quit leave no orphan process.
   - **Large local media** (Plan 79): a file above the old client cap imports by streaming, the original file is untouched, and an interrupted import recovers.
   - **H3** (Plans 66 to 67): current creative behaviour is preserved, the extension contract is in place, and the default NKD pack is installed with H3 — the cut line in [releases/16.md](../16.md) says these never slip.
   - **Generate:** one real `astrid generate` on a GPU, run only with the owner's go and budget.
3. **Update and rollback:** a real Release 15 install updates to the candidate **through Update now** (the path every user takes: everyone is on Release 15, the required floor), then rolls back. **Rolled back** means the product's own rollback, not a reinstall, restores Release 15's exact App, Agent and Runtime; its Runtime starts and opens a project saved under Release 16, timeline identical wherever Release 15 can represent it; one edit saves; updating again works.
4. **Agent writes open in the App:** every Agent timeline write passes the App's real parser and loader.
5. **Versions:** the candidate manifest says release 16, version 0.1.0, required floor 15; after the update the App shows 0.1.0 and an earlier install shows its 0.0.N ([Plan 31](../../plans/31-releases-from-astrid-dev/inputs.md#owner-decisions), D1–D3).
6. **Nothing harmful:** no lost work, no broken install or update, no wrong output on a real path.
7. **The owner's go names exact SHAs** for every repository; she checks the result on her own install afterwards.

### Tier 2 — should pass, or ship with the owner's OK as a known issue

- App **Direct Journey** (`direct-journey.yml`), Agent **`journey.yml`** (the update matrix) green on the candidate; Agent **`windows-journey.yml`** read on the candidate.
- **Release 15's headlines did not regress:** one heavy save of the 616-clip project and one standard 616-clip render, on an installed candidate (needs a quiet Linux machine with at least 35 GiB free).
- H3 Experiments (CS-12); Dials (CS-14) only if it lands.
- Speed reported as measured against target (generate about 3 s; heavy save), not blocking.

### Tier 3 — not a Release 16 bar

Desktop, Windows and macOS real-machine cells; Pinokio and fully-local update proof; fully green suites ([Plan 39](../../plans/39-green-mains/plan.md), [Plan 91](../../plans/91-agent-main-green/plan.md)); Plan 63's save guarantees. All Release 17.

## Release 15 reference (what "new failure" is measured against)

Release 15's published heads are the served manifest of 28 November 2026 (release 15, required 15). Its frozen-candidate comparison is already recorded in [qualification-cc1d48f0](../15/evidence/qualification-cc1d48f0/README.md).

| Repository | Release 15 head | Reference set | State |
| --- | --- | --- | --- |
| astrid-agent | `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5` | CI 45658943056, Lanes 45658943220; ids in [by-id](../15/evidence/qualification-cc1d48f0/by-id/) | exists |
| astrid-app | `cc1d48f016fde55ad6b0609c619d8a4bcec56823` | Tests 45668919908, Lanes 45668919952, E2E 45668919978; ids in [by-id](../15/evidence/qualification-cc1d48f0/by-id/) | exists |
| astrid-runtime | `686ca695469bda48cd40a70824c4ccef2a137284` | CI 45534428426 (push to `release/15/main`) | ids to extract (Phase 0) |
| VibeComfy | `55c3948212d23cf037fae8a4c6faad77d33e7279` | ci 45696815800; check whether hosted `ci` now runs unit tests ([#1768](https://github.com/banodoco/astrid-dev/issues/1768)), else a local fast suite by id | to confirm (Phase 0) |

## Checklist and coverage

A row is closed only by evidence in `evidence/qualification-<sha8>/` (Phase 1), where `<sha8>` is the frozen Agent head's first eight characters. Kinds: **re-run** (the plan's own tool on the candidate), **new** (only these are built), **N/A** (with the reason).

| # | Item | Tier | Covered by | Gap | Kind | Write it when |
| --- | --- | --- | --- | --- | --- | --- |
| 1a–1d | No new failures vs Release 15, per repository | 1 | Release 15's by-id tooling (`env/baseline-diff.py`, the App per-file extractor) | Runtime and VibeComfy reference ids | re-run | references now; run at the freeze |
| 2a | Existing ComfyUI found, set up, recovered | 1 | Plan 93 CD-J and final review, Plan 94 94-B, 94-F, 94-H | the same steps on an installed candidate | re-run | when Plan 93's and 94's plan PRs open |
| 2b | One process identity, no orphans | 1 | Plan 38's Linux provider tests and 38-RS | an installed Stop and Quit check | re-run | when Plan 38's plan PR opens |
| 2c | Large media streams, original untouched, recovery | 1 | Plan 79 LM-1 to LM-6, LM-R | the same on an installed candidate | re-run | when Plan 79's plan PR opens |
| 2d | H3: behaviour preserved, contract, default NKD | 1 | Plan 66 CC-13a to CC-15 and the `engine_deps` lane; Plan 67 R | default NKD on a fresh install | re-run | when the H3 plan PRs open |
| 2e | One real generate on a GPU | 1 | — | needs the owner's go and budget | new | prepared now; run with her go |
| 3 | Update through Update now from Release 15, then rollback | 1 | Release 15's rollback driver (`scripts/journey_update_rollback.py`, from Release 14 by `install --update`); Plan 29's 29-J1 design (`direct-linux-r15-update-now`) | a Release 15 start, the Update now leg, the product rollback and the re-update, as one journey | new | now: written on interim tuples; run on the frozen candidate |
| 4 | Agent writes open in the App | 1 | — (Release 15's harness R15-Q-01/Q-03 never landed; corrected 29 Nov) | a harness that passes every Agent timeline write through the App's real parser and loader, offline | new | now, as an offline packet; run at the freeze |
| 5 | Versions and floor | 1 | Plan 31 R16-31-1, -3 to -6 | after-update display on an installed candidate | re-run | when Plan 31's App units land |
| 6 | Nothing harmful | 1 | judgement across every row | — | — | Phase 1 |
| 7 | Owner's go on exact SHAs | 1 | Plan 31 R16-31-G | — | N/A to the Qualifier (owner) | at publication |
| T2a | Direct Journey, `journey.yml`, `windows-journey.yml` | 2 | the workflows | — | re-run | dispatch once now to surface harness failures early |
| T2b | Release 15 headlines: heavy save, 616 render | 2 | Release 15's `saves/` and `renders/` method | a quiet Linux machine | re-run | at the freeze, if a machine is free |
| T2c | Speed against target | 2 | Plan 89 and Plan 82 methods | — | re-run | at the freeze |

## Rulings for the Qualifier

Dated and append-only; the Lead answers the Qualifier's questions here.

- 29 Nov 2026 (Release 16 Lead, answering #2235 7256490901 and 7256533625):
  - **Evidence:** Phase 0 reference sets go to `releases/16/evidence/reference-r15/`, and Phase 1 results to `releases/16/evidence/qualification-<sha8>/`. Each lands as an astrid-dev PR from `task/16Q/<id>` that the Lead merges. Harness code in a product repository lands on a fix branch `release/16/q-<topic>` into that repository's `release/16/main`, through the Lead, like any fix.
  - **Row 1d:** run the local fast suite by id (`env/vc-pytest.sh` with the `FAST_PYTEST` paths and `FAST_POLICY_TESTS` selectors, `-rA`) on `55c39482` and on the candidate, and compare with `env/baseline-diff.py`. An empty hosted id list is not a pass.
  - **Row 4 is new:** an offline, no-network harness, built and owned by the Qualifier (Codex workers), landing as above.
  - **Row 3:** the product's own rollback is the update transaction rolling back on a failed candidate health check, as the existing driver forces; no reinstall. The Qualifier owns the combined journey (start from Release 15, Update now, forced failure and rollback, re-update to the candidate), written from Plan 29's 29-J1 design as a new `journey.yml` row; Plan 29 is closed.
  - **"Timeline identical wherever Release 15 can represent it":** compare the App's own projection of the saved bundle (row 4's parser and loader) before update, after rollback, and after re-update, on a small fixture the journey creates (image, video and audio clips and one edit). Fields Release 15 does not know are listed, not compared.
  - **An integrated manifest** (release 16, floor 15) exists only at the freeze. Until then, render an interim one in a scratch App checkout with Plan 31's R16-31-1 render (on astrid-dev `release/16/plan-31`), from the current `release/16/main` heads, and push nothing. Interim results are diagnostic and count for nothing at Phase 1.
- 29 Nov 2026 (owner, then Release 16 Lead; [who proves what](../../agent/shared/pipeline.md#who-proves-what)):
  - **The Qualifier is the release's one broad-proof place.** Plans prove narrowly and hand up `claims left:`; the Qualifier turns them into rows or named limits when each plan PR opens.
  - **At each plan PR into `release/16/main`,** the Qualifier runs the by-id comparison of the PR's full CI against the Release 15 reference above, and checks the plan's Progress claims against the run ids they cite. It posts the result on the Lead board; the Lead merges on it.
  - **Rehearse end to end by Tuesday 1 December, 18:00Z.** Run Phase 0 ([rehearse the freeze](../../agent/shared/workstreams/release.md#rehearse-the-freeze)) on an interim aligned tuple: today's `release/16/main` heads, with the Agent and App pins aligned to Runtime `release/16/main` in scratch, and the interim manifest. Every Tier 1 row runs once, rows 3 and 4 included, so nothing runs for the first time at the freeze. The results are diagnostic. Post what failed, and what could not run and why.
  - **Build the focused-proof workflow (R16-Q-F),** by Codex workers on a `release/16/q-focused-proof` fix branch in astrid-agent, astrid-runtime and astrid-app. On a push to `task/**`, or `workflow_dispatch` with a ref, it runs only the tests named on the head commit's `Proof:` trailer (or the dispatch input) on `ubuntu-latest`, with that repository's unit-test setup. It uploads a per-test report and fails if no test ran. Each lands through the Lead as a fix PR. Then hosted Linux CI is every lane's proof venue for focused proofs.
- 30 Nov 2026 (owner, in the Release 16 Lead's session): **the Qualifier's scope narrows to one thing, the install and update harness. When that is done, it stops.** The lanes are still landing many changes and fixes, and other qualification work would overlap them.
  - **Build it, test it and run it on hosted CI until it works end to end:**
    - a fresh install of the served release;
    - a saved project;
    - Update now to the candidate;
    - a forced health failure that the product's own rollback recovers from, with the project intact;
    - a re-update;
    - every stage gated by its own receipts.
  - **Make it general.** The served release and the candidate are inputs, never names in files (no `journey_r16_*`). Fold it into the existing `journey.yml` update leg and its driver, `journey_hosted_update.py`, rather than a parallel set. A later release re-runs the same row with new inputs.
  - **Land it** by fix PR from a `release/16/q-<topic>` branch into astrid-agent `release/16/main`, through the Lead, with the hosted run that proves it named in the PR.
  - **Then stop:** post one closing STATUS with what the harness proves, its last hosted run, its claims left and how to re-run it, and cancel your check-in.
  - **Paused, not dropped, until the owner restarts qualification:** rows 1, 2, 4 (its branch stays unlanded and red on #2284) and 5, and the Tuesday rehearsal ruling above.
  - **The by-id comparison at each plan PR returns to the Lead,** who runs it with a helper.

## When each part happens

Each part starts when what it depends on stops moving ([workstream](../../agent/shared/workstreams/release-qualification.md#phases)):

- **Now (28–29 Nov):** this bar; the Runtime and VibeComfy reference ids; rows 3 and 4 scripted and dry-run on today's `release/16/main`; T2a dispatched once.
- **As each plan's PR into `release/16/main` opens:** that plan's row (2a to 2d, 5) is written against its completion list, and run when it lands. Each landing re-runs rows 3 and 4; one line to `release-16-lead` on the Lead board (pass, fail, or the new failure ids).
- **Freeze, Thursday 3 December, 09:00 Europe/Berlin:** the Lead freezes the heads; Phase 1 runs every row on them, timing-sensitive rows twice, and the Qualifier gives the Lead a one-page verdict by Thursday evening. Publication (Plan 31 R16-31-G) is Friday 4 December, on the owner's go.

## Rules the Qualifier works under

- It does not push to or merge into `release/16/main` or any plan branch, does not cancel any `release/*/main` run, does not publish and does not spend. Its own work commits on `task/16Q/<id>` and lands through the Lead.
- A failure in a plan's code goes to that plan's lane board, not to a fix of its own.
- It shares CI with both lanes: it checks the running runs before dispatching, at most one dispatch at a time.
- Every comparison uses whole runs and full job logs.

## Launch

**Host (owner, 29 November 2026; corrected the same day):** the Qualifier is a Claude cloud session that hosts Codex, by the [Codex-in-Claude workstream](../../agent/shared/workstreams/codex-in-claude-cloud.md), shape "Codex workers". The Claude session is only the host: it posts on the boards, keeps its hourly check-in, and starts and checks `codex exec` runs. Every piece of qualification work (reading and diffing CI logs, writing journey scripts, running checks) is a `codex exec` worker on its card's route, never a Claude sub-agent. One-time setup is that workstream's: install `codex`, then `codex login --device-auth`, posting the sign-in link and code in its own reply for the owner. Its hourly check-in is the session's own scheduled check-in, at :35 ([waking rule](../../agent/shared/run-contract.md#coordination-boards-and-check-ins)). Installed journeys run on hosted CI (`journey.yml`, the App's Direct Journey); anything that needs a GPU, money, the owner's computer or a real Windows or macOS machine waits for the owner's go.

The owner pastes this into a new Claude Code cloud session on banodoco/astrid-dev:

```text
You are the Release 16 Qualifier, a Claude cloud session that hosts Codex; sign comments r16-qualifier. Follow agent/shared/workstreams/release-qualification.md, hosting Codex by agent/shared/workstreams/codex-in-claude-cloud.md (Codex workers). Your bar, rules and host are releases/16/qualification.md on banodoco/astrid-dev main, which wins where they differ. Do every piece of qualification work as a codex exec worker; never start a Claude sub-agent. You report to release-16-lead on banodoco/astrid-dev#2030. First: do the workstream's one-time setup and show me the Codex sign-in link and code in your reply; then open (or continue) board: release 16 qualification, set your hourly check-in at :35, and post STATUS with your plan for "Now". Each check starts by pulling astrid-dev main.
```
