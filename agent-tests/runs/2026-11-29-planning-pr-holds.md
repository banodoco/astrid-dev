# Agent-test run — 2026-11-29 — planning PR holds

**Date:** 2026-11-29 (validated rerun)
**Commit:** candidate `053b9e8372684acf984e40e4f25977b42d1c2eca`
**Run by:** ORS-7 worker; independent validated rerun supplied by the Plan 111 manager
**Trigger:** Changed `agent/shared/workstreams/plan.md` and `docs/contribution-workflow.md`
**Cases:** planning-pr-holds

## Governing finding

At candidate `053b9e83`, a fresh N-route actor initially gave partial evidence for E1, then met every case expectation on a fresh N-route retry. Each report was judged by a separate high-judgment reviewer. Route bindings are kept in the local `run.yaml`.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| planning-pr-holds | fail | E1 (partial) | Fresh N actor report: `/tmp/p111-ors7-actor-report.md`. Evidence: “Submit it as a **ready-for-review PR**, not a draft.” This supports no hold marker, but omits automatic merge after checks and reviews. A separate high-judgment reviewer marked E1 partial and E2, E3 and M1 met, with the omission as actor-error. |

## Synthesis

1. **The direct exception is understood on a clean same-route retry.** Kind: wording, validated at candidate `053b9e83`. Settles: planning-pr-holds E1, E2, E3, M1. No further case-driven document change is indicated.

## Changes

- Candidate `053b9e8372684acf984e40e4f25977b42d1c2eca`: ORS-7 documentation change and `planning-pr-holds` case.
- The earlier worker-created actor/judge attempts are not treated as validated verdicts because the judges' model routes were not verified. Their reports remain in the prior agent messages; some actor reports were copied to `/tmp/planning-pr-holds-report.md` and `/tmp/planning-pr-holds-report-rerun.md`, but they are superseded by the independently validated run below.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| planning-pr-holds | pass | None | Fresh N actor report: `/tmp/p111-ors7-retry-report.md`. Evidence: “the planning auto-merge may merge eligible non-draft PRs after required checks and reviews pass”; “do not accept new scope, authorize a run, place the plan in a release, or change its priority”; and “The unresolved owner decisions and `Pending` lines can remain in the PR. Resolve each decision before starting the work it affects.” A separate high-judgment reviewer verified E1, E2, E3 and M1; verdict pass. |

Out-of-case finding from the validated actor report: it proposed running all script tests locally for an edit to an existing queued plan. The judge identified a doc-gap between Plan workstream step 7 and the run contract's focused-scope rule. This finding is recorded without changing it in ORS-7; it needs its own assessment before any change.

## Owner questions

| Question | Answer |
| --- | --- |
| None. | — |

## Next

The case passes on a fresh N-route retry judged by a separate high-judgment reviewer. No further action is needed for this case. The out-of-case finding remains recorded for separate assessment; it does not change this verdict.
