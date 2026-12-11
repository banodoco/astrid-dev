---
description: The deployer's tick for normal (N) cards, run as Muse Ember workers in disposable workspaces beside the lane's ChatGPT chats. Each card gets a fresh workspace from shared base clones, runs headless, proves, posts, and is deleted.
---

# Deploy Muse Ember workers

## When to use

For an explicit [dispatcher](#dispatch-with-explicit-worker-bindings) use that section instead of the default ChatGPT routing, caps and escalation below.

At each tick of a [deployer](../deployer.md) whose lane brief has an `Ember:` line. Run it in the same tick as [Deploy ChatGPT chats](chatgpt.md): Ember takes the lane's `N` cards, and ChatGPT keeps `X`, `S` and `T` cards and every review. The model, its terms and its free window are in the [run contract](../../shared/run-contract.md#muse-ember-route-for-n) (owner, 8 Dec 2026).

Two ideas cover the cases the steps don't:
- **Only the venue changes.** An Ember worker is a holder like any chat. It is claimed with `task claim`, has a start record, posts READY-PROOF or BLOCKED on its plan board, and is accepted by `task accept`. The orchestrator can't tell the two apart except by the start record's `chat:` line.
- **Nothing outlives its card.** Each worker gets one workspace from the shared base clones, and that workspace is deleted when the card leaves the worker, whether it passed, failed, timed out or was released. The pushed task branch is the only thing kept.

## Outcome

Every READY `N` card in the lane is running in an Ember worker, and every `X`, `S` and `T` card goes through ChatGPT. No more workspaces exist on the machine than workers running.

**Two separate counts (owner, 8 Dec 2026).** ChatGPT keeps its caps unchanged: the lane's open writers, 4 new starts per tick, and the account's 9. Ember has no lane cap and no per-tick limit. Only the machine (free disk) and the API's rate limit stop it. An Ember worker never counts toward a ChatGPT cap, and a ChatGPT chat never counts toward Ember.

## Inputs

- The lane brief's `Ember: on` line. Without it, the lane runs every card in ChatGPT. A brief may add a cap (`Ember: on, at most <k> workers`) only to protect a small machine.
- The machine's Ember set-up (below), checked at the first tick.
- `task ready --lane <brief> --held` and `--free`, as in [Deploy ChatGPT chats](chatgpt.md#procedure).
- The [task start message](../manager/chatgpt-chats.md#task-start-message), filled from the card's row. It is the worker's prompt, unchanged.

## Set-up, once per machine

The details are settled on the machine that runs the deployer. Whatever they are, they must give:

1. **Muse Code** (`muse`) installed, signed in by `META_API_KEY` in the deployer's environment, in Standard mode. Never Contributor mode, where Meta trains on the code. The key never appears in a post, a prompt or a log.
2. **Base clones**, one per repository the lane's plans use, in one directory (for example `~/ember/base/<repo>`). Each is fetched at the start of every tick. They are the only long-lived copies.
3. **Shared package caches** (uv for Python, the pnpm store for Node), so a workspace links dependencies rather than downloading them again.
4. **A runner** that, given a card, does steps 3 to 5 of the procedure below and exits. It is a script in this repository with a test, and it never decides anything about the card.
5. **Separate counts in the tools.** `task ready --free` leaves holders named `-e<n>` out of every ChatGPT count (the lane's open writers, the per-tick starts and the account's 9). It admits every READY `N` card for Ember on its own `ADMIT EMBER` line, with no cap unless the brief sets one, and prints the two counts separately: `chatgpt open <m> of <cap>`, `ember running <r>`. Here `running` counts held `-e<n>` cards in open board states, including `stale` and `nudged`; it is not an operating-system process or worktree count.
6. **A dry run** of a closed `N` card on the machine before the first lane's brief gets its `Ember:` line (done 8 Dec 2026: Plan 126 TS-2, #2696 7527261406). Post the result on the deployer board to the Lead: the card, its run, and its new failures by id against the base.

## Procedure

Run this at your slot, before [Deploy ChatGPT chats](chatgpt.md) step 5, so Ember takes the `N` cards first.

1. **Read.** Run `--held` as in the ChatGPT tick's step 1. Ember holders show with `chat: ember:<run id>`.
2. **Collect finished workers.** For each worker that has exited:
   - **READY-PROOF posted:** accept it as in the ChatGPT tick's step 3.
   - **BLOCKED posted:** leave it to the orchestrator, as for a chat.
   - **Exited with no post, or over its step budget:** the worker died. Release the card with `task release ... --reason "ember worker died: <exit>"` and start it once more in Ember from the branch head the RELEASE names. After a second death, release it and start it in ChatGPT one band up, at `X`, as the [sweep rule](../manager/sweep.md) says. A card never goes back to Ember after that.

   Then delete its workspace, in all four cases.
3. **Start N cards.** Run `--free` as in the ChatGPT tick's step 5. Start an Ember worker for each `ADMIT EMBER` line: a READY card whose route is `N`, that runs on this machine and needs no browser, GPU or owner's computer.
   - Claim it with holder `<lane>-<card>-e<n>`.
   - Create a fresh workspace from the base clone: a `git worktree` on the card's task branch, or a new task branch from the plan branch.
   - Start the runner on it, with `muse exec` headless, the start message as the prompt file, and a step budget.
   - Post the start record (an ACK replying to the RESERVATION) with `chat: ember:<run id>` and `base: <full SHA>`.

   There is no Ember cap unless the brief sets one. Every `ADMIT START` line goes to ChatGPT as before, within the ChatGPT caps.
4. **The worker's own run.** The runner pushes the task branch and posts READY-PROOF or BLOCKED on the plan board, signed by its holder. It posts nothing else.
   - **Where the repository has a focused-proof workflow** (astrid-agent, astrid-runtime, astrid-app), it runs the card's named proof as a hosted run — the same proof a ChatGPT worker names — and posts the run id.
   - **In `astrid-dev` itself**, which has no workflow to dispatch, the proof is the records PR the push is opened against: the runner posts READY-PROOF only once that PR's `documentation-tests` shards are green, and names the PR number and the run ids. A skipped dispatch is never a proof success (Lead, 10 Dec 2026).
5. **Clean up.** After every worker exits, delete its worktree, its temporary files and any process it left. Then check the machine: if workspaces outnumber running workers, delete the extras, and start nothing this tick if free disk is low. Name both in your STATUS.
6. **STATUS.** Add an `ember:` line to the tick's STATUS: running workers, starts, deaths, workspaces on disk, free disk.

## Completion

Each `N` card is in a worker or back in ChatGPT after two deaths. The machine holds one workspace per running worker and none for finished ones. The STATUS has the `ember:` line.

## Limits

- **Spend:** Ember is free until 11:59pm PT on 15 Dec 2026, and billing then starts automatically. Start no Ember worker after that time without the owner's recorded go: the lane runs every card in ChatGPT until then.
- **Rate:** the API allows 150 requests and 3M tokens a minute across all lanes. If a worker is refused for rate, start nothing new this tick and post it on the deployer board.
- **Never in Ember:** `X`, `S` and `T` cards, reviews, cards that need a browser, GPU or the owner's computer, and a card that has died twice.

## Dispatch with explicit worker bindings

Apply the [run contract](../../shared/run-contract.md#dispatcher-worker-bindings) throughout. Keep the normal deployer tick and proof requirements. No browser assignment or project manager is needed.

1. **Check authority.** Require the approved running brief on main with `**Go:** Owner, ` followed by the dated decision and link, your own session on the Deployer line, an assigned signing mailbox for the orchestrator, and the Lead's [ACTIVATE](chatgpt.md#standby) addressed to you. Verify actual model access, approved terms and worker checkouts before claims. If free use has ended, hold any affected work until costs are authorised.
2. **Read** `python3 scripts/astrid_dev.py task ready --lane <brief> --held` and repeat with `--free <available Astra slots>`. The brief's writer and start limits apply to Astra. Ember has its own capacity. Handle replies first. Resume only the recorded worker, after matching holder, route, start ACK and current card. Never convert an unavailable resume into another start.
3. **Dispatch only named admissions.** Reserve the exact card once. Use the Ember steps above for `ADMIT EMBER` with holder `<lane>-<plan>-<card>-e<n>`. For `ADMIT ASTRA` use `<lane>-<plan>-<card>-a<n>`. Start one isolated Codex worker on the recorded Astra binding, with the exact branch, base, allowed paths, tests and proof destination from the [worker instructions](../worker.md). Verify the returned run and binding. Reply to the reservation with `chat: astra:<run-id>` and `base: <full SHA>`. Hold on any generic start or mismatch. Reviews require the orchestrator's separate REQUEST and a fresh read-only reviewer on the approved binding.
4. **Preserve routing.** Use the [normal acceptance checks](chatgpt.md#procedure). After two Ember deaths, preserve the pushed head and ask the orchestrator to record a justified X reroute or hold. A card still marked N never goes to another model. Escalate an unavailable worker, unsupported proof or unmapped route with the exact unblock condition.
