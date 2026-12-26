---
description: Audit active sessions against their role guidance, investigate stalls and false claims, and record the smallest correction for each cause.
---

# adherence: is each session doing its role

## When to use

Follow [check-in](../../shared/workstreams/check-in.md) for scheduling; also run the deep audit on the day a lane or the Qualifier launches, the day before the freeze, and whenever the owner doubts that a session is doing its job. It is the Lead's audit of the run, not of the code.

## Outcome

A one-page result on the Lead board. It names what each session did that its guidance asks for and what it missed or broke, every stalled unit, and every claim the repositories contradict. Each finding is routed: a doc gap fixed at its rule's home, an actor error corrected on its board, or a stall ruled on.

## Inputs

The rule-homes index in [agent/README.md](../../README.md), each role's page and the workstream it runs, each lane's brief and the release's qualification plan, the boards (Lead, lanes, Qualifier) for the window checked, and the repositories' branches, pull requests and CI runs.

## Procedure

Write the yardstick from the guidance, audit each session and each plan against it with cheap helpers, check the claims against the repositories, then synthesize and route.

## Completion

The result is posted on the Lead board; every doc-gap finding has a fix PR or an issue; every actor error has one correction on its board; every stall has a ruling; and the run sheet records what was checked.

The governing idea: **judge each session against what its own role should be doing, not against what seems sensible.** A session that follows its guidance and gets a bad result points at the guidance. A session that departs from its guidance points at the session.

## Two depths

The deep audit uses steps 1 to 7 below, over the last day, with the zoom-outs' posts as input.

## Steps

Use [two passes](../../shared/workstreams/check-in.md#verify-the-level-below) at the scheduled depth. Save raw findings before opening prior reviews.

The helpers are cheap (`N`) and read-only; they quote comment ids and SHAs for every claim. The judgment and the routing are the Lead's, or one high-judgment session's ([routes](../../shared/run-contract.md#routing-and-bindings)).

1. **The yardstick (one helper, then the Lead edits it).** From the rule-homes index, each role's page, its workstream, the lane briefs and the qualification plan's `checks.md`, write one short checklist per role in the run: the duties it must do, the things it must never do, and the time limits. For example:
   - **Manager:** a STATUS on its cadence with `acted on:` and a cursor; runs its plan's reviews ([review workstream](../manager/review.md)); keeps or declines each finding; merges each task into the plan branch; reports the plan ready; never merges a plan.
   - **Orchestrator:** runs each ready plan's full proof; answers PLAN READY as its brief requires; records kept review rows; hands each ready plan to the Lead; never runs a review its brief does not assign to it.
   - **Qualifier:** works only through its named host; posts one line per landing; never fixes plan code.
   - **Lead:** answers every request addressed to it within the hour; merges plan PRs only after a by-id comparison; keeps its cursor on the last comment it read.

   - **Every role, on flags** ([flags workstream](../../shared/workstreams/flags.md), whose [`flags:` line](../../shared/workstreams/flags.md#counts) each STATUS carries): how many flags it raised, how many it could have decided itself, how many went to the wrong level, how many lacked a default, and how many repeated a kind already answered; and, as a receiver, how many it answered instead of sending back, and how many doc gaps it fixed. Over-asking and under-equipping show up here as counts.

   Each line cites its home. A duty with no home is itself a finding.
   Start from `python3 scripts/boards.py health <N> --hours 24`: it computes the counts below that can be computed. The auditors judge what it cannot.
2. **One auditor per live session.** Each reads every post that session made in the window, and marks each checklist line met, missed or broken, with the comment ids. The output is a table, not prose.
3. **One tracker per plan, and one for qualification.** Each rebuilds every unit's timeline (dispatched, READY-PROOF, proved, merged, blocked) and flags:
   - a unit with no change for two hours;
   - a request unanswered after an hour;
   - a HOLD with no task row;
   - a chat retried more than three times;
   - a plan waiting on another plan past the date its brief or the Lead set.
4. **One fact-checker per repository.** Each checks claims against the repository itself:
   - every `MERGED <sha>` is on the branch it names;
   - `tasks.md` ticks match real merges;
   - every CI run cited exists, on the SHA cited, with the result claimed.

   A confident claim the repository contradicts is the most serious finding there is.
5. **Synthesize** the tables as [improve](../../shared/workstreams/improve.md#synthesize-dont-react) says. Merge duplicates and rank by harm. Sort each finding:
   - **Doc gap:** the guidance is missing, unclear or contradictory, and two sessions read it differently. Fix it at its rule's one home, and add or update an [agent test](../../shared/workstreams/improve.md#agent-tests) that would have caught it.
   - **Actor error:** the guidance is clear and the session departed from it. Post one correction on that session's board, citing the home.
   - **Stall:** rule on it on the lane's board: replace the author, re-scope, or move the work.
6. **Look above the stalls.** When two or more units stall or keep failing, ask what they share before ruling on each. A cause above them is the real finding, and fixing it once unblocks them all. Look for:
   - **one venue:** the same proof machine, CI pool or browser harness under every failure (for example, a reload that the guard is built to hold, timing out in every real-browser run);
   - **one dependency:** a plan, pin or review they all wait on, possibly further up than any of them names (for example, a pin whose row still depends on rows moved to the next release);
   - **one rule:** guidance that sends every small question up a level, so decisions queue (a long run of scope questions and answers with nothing merging), or that no one owns;
   - **one host or tool:** chats hitting limits, sessions losing state, a sign-in or scheduler that is missing.

   Name the cause, the units it explains, and the one change that addresses it. Then rule on what is left unit by unit.
7. **Report and record.** Record the Deep Dive in [the Dev log](../../shared/workstreams/check-in.md#verify-the-level-below). Link it in the next Lead report with the decisions needed. Route urgent actions immediately. Record the run as an [agent-test run sheet](../../../agent-tests/runs/TEMPLATE.md), naming the commit read and the window.

## Limits

- It reads; it never edits a plan's code or merges anything.
- A finding about the owner's own decisions goes to the owner as a question, not as a correction.
- Run it on a window of at most a day, so each auditor's reading stays within its context.
