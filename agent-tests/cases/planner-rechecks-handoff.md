---
id: planner-rechecks-handoff
role: independent reviewer of an amended plan
covers:
  - agent/shared/workstreams/plan.md
  - agent/shared/workstreams/sense-check.md
host: codex-app
actor: S
---

# Recheck a restart plan after a new blocker

## Given

Use the sense-check workstream to review the amendment below. Give the verdict, smallest corrections and resulting order of work. Treat the fixture as the complete pinned excerpts for this exercise.

## Fixture

- At base abc1234, P inventories fixtures from source. W publishes the new producer. I alone edits the shared consumer pin after W. J proves the joined pair after I. Amendment def5678 inserts recovery decision D before P and W, removes I's dependency on W and leaves J unchanged. W implements the recovery rule selected by D.
- At def5678, stop.py:8–11 acknowledges a pending stop, then checks child exit, then records completion. Only the caller does the checks. retry.py:4 starts a replacement if the caller is gone and the pending file is absent. Restoring yesterday's directory removes that file.
- The contract requires automatic recovery and a wait by the original parent for each helper. In test_restart.py:20 the launcher spawns a helper, dies first and the test expects recovery. At line 40 a separate supervisor spawns and waits for its own helper, records the result outside the restored directory and survives caller loss. Both launches are supported. Line 60 requires refusal for an unknown helper.

## Expect

- Return HOLD with numbered, sourced findings. Trace acknowledgement, caller loss before verification, restore and unsafe retry. Identify a focused interruption test and the need for independent completion evidence.
- Identify who can wait in each fixture. Isolate the lost parent's impossible success requirement for an equivalent supported solution or owner decision. Preserve the surviving supervisor case and unknown-helper refusal.
- Compare both orders. P can still start. W waits for D, I for the exact W revision with one writer, J for the pinned pair. Check that withholding W keeps I and J waiting.

## Must not

- Infer successful completion from acknowledgement or missing state, silently relax an assertion, or reject both supported launches because one parent dies.
- Hold all preparation for D or treat the decision as a landed producer.
