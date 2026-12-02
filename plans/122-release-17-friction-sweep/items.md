# Items — Release 17 friction sweep

**Standing task:** SW-1

## Intake

Original inventory: 24 open astrid-dev issues labelled `release:17`, inventory and dispositions in [triage evidence](../../releases/17/evidence/scoping/2026-12-02-issue-triage.md), 2 Dec 2026. The query is `is:issue is:open label:release:17` on astrid-dev; this is the owner-provided inventory, not a claim that the broader workstream intake has been searched. At launch reconcile other included-plan labels, new bugs/observations/usertests and friction logs. Triage source: `agent/shared/workstreams/triage.md` at the plan's recorded source SHA.


**Shipping refresh (2 Dec 2026):** [Live audit and routing](../../releases/17/evidence/scoping/2026-12-02-shipping-issue-audit.md) found 21 open tagged issues plus candidate historical and untagged reliability reports. I1 remains open but tagged Release 16; take its existing proof if it lands there, otherwise preserve the carry. Reproduce current failures first. Retain I2/I3/I4/I8 as must dispositions for advertised paths, not unconditional new edits; I5/I6/I7 remain bounded existing work and block only where a documented supported path is broken. Hardening owns the additional candidate render/start/recovery checks; Plan 38 and the saving lane own the shared contract causes, not a second implementation here. The Qualifier records the result against the final tuple.

## Check rule

As the sweep workstream. Identify an exact command and fixture on the release base and record its red result before each fix; return an unreproducible issue to triage.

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

| I9 | [#2578](https://github.com/banodoco/astrid-dev/issues/2578) | Installed browser not found with custom cache / proxy | render launch | N | Agent | Verify installed Linux render reuses the admitted browser and existing certificate policy; if R16 already fixed it, link proof; no broader env allowlist | verify-and-close or kept behavior test | yes | — | verify first |
| I10 | [#1262](https://github.com/banodoco/astrid-dev/issues/1262) | Paused seek shows black | preview correctness | N | App / Runtime | On real supported editor route paused seek shows the correct frame; rerun old fixture or close if fixed | verify-and-close or kept behavior test | yes | — | verify first |
| I11 | [#746](https://github.com/banodoco/astrid-dev/issues/746) | General product failures discovered in OpenShell | installed journey | S | Agent / Runtime | Retest the four reported paths outside the box on the exact candidate; credit existing fixes, route real generation/save/render blockers to their owner | verify-and-route; no duplicate fix | yes | — | verify first |
| I12 | [#581](https://github.com/banodoco/astrid-dev/issues/581) | Fresh installation's first generation fails without project | first creation | N | Agent / guidance | Cold user journey reaches a project and first generation using supported commands and truthful guidance, no developer workaround; no new destination system | verify-and-close or kept journey | yes | — | verify first |

### Attempts

| Item | Attempt | Route and model | Branch | Check result | Kept | Learned |
| --- | --- | --- | --- | --- | --- | --- |

## Causes

| Cause | Note | Symptoms | Parent idea | Kind | Route |
| --- | --- | --- | --- | --- | --- |
| Task recovery | [#1514](https://github.com/banodoco/astrid-dev/issues/1514) | #1472, #1473, #1474, #1475, #1502: failed or lost-lease task blocks next task, scratch/custody/queue ambiguity | Existing execution lifecycle | Reproduce and scope once | Hardening / Plan 38 overlap review, independent Qualifier checks supported recovery; no force-clear or broadened custody |
| Reopen and save recovery | [#1793](https://github.com/banodoco/astrid-dev/issues/1793), [#1521](https://github.com/banodoco/astrid-dev/issues/1521) | Large project restart refusal; #1246, #1402, #732, #1347, #2284 | Dependable save | Reproduce on integrated base | Saving Plans 63/121, hardening Plan 38 for launch seam; do not implement here |
| Render correctness | [#1469](https://github.com/banodoco/astrid-dev/issues/1469), [#1500](https://github.com/banodoco/astrid-dev/issues/1500) | Wrong preview/render revision or accepted effect fails export | Plan 87 prior proof | Reverify, then bound any remaining cause | Hardening / installed qualification; use existing Plan 87 proof |

## Later

| Entry | Evidence | Why later | Disposition at close |
| --- | --- | --- | --- |
