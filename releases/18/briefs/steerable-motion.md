# Lane brief — Steerable Motion

**Lane:** steerable-motion
**Releases:** 18, continuing in 19
**State:** running — full resume for Plans 141, 142, 143 and 140 (Lead, 16 Dec 2026, under the owner's top-priority and full-capacity directions; [ruling](../../18.md#rulings)). Every card is admitted by its normal dependencies and shared-writer reservations; no other scoping applies.
**Go:** owner exception and personal launch, 15 Dec 2026: “I GIVE YOU PERMISSION” and “OVERRIDE IT, GET IT MOVING” ([record](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7743333776)). That scoped restart allowed one supervised 141/R18-0 inventory; the [full resume](../../18.md#rulings) (Lead, 16 Dec 2026) supersedes it for Plans 141, 142, 143 and 140. Paid DeepSeek Flash and GLM use is approved for this lane (owner, 16 Dec 2026, [decision](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7773016293), [direction on every board](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7773161323)). Under [start by default](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7773101627) every READY card whose dependencies are met is granted at the next pass with no writer or start cap, NO-RESULT holds acceptance only, and shared-writer coordination is a reservation, not a start gate. No paid GPU, publication or rerun of a spent delivery follows; the review bindings, the ledger reserve and the uncertain-charge hold are unchanged.
**Orchestrator:** EC2 host `i-0329d7a543e566939`, signing `steerable-motion-orchestrator` under the [personal assignment](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7725039336) [verified by the Lead](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7725108259) on 15 Dec 2026; supervising from this host since 20 Dec 2026 (the former [Terra on Codex Cloud](codex://threads/6b20d425-6f58-83eb-9c72-97f5a6d34047) thread `6b20d425-6f58-83eb-9c72-97f5a6d34047` is retired). First appointment for cross-repository migration, pins and installed proof.
**Reviewer:** a fresh independent GPT-6.3 Astra reviewer at medium effort for each agreed stop, requested by the orchestrator.
**Board:** [lane #4869](https://github.com/banodoco/astrid-dev/issues/4869) · plan boards [141 #4870](https://github.com/banodoco/astrid-dev/issues/4870), [142 #4871](https://github.com/banodoco/astrid-dev/issues/4871), [143 #4872](https://github.com/banodoco/astrid-dev/issues/4872), [140 #4873](https://github.com/banodoco/astrid-dev/issues/4873), [107 #5174](https://github.com/banodoco/astrid-dev/issues/5174), [66 #5175](https://github.com/banodoco/astrid-dev/issues/5175), [118 #5158](https://github.com/banodoco/astrid-dev/issues/5158).

## Lane North Star

- **North star:** Steerable Motion installs as Astrid's H3 generator, with NKD, RAMP, Dials and Context Smashing as four removable defaults and LanPaint gone from the new host and defaults.
- **Proof it moved:** The [joined installed journey](../../19/qualification.md#steerable-motion) on one candidate: revise a shot through Retake, adjust one placement through RAMP, blend paired inputs with Omni Reference Blend, with existing projects and individual choices preserved.
- **Not this lane:** Non-gating three-repository migrations — the four packs move without waiting on refactors that gate nothing, and native masked and full-frame editing stays.

## Outcome

Install Steerable Motion as Astrid's H3 generator. Bundle NKD, RAMP, Dials and Context Smashing as [four removable defaults](../evidence/scoping/steerable-motion-subpacks.md). Revise a shot through Retake, adjust one placement through RAMP and blend paired inputs with Omni Reference Blend. Preserve existing projects and individual choices. [Remove LanPaint entirely](../../../plans/141-steerable-motion-extraction/evidence/cleanup.md#remove-lanpaint-completely) from the new host and defaults. Keep native masked and full-frame editing. The [joined installed journey](../../19/qualification.md#steerable-motion) must work on one candidate.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [141 Steerable Motion extraction](../../../plans/141-steerable-motion-extraction/plan.md) | 19 | Carried to Release 19 under Option A + B2 (owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-141` at `3e4683a2ae`); continue under `release-19-lead` (`#5140`). | astrid-agent: `release/19/plan-141`, Steerable-Motion and poms_packs by pack PR |
| [142 Pack relationships](../../../plans/142-pack-relationships/plan.md) | 19 | Carried to Release 19 under Option A + B2 (owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-142` at astrid-agent `3ddc5b211f`, astrid-runtime `63494904e7`, astrid-app `f277129dd9`, VibeComfy `469fc09a32`); continue under `release-19-lead` (`#5140`). | astrid-agent: `release/19/plan-142`; astrid-runtime: `release/19/plan-142`; astrid-app: `release/19/plan-142`; VibeComfy: `release/19/plan-142` |
| [143 Retake workflow](../../../plans/143-retake-workflow/plan.md) | 19 | Carried to Release 19 under Option A + B2 (owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-143` at `d9438496fb`); continue under `release-19-lead` (`#5140`). | astrid-agent: `release/19/plan-143`, Steerable-Motion and poms_packs by pack PR |
| [140 Reference controls](../../../plans/140-h3-reference-controls/plan.md) | 19 | Remaining open rows carried to Release 19 under Option A + B2 (owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-140` at `4a9c4802f9`); `Steerable-Motion` pack commits `#101`/`#107`/`#108`/`#109`/`#110` sit in `release/18/main@0a9f98e5`. | astrid-agent: `release/19/plan-140`, Steerable-Motion and poms_packs by pack PR |
| [107 H3 passes](../../../plans/107-h3-passes/plan.md) | 19 | Carried to Release 19 under Option A + B2 (owner, 23 Dec 2026; cut 23 Dec 2026 from `release/17/plan-107` at `942cef2a0d`). | astrid-agent: `release/19/plan-107` |
| [66 H3 composable core](../../../plans/66-h3-composable-core/plan.md) | 18 | Carried from Release 17. Review with 67; FM-1 was released after three attempts and LAND-1 shipped. | astrid-agent: `release/18/plan-66` (not yet cut) |
| [118 Recast checklist](../../../plans/118-recast-checklist/plan.md) | 18 | Carried from Release 17. RC-9 is the owner-only proving run on a real scene and the only row open when Release 17 closed; the Lead and workers must not dispatch it or infer it from CPU integration (Lead, 11 Dec 2026). | astrid-agent: `release/18/plan-118` (not yet cut) |

**Sources.** All listed plan branches are uncut. Before dispatch record reconciled release heads and retained changes in each plan. Compare [inspection pins and rehearsal](../evidence/scoping/steerable-motion.md) with the actual donors. Use the [landing rule](../../../agent/shared/pipeline.md#branches-and-pull-requests). Product release branches feed `release/18/main`. Dev records land by PR to `main`. `banodoco/Steerable-Motion` carries Release 19 pack work on `release/19/main` (cut from clean-start `release/18/main@0a9f98e5`) (no common ancestor with frozen legacy `main` `1b18a647`); `poms_packs` has no release branch. Stage Release 18 `Steerable-Motion` pack cards from `release/18/main` (never merge `release/18/main` into a branch cut from legacy `main`); only legacy-recovery cards (`EX-2`, `EX-2a`) read frozen legacy `main` `1b18a647`. No pack publication or default-branch cutover during preparation.

**First dispatch after activation.** The dispatcher starts each plan with R18-0. Ember gathers the inventory. The orchestrator approves the pins and writer assignments for that plan. Launch EX-1, EX-2 and EX-9, PK-1, PK-8 and PK-10, RT-1 and RT-2, SM-3, SM-4 and SM-15 as their own inputs and capacity allow. Missing H3 holds EX-1 and its consumers. Use the recorded donor for staging Retake and synthetic fixtures for independent contract checks. Missing worker access holds SM-3 and live proofs, leaving CPU work available. No stage depends on the entire previous project when a pinned fixture suffices.

**Handoffs.** The orchestrator records the producing commit, fixture digest and consuming run on the lane board. The receiving author verifies each pin and replays its focused check. Reconcile changed pins before joining.

- EX-1 establishes the root pack and `steerable_motion.provider`. EX-7 migrates identities and EX-8 stages NKD and Dials alongside EX-3 hook work. EX-9 isolates discovery, EX-3 carries the admitted workflow identity through execution, and EX-10 moves generator policy out of preflight. After EX-1, [EX-12](../../../plans/141-steerable-motion-extraction/evidence/cleanup.md) simplifies the stock recipe alongside EX-3. Keep SM-2 and SM-5 fixtures isolated and reconcile shared compiler edits on EX-12 before landing. EX-4 joins EX-7, EX-8, EX-11 and EX-12 and replays parity, repeated-file staging and evidence from an independent generator before switching. EX-6 rehearses recovery from the successor README using both pinned ComfyUI demos. EX-5 uses a flat stock fixture. PK-10 builds a reusable source reader against independent fixtures. PK-4 checks the real staged sources after merging 141 into 142. Only generated copies of the host and four children go into poms_packs. Retake remains independently authored there.
- EX-1 stock fixture → SM-2 discovery. EX-3 hook contract → SM-5 binding on a fixture. Reconcile EX-10 before joining. EX-3 hands Agent engine facts to EX-10, then SM-8 reconciles any additional worker evidence on that revision. Keep SM-8 fixture work independent. 141 owns workflow discovery and execution. 142 consumes admitted metadata through PK-1 and PK-5. PK-6 links the EX-11 example from installed help. Replay the [three responsibilities](../../../plans/141-steerable-motion-extraction/plan.md#vibecomfy-boundary) on the final candidate. Coordinate edits with portable-generation on the shared point and generation files. EX-5 installed stock and rollback pair → PK-4 inventory, RT-3 upgrade and SM-10 defaults. Consume the integrated stock revision before accepting these joins.
- PK-1 freezes the [shared caller fixture](../../../plans/140-h3-reference-controls/inputs.md#references) for RS1 and PK-5. PK-5 passes the tested preflight to RT-3 and RS1. SM-2 can stage independently. Use PK-1's caller fixture in PK-4. Replay with real Retake at the lane join. RT-4 uses stock H3 and can close independently of RAMP.
- PK-8 owns selection and durable decline on the production release path. PK-2 and PK-9 share PK-1 inventory and PK-8 consent. PK-9 exposes the operation to PK-3 through Runtime. Confirm Runtime ownership with the Lead at reconciliation. PK-10 owns source paths. Give PK-8 and PK-10 separate transaction edit windows. Reconcile Plan 47 IP1 and IP3A before reusing them. Reserve the shared transaction writer with 47. Stage PK-8 against the existing transaction with fixtures. Land 141 stock migration first, then merge it forward into 142 and replay PK-8 before PK-4. EX-7 does not depend on 142. Serialize edits if the two need the same files. Do not wait on all of 47.
- PK-5 and PK-6 consume PK-1 in parallel with management. PK-7 tests both on a non-video host. The orchestrator joins PK-5 query results with RT-3 and SM-2 and replays the PK-7 exercise against the installed Steerable Motion contract. Require declarations, effective selection and observed output to agree.
- SM-5 generic binding → SM-6 strict adapter. SM-15 proves paired inputs for RS1. SM-16 integrates the paired join after SM-5. Serialize compiler edits with SM-8. SM-18 exposes the blend through SM-7/9 clients. SM-17 rechecks installed NKD and Dials. SM-10 joins the four with PK-4. SM-11 gates the four-default release claim.
- Reconcile the integrated host manifest once after the Retake ownership switch and RAMP defaults. Replay the combined journey even if every plan passed individually. Watch for a later snapshot restoring embedded Retake or overwriting the user's opt-out.

## Queue

- [141 execution units](../../../plans/141-steerable-motion-extraction/tasks.md)
- [142 execution units](../../../plans/142-pack-relationships/tasks.md)
- [143 execution units](../../../plans/143-retake-workflow/tasks.md)
- [140 execution units](../../../plans/140-h3-reference-controls/tasks.md)
- [107 execution units](../../../plans/107-h3-passes/tasks.md)
- [66 execution units](../../../plans/66-h3-composable-core/tasks.md)
- [118 execution units](../../../plans/118-recast-checklist/tasks.md)

## How it runs

**Option:** hosted with one [programmatic dispatcher](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in) for the lane.

**Execution until handoff.** Use Astrid Dev's [task dispatcher](../../../docs/task-dispatch.md) with the workspace's pinned Otto. This lane can launch under its existing release gates independently of the Otto migration. Check `python3 scripts/task_dispatch.py --inspect --lane steerable-motion` on current main before activation. Expect `steerable-motion-deployer` for exactly 140, 141, 142, 143, 107, 66 and 118. The lane is running: a pass that admits nothing while `python3 scripts/astrid_dev.py task ready` lists READY cards is a lane fault, not a queue state, so write a grant for every READY card ([start by default](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7773101627)).

Keep one dispatcher and one host state directory. Any [Otto comparison](../evidence/scoping/steerable-motion-readiness.md#otto-records-and-dispatch-comparison) is read-only. Keep claims, receipts, budgets and recovery with their original holder. Transfer a cleared scope only through the [Release 18 adoption ruling](../../18.md#rulings) after reconciling outstanding work, disabling the previous entry point and verifying rollback. Do not start a second scheduler.

- **Start.** Prepare the inventory and board details while the Lead reconciles shared exclusions. Verify sessions, limits, sources, branches and CI capacity. At activation open and link the boards before admission.
- **Board posting (R207).** Every host exports `OTTO_BOARD_SEND_STORE="$HOME/.local/state/astrid-dispatch/board-send.sqlite3"` and `OTTO_BOARD_POSTER="astrid-worker-c954b8f9"` before any Otto board command. One shared store; never reset or replace a live one. The lane dispatcher `sm-dispatch-once.sh` exports both for every pass.
- **Readiness.** Once scope lands and the authorized brief is running, run `python3 scripts/astrid_dev.py plan ready <number>` for 141, 142, 143 and 140 before claim. Save the checklists and refresh after source changes. The [card checks](../evidence/scoping/steerable-motion-readiness.md) describe waits while prepared.
- **Dispatch.** The dispatcher reserves eligible cards across the four plans under one [route policy](#worker-routes). The orchestrator approves permits and serializes shared writers. Hold unavailable routes and report the reason. No other automatic fallback; the DeepSeek switch in [worker routes](#worker-routes) is the only authorised one.
- **Proof.** The dispatcher returns evidence to each plan board. The orchestrator inspects task results, tests merged trees and verifies the installed journey on the joined candidate. The Lead owns release qualification.
- **Reviews.** The [owner agreed](../../18.md#rulings) to five rounds at most, one final R per plan and one early RS1 on the shared reference contract in 140. The orchestrator records independent verdicts and verifies fixes before dependent work. Escalate any additional round.
- **Check-ins.** On personal launch [start supervision](../../../agent/shared/workstreams/check-in.md#switch-from-transfer-to-operations). Keep worker starts and their timer off until cleared. Record the approved worker interval separately.
- **Merges.** The orchestrator owns task acceptance and integration, escalating landing conflicts to the Lead. Lead lands ready release PRs singly. Prefer 141 then 142, followed by 143 and 140. Allow independent ready work to land early. Merge forward and retest after each shared writer.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | Resolve holds on the [Lead issue](https://github.com/banodoco/astrid-dev/issues/4341) until activation, then [supervise and report](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#supervise-the-lane) | from personal launch until cancellation, handoff, a new pause or lane closure |

## Roles

- **Orchestrator:** accountable for all four plans and the shared candidate. It is the task merge authority for its cards, at least the records-only astrid-dev cards: it may merge tasks into their plan branch by [close a task](../../../agent/shared/workstreams/close-task.md) (`task close --as orchestrator`), and close a records-only astrid-dev card on its merged main records PR the same way.
- **Plan board, Plan 141:** https://github.com/banodoco/astrid-dev/issues/4870
- **Plan board, Plan 142:** https://github.com/banodoco/astrid-dev/issues/4871
- **Plan board, Plan 143:** https://github.com/banodoco/astrid-dev/issues/4872
- **Plan board, Plan 140:** https://github.com/banodoco/astrid-dev/issues/4873
- **Plan board, Plan 107:** https://github.com/banodoco/astrid-dev/issues/5174
- **Plan board, Plan 66:** https://github.com/banodoco/astrid-dev/issues/5175
- **Plan board, Plan 118:** https://github.com/banodoco/astrid-dev/issues/5158
- **Dispatcher:** `steerable-motion-deployer`. Plans: 141, 142, 143, 140, 107, 66 and 118. No cap on open writers and no cap on new starts per tick across all routes (owner, 16 Dec 2026), subject to tighter host and release limits. First pass limit one. Record one supervising host and shared state directory at activation.
- **Programmatic dispatch:** on
- **Pack-PR proof venue:** `Steerable-Motion` and `poms_packs`, each proving on its own PR checks. Neither repository has a `focused-proof.yml` workflow to dispatch: a card that writes there runs its focused proof in the isolated checkout on the exact head and lands as a pack PR (`Steerable-Motion` Release 19 pack cards target `release/19/main` [cut from `release/18/main@0a9f98e5`], never frozen legacy `main` `1b18a647`; `poms_packs` has no release branch and pins approved PR commits). A pack repository without `focused-proof.yml` never holds the lane's other cards ([start by default](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7773101627)).
- **Ember:** on, within the shared limits.
- **Dispatch routes:** N on Muse Ember 1.1 Standard until the free window no longer fits a new start, then DeepSeek V4.1 Flash via Modal through `scripts/glm_runner.py --route deepseek-flash` (owner, 16 Dec 2026; [release ruling](../../18.md#rulings)); X on `aws/us.anthropic.claude-sonnet-5-5`, S on `gcp/google/gemini-4-neon` and reviews on `aws/us.openai.gpt-6.3-astra`, each `native` on the supervising parent through OMP ([owner roster](https://github.com/banodoco/astrid-dev/pull/5075)). No route uses `codex exec`. See [worker routes](#worker-routes).
- **Reviewer:** one independent reviewer per agreed review.
- **Advisor:** follow the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run).
- **Owner:** see Owner only.

## Worker routes

Owner selection, 14 December 2026; rebased onto the canonical owner roster, 16 December 2026 ([#5075](https://github.com/banodoco/astrid-dev/pull/5075)). Record the [actual bindings](../../../agent/shared/run-contract.md#routing-and-bindings) and capacity on the run board.

| Route | Work | How to run it |
| --- | --- | --- |
| N · 37 | Bounded implementation, inventories and checks | Muse Ember 1.1 Standard (`muse-ember-1.1`), Contributor off, clean HOME, until the free window no longer fits a new start; then DeepSeek V4.1 Flash via Modal through `scripts/glm_runner.py --route deepseek-flash`. |
| X · 7 | EX-7, EX-4, PK-8, RT-3, SM-5, SM-8, SM-16 | Supervising parent runs `aws/us.anthropic.claude-sonnet-5-5` at `default` through OMP. |
| S · 1 author | SM-2 reference contract | Supervising parent runs `gcp/google/gemini-4-neon` at `high` through OMP. Supervise the external pack checkout as described below. |
| review · 5 | 140 RS1 and one R per plan | The supervising parent starts a fresh, independent read-only `aws/us.openai.gpt-6.3-astra` at `high` outside the author queue. Exclude authors and their helpers from reviewing their work. |

Give X, S and review authors fresh Ember helpers for fact finding, mechanical work and checks. The parent can supply helpers to an isolated worker. Count helpers against available capacity. Keep design, final changes, acceptance and review judgments with the responsible lead. Record actual models, efforts and helper contributions with each result.

**Permit at activation.** Use the [per-route bindings](../../../docs/task-dispatch.md#bind-x-and-s-per-route) below in an expiring local permit for the dispatcher. Each route binds its canonical owner-roster model `native` on the supervising parent through OMP, so no private Codex provider config, `codex_config` or `codex exec` login is required. `default` denotes the parent provider's default effort. Keep the permit and provider details off GitHub.

```json
{
  "session": "steerable-motion-deployer",
  "routes": {
    "X": {"transport": "native", "model": "aws/us.anthropic.claude-sonnet-5-5", "effort": "default"},
    "S": {"transport": "native", "model": "gcp/google/gemini-4-neon", "effort": "high"}
  }
}
```

1. Check the current go, brief hash, expiry and card grants. Preflight the ordinary pass for N and the supervised `--native-parent` pass for X and S with the same permit and state. Omit the shared Astra fallback and `--native-astra`. Keep reviews, landings and multi-repository changes out of automated author grants. For cross-repository cards, split into single-repository grants at reconciliation or supervise the same route directly with one recorded holder.
2. Take each waiting handoff immediately. For X, have the supervising parent run the author on `aws/us.anthropic.claude-sonnet-5-5` at `default` through OMP; for S, start a fresh `gcp/google/gemini-4-neon` author at `high`. Verify the returned model and identity before relaying the final reply, and relay the result to the original holder. Hold any mismatch.
3. Recheck availability before each start. The current [Ember window](../../../scripts/task_dispatch.py) ends new Muse starts from 16 December 2026 at 07:14 UTC, including helpers, once the entire granted duration no longer fits before the 07:59 UTC end, both when preparing the permit and immediately before launch. From then, new N starts and Ember helpers use DeepSeek V4.1 Flash instead (owner, 16 Dec 2026; [release ruling](../../18.md#rulings)); verify the worker host enforces the longer of 45 minutes and the granted runtime before each Muse start. This plan grants no spend.

**Parent-native execution.** X, S and reviews run on the supervising parent through OMP — never `codex exec` — so a fleet host needs no Codex login. Check the host model and effort before launch: X is `aws/us.anthropic.claude-sonnet-5-5` at `default`, S is `gcp/google/gemini-4-neon` at `high`, and reviews are `aws/us.openai.gpt-6.3-astra` at `high`.

- **SM-2.** At reconciliation, verify the recorded target and hosted `focused-proof.yml` workflow. The external Steerable-Motion pack currently has neither a plan branch nor this workflow. Keep its change out of the automatic queue. After activation and reservation, the supervising parent starts a fresh `gcp/google/gemini-4-neon` author at `high` through OMP in the isolated pack checkout with the bounded author prompt, and records its agent ID. Verify the resulting diff, focused tests and pinned revision before handoff. Never redirect a pack change to Dev to make it eligible.
- **Reviews.** Follow the [independent review procedure](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in). When due, the orchestrator checks the remaining budget, records `review start` with a fresh identity and exact ranges, then starts a fresh, independent read-only `aws/us.openai.gpt-6.3-astra` at `high` on the supervising parent with the review brief, fresh helper evidence and pinned diff. Check the returned evidence and record `review verdict` once. Never grant a review an author permit or auto-accept the result.

## Standing rulings

- **Placement:** All four projects share one lane. The owner's 15 Dec 2026 exception overrides the release pause for this lane ([ruling](../../18.md#rulings)); Release 17 priority and CI order are unchanged.
- **Steerable-Motion Release 19 base branch (Option A + B2, owner, 23 Dec 2026):** Astrid pack cards in `banodoco/Steerable-Motion` target `release/19/main` (cut from `release/18/main@0a9f98e5d6`, current head `260d238cbb`), never frozen legacy `main` (`1b18a647`, unrelated history). Only legacy-recovery cards (`EX-2`, `EX-2a`) read `1b18a647`.
- **Card file reservations:** Narrowing a card's file reservation to its own declared Scope files — strictly inside the card's Scope, zero assertion changes — is an orchestrator decision, recorded in the lane permit and the card's `tasks.md` row; it is never a Lead escalation. A terminal receipt (`DIED`, `BLOCKED`, or an accepted card's `READY-PROOF`/`RECONCILE`) is archived by the orchestrator so it stops reserving paths. (Lead, 22 Dec 2026, [#4869/7940574539](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-7940574539))
- **Plan 142 App branch retarget:** `banodoco/astrid-app:release/19/plan-142` is the target for all future Plan 142 App PRs — fast-forwarded `e5be002836` → `f277129dd9e94492b38e6d1bd61c1ab71bf01201` (`142/PK-4a-app`); `release/18/plan-142@f277129dd9` stays inactive (`release/18/main@c319703525` frozen). (release-19-lead, 23 Dec 2026, [#4869/7994838916](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-7994838916))
- **Plan 143 `RT-3a` `141/EX-5` pin forward-merge (`R19-SM-R2-RT3A-EX5-PIN`):** Fast-forward `banodoco/astrid-agent:release/19/plan-143` with the `--no-ff` forward-merge of `141/EX-5` (`3e4683a2`, preserved at `task/143/EX-5-pin-merge@facfff490`) without adding an in-repo `h3_av` shim on Plan 141; `143/RT-3a` owns migrating `tests/integrations/test_retake_consumer.py` onto the installed-pack surface (preserving every assertion) so all 11 RT-2 caller tests pass alongside `test_setup_skill_pack.py`, `test_installer_default_packs.py`, and `test_retake_upgrade.py`. (release-19-lead, 24 Dec 2026, [#4869/8026206306](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8026206306))
- **Plan 143 `RT-3a` `142/PK-5` pin forward-merge (`R19-SM-RT3A-PK5-PIN`):** Forward-merge `--no-ff` exact Plan 142 `PK-5` commit `banodoco/astrid-agent@f25a490ce8e45c452444d82a6f6e197b9e10ba1c` (not the later `release/19/plan-142` tip `3ddc5b211`) into `banodoco/astrid-agent:release/19/plan-143`, resolving the single `tests/core/pack/test_defaults.py` content conflict while preserving every assertion from both sides and verifying `test_defaults.py` and `test_public_capabilities.py` pass before pushing and admitting `143/RT-3a`. (release-19-lead, 24 Dec 2026, [#4869/8029232292](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8029232292))
- **Plan 143 `RT-3b` single-repo pack-PR split (`R19-SM-RT3B-SPLIT`):** Because `task_dispatch.py` refuses multi-repository cards without recorded plan branches in both repos, split `143/RT-3b` in `plans/143-retake-workflow/tasks.md` (preserving 100% of scope, proofs and Completion; zero scope cut) into **`RT-3b1`** (`X`, depends on `RT-3a`, `poms_packs` `retake/` pack PR — method checks, public use declaration, optional strength request, unavailable saved-effect remedy, PK-1/PK-5 fixture proof, `tests/test_retake_resources.py` + snapshot check) and **`RT-3b2`** (`X`, depends on `RT-3b1`, `Steerable-Motion` `release/19/main` pack PR — root manifests, docs, donor `use_tags` logic, host manifest binding under sole manifest writer, preserving H3 validation), and repoint `RT-4` to `RT-3b1, RT-3b2`. (release-19-lead, 24 Dec 2026, #4869)
- **Plan 143 pack base re-pins (`R19-SM-POMSPACKS-PIN`, `R19-SM-SM-PACK-PIN`):** Plan 143 `RT-3b1` branches from `banodoco/poms_packs` `main` `b12566bdd952d5e40e775714dcce0272d22c4102` — RT-1's landed `retake` pack and `tests/test_retake_resources.py` (poms_packs#8) — superseding the stale 16 Dec pin `81dcf0b4`, while `RT-3b2` branches from `banodoco/Steerable-Motion` `release/19/main` `b5df02d8` (not frozen legacy `main` `1b18a647`; PR `#5975`), both recorded in `plans/143-retake-workflow/inputs.md`. `task_dispatch.py` reads those inputs pins, so the re-pins need no permit edit; a native author handed a stale base rebases its worktree onto the pinned head before editing. (release-19-lead, 24 Dec 2026, [#4869/8047474595](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8047474595))
- **Pack-repo proof & receipt venue (`R19-SM-RT3B1-PACK-PROOF-VENUE`, amended for `RM#1/8046730425`):** Pack repos with scaffold-only CI (`banodoco/poms_packs`, `banodoco/Steerable-Motion`, covering `RT-3b1` and `RT-3b2`) prove directly via orchestrator-run pytest against the pinned plan Agent/Runtime tree on exact head SHA (never scaffold CI `echo`, never an empty runner commit). While `TOOL-FAULT` [`RM#1/8046730425`](https://github.com/peteromallet/2nd-Renaissance-Man/issues/1#issuecomment-8046730425) is open (broker App lacks write/comment/merge scope on `banodoco/poms_packs` and `banodoco/Steerable-Motion`), post canonical `-rA` proof receipts (PR URL, head/base SHA, command, verbatim `-rA` output) on the **plan board** (e.g. `#4872`) and **Lead board (`#5140`)** — do not attempt to comment on or merge the pack PR via `gh`, and never claim a receipt landed on the pack PR without checking `gh pr view --json comments`. Escalate green protected pack PRs once to `@peteromallet` on `#5140` while starting downstream non-conflicting cards (e.g. `RT-3b2` against `poms_packs@07ee42c1`), close via checked records PR (`RM#1/8004076154`), and backfill the final merge SHA on `tasks.md` after Owner merges. (release-19-lead, 24 Dec 2026, [#4869/8046500766](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8046500766))
- **Mandatory R18 Steerable Motion fixes (owner, 22 Dec 2026, [#4341/7963726951](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7963726951), [#4869/7964609425](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-7964609425)):** Amending `#4869/7955699343`, `provider.schema.json` is unblocked for these targeted R18 bug fixes only (no Plan 149 scope, no Attention Broker, no Discord packs). Homes recorded by Lead (`R310.3`): (1) proven `Turbo + Dials` composition with explicit order, Probe 1 quantized-linear numerical weight/eject check, and bounded eval counts with RAMP (no blanket `additive × chain` matrix; honest refusal if real Dials loader + approved asset cannot land before freeze) → Plan 140 `SM-17` (`i-022354b9251bc6255`); (2) RAMP `exclusive` `optimized_attention_override` surface after `ModelAttentionBackend` with pinned-runtime test proving preserved backend/explicit fallback, second-owner refusal, no silent `share`-to-multiplier fallback, incompatible-mask refusal, and exception restore → Plan 140 `SM-6` (`i-022354b9251bc6255`); (3) canonical `Steerable-Motion/extensions/points/provider.schema.json` generating `astrid-agent` `h3_av` copy + identical dual-admission parity fixtures → Plan 141 `EX-13` (`i-0329d7a543e566939`); (4) `steerable_motion.library` cutover retiring `h3_av.library` (`source-contract.json:158`, no alias) + RAMP/Context Smashing `pack.yaml` manifests → Plan 140 `SM-17` (`i-022354b9251bc6255`); (5) pre-fix frozen-take replay/refusal regression test → Plan 143 `RT-3a` (`i-0329d7a543e566939`). Gate: real admission & compilation of `Turbo+Dials`, `Turbo+RAMP`, `Dials+RAMP`, and all three, one live render per advertised stack within `SM-11`'s approved GPU scope, hand-audit of four starter packs labelled `declared, not verified` → Plan 140 `SM-10a`/`SM-11`.

## Context

- [Shared asset and finish behavior](../../../plans/141-steerable-motion-extraction/evidence/shared-capabilities.md)
- [Successor README and original ComfyUI instructions](../../../plans/141-steerable-motion-extraction/evidence/legacy-readme.md)
- [Astra review and VibeComfy boundary](../../../plans/141-steerable-motion-extraction/evidence/vibecomfy.md)
- [Release 17 reuse, migration reproduction and readiness](../evidence/scoping/steerable-motion-readiness.md)
- [Cross-plan architecture review](../evidence/scoping/steerable-motion-architecture.md)
- [Scope and rehearsal](../evidence/scoping/steerable-motion.md) and [original issue](https://github.com/banodoco/astrid-dev/issues/4790).
- **Skills:** 141 retains the H3 generator instructions, 143 moves the Retake skill and workstreams, 142 documents author discovery, 140 owns the provider example. Preserve old entry resolution through upgrade.

## Cut line and coordination

- **Never slips:** one admitted host, existing project recovery, consent, no silent fallback and no unapproved spend.
- **Slips first:** defer optional refinements. If a live result cannot qualify, withhold the affected default and feature. Report the missing proof and safe independent subset to the owner before changing any release commitment.
- **Other lanes:** Release 17 H3 retains 107 and 126 handoffs. Pin or exclude 107 changes at handoff without gating on its completion. Retarget any included HP-8 provider. Confirm donor freeze or integrated successor before replacing stock H3. Coordinate installer fixtures with portable-generation 47 and workflow routing with 17. Reserve shot edits with timeline-fit. Use one writer at a time for Agent shot data, the host manifest and default bundle. EX-3 precedes SM-7 on shot files. Record the EX-1 recipe move with 126's R18-TAGS owner. That owner rebases the carried row onto the external paths and retains the broader Minkhole proof. SM-7 replays tag fill and missing-tag refusal on its changed recipe. EX-7 owns the provider migration, EX-8 the two retained sources and EX-4 the stock manifest. Apply RT-3 and SM-10 serially and regenerate snapshots from the combined tree.
- **CI:** coordinate with [Release Lead](https://github.com/banodoco/astrid-dev/issues/4341), prioritize current-release work, stagger full runs and reserve live hardware only with explicit approval.

## Owner only

Release resume, go, scope changes, review and spend limits, real hardware, publication, legacy cutover and Manager retirement. Keep the prior host and bundle restorable until the switch is verified.

## Launch

The owner personally appointed this thread for recovery and directed eligible work once custody, exclusions and scoped RESUME are verified. No repeat request for appointment. Reconcile the integrated H3 donor including Agent #797 before EX-1. Keep Release 17 H3 ownership separate. Prepare one dispatcher and open the board only at activation.

Each hour verify what advanced, resolve routine blockers and check the effect. Escalate shared or authority gaps immediately to [the Lead](https://github.com/banodoco/astrid-dev/issues/4341) with evidence and the next UTC check. Continue unaffected work. Retain all other worker, review and spending limits.

**First turn after launch.** Verify your check-in and post STATUS immediately. Trace 141/R18-0 through plan readiness, claim, board, recorded wait and activation dependency. Prepare the required changes. Verify the first eligible inventory after clearance. Follow [Launch the queue](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue) for one supervised pass before repeats.

Use this role and brief pointer inside the complete owner launch.

```text
Follow astrid-dev-orchestrator at “Taking this role” with releases/18/briefs/steerable-motion.md on banodoco/astrid-dev main. Set or reuse your hourly check-in and post STATUS now. Resolve any admission hold. Verify or start the dispatcher as soon as cleared.
```

## Status

Read `python3 scripts/astrid_dev.py release status 18` and the lane board once open.
