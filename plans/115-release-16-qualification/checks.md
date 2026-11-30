# Checks — Release 16 qualification

**Standing task:** QP-1

This board is the qualification plan's one record of each check. The [release qualification workstream](../../agent/shared/workstreams/release-qualification.md) defines the bar, the coverage map, the phases and the harness. Authority lives in [plan.md](plan.md) and [inputs.md](inputs.md); the owner's decisions (the restart, the GPU run) are in its Run start and Owner decisions. It binds the Qualifier (`r16-qualifier`, board [#2235](https://github.com/banodoco/astrid-dev/issues/2235)) and the Lead's by-id gate ([#2030](https://github.com/banodoco/astrid-dev/issues/2030)).

States are read from the Qualifier's posts on #2235 up to 15:36Z on 30 November 2026. `Not run yet` means nothing is reported.

## The bar

The Qualifier finds, measures, records and reports. **It never decides that a failure is acceptable:** that is the Lead's recommendation and the owner's call. The owner reserves publishing, paid runs, GPU use, her machine, install and media, and changes to this bar.

**Scope:** CPU and Linux. Desktop, Windows and macOS are marked unqualified in the release notes and their real-machine cells are Release 17. Promises: Plans 93, 94, 38, 79 and 31 (dependable lane); Plans 66 and 67 with default NKD (H3 lane).

**Tier 1 — blocks shipping**

1. **No new failures against Release 15,** by test id, whole run to whole run (never one shard against one shard), from full job logs, in every repository. A missing id is red until explained. A Darwin-only id does not block.
2. **Each promise works on a real installed build of the frozen candidate, on Linux:**
   - **Existing ComfyUI** (Plans 93, 94): an existing Git ComfyUI install is found, checked before it is called ready, and set up; a failed setup recovers.
   - **One process identity** (Plan 38): the Agent and the Runtime agree on the Runtime they run, and Stop and Quit leave no orphan process.
   - **Large local media** (Plan 79): a file above the old client cap streams in, the original is untouched, an interrupted import recovers.
   - **H3** (Plans 66, 67): current creative behaviour is preserved, the extension contract is in place, and default NKD is installed with H3.
   - **Generate:** one real `astrid generate` on a GPU, only with the owner's go and budget.
3. **Update and rollback:** a real Release 15 install updates to the candidate **through Update now** (required floor 15), then rolls back. The product's own rollback, not a reinstall, restores Release 15's exact App, Agent and Runtime; its Runtime starts and opens a project saved under Release 16, timeline identical wherever Release 15 can represent it; one edit saves; updating again works.
4. **Agent writes open in the App:** every Agent timeline write passes the App's real parser and loader.
5. **Versions:** the candidate manifest says release 16, version 0.1.0, required floor 15; after the update the App shows 0.1.0 and an earlier install shows its 0.0.N ([Plan 31](../31-releases-from-astrid-dev/inputs.md#owner-decisions), D1 to D3).
6. **Nothing harmful:** no lost work, broken install or update, or wrong output on a real path.
7. **The owner's go names exact SHAs** for every repository; she checks the result on her own install afterwards.

**Tier 2 — should pass, or ship as a known issue with the owner's OK:** App Direct Journey and Agent `journey.yml` green on the candidate; `windows-journey.yml` read; no regression in Release 15's headlines (one heavy save of the 616-clip project and one standard 616-clip render, on a quiet Linux machine with 35 GiB free); H3 Experiments (CS-12), Dials (CS-14) only if it lands; speed reported against target (generate about 3 s; heavy save), not blocking.

**Tier 3 — Release 17, not a bar here:** Desktop, Windows and macOS real-machine cells; Pinokio and fully-local update proof; fully green suites ([Plan 39](../39-green-mains/plan.md), [Plan 91](../91-agent-main-green/plan.md)); Plan 63's save guarantees.

## Previous-release reference

What "new failure" is measured against: Release 15's published heads, the served manifest of 28 November 2026 (release 15, required 15); [qualification-cc1d48f0](../../releases/15/evidence/qualification-cc1d48f0/README.md) is its comparison. The reference sets are on [inputs.md](inputs.md#source-identities); how each is used:

| Repository | Release 15 head | Reference set and its use |
| --- | --- | --- |
| astrid-agent | `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5` | CI 45658943056 (Agent), Lanes 45658943220; ids in [by-id](../../releases/15/evidence/qualification-cc1d48f0/by-id/) (row 1a) |
| astrid-app | `cc1d48f016fde55ad6b0609c619d8a4bcec56823` | Tests 45668919908, Lanes 45668919952, E2E 45668919978; ids in [by-id](../../releases/15/evidence/qualification-cc1d48f0/by-id/) (row 1b, per-test comparison not built yet) |
| astrid-runtime | `686ca695469bda48cd40a70824c4ccef2a137284` | CI 45534428426 (Runtime, push to `release/15/main`); reference ids extracted and landed on main (R16-Q-01, [#2254](https://github.com/banodoco/astrid-dev/pull/2254), `46dcaf6a`) (row 1c) |
| VibeComfy | `55c3948212d23cf037fae8a4c6faad77d33e7279` | ci 45696815800; hosted `ci` may not run unit tests ([#1768](https://github.com/banodoco/astrid-dev/issues/1768)), so row 1d runs a local fast suite by id |

## Checklist

A row closes only on evidence in `releases/16/evidence/qualification-<sha8>/` (frozen Agent head); each runs on an installed candidate. `re-run` is the plan's own tool on the candidate; `new` is built here, by the task named in Gap. Rows 6 and 7 are judgement and the owner's go; Tier 2 runs the workflows and Release 15's `saves/` and `renders/` method. Interim-tuple and `release/16/main` results are diagnostic: they count for nothing at Phase 1.

| ID | Item | Tier | Covered by | Kind | Gap | State |
| --- | --- | --- | --- | --- | --- | --- |
| 1a | No new failures vs Release 15: astrid-agent | 1 | `env/baseline-diff.py` | re-run | none | Reference ready (29 Nov); by-id comparisons at plan PRs are the Lead's since 30 Nov; whole-run comparison on the candidate not run yet |
| 1b | No new failures vs Release 15: astrid-app | 1 | the App per-file extractor | re-run | the App per-test comparison is not built, QP-3 | Not run yet; findings due Tue 1 Dec 12:00Z, then the extractor (done Tue 18:00Z) or a named limit proposed by Tue 18:00Z |
| 1c | No new failures vs Release 15: astrid-runtime | 1 | `env/baseline-diff.py` | re-run | none | Reference ids landed (#2254); Runtime LM-1 (#141) compared by id at its PR, 0 new vs `643169e5` (29 Nov); candidate not run yet |
| 1d | No new failures vs Release 15: VibeComfy | 1 | `env/vc-pytest.sh` local fast suite by id on `55c39482` and the candidate, compared with `env/baseline-diff.py` | re-run | none | `55c39482`: one complete run, 758 passed, 9 failed, 9 skipped (9 ids, evidence PR); a second run for flakiness was going; candidate not run yet |
| 2a | Existing ComfyUI found, set up, recovered | 1 | Plan 93 CD-J and final review; Plan 94 94-B, 94-F, 94-H | re-run | installed Linux Git journey and Plan 94's proofs | Defined (R16-Q-06); dry run at Agent `d3b94f28`: 12 of 13 selections pass, one inherited failure (`tests/test_onboarding_one_home.py::test_shipped_skills_run_astrid_through_the_launcher_not_python_m`, also in Release 15's ids); installed legs not run yet |
| 2b | One process identity, no orphans | 1 | Plan 38 Linux provider tests, 38-RS (installed Stop and Quit) | re-run | none | Not run yet |
| 2c | Large media streams, original untouched, recovery | 1 | Plan 79 LM-1 to LM-6, LM-R | re-run | none | Not run yet |
| 2d | H3 behaviour preserved, contract, default NKD | 1 | Plan 66 CC-13a to CC-15 and the `engine_deps` lane; Plan 67 R (default NKD on a fresh install) | re-run | none | Not run yet |
| 2e | One real generate on a GPU | 1 | one RunPod run at the freeze (owner, 30 Nov) | new | the preparation, QP-4: script, pod size, the exact `astrid generate` command | Not run yet; no pod before the freeze; no RunPod credential in the Qualifier's session, the owner saves one at the freeze |
| 3 | Update now from Release 15, then rollback | 1 | `scripts/journey_update_rollback.py`; Plan 29's 29-J1 design (`direct-linux-r15-update-now`); one journey from Release 15 through Update now, rollback and re-update | new | none: the harness landed in astrid-agent `release/16/main` at `4d9d06e9` ([astrid-agent#708](https://github.com/banodoco/astrid-agent/pull/708), #2321) | Harness proved on the interim tuple (last hosted run [46336328374](https://github.com/banodoco/astrid-agent/actions/runs/46336328374): 13 stages pass, receipt validation `errors: []`); frozen candidate not run yet, run twice at Phase 1 |
| 4 | Agent writes open in the App | 1 | an offline harness through the App's real parser and loader (Release 15's R15-Q-01 and Q-03 never landed) | new | row 4's harness, QP-2 | In progress on `release/16/q-agent-writes-open` (`1e6e86c3`); hosted proof 109 passed, 2 failed (`track.create`, `track.set`, [#2284](https://github.com/banodoco/astrid-dev/issues/2284), also in Release 15, red on purpose); two Codex HOLDs, a mutation matrix being built (R16-Q-18); "30 of 36 operations covered" is an upper bound; 4 operations no-bundle; PR not open |
| 5 | Versions and floor | 1 | Plan 31 R16-31-1, -3 to -6 | re-run | none | Not run yet |
| 6 | Nothing harmful | 1 | judgement over rows 1 to 5, and the Qualifier's findings | N/A | judgement, not a test | Not run yet |
| 7 | The owner's go names exact SHAs | 1 | the owner | N/A | the owner's go, not a test | Not run yet |
| T2a | App Direct Journey and Agent `journey.yml` green on the candidate; `windows-journey.yml` read | 2 | the existing workflows | re-run | none | App Direct Journey [46301850772](https://github.com/banodoco/astrid-app/actions/runs/46301850772) passed on `release/16/main` (App `50c65a17`, Agent `4e805b23`, Runtime `643169e5`), not the candidate; Agent `journey.yml` and `windows-journey.yml` not run yet |
| T2b | No regression in Release 15's headlines: one heavy save of the 616-clip project, one standard 616-clip render | 2 | Release 15's `saves/` and `renders/` method | re-run | none | Not run yet |
| T2c | H3 Experiments (CS-12); Dials (CS-14) only if it lands | 2 | Plan 66 | re-run | none | Not run yet |
| T2d | Speed reported against target (generate about 3 s; heavy save), not blocking | 2 | the measurement drivers | re-run | none | Not run yet |
| T3 | Desktop, Windows and macOS real-machine cells; Pinokio and fully-local update proof; fully green suites; Plan 63's save guarantees | 3 | Release 17 | N/A | Release 17 | Not a bar here |

### Rulings

- **Evidence (Lead, 29 Nov 2026):** reference sets go to `releases/16/evidence/reference-r15/`, results to `releases/16/evidence/qualification-<sha8>/`, each as an astrid-dev PR from `task/16Q/<id>` that the Lead merges. Product-repository harness code lands on `release/16/q-<topic>` into its `release/16/main` through the Lead.
- **Row 1d (Lead, 29 Nov 2026):** run the local fast suite by id (`env/vc-pytest.sh`, `FAST_PYTEST` paths and `FAST_POLICY_TESTS` selectors, `-rA`) on `55c39482` and the candidate; compare with `env/baseline-diff.py`. An empty hosted id list is not a pass.
- **Row 3 (Lead, 29 Nov 2026):** rollback is the update transaction rolling back on a failed candidate health check, as the existing driver forces. "Timeline identical" compares the App's own projection of the saved bundle (row 4's parser and loader) before update, after rollback and after re-update, on a small fixture (image, video and audio clips, one edit); fields Release 15 does not know are listed, not compared. A worker-scoped fault is accepted if it makes the candidate's own health check fail on the real update path and the product's own rollback then runs, proved by the update worker's receipts, not a simulation (Lead, 29 Nov 2026). The `last-run.json` corroboration is replaced by the worker and transaction records, the verification traceback, the refusal witness and the printed outcome; accepted as a claim left (Lead, 30 Nov 2026).
- **Row 4 (Lead, 29 Nov 2026):** add a Runtime-backed leg for the Runtime-only routes, run on the installed frozen candidate on the same stack as row 3's journey; if it cannot run by the verdict on Thursday evening, the verdict names those routes as an open claim and row 4 does not close the literal "every Agent timeline write". The two failing `track.create` and `track.set` cases stay red, never xfailed; Node 20.19.4 is pinned in the harness; the red branch was not to land while red (29 Nov); on the restart (30 Nov) its PR into `release/16/main` opens red on #2284 and the Lead gates it by id.
- **Integrated manifest (Lead, 29 Nov 2026):** exists only at the freeze. Before it, an interim one rendered in a scratch App checkout (R16-31-1) is diagnostic, pushes nothing and counts for nothing at Phase 1. The interim-tuple pin branches are `q-interim/<sha8>`, not under `release/16/`, with no PR, deleted after the rehearsal.
- **Who proves what (owner and Lead, 29 Nov 2026, [pipeline](../../agent/shared/pipeline.md#who-proves-what)):** plans prove narrowly and hand up `claims left:`; the Qualifier, the one broad-proof place, turns them into rows or named limits. At each plan PR into `release/16/main`, the by-id comparison of the PR's full CI against the reference, with a check of the plan's Progress claims against the run ids they cite, is posted on the Lead board and the Lead merges on it. Since 30 Nov the Lead runs it with a helper. The bar for every comparison is no worse than the base, by id: new red blocks, inherited red never does.
- **Focused-proof workflow R16-Q-F (owner and Lead, 29 Nov 2026):** see [inputs.md](inputs.md#owner-decisions), D6.
- **Qualifier scope and row 2e (owner, 30 Nov 2026):** see [inputs.md](inputs.md#owner-decisions), D1 and D2. Phase 1 is Thu 3 Dec from the freeze, timing-sensitive rows twice ([timeline](../../releases/16.md#timeline)).
- **Qualifier rules:** it does not push to or merge into `release/16/main` or any plan branch, cancel any `release/*/main` run, publish or spend; its work commits on `task/16Q/<id>`. A plan-code failure goes to that lane's board (#2086 dependable, #2090 H3). It checks running CI first, one dispatch at a time, and compares whole runs from full job logs. Codex workers do its work ([workstream](../../agent/shared/workstreams/codex-in-claude-cloud.md)), never a Claude sub-agent. Reviews of its S-route harness code go to Codex Astra `xhigh`, then Opus, then BLOCKED to the Lead.

## Claims and support matrix

Pending owner agreement, not proof. The [immutable SYN matrix](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md#7-exact-support-negative-and-preservation-matrix) supplies each exact row and witness. Each receipt records tuple, route, platform, version or driver, result and limits; PASS, FAIL, UNKNOWN or NOT RUN and justified NOT APPLICABLE stay distinct. P31's RL-R and the owner go join the retained-route evidence. Rows owned by P09, P10, P30, P90, P04 and P63 are Release 17 obligations (owner, 28 Nov 2026); the text is as written.

| Matrix row families | Owner and proof join |
| --- | --- |
| INST, UPDATE, ORIGIN, SCHEMA-CHANGE, PAIR-MIX, NEG-TRANSACTION, NEG-ROLLBACK, NEG-STATE | P09 IU-1/13/15/END and P29/P30 route cells; P35 migration, P38 custody, P63/P79 pending-work guards; lived-in origin and migration and rollback receipts before go. Linux arm64: a support or refusal decision. |
| PIN-W/M/L hosted and local, LINUX-OLD, NEG-CUSTODY | P10 PIN-2/3/4, P30 UR-15/18, P38 E1/F1; genuine engine and native settlement receipts before go. |
| ENV93-DESKTOP/EXIST/MPS/PIN, ENV90-REUSE/SAM | P93 CD-2/3/5, P90 WS-2/9/3/16/TR-1/R; P56 WS-L stays separately owner-authorized after P90 R. Target, consent, delivery and first and warm result receipts. |
| NEG-TARGET/PLAN/TRUST/ENV/ENTRY | P93 CD-1/2/3, P90 WS-2/3/4/9/16/TR-1/UP-1, P35 S35-4, P94 ER-2/3/4: target and source, decline, grant and revoke, environment failure and staged-publication receipts before go. |
| ENV94-MANAGED, GPU-WIN/LINUX-RTX20/30/40/50 | P94 ER-0/2/3/4/5/ER-L and P34: eight physical family compute cells with small real workloads; the full-journey subset is separate. Two accepted cold and recovery rounds before go. |
| Editing, media, render and measurement rows; NEG-VALIDATION/STATE | P63 CC-3/4/4b/5/6/7/10/13 to 17/R0, P04 CE-FINAL, P79 LM-1 to 6/R, P87 RN-10/11/14/15/R; the Lead coordinates comparable evidence with existing drivers; candidate, fixture, custody and comparison receipts before go. |
| NEG-PAID, NEG-WIN-GUARD | P94 ER-P1 with a Lead-designated paid-lifecycle custodian, Runtime and P38; P38 E1/F1 and the security owner for #682. Prove or restrict the capability; paid permission is separate; ER-L does not depend on paid proof. |
| PUB-DRAFT/AUTH/CUTOVER | P31 RL-1c, RL-2b/c/d, RL-3, RL-R, RL-G with P29 consumers and owner-controlled protections; generated, served and deployment receipts; one protected final transition. |

Every material negative and route cell maps to these tasks; proof is shared only with explicit route or mechanism equivalence and owner acceptance. Pending limits and gaps are never reported as passes.

**Claims left by the Qualifier's own work** (named limits so far, none accepted yet):
- the harness's proofs are on an interim tuple, not the frozen candidate;
- row 3 exercised only served release 15 (the floor); an older served release is untested and probably lacks the Update now worker the fault attaches to;
- row 3's legacy `post_update_identity` report field reads `not-run` (cosmetic; receipt validation covers identity), and the 90 s health window the candidate save must fit held in all three runs;
- row 3's fixture is SDK media plus a recipe bundle; Pinokio is a placeholder;
- row 4's hosted proof is on current `release/16/main` and App `50c65a17`, offline only (no Runtime publication, no installed App); coverage counts are provisional until review round 3; its two golden fixtures were edited (`recipe_parent_media.json`, `native_word_anchor.json`; the reviewer found the edits legitimate; the Lead's confirmation is wanted) as two isolated commits `d1b5a473` and `f2d7797c`;
- `unit` and `unit shard 1 / 8` in the Agent's CI fail on the base too.

## Verdict

No verdict yet. At the freeze the Qualifier runs Phase 1 and writes the one-page verdict against Release 15 here: each Tier 1 row's result, the named limits, and the Lead's recommendation. Acceptance is the owner's call.
