# Release 16 qualification

**Project:** Release 16 qualification

**Goal:** Release 16's candidate is checked against its bar on real installed builds, and the owner holds a one-page, evidence-backed verdict against Release 15 before deciding to ship.

**Status:** active

**Owner:** The Release 16 Qualifier, session `session_011EzfW1rnjNYwXyeXnWgUW5` (signs `r16-qualifier`), board [#2235](https://github.com/banodoco/astrid-dev/issues/2235), restarted by the owner on 30 November 2026

**Estimate:** About 4 calendar days to the verdict: row 4 and row 1b by Tue 1 Dec, the dry run Wed 2 Dec, Phase 1 on Thu 3 Dec after the freeze, the verdict that evening.

**Waiting on:** the Thu 3 Dec freeze for Phase 1 and for the row 2e GPU run (the owner saves a RunPod credential then); the Lead's by-id gate for row 4's landing.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-001 — Reliability isn't proven across supported setups](../../vision/gaps/F-001-platform-reliability.md) (primary): the bar is the proof that a release works on a real install. F-001's route does not name this plan, so there is no `Contributes to closure` line.

**Template:** qualification

## Outcome and scope

This plan is the first [qualification plan](../../agent/shared/glossary.md). Its [board](checks.md) holds Release 16's Tier 1 bar: the checks that block shipping, each with its state and evidence. The plan's outcome is that every Tier 1 row is closed by evidence on the frozen candidate, or named as a limit the Lead recommends and the owner accepts or rejects.

Included:
- the bar, the Release 15 reference, the checklist (rows 1a to 7), the Tier 2 and Tier 3 rows, the claims and the support matrix, all in [checks.md](checks.md);
- building the `new` rows: row 3 (update and rollback; landed), row 4 (Agent writes open in the App), row 1b's App per-test comparison, and row 2e's one GPU run;
- the Wed 2 Dec dry run of the whole checklist and the Thu 3 Dec Phase 1 on the frozen heads, with the verdict.

Out of scope:
- fixing plan code: a failure goes to that lane's board;
- Desktop, Windows and macOS real-machine cells, which are Release 17;
- publishing, paid runs, GPU use beyond the one approved run, the owner's machine, install and media, and changes to the bar, which the owner reserves.

## Existing work and decision

This plan reuses the [release qualification workstream](../../agent/shared/workstreams/release-qualification.md), the `qualification` template (`templates/project/qualification/`, with its `checks.md` board), the existing install and update harness (astrid-agent `4d9d06e9`), and the project template seam that Plans 95 and 112 built for `sweep` and `speed`. Release 16's qualification ran as one page, `releases/16/qualification.md`, until the owner made qualification a normal project type on 30 November 2026 and converted it here; nothing was lost, and the page is retired.

The evidence and the owner's decisions are in [inputs](inputs.md).

## Sequence and readiness

1. **Before the freeze** ([tasks](tasks.md)): finish row 4's harness and land it through the Lead's by-id gate; close row 1's App per-test comparison or propose a named limit by 18:00Z Tue 1 Dec; prepare row 2e with no pod started.
2. **The dry run, Wed 2 Dec:** every row once on the then-current `release/16/main` tuple, each reported ready, failing or missing by 18:00Z.
3. **Phase 1, Thu 3 Dec, from the freeze (08:00Z):** every row on the frozen heads, timing-sensitive rows twice, then the one-page verdict to the Lead that evening.

The Qualifier runs nothing broad on moving code before the dry run. Recording this plan authorizes nothing beyond the owner's decisions in `inputs.md` ([run contract](../../agent/shared/run-contract.md#scope-source-identity-and-state)).

## Interfaces and handoff

**Consumes:**
- `release/16/main` in astrid-agent, astrid-runtime, astrid-app and VibeComfy, and the frozen heads at the freeze;
- Release 15's published heads and reference sets, at the revisions in [checks.md](checks.md#previous-release-reference);
- each plan's `claims left:` at its PR into `release/16/main`.

**Produces:**
- a closed row, a named limit, or a failing id for each check, on [checks.md](checks.md);
- evidence under `releases/16/evidence/` (`reference-r15/`, `qualification-<sha8>/`);
- the one-page verdict in [checks.md](checks.md#verdict).

## Completion

The plan is complete when every Tier 1 row is `passed` on the frozen candidate or is a named limit the owner has accepted, Tier 2 rows are passed or listed as known issues, and the verdict is written and held by the Lead.

The negative cases:
- a row closed without evidence, or on an interim tuple, does not count;
- an inherited failure is not a new failure, and a missing test id is red until explained;
- a limit the Lead has not recommended and the owner has not accepted is an open claim, not a pass.
