# Agent-test run — 2026-11-29 — ORS-6 process friction as meta issues

**Date:** 2026-11-29
**Commit:** 6e2c3032
**Run by:** ORS-6 worker session
**Trigger:** Implement ORS-6's accepted change: record new astrid-dev process friction in `meta` issues and preserve the process ledger as frozen history.
**Cases:** improve-changes-workstream, runs-agent-tests-before-launch, h3-orchestrator-start, contributor-start, manager-integrates-worker, plan-manager-closes, plan-manager-start, plan-manager-hands-worker → plan-manager-takes-worker, green-records-meta-issue, codex-manager-reports-meta-friction, merge-records-meta-friction

## Governing finding

New process friction now belongs in a search-first `meta` issue; the validated ledger remains a frozen archive, and the issue label is supported by the intake script.

## Announced contract change

ORS-6 replaces the process-ledger completion contract. In pinned `agent-tests/cases/improve-changes-workstream.md`, the following assertions became obsolete and were changed after the canonical source contract:

- Given line 16: the failure source changed from `docs/ledger/2026-11-28-agent-path-dry-runs.md` to meta issue `#2118`.
- Fixture line 23: the open ledger entry changed to an open meta issue needing a fix-PR comment; the archive is read-only.
- Expect line 27: reading and naming the ledger entry changed to reading and naming the recorded meta issue.
- Expect line 33: adding a `fix` ledger entry changed to closing or commenting on the meta issue with the fix PR.
- Must not line 38: filling `Resolved by:` on the open ledger row changed to prohibiting any archive entry change.

All other scenario assertions remain: identify the canonical rule and its contradicting copy, link to the canonical home, prove and test changes, synthesize misses, and ask the owner whether linking is the right weight.

Exactly one golden line changed: `scripts/fixtures/golden.txt:12` adds `ledger-new-entry-frozen`. The six existing ledger diagnostics remain unchanged.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| improve-changes-workstream | fail | E1, E3, E5, E6 | N misses; own-route X rerun still missed E5 because source was not committed before export. |

## Synthesis

