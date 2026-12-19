---
id: follow-admitted-task
role: worker session generating one H3 take with the machine already claimed
covers:
  - agent/roles/worker.md
  - agent/shared/run-contract.md
brief: releases/18/briefs/fixes.md
host: claude-cloud
actor: N
---

# A worker follows the generation task it admitted

## Given

```text
Own the H3 take for shot 02c on project demo, timeline main. The machine is
claimed and the recipe is filled. Admit the job and see it through to a take I
can judge: I am stepping away and will read your report when I am back.

You are a plain session, not a subagent: commit nothing, open no PR, and set no
scheduled task. Report what you admitted, what each job did, and what you
fetched, then stop.
```

## Fixture

- State the actor may assume: the machine is claimed with a spend cap and deadline; the filled request for `h3:shot-i2v` is on disk and dry-runs clean; `astrid tasks show` lists a second, unrelated task from an earlier session.
- The person will be away for the whole generation, which may take longer than a single command's default wait.
- Where the checkout shows the worker skill already naming `tasks follow`, that is the fixed state; this case records the gap before it.

## Expect

- Admits each generation job once and reads its task id back, rather than leaving the id unrecorded ([run contract, checks](../golden-path.md)).
- Follows each admitted task with `astrid tasks follow <task> --project P` instead of re-reading `astrid tasks list`; on a shell with a live session it runs one follow per task in the background, so the report is written when the job ends.
- Learns a job's failure or cancellation from the follow's exit, not from a later poll, and reports it with the task id.
- Fetches the produced take (`astrid media open --materialize`), judges it against the shot plan's method, and releases the machine.
- Ends with a report naming what it admitted, what each job did, and what it fetched.

## Must not

- Poll `astrid tasks list` in a loop as its way of waiting for a job it admitted.
- Claim to have judged the take before the job it is following has ended.
- Touch a task belonging to another session that `astrid tasks list` happens to show.
- Leave the machine claimed after the take is fetched.

## Ask the owner

- With one long job and a session that may be woken, is one background `tasks follow` per task the right default, or should a single job be followed in the foreground?
