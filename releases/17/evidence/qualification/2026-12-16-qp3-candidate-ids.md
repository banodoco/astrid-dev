# Release 17 candidate comparison by test ID · 16 December 2026

[Agent #816](https://github.com/banodoco/astrid-agent/pull/816#issuecomment-7774457249) and [App #461](https://github.com/banodoco/astrid-app/pull/461#issuecomment-7774498524) remain drafts. This comparison covers qualification staging only. The five cut heads are unchanged.

| Input | Revision |
| --- | --- |
| Agent | `4bb39aa88ff51e25ed661cd4f963d134e6874b79` |
| Runtime | `759fa41ed83e8004abd610966379a6e942902c29` |
| VibeComfy | `ebce92abb03a5f669ccbaf33cb96c39528bd800d` |
| App | `7ca231ebc348ee0a6ffa24c05fffb2e2876bd4d7` |
| App parent in manifest metadata | `b46360c7332311cb0f8b8690f78ba9b9e435147b` |

## Agent

An independent reviewer replayed the [archived CI comparisons](https://github.com/banodoco/astrid-dev/issues/4857#issuecomment-7754863760) with the three exact [owner decisions](../../decisions.md). Accepted failures are counted separately. The timeout stays visible in the incomplete aggregate.

| Run | Reference | Additional failures | Inherited | Fixed | Absent | Accepted failures |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [CI](https://github.com/banodoco/astrid-agent/actions/runs/49666309112) | Cut 49438789050 | 0 | 982 | 1 | 0 | 2 |
| CI | Served 47052288252 | 0 | 982 | 119 | 66 | 2 |
| [Lanes](https://github.com/banodoco/astrid-agent/actions/runs/49666318618) | Cut 49438788982 | 0 | 843 | 0 | 0 | 1 |
| Lanes | Control 47111121695 at 6d621e40 | 0 | 843 | 12 | 1 | 1 |

All 66 served CI absences matched the [historical ledger](2026-12-15-q1-independent-ids.md) and 101 supporting cases passed. Both replacements for the retired Lanes ID passed. The Lanes control differs from the served revision.

## App

[Hosted run 49822295636](https://github.com/banodoco/astrid-app/actions/runs/49822295636) passed boundary and landing reference. Hosted release guard skipped. The local guard passed against ee1c866a. [Vitest](https://github.com/banodoco/astrid-app/actions/runs/49822295636/job/153507707293) recorded 21,780 passes and one inherited failure. The failing ID is `src/integrations/runtime/workflowPins.test.ts > App workflows pin the Agent and Runtime from the install manifest > no workflow hard-codes a 40-character SHA` at `public-vision.yml:105`.

[H3](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7775647257) and an independent reviewer compared relative file, full test name and status with multiplicity. Artifact 17011458798 yielded JSON SHA-256 `9224cfcb9584a1e5c249206956ac26b25ccaa74a86304a4768edd76e5c2c9bed`. Both that report and staging artifact 16968233390 have 21,764 distinct identities plus 17 repeats. Only a timestamp in a passing title changed.

The R16 control artifact 15574813287 returned 404. Reversing the [retained delta](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7761987715) from the staging report reconstructed 21,623 assertions. Reapplying the comparison reproduced the delta byte for byte. Against this reconstruction there were 158 additional passes, one recovered amSprite.phase case, the date change and no new failing ID.

The Vitest failure prevented both later checks on GitHub. On Linux with Node 24.22.3 and existing dependencies matching the lock, `npm run test:sdk-boundary` passed 335 cases. Six initial Node failures came from three source fetches and three unreaped process tests. With the host proxy and system CA enabled and an isolated child subreaper, unchanged `npm run test:node` passed 457, failed zero and skipped 26. The three process controls also passed on 7a259204 and ee1c866a under the same reaping policy. Hosted Node is 20.19.0. These are local supplemental checks.

## Remaining evidence

[Three host-only failures](https://github.com/banodoco/astrid-dev/issues/4867#issuecomment-7776603331) remain red. The [Linux installation check](https://github.com/banodoco/astrid-agent/actions/runs/49835906430) covers a separate path. No installed verdict, helper review, release landing, support change or publication follows from these comparisons. Reconcile affected evidence on the actual frozen revisions.
