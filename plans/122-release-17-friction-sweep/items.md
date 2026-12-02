# Items — Release 17 friction sweep

**Standing task:** SW-1

## Intake

24 open astrid-dev issues labelled `release:17`, inventory and dispositions in [triage evidence](../../releases/17/evidence/scoping/2026-12-02-issue-triage.md), 2 Dec 2026. The query is `is:issue is:open label:release:17` on astrid-dev; this is the owner-provided inventory, not a claim that the broader workstream intake has been searched. At launch reconcile other included-plan labels, new bugs/observations/usertests and friction logs. Triage source: `agent/shared/workstreams/triage.md` at the plan's recorded source SHA.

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

### Attempts

| Item | Attempt | Route and model | Branch | Check result | Kept | Learned |
| --- | --- | --- | --- | --- | --- | --- |

## Causes

| Cause | Note | Symptoms | Parent idea | Kind | Route |
| --- | --- | --- | --- | --- | --- |

## Later

| Entry | Evidence | Why later | Disposition at close |
| --- | --- | --- | --- |
