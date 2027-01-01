# Lane brief — Release 18 fixes

**Lane:** fixes
**Releases:** 18, continuing in 19
**State:** running — [scoped RESUME, Lead, 15 Dec 2026](../../18.md#rulings) under the owner's conditional restart. Former Claude holders are excluded; recover lost local work from the inventory. Holds named below and in the plans stay in force.
**Go:** owner, 13 Dec 2026: standing permission to the Release 18 Lead to do whatever the release needs ([Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)), recorded by `release-18-lead`. The go covers this brief as written: its routes, limits, Muse window, GLM spend terms and the Early start and Harm fixes rulings. Bring-ins of Release 17 fixes follow the Release 17 bring-ins ruling; anything beyond it comes to the Lead. The owner's launch message to the orchestrator session starts the run; nothing is dispatched before it.
**Orchestrator:** EC2 host `i-08f6c995931bfd254`, signing `fixes-orchestrator` under the [personal assignment](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7725014835) [verified by the Lead](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7725104579) on 15 Dec 2026; supervising from this host since 20 Dec 2026 (retired former [Terra on Codex Cloud](codex://threads/6b20d3fd-e3a8-83eb-abd2-cb32e809207d) thread `6b20d3fd-e3a8-83eb-abd2-cb32e809207d`). Preserve the previous host `session_011EzfW16ibb8RYtBH7rbQCN`, its records and any unresolved work. No new grants to the former holder.
**Reviewer:** a fresh independent read-only Claude Opus subagent or session per review, never an author of the work reviewed, requested and recorded by the orchestrator under the [review workstream](../../../agent/roles/manager/review.md).
**Board:** [`board: lane fixes` #4423](https://github.com/banodoco/astrid-dev/issues/4423), opened at launch (13 Dec 2026). Lane status stays on it; each plan's task claims, reservations, receipts and MERGED markers go on its own plan board (Roles).

This brief is the orchestrator's master document ([orchestrator](../../../agent/roles/orchestrator.md)): current state only, at most 2,500 words, Standing rulings at most 900; procedure stays in the skills. This is the one home for how the fixes lane runs. Its plans, order, rulings and limits live here; the [release page](../../18.md) and each plan's `tasks.md` link to it and never copy it.

## Lane North Star

- **North star:** Creators stop hitting the Release 18 friction: every triage row is fixed, verified and closed, or routed to a named owner with a reason.
- **Proof it moved:** Each row fixed with its own red-then-green check on `release/18/main`; Update working on Ubuntu 22.04 and Debian 12 (systemd below 254); update wording truthful about direction.
- **Not this lane:** Redoing a fix already sitting on an unmerged `release/17/*` branch instead of bringing it in with its own test, and closing a row without one.

## Outcome

Creators stop hitting the friction triaged for Release 18. Each sweep row is fixed with its own red-then-green check on `release/18/main`, verified and closed, or routed to an owner with a reason. Fixes that already exist on unmerged `release/17/*` branches are brought in with their own tests rather than redone. Separately, Update now works on Ubuntu 22.04 and Debian 12 (systemd below 254). Update wording is truthful about direction: Astrid says "update" only when the installed release is behind, never offers a downgrade when ahead, offers diagnosis when unknown, and a fully local install reports "up to date" only when both halves are current.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [135 Release 18 friction sweep](../../../plans/135-release-18-friction-sweep/plan.md) | 18 | R18-0 records, then the sweep's independent rows: fresh fixes with a red check on `release/18/main`. Bring-ins of unmerged `release/17/*` fixes start once Release 17's Lead declines them by name; rows on files Release 17 holds wait for its freeze. The sweep stops taking rows at the Release 18 freeze | astrid-agent: `release/18/plan-135` at `fca82d4e45a3008593f1bffd83bb5e709edae157`; astrid-runtime: `release/18/plan-135` at `ca0c6cd31b6122ff6decf83ebb208206571701cc`; astrid-app: `release/18/plan-135` at `42ebdb8b2c042fb8998add99c2f9b539051da9ea` — Agent, Runtime and App cut 13 Dec from `release/18/main`; VibeComfy and astrid-dev land by their own rules |
| [30 Update everywhere, cut down](../../../plans/30-update-everywhere/plan.md) | 19 | Remaining rows (`UR-16a`–`LA-7`) carried to Release 19 under Option A + B2 (owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-30` at astrid-agent `5f31b4c3a0`, astrid-runtime `6887d5ffa3`, astrid-app `3f74c73090`); Release 18 keeps the landed standalone slice. | astrid-agent: `release/19/plan-30`; astrid-runtime: `release/19/plan-30`; astrid-app: `release/19/plan-30` |
| [35 One home for user state](../../../plans/35-one-home-for-user-state/plan.md) | 19 | Remaining rows (`S35-2b3`, `S35-4a1`, `S35-4j`, `S35-4r`, `Export`, `CLI`) and Stage-2 landing carried to Release 19 under Option A + B2 (owner, 23 Dec 2026; `R330.2`; cut 23 Dec 2026 from `release/18/plan-35` at astrid-app `0ed8c5357b`, astrid-runtime `e2be3233b5`). | astrid-app: `release/19/plan-35`; astrid-runtime: `release/19/plan-35`; astrid-agent: `release/19/plan-35` |
| [09 Install and update confidence](../../../plans/09-install-and-update-confidence/plan.md) | 19 | Remaining rows (`09-B3`, `09-B4`, `R1.2`–`R1.4`) carried to Release 19 under Option A + B2 (owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-09` at astrid-agent `5e637a4790`, astrid-app `bfa47a915a`). Keep the 09-B3 first-file hold and 09-B4 parked. | astrid-agent: `release/19/plan-09`; astrid-app: `release/19/plan-09` |
| [38 One process identity](../../../plans/38-one-process-identity/plan.md) | 19 | Carried to Release 19 under Option A + B2 (owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-38` at astrid-agent `1dd5466f44`). Agent only; Runtime shipped in 17. Preserve the direct-launch hold, the LR2 upgrade note, the LR5 review limit and 38-11 at 3/4. | astrid-agent: `release/19/plan-38` |
| [63 Dependable saving](../../../plans/63-dependable-saving/plan.md) | 19 | Remaining CC rows (`CC-5a`–`CC-17`, `CC-13`) carried to Release 19 under Option A + B2 (owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-63` at astrid-agent `9bfbce1933`, astrid-runtime `def73d7c70`, astrid-app `8f5bd88506`). Preserve both CC-13 results and the four blockers. | astrid-agent: `release/19/plan-63`; astrid-runtime: `release/19/plan-63`; astrid-app: `release/19/plan-63` |
| [31 Releases from astrid-dev](../../../plans/31-releases-from-astrid-dev/plan.md) | 19 | Remaining release-control rows (`R18-31-RL1b`–`R18-31-O-2`) carried to Release 19 under Option A + B2 (owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-31` at astrid-app `f016b0d5ad`). | astrid-app: `release/19/plan-31` |
| [127 Task deployer](../../../plans/127-task-deployer/plan.md) | 18 | Carried from Release 17 (Lead, 15 Dec 2026). DP-7 and DP-8 stay Dev main tooling; both holders belonged to the retired Release 17 run, so the Lead names the session before either runs. | astrid-dev: `release/18/plan-127` (not yet cut) |
| [87 The renderer works end to end](../../../plans/87-render-works/plan.md) | 18 | Carried from Release 17 (Lead, 15 Dec 2026). Rows 87-I9, 87-03, 87-05 and 87-06. Retain the Agent 38 dependency and approved quiet Linux venue. | astrid-agent: `release/18/plan-87`; astrid-app: `release/18/plan-87`; astrid-dev: `release/18/plan-87` |
| [147 Release 19 friction sweep](../../../plans/147-release-19-friction-sweep/plan.md) | 19 | Placed in `fixes` under Owner Option A (`#5140/7936956965`, `$0` CPU-only, non-gating, stops cleanly at Release 19 freeze; `astrid-agent#866` merged `f0e3fa1d`) + Lead `R19-FIXES-PLAN-147-PLACEMENT` ([`#4423/8042910621`](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-8042910621)); cut 24 Dec 2026 at `61b4071438`. | astrid-agent: `release/19/plan-147`; astrid-dev: `release/19/plan-147` |
| [90 Workflow set-up: one exact plan and one approval](../../../plans/90-workflow-setup-exact-plan/plan.md) | 19 | Rows (`WS-3T`, `WS-12`, `WS-16`, `TR-1`, `UP-1`, `R-WS16`, `R-WS16.1`–`R-WS16.7`, `RS1.5-B`, `WS-3-REF`, `WS-3d-REST`, `WS-3v-PORT`, `WS-3v-WIN`) carried to Release 19 (owner-approved [`#6098/8127783753`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127783753), [Release 19 fixes row](../../19.md#lanes); held pending R19 intake and the blocking `R-WS16.1..7` HOLD on `d5ff2f05`; `WS-3T`/`WS-3v-WIN` tester-gated; Plan 56 stays `paused` and `LE-15` landed in `#590`). | no `release/19` branch cut yet — held; continue `release/18/plan-90` at `ef7393acd44973984ac5375b26a234049a96b2f7` |
| [121 Timeline commit contract](../../../plans/121-timeline-commit-contract/plan.md) | 19 | Rows (`R1.1`, `R1.5`) carried to Release 19 (owner-approved [`#6098/8127783753`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127783753), [Release 19 fixes row](../../19.md#lanes); held behind Plan 38 `38-R18` Agent re-vendor and the installed Q5 comparator venue; preserves `astrid-agent@5c51d3a76f` and `astrid-runtime@71385655b2`). | no `release/19` branch cut yet — held; continue `release/18/plan-121` at `5c51d3a76f2e9d50494d00c9f7821acc394789e6` |
| [161 Managed render recovery](../../../plans/161-managed-render-recovery/plan.md) | 19 | Placed in `fixes` by the owner's direction, recorded by [`R19-FIXES-PLAN-161-PLACEMENT`](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-8262575515): scope **A** only, the default dependable managed macOS render — the next job after a clean or cancelled render, and refusal after a lost host until retirement is proved. It is `queued` and `Unassigned`, with no go, no priority and no contribution request, and nothing dispatches until its own `**Run start:**` is authorized. | no `release/19` branch cut yet — held |

**Independent first starts.** Plan 135's intake and fresh N-route rows (CLI and SDK message polish, hint and parser fixes) and Plan 30's R18-0 and card C need nothing from another lane. Plan 30's UR-15 probe needs only a hosted runner. Declined bring-ins may start now; bring-ins on held files and UR-15 code wait for Release 17's freeze. The real-update proof waits for Release 17's publication.

**Critical handoffs.** For each bring-in, the artifact is the `release/17/*` branch at a recorded SHA with its red test. The first consumer is the Plan 135 row that cuts it onto `release/18/plan-135`. The focused replay is that test, red on `release/18/main` and green on the task head. A verify-and-close batch for the issues fixed on `release/17/main` runs when Release 17 lands on `main`. For Plan 30, card B's decision logic lands before Plan 31's RL-2a and RL-3 rebuild on it.

**Rehearsal and early work.** No [lane rehearsal](../../../agent/shared/workstreams/sense-check.md#rehearse-a-lane) verdict yet; the Lead links one here before asking for the go. The early start is recorded under Standing rulings ([early work](../../../agent/shared/workstreams/scope-release.md#decide-what-can-start-early)).

## Queue

[Plan 135 tasks](../../../plans/135-release-18-friction-sweep/tasks.md) · [Plan 147 tasks](../../../plans/147-release-19-friction-sweep/tasks.md) · [Plan 30 tasks](../../../plans/30-update-everywhere/tasks.md) · [Plan 35 tasks](../../../plans/35-one-home-for-user-state/tasks.md) · [Plan 09 tasks](../../../plans/09-install-and-update-confidence/tasks.md) · [Plan 38 tasks](../../../plans/38-one-process-identity/tasks.md) · [Plan 63 tasks](../../../plans/63-dependable-saving/tasks.md) · [Plan 31 tasks](../../../plans/31-releases-from-astrid-dev/tasks.md) · [Plan 127 tasks](../../../plans/127-task-deployer/tasks.md) · [Plan 87 tasks](../../../plans/87-render-works/tasks.md) · [Plan 90 tasks](../../../plans/90-workflow-setup-exact-plan/tasks.md) · [Plan 121 tasks](../../../plans/121-timeline-commit-contract/tasks.md) · [Plan 161 tasks](../../../plans/161-managed-render-recovery/tasks.md). Each carried plan's first line asks for the R18-0 rewrite to this brief.

## How it runs

**Restart.** Recover the 16 local heads and bundles before retiring the old machine. Keep each sweep item’s claim and red/green proof separate. Do not send SW-1 as a single worker task or push local task branches through the generic runner. Restrict Plan 30 to the current release cut. Follow [direct supervision and reporting](../evidence/role-handoffs.md#dispatch-and-reporting). No extra manager or dispatcher session.

**Option:** hosted, direct orchestration. The orchestrator manages both plans itself and runs one worker per card or sweep item on the routes below. Plan 135 follows the [sweep workstream](../../../agent/roles/manager/sweep.md) with its item board. There are no managers and no deployer.

- **Routes.** The orchestrator plans, splits, dispatches, verifies and decides; it does not write the code. Muse Ember 1.1 does the heavy lifting: work is split into `N` cards wherever possible, and a card goes to `X` or `S` only when it cannot be made `N`, with the reason on the card. `N`: Muse Ember Standard (`muse-ember-1.1`, Standard mode, Contributor mode off), through the approved host within the lane’s branch and proof rules ([run contract](../../../agent/shared/run-contract.md#muse-ember-route-for-n), [Ember workers](../../../agent/roles/dispatcher/ember.md)). Its free window ends 16 Dec 2026 07:59 UTC; no new start at or after 07:14 UTC, rechecked before each start. After it, no paid Ember; new `N` starts use DeepSeek V4.1 Flash via Modal through `scripts/glm_runner.py --route deepseek-flash` (owner, 16 Dec 2026; [release ruling](../../18.md#rulings)), with the permit's `deepseek_ceiling`, the ledger reserve and the uncertain-charge hold. `X` stays GLM. `X`: GLM-5.4 on Modal, driven by oh-my-pi (`omp`) through `scripts/glm_runner.py`, which reserves before each start and settles from usage; its key is the environment secret `MODAL_PROXY_TOKEN`, by name only, and its endpoint comes from the environment's `GLM_BASE_URL` and `GLM_MODEL`. Modal settings apply only to the GLM subprocess, never to Claude. `S`: a fresh native Claude Opus subagent on a verified Claude worker host, one per card, verified as Opus from the host's tool result, continued only by SendMessage to its exact ID. Reviews: a fresh independent read-only Opus subagent or session, never an author of the work reviewed. For GLM apply the [current release ruling](../../18.md#rulings). Reconcile all prior charges and wait for resumed STATUS and the Lead’s explicit confirmation of the applicable spending terms before any paid attempt. Hold unknown charges. Claude uses the owner's Claude capacity; Muse is free only inside its window.
- **N-ledger cap (`R19-FIXES-N-LEDGER-CEILING`, amends `R301.3`, 28 Dec 2026, [#4423/8141202779](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-8141202779)).** This lane's `N` ledger runs with `--ceiling 1000` under the owner's 13 Dec unlimited-GLM cap ([Rulings](../../18.md#rulings), `R70`). `scripts/glm_runner.py run` still needs the flag given explicitly, so pass `--ceiling 1000`; when `settled` comes within `50` of the operational CLI flag, raise it in a checked brief PR before stalling `N` cards.
- **Start.** After the [handoff and resume checks](../evidence/restart-review.md) and owner launch, follow [direct supervision](../../../agent/roles/orchestrator/supervise-check-in.md). Verify astrid-dev main carries this brief with State `running` and the go, that Plans 30, 35 and 135 are in [Release 18's Included plans](../../18.md#included-plans), and the current heads. Check which repositories have cut `release/18/main` and whether Release 17 has frozen or published. Reuse #4423 and its cursor. Report recovered heads, blocked branches, the next eligible rows and the verified check-in schedule in the first STATUS.
- **Dispatch.** The orchestrator alone dispatches, on each row's [route](../../../agent/shared/run-contract.md#routing-and-bindings). Run Ember (`N`), `X` and `S` writers with no per-lane cap (owner, 16 Dec 2026), one per file cluster. Task branches stay local in the orchestrator's base clones: a `task/**` push starts a hosted Focused proof run. Before a row touches a file another lane reserves, post the function list on that lane's board and on the [Lead board #6098](https://github.com/banodoco/astrid-dev/issues/6098). A row whose route is unavailable, or that needs a machine, money or a credential, waits and is reported.
- **Host board env (R207, 20 Dec 2026; canonical `[bot]` login, 29 Dec 2026).** Every host exports `OTTO_BOARD_SEND_STORE="$HOME/.local/state/astrid-dispatch/board-send.sqlite3"` and `OTTO_BOARD_POSTER="astrid-worker-c954b8f9[bot]"` before any board command (`mkdir -p "$HOME/.local/state/astrid-dispatch"` once if absent; one shared store, never reset or replace a live one). Without them Otto refuses at effect preparation (`cannot prepare effects: configure OTTO_BOARD_SEND_STORE …`), which is what failed the 13:43Z pass on `i-08f6c995931bfd254`.
- **Proof.** Workers run each row's fixed check red on the base, then green on the exact task head, on CPU. Hosted runs have no fixed cap; before each dispatch the orchestrator checks that no `banodoco` Actions job is queued, and pauses while a Release 17 job has waited over 5 minutes (Lead [RULING 7664836679](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7664836679), 13 Dec 2026). Hosted Focused proof covers each batch's selectors; full CI runs only for a plan landing. The orchestrator verifies each merged result and runs the sweep's wider comparison about every four merges and before each plan PR. Hosted proof runs on GitHub Actions hosted runners. UR-15 adds the one Ubuntu 22.04 hosted row agreed on 2 Dec and a focused Debian 12 VM check on a hosted Linux runner. Plan 30's real-update proof runs after Release 17 publishes.
- **Reviews.** Plan 135 follows the review rows in its own `tasks.md`. Plan 30 has at most 2 rounds (UR-R), the budget agreed on 8 Nov 2026. The orchestrator requests each review on an exact range, records the rounds used and turns findings into R rows or recorded declines.
- **Check-ins.** Follow [check-in](../../../agent/shared/workstreams/check-in.md) using the table below.
- **Merges.** The orchestrator owns [task acceptance](../../../agent/shared/pipeline.md#branches-and-pull-requests) and merges tasks into `release/18/plan-135` and `release/18/plan-30`. It opens each plan PR into `release/18/main` and handles exceptions. The Lead lands each plan with a by-id CI comparison.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | Release 17 freeze or publication, open bring-ins, `copy.ts` writer order | lane done |

Defaults and steps: [check-in](../../../agent/shared/workstreams/check-in.md).

## Roles

- **Orchestrator:** accountable for Plans 135, 30, 35, 09, 38, 63, 31, 87, 90, 121, 147 and 161 ([who answers for a run](../../../agent/shared/run-contract.md#who-answers-for-a-run)). Without asking, it may merge cards into each plan branch, verify-and-close an issue whose fixed check passes on the release branch, and split a row that spans repositories. It may route an owned or cause-class issue to its existing owner with a reason.
- **Execution mode:** direct — the orchestrator holds the manager duties for Plans 135, 30, 35, 09, 38, 63, 31, 87, 90, 121, 147 and 161 itself; there is no separate manager.
- **Plan board, Plan 30:** https://github.com/banodoco/astrid-dev/issues/4930
- **Plan board, Plan 135:** https://github.com/banodoco/astrid-dev/issues/4931
- **Plan board, Plan 35:** https://github.com/banodoco/astrid-dev/issues/4942
- **Plan board, Plan 09:** https://github.com/banodoco/astrid-dev/issues/5176
- **Plan board, Plan 38:** https://github.com/banodoco/astrid-dev/issues/5177
- **Plan board, Plan 63:** https://github.com/banodoco/astrid-dev/issues/5178
- **Plan board, Plan 31:** https://github.com/banodoco/astrid-dev/issues/5179
- **Plan board, Plan 127:** https://github.com/banodoco/astrid-dev/issues/5180
- **Plan board, Plan 87:** https://github.com/banodoco/astrid-dev/issues/5181
- **Plan board, Plan 147:** https://github.com/banodoco/astrid-dev/issues/5960
- **Plan boards:** task claims, reservations, receipts and MERGED markers go on each plan's board above; lane status stays on #4423. Track individual sweep items in [items.md](../../../plans/135-release-18-friction-sweep/items.md).
- **Dispatcher:** `fixes-orchestrator`. Plans: 30, 35, 09, 38, 63, 31, 87, 147 and 161. No cap on open writers and no cap on new starts per tick (owner, 16 Dec 2026). **Two-repository cards this lane admits by name** (the dispatcher's two-repository guard in `scripts/otto_dev.py`; owner, 16 Dec 2026): `LA-7` (30, astrid-app + astrid-runtime). `UR-16a` was split into single-repo rows `UR-16a` (Runtime) and `UR-16a-agent` (Agent) under `R19-FIXES-UR16A-SPLIT-AND-PROOF-VENUE`, so it no longer needs the two-repository guard bypass.
- **Programmatic dispatch:** on
- **Managed profile:** modal-v1
- **Authority generation:** 1
- **Authority release:** 19
- **Authority board:** https://github.com/banodoco/astrid-dev/issues/4423
- **Authority dispatcher:** `fixes-orchestrator`
- **Authority principal:** `ec2:i-08f6c995931bfd254`
- **Authority session:** `fixes-orchestrator`
- **Authority activation:** https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7725014835, https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7725104579, https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7773016293
- **Authority approval:** https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-8262610882
- **Authority repos:** banodoco/astrid-dev, banodoco/astrid-agent, banodoco/astrid-app, banodoco/astrid-runtime
- **Authority routes:** N=ember+deepseek-flash; X=glm; S=pending; review=pending
- **Authority spend:** ledger=fixes; deepseek_ceiling=100000; glm_ceiling=pending; paid_gpu=none; publication=none
- **Authority actions:** claim, reserve, spawn, relay, push, pr, proof, reap
- **Authority exceptions:** 30/LA-7
- **Ember:** on
- **Workers:** one per card on its route (Routes): Ember for `N`, GLM-5.4 for `X`, an Opus subagent for `S`.
- **Reviewer:** one fresh independent read-only Opus reviewer per [review](../../../agent/roles/manager/review.md), never an author of the work reviewed.
- **Advisor:** the chain in the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run); the Lead for cross-lane and release decisions.
- **Owner:** see Owner only.

## Standing rulings

Inherits every rung above ([brief ladder](../../../agent/shared/workstreams/release.md#keep-the-releases-records)); current R19 state only (completed R18/R17 history — Plan 135, Plan 147 `SW-1`, `R19-FIXES-PLAN38-BIRTHID-SLICE`, `R19-APP568-HOLDER-TRANSFER-TO-TI`, 12–16 Dec R18/R17 bring-in notes — remains in `releases/18/decisions.md` and `#4423`).

- **Proof venue & `.mjs` / workflow-free App proofs (owner 12 Dec; `R293.1`, `R19-FIXES-8703-NO-WORKFLOW-VENUE`):** GitHub Actions hosted runners only unless owner rules otherwise. An App `.mjs` `node --test` card must also name a scoped Vitest `.test.ts(x)` selector so `extract_proof_selectors` admits it (`#4423/7946306586`). Proof-only App cards without `workflows: write` (`87-03` etc.) run via `scripts/<area>/<card>.test.mjs` + `Proof:` trailer on `task/<P>/<card>` cut from `release/19/main`, never a new `.github/workflows/*.yml` (`#4423/8207468839`).
- **Dispatcher plan list (`R19-PG-TRIM-DONE-PLANS`, `R19-FIXES-HELD-CARRIES-OUT-OF-DISPATCHER-PLANS`, `R19-FIXES-PLAN-161-PLACEMENT`):** `**Dispatcher:**` `Plans:` scans `30, 35, 09, 38, 63, 31, 87, 147 and 161` (done `147` and unauthorized `queued` `161` yield zero dispatchable cards; paused `127` dropped). Held un-cut carries `90` and `121` stay in `Plans and order`/`Queue`/`Roles` and join `Dispatcher: Plans:` only once their canonical board and `release/19/plan-*` branch exist ([#4423/8212827973](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-8212827973), [#4423/8262575515](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-8262575515)).
- **Plan 35 & Plan 30 R19 custody & splits (`R19-FIXES-PLAN35-CUSTODY-AND-RECORDS`, `R19-FIXES-PLAN30-CPU-GO`, `R19-FIXES-UR16A-SPLIT-AND-PROOF-VENUE`):** `fixes` holds sole R19 custody of Plan 35 (`#5140/8085672053`; `astrid-app#568` write custody is TI's under `R19-APP568-HOLDER-TRANSFER-TO-TI`, `fixes` retains Plan 35 closeout). Plan 30 `UR-16a..LA-7` have `$0` CPU GO on R19 (`#4423/8094806242`). `30/UR-16a` splits into Runtime `UR-16a` and Agent `UR-16a-agent` (`Depends on: UR-16a`): prove `UR-16a-agent` on hosted CI only after Runtime Plan 30 lands and `runtime.lock.json` advances (or locally against sibling `astrid-runtime@46fca832`; never vendor `helper_protocol.py` into Agent; `#4423/8167913968`).
- **Plan 38 acyclic landing DAG (`R19-FIXES-PLAN38-ORDER`):** `astrid-agent#1112` stays held until Wave D (`Wave A: 38-LAND-F1..F3 + 38-R18-CUSTODY` → `Wave B: 38-LR5 (S)` → `Wave C: 38-R18 (S)` → `Wave D: 38-LAND (X)`). Never name a `*-LAND` card ID inside a predecessor's `Depends on:` cell (`#4423/8207468839`).
- **Plan 63 single-repo split & replay-projection rule (`R19-FIXES-63-CC24-PER-REPO-SPLIT`, `R19-FIXES-63-CC22-UNIFY-REPLAY-PROJECTION`):** Multi-repo `63/CC-24` splits into single-repo Route-`N` `63/CC-24-agent` + `63/CC-24-app` without changing `authority_digest` (`#4423/8263525866`). `63/CC-22` unifies write-side `_replays_from_accepted_records()` with the read-side replay projection helper (`_history_metadata` + `commands` + base ids, no `steps`), preserving 0 new failures vs `9c71f344ea` (`#4423/8279683301`).
- **`$0` direct supervised transport & `<=18m` timeout guard (`R19-FIXES-X-DIRECT-TRANSPORT`, `R19-FIXES-BOUNDED-DIRECT-TIMEOUT-GUARD`, `PASSIVE-FLAG`):** Ready `X` rows (`63/CC-19`, `63/CC-22`) and bounded single-cluster chunks of `38-LAND-remediation-5/6/7` (never re-dispatched oversized onto 45m Modal `deepseek-flash`) run one card/chunk per tick via OMP's host-configured `$0` `task` subagent (omit agent kind — never hardcode `sonnet`), `<=18 min` wall-clock cap inside the 30m controller window so `#4423` STATUS always posts before `rc=3`, strict single writer per file, isolated worktree, hosted `focused-proof.yml`, canonical `#5177`/`#5178` receipts, zero permit/envelope mutation (`Authority generation:`/`routes:` untouched for owner's gen-2 `4650f60b…` approval; `#4423/8273772705`, `#4423/8275265744`). Independent Opus `S` review of `38-R18` waits until the 20-id remediation clears on `release/19/plan-38`.

## Context

- **Decisions and their reasons:** the [issue triage](../evidence/scoping/2026-12-12-issue-triage.md) sets the sweep's rows and cause groups. About 30 rows start, half of them bring-ins, plus one verify-and-close batch. Agent has about 22, Runtime 5, App 2, VibeComfy 1 and Dev 2. The [infrastructure and install scoping](../evidence/scoping/2026-12-12-plans-infra-green-install.md#plan-30-update-everywhere) gives Plan 30's cut-down, about 4–5 days. The [Plan 30 scope review](../../../plans/30-update-everywhere/evidence/2026-12-02-scope-review.md) defines cards A to C. Owner decisions are in [Plan 30 inputs](../../../plans/30-update-everywhere/inputs.md#owner-decisions) and Plan 135's inputs.
- **Skills:** [sweep workstream](../../../agent/roles/manager/sweep.md), [triage](../../../agent/shared/workstreams/triage.md), [iterate](../../../agent/shared/workstreams/iterate.md), the [run contract's routing](../../../agent/shared/run-contract.md#routing-and-bindings), [Deploy Muse Ember workers](../../../agent/roles/dispatcher/ember.md) and the [review workstream](../../../agent/roles/manager/review.md).

## Cut line and coordination

- **Never slips:** no lost work. Harm-class rows (data, install or update damage, a film that cannot render) come before polish. No assertion is weakened to turn a row green. Update never offers a downgrade, and never says "update" when the install is ahead.
- **Slips first:** sweep polish rows, then bring-ins whose branch cannot be located, then Plan 30's card C. UR-15 and card B are Plan 30's must rows.
- **Portable generation:** Plan 32's machine-host files are portable-generation's: `astrid/core/execution/{generic_host,machine_host,machine_attempts,machine_run,target_provider}.py`, `astrid/sdk/{generation,invocation}.py` and `machine_protocol.py`. A sweep row that needs them goes to that lane through the Lead.
- **Release 17:** Plan 09 (core) holds the installer files until Release 17's freeze. Rendering rows that touch `ffmpeg/elements.py` (#3760) reserve with the dependable lane's 128 CR-10 and 125 EA-2e. Do not land `release/17/plan-125` or `plan-128` work here. H3 rows (#3570, #3571, #3473, #4068) stay with the H3 lane.
- **Plan 31:** card B and card C's decision logic lands before Plan 31's RL-2a and RL-3, which edit the same App update files.
- **CI:** Release 17's runs first, then the other Release 18 lanes. The Lead staggers release-branch runs.

## Owner only

- Plan scope, including rows beyond the sweep's intake rule and any change to Plan 30's cut-down. Owner decisions are also needed on the #3574 recast umbrella's placement and on #3756 item 6.
- Money, including any paid runner, generation or rental.
- Machines beyond GitHub Actions hosted runners.
- Credentials.
- Publication, and the go on this brief.

## Launch

The owner personally appointed this thread for recovery and directed eligible work once custody, exclusions and scoped RESUME are verified. No repeat request for appointment. Reconcile the 16 heads, three bundles and unpushed work. Verify B/C proof against the retained App base. Run directly without a dispatcher.

Each hour verify what advanced, resolve routine blockers and check the effect. Escalate shared or authority gaps immediately to [the Lead](https://github.com/banodoco/astrid-dev/issues/6098) with evidence and the next UTC check. Continue unaffected work. Retain all other worker, review and spending limits.

**First turn after launch.** Set or reuse your check-in and post STATUS immediately. Supervise the existing sweep directly and take its first eligible action. Keep the generic worker timer off. Report a specific hold and next action for any blocked work. Continue eligible work now.

Use this role and brief pointer inside the complete owner launch.

```text
Follow astrid-dev-orchestrator at “Taking this role” with releases/18/briefs/fixes.md on banodoco/astrid-dev main. Once authorized, set or reuse the parent check-in from the Check-ins table and post STATUS now. Supervise the existing list directly.
```

## Status

Read `python3 scripts/astrid_dev.py release status 18` and this lane's board. Do not keep a second copy here.