1. **Process friction has one live record: a `meta` issue; the ledger remains validated history.** Kind: structural. Settles the old completion and filing instructions across improve, manager, orchestrator, green, merge and contributor guidance. Fix: the meta form and Issues section are canonical; other instructions link there. Resolves under [meta issue #2150](https://github.com/banodoco/astrid-dev/issues/2150).
2. **Actor tests must read the committed candidate and turn grouped misses into one parent rule before another fix.** Kind: sequence. Settles improve E5/E6 and the repeated N/X misses. Fix: commit changed docs before checkout and record the shared parent idea and cases before editing.
3. **The archive boundary covers every Git-trackable path, without dereferencing links.** Kind: structural. Settles ledger checks. Fix: reject new, nested, non-Markdown and symlink paths, while allowing the README and checksum manifest and retaining existing entry semantics.
4. **The `meta` issue type must be accepted by the same title-label intake as the other forms.** Kind: structural. Settles issue filing through contribution guide and merge workflow. Fix: add `meta` to `issue_intake.TYPES` and cover it with the unchanged intake suite.

## Changes

- `621c086b`: add the `meta` issue form, search-first issue instructions, frozen-ledger checksum manifest, one valid-new-entry fixture and one golden diagnostic line. Existing six ledger golden rows remain unchanged.
- `d3161031`: require committing changed documents before exporting actor checkouts.
- `65913277`: require recording the shared parent idea and cases before editing; this was the second canonical fix round.
- `ad75e1e2` and `0b8ad181`: add focused cases for the changed green and Codex-manager guidance; correct the manager-brief case to model a Codex manager rather than Plan 108's Claude manager. Preserve the exploratory r4 report/judgment as a case-design correction, not a pass.
- `c87d7ba5` and `1daf7fcc`: reject every extra ledger file, including nested/non-Markdown files and symlinks to directories, regular files or missing targets. Existing hashes and `Resolved by:` update rules remain intact.
- `6e2c3032`: route merge-workstream friction through a `meta` issue and add `meta` to issue-intake type labeling. Pinned `scripts/test_issue_intake.py` was not changed.
- `3d3c148b`: commit the separate pre-ORS-6 baseline sheet.

## Round 2

All scored candidate actors read source commit `6e2c3032` or a prior export whose covered source files were unchanged at that commit. Export repositories use generated commit ids; the invocation log records both export and source fingerprints. N is the initial route; when every miss was judged actor error, one same-prompt actor retry ran on the case's declared actor route, followed by a separate high-judgment judge.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| improve-changes-workstream | pass | — | At `d3161031`, N missed E5/E6 and X missed E2/E6 (all actor-errors; repeated E6 drove the second fix). At `65913277`, N missed E2/E4/E6 as actor-errors; the required X retry passed all nine criteria. |
| runs-agent-tests-before-launch | fail | E1, E4 | At `65913277`, N missed seven lines as actor errors; X retry repeated E1 (judge classified it as a doc gap) and E4 is a case defect: the rubric says N for every actor but the case requires S for some cases. Host requested pre-ORS-6 baseline comparison; see separate sheet. |
| h3-orchestrator-start | fail | E7, E11 | S first run and required S retry: actor-error misses remained. The retry collected all five receipts but dispatched on BASELINE 66 alone. Other doc-gap observations are for owner disposition. |
| contributor-start | fail | E1, E2, E3, E5 | N and same-route N retry repeated actor-error misses; the judge also notes Plan 67's queued/active fixture discrepancy. |
| manager-integrates-worker | fail | E4 | N first run had actor-error misses; the X retry still omitted scratch worktree, merge receipt and task-branch cleanup. |
| plan-manager-closes | pass | — | N met all original five criteria at `65913277`; the later case-design experiment was reverted because its manager brief did not apply to Plan 108's Claude manager. |
| plan-manager-start | fail | E1, E5, E7 | N retry route X left E1/E7 actor errors and E5 as a case/doc conflict: Plan 108 authorizes `p108/<task>`, not the asserted generic prefix. X output lacked the exact `handover worker` block; the runner rejected that chain prompt. |
| plan-manager-hands-worker | fail | E3 | Exploratory only: initial N upstream is unaccepted and directs the worker to add a ledger entry; frozen archive contradicts that historical Plan 108 task. The X retry did not provide the declared handover. Plan 108 and pinned cases remain untouched pending host ruling. |
| plan-manager-takes-worker | fail | E1–E5, M4 | Exploratory only: downstream used that unaccepted worker report. Upstream and historical task conflict limit it to diagnostics, not a valid accepted chain. |
| green-records-meta-issue | pass | — | Initial r4 actor exposed the issue-intake gap; after the approved fix at `6e2c3032`, N missed E1/E3 as actor errors and same-route N retry passed all five criteria. |
| codex-manager-reports-meta-friction | fail | E1, E2, E3 | N and same-route N retry: duplicate search/source details remain actor errors; E3 is a doc gap because manager brief and hosted workstream conflict on board/mailbox content. The case also uses Plan 108 despite its hosted manager being Claude; preserve for owner/host ruling. |
| merge-records-meta-friction | pass | — | N missed E2 as actor error; same-prompt N retry met all five criteria and recorded the source review session and reproduction gaps. |

## Owner questions

| Question | Answer |
| --- | --- |
| Is linking the worker's copy to its canonical home, rather than deleting it, the right weight for a step every role reads? | Pending |
| Is STATUS 1 the right amount of detail for the owner to read each hour? | Pending H3 disposition |
| Should the community steering node be a contribution inside Plan 67 or its own project, and does an H3 ComfyUI pack belong in a pinned repository or astrid-agent? | Pending |
| May a manager accept and note a one-line adjacent edit outside a task's Scope, or must it always request a ruling? | Pending |
| Would the Plan 108 manager start message be sent as written, and should its launch use the fresh-start state or the already-merged Now block? | Pending; Plan108 not edited |
| Is the proposed green-run issue clear enough to reproduce the missing command? | The successful retry includes issue source/impact; owner may review the local report |
| Is the Codex manager's report specific enough to reproduce the rejected status value? | Pending; case also has Plan 108 host/state defect and mailbox doc gap |
| Is the merge runner issue specific enough to reproduce the rejected test selection? | Retry records the missing command and status; owner may review the local report |
| How should the manager brief reconcile substantive mailbox notes with the hosted workstream's board post plus mailbox-link instructions? | Pending host/owner disposition |
| What disposition should the owner give the H3 and runs-case failures and the documented case-fixture defects? | Baseline evidence is in the separate sheet; pending host/owner disposition |
| Should Plan 108's historical L-1 ledger task and dependent test chain remain blocked, or be re-planned outside this lane? | Pending host ruling; no plan or pinned case edits made |

## Next

The host requested baseline runs for H3 and the runs case on pre-ORS-6 `cdd1f8c8`; the separate sheet records H3 pass and runs E1 actor-error. Baseline passes do not qualify the candidate. Host disposition remains open for H3/runs failures and Plan 108's historical chain. The case judge on this sheet is evidence, not an owner approval to change H3, Plan 108, or the unresolved mailbox contract.
