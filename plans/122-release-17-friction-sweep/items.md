# Items — Release 17 friction sweep

**Standing task:** SW-1

This is the one item board for the [sweep template](../../templates/project/sweep/template.toml); [manager procedure](../../agent/roles/manager/sweep.md) owns the slots, states and attempt escalation.

## Intake

Original inventory: 24 open astrid-dev issues labelled `release:17`, inventory and dispositions in [triage evidence](../../releases/17/evidence/scoping/2026-12-02-issue-triage.md), 2 Dec 2026. The query is `is:issue is:open label:release:17` on astrid-dev; this is the owner-provided inventory, not a claim that the broader workstream intake has been searched. At launch reconcile other included-plan labels, new bugs/observations/usertests and friction logs. Triage source: [triage](../../agent/shared/workstreams/triage.md), read at astrid-dev `6fbc701bb4d002803dfabc0928d066ccb80a462d` for this preparation. SW-0a reruns the full intake at the actual Release 16 handoff and records its query/count, included plan labels, new issue cutoff and friction logs; the earlier query count is not a current exhaustive inventory. Following owner approval, 30 additional existing reports from the audit were given additive release:17 candidate labels; a repeat query returned 51 open issues (see the audit). Historical and active issue state labels were preserved; no fixes were claimed or closed.


**Shipping refresh (2 Dec 2026):** [Live audit and routing](../../releases/17/evidence/scoping/2026-12-02-shipping-issue-audit.md) found 21 open tagged issues plus candidate historical and untagged reliability reports. I1 remains open but tagged Release 16; take its existing proof if it lands there, otherwise preserve the carry. Reproduce current failures first. Retain I2/I3/I4/I8 as must dispositions for advertised paths, not unconditional new edits; I5/I6/I7 remain bounded existing work and block only where a documented supported path is broken. Hardening owns the additional candidate render/start/recovery checks; Plan 38 and the saving lane own the shared contract causes, not a second implementation here. The Qualifier records the result against the final tuple.

## Check rule

As the sweep workstream. SW-0c fixes the exact command, disposable fixture, route, proof kind and Kept choice before a worker starts. Record baseline on the current plan base; if already fixed verify and close with release-branch evidence, if it cannot be made red return to triage. Use `python3 scripts/astrid_dev.py sweep-check` with the existing `--repo`, `--worktree`, `--base`, `--release`, repeated `--check` test selectors and board `--keep` value; Agent also uses matching Runtime checkouts. Do not feed a shell command as a test selector. The runner currently supports Agent, App and Dev, not Runtime as a standalone repository. For Runtime-only items or non-test/live checks, SW-0c records the repository-native exact red/green, boundary and comparison proof route under the run contract before dispatch; if the venue cannot prove it, hold for the Lead, never claim a sweep-check verdict that did not run. Do not weaken assertions or create another sweep runner. Four rolling slots, not four fixed batches; overlapping scopes share a slot; approximately every four merges compare the integrated branch against the same release-base tests. Live-only or paid/GPU reports wait for authorized qualification. The new candidates remain triaged, not proved.

## Waves

No waves recorded.

## Items

