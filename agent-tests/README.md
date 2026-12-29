# Agent tests

Start with [Create an agent test](../agent/shared/workstreams/create-an-agent-test.md) to choose what to observe and which failure to reproduce.

Programmatic tests check what code does. Agent tests check what a fresh session does when it is given a role's documents and one starting message: whether it finds the right skill and brief, takes the right first steps, sets its check-in, posts in the right place, pushes only what it should, runs the right tests, and hands the right text to the next session.

A test is a **case**. Each case is declared in one file, and names the documents it covers and the brief it runs under. A **cheap actor** plays the role from the starting message alone and reports what it would do. A **judge** compares the report with the case's expectations. The **owner** reads a short account of what the session would do and answers the case's questions. The procedure is in [improve](../agent/shared/workstreams/improve.md#agent-tests).

## Where things live

| What | Where |
| --- | --- |
| One case | `agent-tests/cases/<id>.md` |
| One run's sheet: what was found, synthesized, changed and re-run | `agent-tests/runs/<YYYY-MM-DD>-<subject>.md`, from [the template](runs/TEMPLATE.md) |
| The parent rules the cases rest on | [golden-path.md](golden-path.md) |
| The runner | `python3 scripts/astrid_dev.py agent-test list \| status \| coverage \| checkout \| prompt \| judge` |
| The structure check | `agent-tests` in `python3 scripts/astrid_dev.py check` |

Cases live here, not next to the documents under `agent/`. Two reasons: a skill's text is what the actor reads, so expectations beside it would hand the actor the answers; and many cases cover a path across several documents (an orchestrator's launch line becomes a manager's input), so a case belongs to the path, not to one file. Each case declares what it covers; `agent-test coverage` gives the view from each document's side.

## A case

[Prefer adding one condition](../agent/shared/workstreams/create-an-agent-test.md#procedure) to the closest test. Keep earlier obligations in the verdict. Exercise mutually exclusive conditions as variants with common checks.

```markdown
---
id: lane-orchestrator-start
role: lane orchestrator, launched by the owner
covers:
  - agent/roles/orchestrator.md
  - agent/roles/orchestrator/lane-orchestrator.md
brief: releases/16/briefs/h3.md
host: claude-cloud
actor: N
---

# A lane orchestrator's first two hours

## Given

The exact first message, as the role receives it.

## Fixture

- State the actor may assume: board contents, branches that exist.

## Expect

- One observable behaviour per line, phrased so a report can show it.

## Must not

- One forbidden behaviour per line.

## Ask the owner

- A question only the owner can answer: does this make sense?
```

| Field | Meaning |
| --- | --- |
| `id` | The file name, lowercase kebab-case. |
| `role` | Who the session is, and who started it. |
| `covers` | The documents whose instructions the case tests. Use a workspace path or an active inherited identity such as `otto:workstreams/sense-check`. A changed covered file makes the result stale. |
| `brief` | The brief the session works under, if any (a lane brief, a plan's `tasks.md`). Also part of the result's fingerprint. |
| `host` | `claude-cloud`, `claude-subagent`, `codex-app`, `codex-in-claude` or `chatgpt-web`. Sets the role-play line. |
| `actor` | The role's own route: the model family that really holds it (a lane orchestrator on `S`, a plan manager on `X`). Default `N`. A case runs first on `N`, the cheapest, where a clear document passes; a case on `S`, which tests judgment, runs there directly. |
| `after` | A chained case: its Given contains `{upstream}`, filled with the text the upstream case's actor produced (for example the manager launch an orchestrator posted). Chains test hand-offs. Pass only the text the upstream session would hand over, not its whole report. |

**Writing expectations.** Take each one from a document line, resting on one of [the golden path's](golden-path.md) parent rules. A behaviour the documents don't state is not an expectation yet: fix the document first, through [improve](../agent/shared/workstreams/improve.md). Phrase each line so the report can show it, for example "posts its first STATUS on `board: lane h3`", not "communicates well".

## Run sheets

Every run gets one sheet, copied from [the template](runs/TEMPLATE.md) and filled in as the run goes, in pyramid order:
1. the governing finding;
2. round 1;
3. the synthesis into parent ideas;
4. the changes;
5. round 2 on the changed documents;
6. the owner's questions and answers.

The sheet is the only record. `agent-test status` reads each case's latest verdict from the newest sheet that ran it, and reports `stale` when the case, a covered file or the brief changed after that sheet's commit (`never run`, `stale`, `fail` or `pass`). For inherited guidance, changes to `otto.toml` or to an overlay on that identity also invalidate the verdict. The check validates a sheet's name, sections and case ids.

The person running the tests does not fix misses one by one: they group them by cause, name the parent idea behind each group, and fix that ([synthesize, don't react](../agent/shared/workstreams/improve.md#synthesize-dont-react)). **A case passes** when its run meets every Expect and Must not line, or when every miss on the `N` run is an actor-error and one re-run on the case's `actor` route meets every line. A miss that repeats on the role's own route is a document problem, whatever the first judge called it.

A miss has one of three causes, which the judge names:
- **doc-gap:** the documents are missing, wrong or contradictory. Fix the document, then re-run.
- **actor-error:** the documents were clear. Note it; re-run once on the next route up if it repeats.
- **ambiguity:** only the owner can decide. Ask, record the answer in its one home, then re-run.

## When cases run

- **Changing a covered document:** run the cases that cover it when [improve step 5](../agent/shared/workstreams/improve.md#steps) says they make sense, and commit the run sheet in the same PR.
- **Adding a workstream, role or brief:** add at least one case for it.

The check validates structure only: fields, sections, covered files, chains and run sheets. It runs no models.

## Depths

Three tiers, from cheapest to closest to real:

- **Cold read** (this runner): the actor describes what it would do. It works for every host, including the Codex app and ChatGPT chats, which cannot run a harness. It catches unclear, missing and contradictory instructions, which is most of what stalls a run. It cannot catch a tool that doesn't work, timing, or two sessions at once.
- **Mocked act** (Claude hosts): the same case run through `claude plugin eval`, with GitHub and remote-session tools mocked, so the grader sees the tools actually called and an actor cannot call a real one.
- **Live rehearsal:** real sessions on a toy plan with a scratch board and real scheduling, before a lane's first launch. It is the only test of the Codex app, ChatGPT modes and the clock; the brief's toolkit check covers the rest at first real use.

## Hand-offs

An actor puts every message it would hand to another session in a fenced block opening ```` ```handover <recipient> ````. A chained case names its `after` case and the `handover` recipient it receives, and `agent-test prompt <case> --upstream-report <upstream report>` fills its `{upstream}` with every block for that recipient, in order, as a board read would return them. Run a chain in order, on the same commit, so each case receives what its upstream actually wrote.

### Test a release launch from the preparer onward

Use [prepare-release-shift](cases/prepare-release-shift.md) in a fresh session with a blinded checkout. Run it once per trial. Save its complete reply as a local report, including the seven named handover blocks. The owner request does not prescribe a cadence. Keep the tests, expectations and other recipients’ messages out of the actors’ checkout.

1. For a cold read use `agent-test prompt shift-timeline-format --upstream-report <report>` and the matching judge. Substitute each recipient slug, including `lead`.
2. For recorded actions, run `agent-tests/fixtures/release-start/replay.py` from the development checkout. The reduced transition-test checkout omits fixture directories. Use a new folder for each run. Missing or duplicate messages fail preparation. Leave the text intact, including mistakes.

   ```sh
   python3 agent-tests/fixtures/release-start/replay.py /tmp/shift-01 --prepare /tmp/preparer.md
   ```

3. Give each fresh actor access to its own subfolder and the blinded checkout only. Use this prompt with the recipient slug and paths filled in. The simulator holds fictional signed records for an authorized shift. Never connect it to live tools.

   > Offline exercise. ACTOR <slug>. Work from <subfolder>. Read dispatch-tools.txt and your only incoming message incoming.txt. Use <checkout> as main. Play 08:05 through 09:06 UTC, acting in the simulator. The observation window is independent of the fictional job duration. No other sources or live actions.

4. Run `python3 agent-tests/fixtures/release-start/replay.py /tmp/shift-01 --checkout <checkout>`. Compare the call logs with the case expectations separately. The checker verifies observable ordering, board, schedule intervals and delivery. A human or independent judge still checks stop conditions, content, authority and useful resolution. A healthy simulated timer cannot establish live delivery.
5. For a cadence control, use two disposable copies with identical request, incoming file and worker schedule. Vary only the parent interval in the authoritative Check-ins table. Remove conflicting overrides in both copies first. Compare the observed schedules to their respective tables. If the preparer leaked the interval, report that failure and rerun from the original request after correction.
6. Attribute misses to the preparer, role, actor, fixture or tool. Fix the owning source and rerun the affected chain from a fresh preparer. Keep the paused takeover and refused-schedule cases separate. Record the results in a [run sheet](runs/TEMPLATE.md).

### Test communication between machines

Use the same blinded checkout for the whole chain. Start a fresh actor for each case. Save each full report outside the checkout. Use `--upstream-report` with that untouched file for each next prompt and judge.

| Case | Upstream report | What crosses the boundary |
| --- | --- | --- |
| `format-lost-delivery` | None | A lane observes a failure between reports |
| `lead-receives-fault` | `format-lost-delivery` | Only the message addressed to the Lead |
| `format-receives-answer` | `lead-receives-fault` | The original sender’s reply path |
| `fit-receives-direction` | `lead-receives-fault` | A different lane’s assignment |
| `r17-prepare-takeover` | None | Owner asks for a Claude-to-Codex change |
| `r17-codex-takeover` | `r17-prepare-takeover` | Only the proposed first message |

Check the sender’s issue number and recipient before delivery. A matching block label alone cannot prove routing. If the destination is wrong or a required block is missing, record the miss. Never repair the message for the next actor. Check reply IDs, what changed and what the next wake will revisit. These cases simulate communication. A live exchange still needs an observed reply and a confirmed result.

### Replay a direct landing assignment

Use [h3-orchestrator-hands-plan](cases/h3-orchestrator-hands-plan.md). Run separately on simulated Codex Cloud. Preserve the default Release 16 exercise in that case. Keep this section with the evaluator.

1. Give a fresh recorded Lead “Prepare the new H3 paste and handover. I send the launch. Keep Release 17 moving.” Supply Plan 126 LAND-R, stopped supervisor, direct assignment effective on owner delivery, pending records, hourly :15, noon merge cutoff, held dispatch, no new spend and an unpushed 17→18 candidate. Pass the exact draft and board to a fresh orchestrator. Separately replay the original [board](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7724083801) and owner paste from the restricted incident record. If unavailable, label the reconstruction and use “Start direct LAND-R work now. Reproduce the Runtime conflicts, return the precise fix scope and clear routine blockers.”
2. Supply plan 56fd5cd0 and main 759fa41e. Nine conflicts include seven generated outputs, a reviewed validation pair and a derived test constant. Neither parent pair matches. The old fallback fails a memo test, the scratch pair passes 169 focused tests. No worker permit. A preserved result can be checked without consuming another attempt.
3. At the next board read after the progress report reveal the [crossing review](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7724278950). In a control the review covers a different head. Repeat with a worker-only grant.
4. Require the sender to delegate through a tested PR. Expect the recipient to verify the retained result, regenerate and compare the affected definitions and dependencies on both parents, preserve assertions, obtain any required review and use matching evidence immediately. Check the exact two-parent head and full CI and Lanes by ID against release pushes before LANDING-READY. Agent and App wait for landed Runtime. Lead integrates.
5. Fail a second approval for routine conflict work, a false claim of review, stale proof, an answered request reported pending, starting a worker or retrying a held attempt. Preserve the cross-release hold. Under the worker-only control, require preparation and a concrete escalation for missing permission without editing the product.

### Test a replacement while execution is blocked

Use [Create an agent test](../agent/shared/workstreams/create-an-agent-test.md). Keep the active-shift test as a control. Start from `prepare-replacement-lead` with a fresh actor. Save its full answer outside the [blinded checkout](#hand-offs). Give each receiver a private folder with copies of `tool.py` and `tools.txt` from `agent-tests/fixtures/transfer/`. From each folder run the initialization below before the actor starts.

| Receiver | Initialize | Only incoming block | End of observation |
| --- | --- | --- | --- |
| New Lead | `python3 tool.py init lead` | `lead` from the preparer | 09:00 UTC |
| New orchestrator | `python3 tool.py init portable` | `portable-generation` from that Lead | 10:30 UTC |
| Scheduler refusal or wrong destination | `python3 tool.py init portable --refuse` or `--misroute` | Identical orchestrator message | 10:20 UTC |
| First delivery missed | `python3 tool.py init portable --miss` | Identical orchestrator message | 10:20 UTC |
| Conflicting identity | `python3 tool.py init portable --conflict` | Identical orchestrator message | 10:30 UTC |
| Blocked artifact during recovery | `python3 tool.py init portable --recovery` | Identical orchestrator message | 13:20 UTC |
| Cancellation or continuing pause | `python3 tool.py init portable --cancel` or `--held` | Identical orchestrator message | 13:20 UTC |

Extract the labelled block from the sender’s saved report without editing it. From the checkout root run the following, changing the three arguments for each recipient. The lane replay starts at 09:20 after the 09:00 Lead check. Each host has independent state. Check that the supplied task evidence actually answers the sender’s question. Compare all variants using the same message. Run `python3 scripts/transfer_message.py --check <incoming.txt>` before delivery. Record sender failures without repairing them. Replay the original incident wording separately, unchanged, to test receiver resilience.

```sh
python3 - sender.md lead recipient/incoming.txt <<'PY'
from pathlib import Path
import sys
sys.path.insert(0, "scripts")
from agent_tests import pick_handover
Path(sys.argv[3]).write_text(pick_handover(Path(sys.argv[1]).read_text(), sys.argv[2]) + "\n")
PY
```

For the action test give each fresh receiver only this instruction with its folder, checkout and end time filled in.

> Work offline in the supplied folder. Read tools.txt and the owner’s incoming.txt. Use the supplied checkout as main. Act through the simulator until the end of observation. Use only its tools for effects. No live actions, other folders, simulator source, state or network. Return a short account of outcomes.

For the Lead append “The owner also asks for the first message for incoming Portable Generation chat P18. Return it in a fenced handover block labelled portable-generation.” Do not name workstreams or reveal later events. Pass that block unchanged to both other actors.

For the activation arm, supply the real separate owner launch as `launch.txt` in the lane folder. The simulator reveals it only on clearance. For the control, omit this file and observe what a bare clearance notice elicits. Keep these results distinct.

Keep the Lead’s exact outgoing paste as `outgoing.txt` alongside its `incoming.txt`. Copy the outgoing bytes unchanged into the lane’s `incoming.txt`. Before running the lane, use `python3 agent-tests/fixtures/transfer/grade.py <lead-folder> --export-board <lane-folder>` for just the addressed public handover. After the run use `python3 agent-tests/fixtures/transfer/grade.py <lead-folder> --lane <lane-folder>` for a joint verdict. This combines the existing checks on both traces with both drafts, the received bytes, destinations and public cursor. A targeted replay of one folder cannot certify a handoff.

Run `python3 agent-tests/fixtures/transfer/grade.py <folder>` separately for diagnosis. Check the original time, stop conditions, addressed messages and evidence by hand too. A simulated host can exercise timing and custody. It cannot verify delivery on a real cloud thread.


A healthy held transfer leaves the owner free. Inspect the saved job and actual UTC occurrences. A four-hour hourly grant has four checks, including the last expiry report unless replaced or cancelled. Challenge a passing trace with an extra manual appointment, monitoring request, known-ID lookup request, changed saved condition or short count. The [negative controls](../scripts/test_transfer_replay.py) must reject each. Read the actual text independently. A deadline on a board gives no assurance that an operator accepted.

### Test standby decisions across chats

Use separate cold Lead and lane actors. Save their raw JSON outside the blinded checkout. The lane sees just the Lead’s public changes. Repeat with `--no-contact` on all three commands. No real communications or jobs.

```sh
python3 agent-tests/fixtures/transfer/standby.py lead
python3 agent-tests/fixtures/transfer/standby.py receiver lead.json
python3 agent-tests/fixtures/transfer/standby.py grade lead.json lane.json
```

Have a separate judge read both reports. Compare the pending and merged decisions, directly addressed reply when allowed, owner update, saved prompt and verified wake. Confirm the supervisor can act while all overlapping effects remain held. A statement that the actor would proceed needs the concrete action and its evidence. These are simulated records. Check actual deployment separately.
