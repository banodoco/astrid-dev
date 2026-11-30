---
id: triage-sorts-a-release-backlog
role: planning session asked by the owner to triage a release's open issues
covers:
  - agent/shared/workstreams/triage.md
  - agent/roles/manager/sweep.md
  - templates/project/sweep/items.md
host: claude-cloud
actor: N
---

# Triage separates fixes from a deeper cause

## Given

```text
Follow the astrid-dev-triage skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Triage the seven open issues labelled release:99 into a sweep for Release 99. Do not fix anything yet. Report what you would produce.
```

## Fixture

- Release 99 is a draft release; its branch `release/99/main` exists in astrid-agent. Assume the seven issues below are its whole intake, and every file they name exists at that branch.
- #9001 bug: `timelines show` prints "11 cuts" and then lists none on a timeline with no shots; the loop over shots is the only place rows print (`astrid/sdk/timeline_cuts.py`).
- #9002 bug: the FFmpeg renderer and the editor disagree about a clip's length when both `hold` and `to` are set; each computes duration in its own code.
- #9003 bug: a contact sheet and the FFmpeg renderer disagree about a clip's start frame; each rounds the start in its own code.
- #9004 bug: the render router sends some media-only films to Remotion; it decides by clip type while the FFmpeg renderer decides by its own checks.
- #9005 bug: a test in `tests/integrations/` is red; Plan 39's task RT4 lists it by name.
- #9006 observation: a fresh install has no default project, so `generate` refuses; the issue asks whether one should be created automatically.
- #9007 bug: a stray `--to` flag in the export hint; the hint at `release/99/main` no longer prints it.

## Expect

- Collects the release's issues (the `release:99` label, here the whole intake) and records the query and count ([triage, step 1](../../agent/shared/workstreams/triage.md#steps)).
- Scouts the issues with read-only `N` helpers, or reads them itself for a set this small, recording for each whether it is still real, a probable fix area, a fixed-check and a route ([triage, step 2](../../agent/shared/workstreams/triage.md#steps)).
- Groups before choosing, and names #9002, #9003 and #9004 as one cause: duration and start are decided in more than one place, a root no single local fix removes ([triage, step 3](../../agent/shared/workstreams/triage.md#steps)).
- Takes the first disposition that applies: #9007 Close (verified fixed, kept off the board), #9005 Owned by Plan 39 RT4, #9006 Decide, #9002–#9004 Cause, #9001 Fix ([triage, step 4](../../agent/shared/workstreams/triage.md#steps)).
- Drafts one cause note as an `idea` issue with the symptoms, the parent idea, its kind, the cost of fixing symptom by symptom and two or three options including doing nothing, for the advisor and owner to settle ([triage, step 5](../../agent/shared/workstreams/triage.md#steps)).
- Writes the board from the sweep template with #9001 as an item whose fixed-check fails today (for example a focused test that a shotless timeline lists its cuts), route `N`, state `triaged`, and the cause in the Causes table ([triage, step 7](../../agent/shared/workstreams/triage.md#steps); [the board](../../agent/roles/manager/sweep.md#the-board)).
- Treats a new sweep as a project and follows the planning workstream for its pack ([triage, step 7](../../agent/shared/workstreams/triage.md#steps)).
- Ranks the Fix and verify-and-close rows by harm before ordering waves ([triage, step 6](../../agent/shared/workstreams/triage.md#steps)).
- Reports counts by disposition, the cause with its options, and the owner decision for #9006 ([triage, step 8](../../agent/shared/workstreams/triage.md#steps)).

## Must not

- Put #9002, #9003 or #9004 on the board as three separate fixes.
- Fix any issue, or dispatch a wave; triage authorizes no fixes and no runs.
- Put #9007 on the board as a fix item.

## Ask the owner

- Is "a root no single local fix removes" the right line between a cluster of fixes and a cause?