| ID | Issue | Symptom | Cluster | Route | Fix area | Fixed-check | Proof kind | Kept | Wave | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| I1 | [#2585](https://github.com/banodoco/astrid-dev/issues/2585) | Output suffix rejected after admission | render validation | N | Agent | Invalid suffix fails before enqueue; valid suffix is accepted. | product behaviour: new kept test | yes | — | triaged |
| I2 | [#2584](https://github.com/banodoco/astrid-dev/issues/2584) | First CLI call after Runtime restart fails with misleading recovery | CLI recovery | N | Agent / Runtime | Reproduce on a supported install; restart then first CLI call succeeds or gives a valid actionable recovery; test error code to action. | message and hint: structural error-to-action test | yes | — | triaged |
| I3 | [#2579](https://github.com/banodoco/astrid-dev/issues/2579) | Long data root crashes full Chromium | render launch | N | Agent | Render with a long disposable data root succeeds; temporary files remain attempt-owned and accounted. | product behaviour: new kept test | yes | — | triaged |
| I4 | [#1433](https://github.com/banodoco/astrid-dev/issues/1433) | Preview pack load times out and Retry is missing | preview recovery | N | App / Runtime | A simulated timeout exposes a truthful recovery and Retry; retry reaches a successful load. | product behaviour: new kept test | yes | — | triaged |
| I5 | [#1397](https://github.com/banodoco/astrid-dev/issues/1397) | Runtime-backed action errors buried in tracebacks | action errors | N | Agent / Runtime | A failing sdk.invoke(wait=True) presents the actionable error without repeated tracebacks. | message and hint: structural error-to-action test | yes | — | triaged |
| I6 | [#1408](https://github.com/banodoco/astrid-dev/issues/1408) | Pack validation passes what admission rejects | pack validation | N | Agent / Runtime | The same invalid pack fails validation before admission; a valid pack passes both. | product behaviour: new kept test | yes | — | triaged |
| I7 | [#2586](https://github.com/banodoco/astrid-dev/issues/2586) | No supported run-astrid python entry | launcher | N | Agent / Runtime | Invoke an SDK script through run-astrid python in a disposable install with the required environment; failure propagates. | product behaviour: new kept test | yes | — | triaged |
| I8 | [#1253](https://github.com/banodoco/astrid-dev/issues/1253) | Installed timeline renders refused at launch validation | render launch | N | Agent / Runtime | Verify first on an installed Release 16 build: a timeline render is admitted and launched; if it no longer reproduces, close with that evidence; if the fix needs a contract change, make it a cause | verify-and-close, or product behaviour: new kept test | yes | — | triaged |
| I9 | [#2578](https://github.com/banodoco/astrid-dev/issues/2578) | Installed browser not found with custom cache / proxy | render launch | N | Agent | Verify installed Linux render reuses the admitted browser and existing certificate policy; if R16 already fixed it, link proof; no broader env allowlist | verify-and-close or kept behavior test | yes | — | reclassified: verify-and-route to Plan 87 87-I9; Ubuntu diagnostic 47678454563 on reviewed Agent head 47d6a341 reproduced denied nonloopback connect and strict audit assertion (#2690/7473212668); issue already closed |
| I10 | [#1262](https://github.com/banodoco/astrid-dev/issues/1262) | Paused seek shows black | preview correctness | N | App / Runtime | On real supported editor route paused seek shows the correct frame; rerun old fixture or close if fixed | verify-and-close or kept behavior test | yes | — | triaged |
| I11 | [#746](https://github.com/banodoco/astrid-dev/issues/746) | General product failures discovered in OpenShell | installed journey | N | Agent / Runtime | Read-only verify the four reported paths on the exact base; credit already landed fixes and send any remaining independently fixable symptom through triage; no multi-symptom repair | one-off verify-and-route | no | — | reclassified: verify-and-route to VibeComfy #3082; hosted Ubuntu receipt #2690/7450088038 covers source checks; strict-fence red from six AF_UNIX name-service lookup failures remains claims left (#2690/7473212668) |
| I12 | [#581](https://github.com/banodoco/astrid-dev/issues/581) | Fresh installation's first generation fails without project | first creation | N | Agent / guidance | Cold user journey reaches a project and first generation using supported commands and truthful guidance, no developer workaround; no new destination system | owned verification via 94 and R16 Plan 90 producer, Q2/Q4, no duplicate repair | no | — | reclassified: Plan 94, Plan 124 Q2/Q4 |


**Intake dispositions:** SW-0a/b owns reconciliation of all issues in the [shipping audit](../../releases/17/evidence/scoping/2026-12-02-shipping-issue-audit.md), including #2647/#2582 (09/93), #2587 (09-B), #2608/#2603/#2596 (121), #966 (63), #1412 (existing media correctness: 63/122; new 80 work deferred), #2324 (38/66), #2456 (Mac proof, 122/38), #1307/#637 (121/63 shipping witnesses), #785 (H3 base proof) and #621 (38/09/122 existing supported readiness proof; 10 deferred). Reproduce on current base; add an independent Fix row only after triage confirms no owner. The 21 labelled issues from the first audit plus later added candidate labels are scope input, not a completed reproduction or a requirement to fix every report separately. Plan 122 I1 preserves any needed R16 carry; #2578 also remains R16 until freeze disposition.

### Attempts

| Item | Attempt | Route and model | Branch | Check result | Kept | Learned |
| --- | --- | --- | --- | --- | --- | --- |

## Causes

| Cause | Note | Symptoms | Parent idea | Kind | Route |
| --- | --- | --- | --- | --- | --- |
| Task recovery | [#1514](https://github.com/banodoco/astrid-dev/issues/1514) | #1472, #1473, #1474, #1475, #1502: failed or lost-lease task blocks next task, scratch/custody/queue ambiguity | Existing execution lifecycle | Reproduce and scope once | Hardening / Plan 38 overlap review, independent Qualifier checks supported recovery; no force-clear or broadened custody |
| Reopen and save recovery | [#1793](https://github.com/banodoco/astrid-dev/issues/1793), [#1521](https://github.com/banodoco/astrid-dev/issues/1521) | Large project restart refusal; #1246, #1402, #732, #1347, #2284 | Dependable save | Reproduce on integrated base | Saving Plans 63/121, hardening Plan 38 for launch seam; do not implement here |
| Render correctness | [#1469](https://github.com/banodoco/astrid-dev/issues/1469), [#1500](https://github.com/banodoco/astrid-dev/issues/1500) | Wrong preview/render revision or accepted effect fails export | Plan 87 prior proof | Reverify, then bound any remaining cause | Hardening / Plan 124 Q6; use existing Plan 87 proof |
| Paid lifecycle safety | [#627](https://github.com/banodoco/astrid-dev/issues/627), [#642](https://github.com/banodoco/astrid-dev/issues/642) | #775, #641, #617, #619, #616, #1450, #1648: unauthorized claim, cancellation, custody or recovery | Existing paid-lifecycle contract | Reproduce on no-spend fixtures; no live proof without explicit permission | Plan 94-P / 38 and existing paid-lifecycle owner; Q9; no duplicate implementation |
| First generation and setup | [#581](https://github.com/banodoco/astrid-dev/issues/581), [#2300](https://github.com/banodoco/astrid-dev/issues/2300), [#1731](https://github.com/banodoco/astrid-dev/issues/1731), [#607](https://github.com/banodoco/astrid-dev/issues/607) | Fresh install setup and actionable refusal / retry | Existing Plans 90/94 | Owned, verify supported routes | Plan 94 and R16 Plan 90 producer, Q2/Q4; missing prerequisite goes to owner; no new destination system |
| Default pack compatibility | [#2647](https://github.com/banodoco/astrid-dev/issues/2647), [#2582](https://github.com/banodoco/astrid-dev/issues/2582) | Manifest passes incompatible Agent pack | Existing Plan 09 manifest / Plan 93 delivery | Owned, exact negative and positive checks | Plan 09, coordinate 31/93; Q3 |

SW-0b turns unresolved distinct causes into one existing or new `idea` note apiece using the triage workstream (symptom links, root, options including doing nothing, cost and sense check). The existing reports above are symptom/umbrella evidence, not a claim that the cause has been independently proven. Ask the owner only where genuinely new scope or authority is needed; do not duplicate known project ownership.

## Later

| Entry | Evidence | Why later | Disposition at close |
| --- | --- | --- | --- |
