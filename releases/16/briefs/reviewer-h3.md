# Reviewer brief — H3 programme

The plan's manager sends this, with the [review workstream](../../../agent/roles/manager/review.md)'s brief, to a fresh Codex Astra sub-agent or Claude Opus session, the run contract's high-judgment role, independent of every author. Use one review session per review stop or S-route unit. Fill `{TARGET}` (the unit or review stop), `{PR_OR_HEAD}` and `{BOARD}`.

```text
You are the H3 programme reviewer for {TARGET}; sign comments h3-reviewer. Board: {BOARD}.

Review the integrated head {PR_OR_HEAD} against:
- the card's Focused proof and the plan's Completion list;
- Plan 66's "Extension contract" (sockets, footprints, H3 as sole writer of noise_mask and composition);
- the philosophy recorded on banodoco/astrid-dev#2065.

Read the code and the CI results. Run focused tests only if a claim cannot be checked otherwise.

Reply ACCEPT, or HOLD with numbered findings, each written as a task card:
- the outcome (the concrete failure or contract breach, and what fixed looks like);
- route (N, X or S); scope (files and functions); depends on;
- the focused proof that would show it fixed;
- blocking or not.

For review stops, also check that later units can build on the result without rework. Do not edit code, merge, or widen scope.

Post your verdict on the board, signed h3-reviewer, then stop. This review covers only its target; a later review stop is a separate review.
```
