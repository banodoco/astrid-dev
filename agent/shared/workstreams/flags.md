---
description: Raise a question or blocker to the level that owns it, with everything needed to answer it once; and, on receiving one, ask why it arrived before answering, so the guidance improves instead of the same question returning.
---

# flags: raising and answering them

## When to use

Every time a session sends a REQUEST, BLOCKED or question up a level, or receives one: a worker to its manager, a manager to its orchestrator, an orchestrator to the Lead, the Lead or Qualifier to the owner. It applies at every level, in every lane.

## Outcome

Each flag reaches the level that owns its decision, is answered once, and the answer is recorded where it covers every case of its kind. A flag that should not have been needed fixes the guidance that made it necessary.

## Inputs

The flag itself; the sender's role page, brief and card; the run contract's [who answers for a run](../run-contract.md#who-answers-for-a-run) and [rulings homes](../run-contract.md#coordination-boards-and-check-ins); the brief's Owner only list; and the earlier flags on the same board.

## Procedure

The sender checks it is theirs to raise and writes it whole; the receiver checks it is theirs to answer, asks why it arrived, then answers once at the right home.

## Completion

The flag has one answer, linked from the sender's next STATUS; the answer is recorded at its home; and any guidance gap it revealed has a fix PR or an issue.

The governing idea: **a flag is a symptom.** Answer the question, and also ask why it had to be asked. Most flags that should not exist come from guidance that did not equip the sender, or that sends every small decision up a level.

## Raising a flag

1. **Is it mine to decide?** If my card, brief or role lets me decide it, I decide it and record it in my READY-PROOF or STATUS. That includes supporting edits needed for my outcome within the assigned repository and explicit limits that keep every existing assertion, and anything my brief's Standing rulings already cover. Asking for permission I already have is the commonest wasted flag.
2. **Is this the level that owns it?** The run contract's [what each level decides](../run-contract.md#who-answers-for-a-run) is the one table.
   - A real conflict with another writer, a changed assertion or fixture, a contract question inside the plan, or a proof run goes to the orchestrator in a lane, or to the plan's manager outside one.
   - Landing order, a dependency or pin between plans, the proof venue, or a cross-lane question goes to the Lead, addressed by its board name (`release-<N>-lead`).
   - Only plan scope, or what is on the brief's Owner only list or the run contract's stop-and-ask list (publication, money, access, credentials, anything irreversible), goes to the owner.
   - Never skip a level, except for something only the owner can do.
3. **Write it whole, once.** [Post on the recipient’s GitHub issue and follow the reply there](check-in.md#coordinate-on-github). Give:
   - the decision needed;
   - the options;
   - my recommendation and why;
   - **what I will do if nobody answers, and by when**;
   - what is blocked meanwhile, and what I carry on with.

   For a shell-capable recorded plan role filing on its plan's manager board, use `submit blocked` or `submit request` with the complete board document (see [workflow commands](../../../docs/workflow-transitions.md)); record in-scope decisions via `submit status` or `submit ready-proof` as appropriate. ChatGPT workers post the same documents directly. For flags routed to a different board (for example the Lead's or lane board), or a message type not supported by `submit`, use the existing board procedure; never redirect a flag merely to fit the CLI. A flag with a default never stalls the run: when its time passes unanswered, the sender applies the default and records it at the answer's home as `(default, <date>)`.
4. **Before calling something a code failure, check the venue.** If it fails only on one machine, CI pool or harness, say so: that is a different flag, about the venue.

## Answering a flag

1. **Is it mine?** If the sender could have decided it, send it back with the rule that lets them, and do not decide it for them. If it belongs to another level, re-route it and say where it should have gone.
2. **Were they equipped?** Find the guidance they would have needed.
   - **Missing or unclear:** that is a doc gap. Answer this flag, then fix the rule at its one home ([rule homes](../../README.md)), so the whole kind of question stops.
   - **Clear:** point to it.
3. **Already permitted?** If they asked for permission their card, brief or role already gives, say so and cite where.
4. **Answer once, at the right home.** A conditional ruling ("if X, do A; otherwise B") covers more than one case. Record it where its reach belongs: the brief's Standing rulings, the plan's `tasks.md`, or the skill. Then reply to the original flag with a DECISION linking it. Send any distinct implementation requests to the responsible roles on their boards.
5. **Look at the pattern.** If this is the second flag of a kind, or several failures share a machine, a dependency, a rule or a tool, find what they share and fix that. The [adherence workstream](../../roles/leader/adherence.md#steps) step "Look above the stalls" lists where to look.
6. **Never leave a flag unanswered.** Answer each flag by your next check-in, sooner if it says it can't wait an hour. At each check-in, list every flag addressed to you since the last one, under any name your board uses for you, and confirm each has an answer. Your cursor is the last comment you read, never your own post.

## Counts

Every STATUS from a Lead, orchestrator, manager or the Qualifier carries one line:

```text
flags: raised <n> (<n> up a level, <n> to the owner), answered <n>, sent back <n>, doc gaps fixed <n>
```

Count since the last STATUS. "Sent back" is a flag returned because the sender could decide it. The [adherence workstream](../../roles/leader/adherence.md#steps) reads these counts.

## Limits

- This page covers how a flag travels. What each level may decide is in the [run contract](../run-contract.md#who-answers-for-a-run), each role's page and each brief.
- A safety, permission or proof rule never bends to a flag's default: those wait for their owner.
