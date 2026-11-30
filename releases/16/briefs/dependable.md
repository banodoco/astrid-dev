# Lane brief — dependable

**Lane:** dependable
**Releases:** 16
**State:** running; takes over Plans 93, 94 and 38 from the earlier Release 16 setup, starts Plans 79 and 31. Its orchestrator moved from Claude to Codex on 28 November (owner).
**Go:** given on 28 November 2026 in the [planning session](https://claude.ai/code/session_011EzfW1gtAhRQwk8pgJMzhG): owner-authorized run of Plans 93, 94, 38 and 79 in Release 16 to the cut, and of Plan 31 as a fifth active plan (owner, 29 November), on Friday 4 December 2026, CPU and Linux scope (see Owner rulings). The orchestrator replaces the Codex Lead `r16-lead` for these plans; their existing managers and chats continue under it.
**Orchestrator:** Codex app chat `Set up dependable orchestrator` on the owner's computer, on route S (Sol), mailbox `dependable-orchestrator` (owner, 28 Nov 2026). It replaces the Claude session `session_011EzfVzdahcZYHKAzfLeHTj`, which opened the board and stood down.
**Reviewer:** started by each plan's manager, one fresh session per review, by the [review workstream](../../../agent/roles/manager/review.md): a new ChatGPT chat in Pro mode, or Claude Opus where the manager has it (owner, 29 Nov 2026)
**Board:** [`board: lane dependable`](https://github.com/banodoco/astrid-dev/issues/2086), opened on 28 November. It is this lane's one message board.

This is the one home for how the dependable lane runs. **Precedence:** for this lane, this brief wins over the orchestrator skill wherever they differ. The [run contract](../../../agent/shared/run-contract.md)'s safety, proof and permission rules win over this brief. Branches, merges and pull requests follow [the pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests).

## Outcome

By the cut, Plans 93, 94, 38 and 79 land in `release/16/main` with their CPU and Linux scope proven: an existing ComfyUI is found, set up and recovered (93, 94), Agent and Runtime agree on one process identity on Linux (38), and local media of any size imports without loading whole files into memory (79). Plan 31 prepares publication from the astrid-dev record, to its Release 16 slice. Desktop and Windows paths are marked unqualified, and their real-machine cells are Release 17 work.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [93 ComfyUI Desktop and existing environments](../../../plans/93-comfyui-desktop-and-existing-environments/plan.md) | 16 | Now: CD-N and CD-3S, then its join and final review | astrid-agent `release/16/plan-93`, astrid-app `release/16/plan-93` |
| [94 Dependable environment setup and recovery](../../../plans/94-dependable-environment-setup-and-recovery/plan.md) | 16 | Now: 94-B; 94-F and 94-H after Plan 93 lands in `release/16/main` | astrid-agent `release/16/plan-94` |
| [38 One process identity](../../../plans/38-one-process-identity/plan.md) | 16 | Now: 38-Q, 38-scan, 38-01 and 38-04 in parallel | astrid-runtime and astrid-agent `release/16/plan-38` |
| [79 Local media of any size](../../../plans/79-local-media-any-size/plan.md) | 16 | Now: its first unit makes every card's Focused proof an exact command | astrid-runtime, astrid-agent and astrid-app `release/16/plan-79`, cut by the orchestrator from `release/16/main` |
| [31 Releases from astrid-dev](../../../plans/31-releases-from-astrid-dev/plan.md) | 16 | Now: R16-31-1, R16-31-2 and R16-31-3 in parallel | astrid-dev and astrid-app `release/16/plan-31` |

**Plan 31 runs now, in full** (owner, 29 November), as a fifth plan beside the four: it does not wait for a freed slot. The orchestrator opens the `r16-p31-manager` Codex chat itself with the [manager launch](#start-messages), cuts App `release/16/plan-31` from `release/16/main`, and dispatches its slice in the order its tasks.md gives: R16-31-1, R16-31-2 and R16-31-3 at once, each in its own chat. It runs only its tasks.md's `Release 16 slice`; every other row is Release 17.

## Queue

Each plan's `tasks.md` is the queue: its Release 16 recovery or remaining queue, in order. [Plan 93](../../../plans/93-comfyui-desktop-and-existing-environments/tasks.md), [Plan 94](../../../plans/94-dependable-environment-setup-and-recovery/tasks.md), [Plan 38](../../../plans/38-one-process-identity/tasks.md), [Plan 79](../../../plans/79-local-media-any-size/tasks.md); then [Plan 31](../../../plans/31-releases-from-astrid-dev/tasks.md), from its `Release 16 slice`. Rows marked `blocked:` or Release 17 are not dispatched.

## How it runs

**Option:** packets

- **Start.** If the lane board already exists, read it from the first post and continue from the last STATUS; skip what is already done (the stand-down below was posted on 28 November). Otherwise take over in the first hour: post `DECISION dependable-orchestrator to: r16-lead: stand down as Release 16 Lead; Plans 93, 94 and 38 now run under releases/16/briefs/dependable.md, by the owner's go recorded there. Post one final STATUS on each plan board, delete your scheduled automation, and stop.` on `board: release 16 lead`; open the lane board, then post one final comment on each plan board ([#2032](https://github.com/banodoco/astrid-dev/issues/2032), [#2051](https://github.com/banodoco/astrid-dev/issues/2051), [#2050](https://github.com/banodoco/astrid-dev/issues/2050)): `DECISION dependable-orchestrator: this plan now runs under releases/16/briefs/dependable.md; post to board: lane dependable from now on, to: dependable-orchestrator`, with the lane board's link, and close the plan board. Each plan's existing manager keeps its chats and its in-flight units; it reads the lane board from its next check-in. Post STATUS 1 listing, per plan, the units in flight and the next one.
- **Dispatch.** Four plans active in ChatGPT at once, one chat each (owner, 28 November), plus Plan 31 (owner, 29 November). A unit already in a chat continues in that chat; a new unit gets a fresh chat from the [chat start message](#start-messages), in its route's mode (N High, X Extra High, S Pro). Plan 79 has no manager yet: the orchestrator opens a new Codex thread for `r16-p79-manager` with the [manager launch](#start-messages) itself, if the Codex app lets one thread start another; the first time, it records the exact steps as a `TOOLKIT` comment on [#2030](https://github.com/banodoco/astrid-dev/issues/2030). If the app can't, it posts `LAUNCH r16-p79-manager` on the lane board and tells the owner. Two units never write the same function at once; 94-F and 94-H wait for Plan 93's merged work.
- **Proof.** New work commits on `task/<PP>/<id>` and posts `READY-PROOF <repo> <branch> <sha> <tests>`; an in-flight draft PR into a plan branch may finish as it is. The proof is the orchestrator's own run of the unit's focused tests, by id, on the merged tree, on the owner's computer (owner, 28 November): in its Codex workspace it keeps local clones of astrid-agent, astrid-runtime and astrid-app, sets up each repository once with its `scripts/worker-env/agent-setup.sh`, merges the task in a scratch worktree, runs the tests there, and pushes the plan branch only if they pass. Evidence is one post: the command, the SHA, and the pass and fail counts. No archives, checksums, tree audits or acceptance tuples; evidence already posted stands and is not redone.
- **Reviews.** Plan 93's final review (R16-P93-R), Plan 94's 94-K, Plan 38's 38-RS and 38-11, Plan 79's LM-R, and Plan 31's R16-31-R need a review's ACCEPT. Each plan's manager runs them by the [review workstream](../../../agent/roles/manager/review.md): it starts the reviewer, keeps or declines each finding, and the orchestrator records the kept rows in its progress PR and dispatches them as units. Other units merge on the orchestrator's proof.
- **Merges.** The orchestrator merges units into each plan branch. When a plan is ready it merges `release/16/main` forward, runs `ci.yml` once on that head, opens the PR into `release/16/main` and posts it on `board: release 16 lead`; the Lead merges, one plan at a time. The Lead answers on this lane board, so the orchestrator never reads the Lead's board. Plan 93 lands first, so that Plan 94 can merge it forward.
- **Check-ins.** The owner set the managers to check in every 30 minutes and the orchestrator once an hour on 28 November. In Europe/Berlin time, the Plan 93 manager starts at :00/:30, Plan 94 at :05/:35, Plan 38 at :10/:40, Plan 79 at :15/:45, and Plan 31 at :20/:50. Each manager posts a signed STATUS when its check is complete, with `cycle:` set to the UTC start of that half-hour. The orchestrator's Codex automation wakes it once an hour at :55. It reads both rounds and waits for every active manager's second-round report before posting its own. If a manager misses the end of the hour, name the missing report and carry the handoff forward. Anything urgent for the orchestrator goes to the owner. Each check starts by pulling banodoco/astrid-dev `main` (`git pull --ff-only` in its astrid-dev clone, and `skills install` again if `agent/` changed), so this brief and every `tasks.md` are current. Each orchestrator check reads the lane board by cursor, acts, and posts one STATUS of 10 lines or fewer with units merged, in flight, blocked with cause, next, `acted on:`, `cursor:`, the [`flags:` line](../../../agent/shared/workstreams/flags.md#counts) and the second round's `cycle:`. A manager's STATUS carries the `flags:` line too, and ends `Signed: r16-p<PP>-manager`.

## Roles

- **Orchestrator:** accountable for every plan in this lane; answers to the owner, and hands each ready plan to the Release 16 Lead. It may cut and merge plan branches, dispatch, resume and replace chats and reviewers, and post on boards.
- **Managers:** each plan's existing Codex manager, `r16-p79-manager`, and `r16-p31-manager`. They open, resume and replace their plan's chats, write each unit's start message, relay to the orchestrator, and run their plan's reviews. They never merge or run proof.
- **Owner:** see [Owner only](#owner-only).

## Standing rulings

Dated and append-only; this is the one home for this lane's rulings.

- 28 Nov 2026 (owner):
  - The orchestrator takes over from the Codex Lead for these plans; existing managers and chats continue under it.
  - Proof is the light pipeline proof above.
  - Release 16 is CPU and Linux. To Release 17: Plan 93 CD-5, CD-0L, CD-3L, CD-4L; Plan 94 94-C, 94-D, 94-I, 94-J, 94-P; Plan 38 38-02, 38-03, 38-08U, 38-10, 38-10W, 38-12 to 38-14. If a Windows machine is booked by Monday 30 November, 94-C's pin and one Windows round return. Desktop and Windows are marked unqualified in the release notes.
- 28 Nov 2026 (Release 16 Lead, on the plans' recorded recommendations):
  - Plan 93: the person starts Desktop (D3); two plans with one RS1 and one final review, as run (D4); base `release/16/main` (D5). CD-3S may edit `tests/test_setup_skill_branches.py` only if the reviewer agrees each assertion keeps its intent.
  - Plan 94: Portable confirmed (D3); no automatic paid rental in Release 16; RS1 and R are one review, 94-K (D5, D6); 94-G runs only if Plan 90's producer has landed by 1 December, else Release 17.
  - Plan 38: renew the quarantine date to 12 December (38-Q) and route each exposed failure to its owner; old-format journals stay fail-closed (D3); Windows #682 is restricted and recorded, not repaired, in Release 16.
- 28 Nov 2026 (owner): Plans 63, 29, 31 and 87 join this lane as its rolling queue. Plans 09, 10, 30, 90 and 04 move to Release 17. So 94-G, which waits on Plan 90, is Release 17.
- 28 Nov 2026 (Release 16 Lead): each queued plan runs only its tasks.md's `Release 16 slice`, checked against `release/16/main` on 28 November; Plan 63 keeps the Plan 04 repairs it needs inside that slice. Plan 31's owner-only rows (O-1, O-2) and the publication go stay with the owner; the Lead runs the publication.
- 28 Nov 2026 (Release 16 Lead, on each queued plan's code check of 28 November, recorded in its tasks.md):
  - Plan 63: the Runtime reply's `outcome` field, same-actor writer identity (#1402), the edit-kind matrix and the 2 s / 4 s speed gate are Release 17; in Release 16 both clients derive the four outcomes from today's typed replies, proven by one shared fixture. 401, 403, 408 and 429 are `unavailable`: kept and retried with the same key. App PR #363 is ported as DS-1. DS-5 may rewrite the seed case that asserts the decline to assert queueing, if the reviewer agrees it keeps its intent. If DS-5 cannot land by the cut, land DS-1, DS-3, DS-4 and DS-6 and record the remaining declines as a Release 17 limit. DS-5 and DS-6 never write the same App file as a Plan 79 unit at once.
  - Plan 29: its Release 16 line is the normal Linux install; Pinokio and fully local keep their current behaviour, marked unqualified, with their proof in Release 17. The slice is proof: it edits no App update file, so Plan 31's version-display units need not wait for it. 29-J1 (Release 15 to Release 16 through Update now, Linux) must pass before publication. The default-pack pin stays as in Release 15 unless Plan 67's astrid-agent#701 lands with proof.
  - Plan 87: the preview follows the render's theme background (#1909, D1); one whole pass per heavy timeline, rerun only on a custody, lease or identity finding (D3); the heavy timelines are the standard 616-clip and film-shaped 621-clip builds, large-shots is Release 17 (D4); RN-14 (motion pack on a fresh install) rides with Plan 93's join only if PACK-B, PACK-DELIVERY and PACK-C are in by 2 December, else Release 17 (D5). The heavy render is 87-06, not RN-14: it needs a quiet Linux machine with at least 35 GiB free for about 3 hours, so the orchestrator asks the owner on `board: release 16 lead` before starting it. 87-05 and 87-06 wait for Plan 38's 38-07; Plan 87 writes nothing in Plan 38's files.
  - Plan 31: R16-31-1 to -6 and R16-31-R are lane work. Its owner decisions (publication route, legacy version numbers, required floor, approver) and the publication go stay with the owner; the Lead runs R16-31-G.
- 28 Nov 2026, later (owner): only Plan 31 stays queued. Plan 63 moves to Release 17; Plans 29 and 87 are closed as done. The Lead's rulings above on Plans 63, 29 and 87 lapse.
- 28 Nov 2026, later (owner): Plan 31's D1–D4 as recommended (recorded in its inputs.md). R16-31-1 and R16-31-2 (astrid-dev only) start now in a fifth chat, outside the four-plan limit; the rest of Plan 31 waits for a freed slot. R16-31-U (Release 15 to 16 through Update now on Linux) must pass before publication.
- 28 Nov 2026, later (Release 16 Lead): the Release 15 to 16 update and rollback check is row 3 of [qualification.md](../qualification.md), run by the Qualifier; it is not a Plan 31 unit. When a plan's PR into `release/16/main` opens, the Qualifier writes that plan's qualification row against its completion list.
- 29 Nov 2026 (owner): start Plan 31 now, in full, as a fifth active plan; the orchestrator opens its manager chat itself. This replaces the one-extra-chat limit of 28 November for Plan 31.
- 29 Nov 2026 (owner): each plan's manager runs its plan's reviews and farms out the findings, by the [review workstream](../../../agent/roles/manager/review.md). The Opus review of R16-P93-R the Lead had started is stopped; the Plan 93 manager runs R16-P93-R in a Pro chat.
- 29 Nov 2026 (owner): a chat blocked by a ChatGPT limit or a loading failure is not escalated. Wait for the next check-in and try again: resume the same chat, or start a fresh one at the task branch head ([fixes are packet work](../../../agent/roles/leader/lane-orchestrators.md#at-each-lead-check-in)). Only a block that persists after three tries goes to the Lead.
- 29 Nov 2026 (Release 16 Lead, answering 7251015779 and 7251036658):
  - R16-31-6 runs twice. Now, as a dry run of the tooling on today's `release/16/main` heads, with the App manifest rendered to release 16 only inside the scratch worktree; nothing is committed or pushed. Then again on the frozen tuple, straight after the freeze (Thursday 3 December, 09:00 Europe/Berlin), before R16-31-G. Only the second run counts for publication.
  - Plan 93 R1.1: first, make R1.1's command use the form the generation skill already has, so `tests/test_onboarding_one_home.py::test_setup_generate_commands_have_the_same_form_in_the_generation_skill` passes unchanged. Only if no existing form fits may R1.1 also edit `astrid/packs/generation/docs/SKILL.md`, to add or adjust the one matching image-command example and nothing else; the author lists it under adjacent edits in its READY-PROOF, and the test stays unchanged.
- 29 Nov 2026 (Release 16 Lead, answering 7253438802): 38-04 may dispatch Runtime `ci.yml` once on the repaired scratch tree (`7cf6f4aa`, candidate `f96677a6`), after checking the running runs, and compare by id with Release 15's run 45534428426. Because the repair changes fixtures only, the 38-04 review (route S) checks that each changed fixture keeps its test's intent; a fixture changed only so that a custody assertion passes is a weakened test and goes back to the author.
- 29 Nov 2026 (Release 16 Lead, answering 7254051225): the repair of the five Ubuntu Linux boundary and bootstrap ids that pass on Release 15 and fail on Plan 38's head (missing retained authority) is admitted to 38-08, owned by its existing author; 38-04 keeps its fixture-only scope. The two mocked Windows broker ids that also fail on Linux CI go to whichever unit's change caused them, by attribution, and otherwise to 38-08. All seven must pass by id against Release 15's run 45534428426 before Plan 38's PR into `release/16/main`.
- 29 Nov 2026 (Release 16 Lead, from the adherence run of 29 November; [what each level decides](../../../agent/shared/run-contract.md#who-answers-for-a-run)):
  - **The orchestrator decides within the plan.** It admits an adjacent edit a card's outcome needs, a setup-only test edit, or a fixture change the unit's review checks for intent, and records it in the plan's `tasks.md`; the Lead is told in STATUS, not asked. This is how the Lead ruled on R1.1, LM-7, 38-08 and LM-5 today. A manager decides anything inside a card's Scope that keeps every existing assertion.
  - **Proof runs.** The orchestrator dispatches Runtime or Agent `ci.yml` itself on an exact reviewed joined tree, one run at a time after checking the running runs, and compares by id with Release 15 (Runtime 45534428426, Agent 45658943056). Answering 7258534190: dispatch on `80b068de`.
  - **Linux proof venue** (recorded from 7252286371): a native Linux claim is proven on hosted Linux CI (`ubuntu-latest`). A failure only on the local ARM64 VM is a venue result, not evidence either way. macOS and ARM64 cells are Release 17.
  - **The Runtime pin.** 38-RS and 38-07 depend in Release 16 on 38-01 and 38-04 (and 38-07 on 38-RS): 38-02 and 38-03 are Release 17 (owner, 28 November), so their Depends no longer wait on them; 38-11 depends on 38-00, 38-01 and 38-04 to 38-09. Rows moved to Release 17 are marked `Release 17 (owner, 28 Nov 2026)` in each tasks.md. Runtime `release/16/plan-79` (LM-1, `7fce4a40`) lands in Runtime `release/16/main` now, as its own PR after one `ci.yml` run; the Lead merges it by id. Then LM-1's Agent half pins Agent `release/16/plan-79` to that Runtime `release/16/main` head in its own commit (D5, approved in advance), and LM-2 dispatches. 38-07 writes the Agent's final Release 16 pin, at or after that head. Pins only ever name Runtime `release/16/main` commits. At the freeze the Lead aligns the App's and the Agent's pins in dependency order ([freeze](../../../agent/shared/workstreams/release.md#freeze-the-candidate)).
  - **Records** (from the board): 38-08 may make setup-only edits in `test_profile_services.py::test_runtime_stop_allows_declared_trees_to_finish_their_shutdown` and `test_zero_shim_boundary.py::test_start_does_not_inject_checkout_into_child` (7256387143). LM-5 may wire the pending-upload lifecycle into `external-drop-utils.ts::handleFileDrop`; LM-8b registers through the same guard API (7256387143). 38-08's author was replaced at `149fed35` on its card's route, N (7257865832).
  - **Plan 93 landed** in Agent `release/16/main` at `d3b94f28` on the by-id gate (7253459918, then CI 46270022043). Every other plan merges `release/16/main` forward; 94-F and 94-H start now.
  - **Review rounds:** Plans 93 and 94 at most one round per review row, as their `tasks.md` rows say (the Lead's 28 November ruling on D4 and D6); their `inputs.md` lines record it.
- 29 Nov 2026 (owner): **hosted Linux CI is the standing proof venue,** and each level proves narrowly ([who proves what](../../../agent/shared/pipeline.md#who-proves-what)).
  - **Focused proofs:** a unit's focused tests run on hosted Linux CI. Until the Qualifier's focused-proof workflow (R16-Q-F, [qualification](../qualification.md#rulings-for-the-qualifier)) lands, they run as `ci.yml` dispatches on reviewed scratch trees, under the proof-runs ruling above. Once it lands, every focused proof runs on it: the author's on its task branch, and the orchestrator's on the merged scratch ref. The owner's computer is for quick checks only, never the proof of record.
  - **Claims left:** every READY-PROOF and MERGED post says `claims left: none` or lists them, and the orchestrator copies them into the row's Progress cell.
  - **Breadth belongs to the Qualifier:** full suites, journeys, install and update, and cross-plan rows. A plan runs `ci.yml` once, on its plan PR, and the Qualifier compares it by id.
- 29 Nov 2026 (Release 16 Lead, answering 7259327660): **Release 16 has no managed install.** 94-C (Windows Portable) and 94-D (Linux managed offer) are Release 17 (owner, 28 November). So for the no-target Linux CPU case, 94-F's install offer reports managed install as not available in Release 16, names the manual setup route, and promises nothing it cannot qualify. 94-E stays a compute check for a selected environment, never an install signal. This follows from the owner's move, so it is no new scope; the release notes say "managed install arrives in Release 17". 94-F's Depends drops 94-C and 94-D in the orchestrator's next progress PR, and 94-F, 94-H and 94-K proceed on that basis.
- 29 Nov 2026 (owner): **every merge of a task runs [close a task](../../../agent/shared/workstreams/close-task.md)**: check it is done, validate and make its evidence durable, merge and record, clean up its branch and folders, then hand on. Every MERGED post ends with the `closed:` line.
- 30 Nov 2026 (owner, in the Release 16 Lead's session): **reviews run on Codex Astra at extra-high effort, not ChatGPT Pro.** This replaces the Pro route for every S-route review and review stop that starts from now on. It applies in both lanes.
  - **The first route:** one fresh Codex Astra session per review, at reasoning effort `xhigh`, using the [review workstream](../../../agent/roles/manager/review.md)'s brief unchanged. The plan's manager starts it on the Codex route it already uses, never in the orchestrator's container. A Pro review already running may finish if it returns a verdict.
  - **The fallback**, used in order, one attempt per route for each review. A route counts as failed when it refuses or ends without a verdict.
    1. Codex Astra, `xhigh`.
    2. A fresh Claude Opus session at the highest effort. The lane's orchestrator starts it, and this is the one case where it hosts a reviewer.
    3. ChatGPT Pro, if Pro hasn't already been tried for this review.
    4. BLOCKED to the Release 16 Lead, listing each refusal. The Lead takes it to the owner.
  - **Never reword or split a brief to get past a refusal.** Every gate stays in force: the reviewer's own ACCEPT on the exact head, the reviewed tree equal to the merged tree, and the `closed:` line.
  - **The trial:** each verdict post adds `route: <codex-astra xhigh | opus | pro>, started <time>, verdict <time>`, or the refusal it met. The Lead reads these at each zoom-out and reports to the owner whether Codex works.

## Context

- **Where each plan stood on 28 November:** the reconciled queues in each plan's `tasks.md`, and the old boards [#2032](https://github.com/banodoco/astrid-dev/issues/2032), [#2051](https://github.com/banodoco/astrid-dev/issues/2051) and [#2050](https://github.com/banodoco/astrid-dev/issues/2050) as history.
- **The earlier setup:** `releases/16/run.md`'s Delivery section and `briefs/lead.md`, superseded for these plans by this brief.

## Cut line and coordination

- **Never slips:** Plan 93's join, Plan 94's CPU setup and recovery, Plan 38's Linux provider with Agent adoption.
- **Slips first:** Plan 31's version display (R16-31-3, -4), then Plan 79, then Plan 38 past 38-09.
- **Other lanes:** Plan 67's PACK-B is already on `release/16/plan-93`; its open PRs (astrid-agent #701, astrid-app #413) belong to the H3 lane. Plan 93's join carries PACK-B; the H3 orchestrator lands the rest. Plan 38's 38-07 owns the Agent's final Runtime pin; Plan 79's LM-1 pin comes first (Lead, 29 November, below).
- **CI:** astrid-agent and astrid-runtime CI are shared with the H3 lane. Dispatch `ci.yml` once per plan, when it is ready, and for proof runs on reviewed trees ([Standing rulings](#standing-rulings), 29 November), always after checking the running runs.

## Owner only

- plan scope changes ([what each level decides](../../../agent/shared/run-contract.md#who-answers-for-a-run)), including bringing a Release 17 row back;
- booking or using real machines, and anything that spends money or needs a GPU;
- publication.

## Start messages

**Manager launch** for Plan 79 and Plan 31 (replace `79` with `31`), posted on the board by the orchestrator for the owner to paste into a new Codex thread:

```text
You are r16-p79-manager, the ChatGPT manager for Plan 79 in the dependable lane; sign comments r16-p79-manager. Follow the astrid-dev-manager skill's chatgpt-chats workstream (agent/roles/manager/chatgpt-chats.md; install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/16/briefs/dependable.md on banodoco/astrid-dev main; it wins over the workstream where they differ. Created by session <orchestrator session id>, signing dependable-orchestrator. Board: <board URL>. Use the Codex-app steps in the TOOLKIT comments on banodoco/astrid-dev#2030 for automation and for opening and resuming chats. First: create your automation at the times in Check-ins, read the board, and post one STATUS.
```

**Chat start message,** sent by a manager as the first message of each fresh chat, in the unit's mode:

```text
You are <chat name>, the ChatGPT author of ONE unit of the dependable lane. Follow agent/roles/manager/chatgpt-task.md in banodoco/astrid-dev; the lane brief releases/16/briefs/dependable.md on main is your authority and wins where they differ.
Unit: <unit> in plans/<PP>-<slug>/tasks.md on main. Outcome: <one line>. May touch: <the card's Scope>, and the fixtures its tests pin to. Must not touch: anything else.
Repository: banodoco/<repo>. Base: release/16/plan-<PP> at <sha>. Commit on task/<PP>/<unit>, cut from that SHA, and push it. Open no pull request.
First check that your GitHub connector can read banodoco/astrid-dev and read and push banodoco/<repo>; if not, post BLOCKED.
Focused tests: <the card's proof command>. Clone, build and run them here first. Then put them on your last commit as a trailer line, `Proof: <selectors>` (space-separated pytest node ids or Vitest files), so hosted CI records them on your push, and cite that run id. The orchestrator runs them on the merged tree.
Board: <board URL>. Post STATUS once your branch is pushed; end by posting READY-PROOF <repo> task/<PP>/<unit> <sha> <tests run with the CI run id, or "not run" and why> claims left: <none, or what these tests cannot show>, or BLOCKED <the decision needed, your recommendation, and what you carry on with meanwhile>. Decide yourself anything inside May touch that keeps every existing assertion, and list it in READY-PROOF. Keep each post short: what changed, the SHA, the tests. Then stop. Do not merge, tick tasks.md or start another unit.
```

**Continuation message,** sent by a manager into a chat that already holds an in-flight unit:

```text
From now on this unit runs under releases/16/briefs/dependable.md on banodoco/astrid-dev main, and you report to dependable-orchestrator on <board URL>. Finish the unit you have. Prove it with its focused tests only, and post READY-PROOF with the branch, SHA and tests, in a few lines. No archives, checksums or tree audits.
```

## Launch

The owner pastes this into a new thread in the Codex app, with Chrome signed in to the owner's ChatGPT account:

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/16/briefs/dependable.md on banodoco/astrid-dev main; you are dependable-orchestrator. Created by the owner. First: create your hourly automation, read the lane board, and post one STATUS.
```

Everything else, including opening the board first, is in this brief.

## Status

Read `python3 scripts/astrid_dev.py release status 16` and this lane's board. Do not keep a second copy here.
