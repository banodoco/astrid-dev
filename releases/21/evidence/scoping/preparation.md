# Release 21 · Scope evidence and lane rehearsal

31 Dec 2026 · [Master page](../../../21.md) · [Brief](../../briefs/native-rust-runtime.md) · [Handoff](../../handoff.md) · [Qualification](../../qualification.md)

**Tier 3.** This release changes authority across repositories and the full set of release claims. The [seven lenses](../../../../agent/shared/workstreams/sense-check.md#the-seven-lenses) apply. The first independent source review returned **HOLD** on the inherited draft. The [fresh convergence verdict](#fresh-convergence-verdict) accepts the corrected proposal for owner review. No operational readiness is implied.

## Intake

[Strategy](../../../../strategy.md) sets the milestone. The generator at `scripts/views.py:95–111` groups patches under the next shipping minor. Its 0.4 list includes this patch. The authored strategy and plan targets place the work inside 0.3. Keep the patch kind and distinguish that placement from the 0.4 hosted milestone. The 0.3 patch fits [LS-006](../../../../vision/gaps/LS-006-independent-creative-foundation.md). Plan 18 tests one extension point under LS-003. The R20 cutover and this lane share the [one-writer principle](../../../../vision/principles/in-the-creators-control.md). Keep the native service independent of tools while preserving local project custody. There is no hosted workspace claim here.

No moved entries or release-tagged issue rows appeared in the release views after `scripts/release_issues.py 21`. No separate sweep is justified by that intake. [Open PR snapshot](prs.md) covers 125 proposals, including older-release work. Refresh at opening and freeze. [Lane options](https://github.com/banodoco/astrid-dev/issues/6896#issuecomment-8264516953) record the delegated grouping and the alternatives.

## Source comparison

Inspection only. R18 (0.1.2) is the published reference in [Publication](../../../18.md#publication) and App main's `public/install-manifest.json`. R19 is open and unpublished. Its App tree still points at an earlier install manifest, so that checkout cannot identify the served update baseline. R20 is a draft with [preparation work](https://github.com/banodoco/astrid-dev/pull/6300). Consult [the R20 Lead](https://github.com/banodoco/astrid-dev/issues/5819) and [the initiative board](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8264484817) for concurrent work.

| Repository | Published R18 source | Inspected main | Inspected release/19/main |
| --- | --- | --- | --- |
| astrid-runtime | `319f9492eb8ce8237cd335e706cad25509489fe3` | `bf2ee05eafed234a94e75b0b94f0549181bfb75c` | `5b6dbea4bcf18cd07d29d19625676019fb46e385` |
| astrid-agent | `3e5ee204d16b82057cf71b2476a3193448f96b43` | `2f46c6bb8d357d283bc7e41340f4efec865c4f9f` | `ffe5dcab4058388848b3b6169434a2758b4d0d2c` |
| astrid-app | `787d6f0ca109762384a478ea66fac0c8ac219dfb` | `fcbaec4fff91e7783064570d19d80219508d1899` | `8bcbb517ddc3092100bc94669a348291ddb83e41` |
| astrid-dev | Records | `b0ff7534e9c47cb4a0f51588792b57bbefedae4a` | Read release records on main |

**Plan findings and dispositions.** [Plan 103](../../../../plans/103-native-workspace-runtime/evidence/r21-scope.md) · [Plan 104](../../../../plans/104-provider-independent-agents/evidence/r21-scope.md) · [Plan 18](../../../../plans/18-timeline-editing/evidence/r21-scope.md). References in each note point to the inspected heads. Accept the path, order, scope, evidence and review-limit corrections there. The proposed card counts include review rows. No product work is marked done. Treat the [148a](../../../../plans/148-personal-cloud-workspaces/plan.md) synthetic fixtures as inputs when available. They supply no published integration, spending permission or dependency on PC-4 or PC-6.

R20 owes Plan 100 NF-5 vectors, the 102 TE-5/R kernel and commit evidence, the TE-6 retirement disposition, 130 AOT-FC format and AOT-7 disposition, and a 101 controller and installation receipt. Confirm NA-4 and NA-5 precede R against [101 tasks](../../../../plans/101-native-astrid-application/tasks.md) even where the release schedule summarizes the order differently. Verify the installed reply and inverse evidence from 102 TE-1 and the [121](../../../../plans/121-timeline-commit-contract/tasks.md) decoder gate. R19 fixtures alone cannot satisfy them.

Read the four tenant examples with the downstream Lead immediately. At opening the R21 Lead pins NF-5 and the public Runtime entry path for NR-1 and AG-1. The lane verifies the R20 engine and the registry before A0. The Lead requires 103's candidate manifest before AG-4 and before the pack replay. An isolated AG-3 adapter supplies no integration evidence.

### Version alignment

The inspection heads **do not form an installable set**. App `runtime.lock.json:63` and Agent `runtime.lock.json:71` and `astrid/resources/runtime.lock.json:71` select `63bd750a4c9dd7624aef9f5b986366f552131c59`. App `src/integrations/runtime/generated-contract-metadata.ts:6` expects `3b296494…` and `contract-metadata.test.ts:13–15` checks that digest. The inspected Runtime `runtime_protocol/contract_metadata.py:5` exposes `5ccd314a…`.

Plan 103 records the accepted Runtime commit, signed artifact and schema digest, then refreshes both Agent locks and installer, then App lock and generated metadata from the same source. Test handshake and rejection of the old digest, package a clean install and verify the identity the App observes. The Lead owns final manifest alignment and any publication request. Repeat affected checks on each changed pin.

At NR-1 inspect Agent `astrid/installer/core.py:215–225`, `astrid/installer/backend.py:1438–1445`, `astrid/packs/runpod/prepared_task.py:440,585,678` and `worker_owner.py:2232,3076`. Include the Agent journey at `astrid/core/dev/reference_realm.py:182–204,228–232`, `astrid/core/dev/journey.py:1222` and `tests/journeys/test_journey_plumbing.py:690–697`. App `src/tools/video-editor/runtime/fixtures/runtime_pack_journey.py:16–17,37–38` and `scripts/save-loop/film-builder.runtime.test.py:4–5,15` invoke Python authority. Recheck what R20 left. At NR-6 convert surviving callers and fixtures to the public contract before retirement. NR-7 owns the first aligned install. NR-8 repeats it after removal. Keep 104’s later session updates behind that boundary.

## Lane rehearsal

**Proposal under review.** On the corrected records `python3 scripts/astrid_dev.py release status 21 --cards` shows 103 with 10 open rows, 104 with 7 and 18 with 10. All are queued. For the first admission and controller responsibilities use [the handoff](../../handoff.md#orchestrator). The single supervised dispatcher can admit independent work after its approved first pass.

Each plan could pass alone while a resumed provider repeats an already committed edit after a crash. On the joined candidate, the orchestrator kills the provider after admission, interrupts the reply, restarts the service, replays the operation and checks one receipt, one edit and an exact undo in App. The Qualifier repeats on installed bits with revocation and an unrelated edit.

1. **Surviving files and authority.** 103 owns Runtime `service.py`, `store.py`, daemon, backup, adoption, watchdog and the replacement native authority. Map Agent callers to the public contract before retirement. 104 owns `astrid/chat`, the session client in App and only the session adapter on that contract. 18 owns the pack registry, rendering and `domain_timelines.py`. Reserve one writer at a time for the CLI and `cli-surface.json`. Reject private Python imports or a second writer in the joined tree.
2. **Remove 103.** After a valid start, A0 and FR-1 can run against the qualified R20 engine. FR-2 and A1–A4 follow their own guards. AG-1 and AG-2, RS1 and isolated AG-3 can continue. Hold AG-4, AG-5 and final 104 proof. Phase A could ship alone only after owner rescope and qualification. Losing 103 removes the native and downstream hosted promises. Losing 18 alone leaves 103 and 104 independent. NR-3 and NR-4 can overlap after NR-2. NR-5 needs NR-3. NR-6 joins them.
3. **Change a pin.** No release or plan heads exist yet. On a new kernel or ABI the orchestrator forward-merges the authorized base and replays 103 parity, A4 and session recovery. A changed tenant interface reopens the R22 consumers. Keep AG-1 and pack discovery eligible when their own bases still match.
4. **Last HOLD or venue missing.** The lane fixes bounded findings. Apply the review rule below. When a real provider or migration venue is missing, continue independent registry and contract tests. Hold the corresponding claim and its dependent merges. A fake adapter cannot close provider recovery.

**Review and capacity.** Apply [the review procedure](../../../../agent/roles/manager/review.md). Within the limit use fresh review. At the limit merge each kept blocking fix with proof and replay `review verdict` using the original document and recorded round. No extra review runs. Unresolved findings go to the Lead and owner. Keep unrelated passes moving. Missing mandatory hardware, cross-repository proof or a full suite holds the affected claim. Stagger CI and isolate measurements on a quiet machine. Do not silently substitute CPU or a different tuple.

**Rehearsal boundary.** With all four clones, `scripts/release_branches.py freshness 21` checked zero open plan heads. `intersections 21` with forecast scopes compared zero pairs. Both reported four unverified repositories because `release/21/main` is absent. The path analysis above is a forecast. Repeat on actual heads with per-plan diffs, ancestry checks, merge simulation and behavioral proof. The three product refs match the landing policy under `--match-only`. Matching a name does not install protection. Verify the ruleset, broker, trusted publisher and real shadow result per repository on Day 0.

**First-message rehearsal.** With the gate closed for an hour, the appointed Lead can compare sources and reply in chat for relay by the initiative lead to [#6896](https://github.com/banodoco/astrid-dev/issues/6896). An orientation reader of [#6898](https://github.com/banodoco/astrid-dev/issues/6898) returns the assignment and waits. Neither starts a timer or worker. If the incumbent has a verified wake, preserve it. For an unreachable host reconcile custody before transfer. At launch require the actual parent wake and a distinct first worker receipt. A failed pass requires holder and log reconciliation, a repeated card failure goes to the owning Lead with evidence. Rehearse the final messages again against actual controllers before delivery.

## Browser walkthrough

31 Dec 2026 · Current product UX (lens 4), on the inspected R19 App. Build an archived copy with `npm ci --ignore-scripts` and `npm run build:hosted`. Serve the built assets to fresh Chromium 156.0.8078.79 contexts via Playwright at a synthetic HTTPS origin. Intercept all external requests, including the loopback health endpoint. No account or real data was used.

- `/tools/video-editor` opened the Lantern Valley guided demo. Its welcome text explicitly describes a replay with no generation.
- `?connect=1` and `?entry=editor` led to “Connect to Astrid on this computer”. Pressing Connect attempted `127.0.0.1:17340/api/runtime/v1/health`. With no local Runtime, the user stayed at local-network permission instructions. [Observed screen after Connect](connection-baseline.png).
- The build passed its remote-host check. Five Vitest files passed, 88 tests in total. These cover `WelcomeConnection`, its same-origin variant, `CreateProjectModal`, `useProjectCRUD.local-workspace` and `useAgentSession`. The tests use doubles and the agent-session suite reported project-element warnings. They do not prove an installed or cross-device journey.

For 103 verify that an installed native service appears through the supported entry path and reports a safe failure on an unavailable or mismatched service. For 104 make lost work, revocation and replacement visible in the same project after restart. For 18 verify the readback and history of an agent edit. No proposed native build is installed here.

## Independent scope review

**GPT-6.3 Astra Max · plan_judgment · 31 Dec 2026.** A fresh reviewer read [the first scope commit](https://github.com/banodoco/astrid-dev/commit/1997e8389e714baa0522f1529c63ed4c5515c2c6), the companion proposal, workstreams, strategy and product sources. **HOLD** on scope and operational rehearsal, **ACCEPT** on the one-lane grouping. The planner accepted the following corrections. Review of scope does not consume any implementation review rounds.

- **Integration.** Reserve the App branch, lock sequence, generated contract and installed replay for the producing plan. Check the mismatched inspection digests above before any handoff.
- **Pack producers.** Added the no-publication preview in A3, ordered A5 after its A4 templates and split FR-1 SDK work from FR-2 CLI changes. Named the 121 wire, inverse and installed receipts and 63 consumer tests. Keep A2 on hold if the acceptance guard fails.
- **Unsupported clients.** Plan 46 is queued. Plan 104 can claim only a supported operation with frontend acknowledgement. Reject anything else. Transfer or retire private installer, worker and fixture callers before removing Python authority.
- **Role and run records.** Point every Run start to the prepared lane with its check-in schedule. Distinguish the PR from main, return the assessment in chat, establish parent supervision before rewriting and claiming plans, and verify issuer, generation and digest before worker admission.
- **UX and handover.** Use the live App walkthrough above as a baseline only. Rehearse the four read-only messages in the isolated agent-test checkout. The first sender flagged an ambiguous pilot link and missing proposal references in the lane orientations. Name the PR and the source of each decision explicitly.


### Sender and receiver replay

Exported [the corrected proposal](https://github.com/banodoco/astrid-dev/commit/fdc0c12df8eb8b6263abb8ad889a3a31e909df92) with `python3 scripts/astrid_dev.py agent-test checkout`. Adapted the first-Lead, prepared-lane and programmatic check-in scenarios to these boards. A fresh sender read the records. A separate reader received the verbatim messages, the main records and simulated events. No worker, timer or board action ran in the exercise.

- With the gate closed for an hour the Lead and lane each returned one read-only response. The reader distinguished the verified appointment from missing host identity and the proposed start order from authority on main. The receiver identified NF-5 after NF-4 as the first missing R20 input, separated the AG-4 handoff, and held A2 for a disjoint acceptance race. The main brief started with interface work alone. In this proposal NR-1, AG-1 and A0 can overlap after supervised admission, with FR-1 independent of the CLI.
- With an unreachable predecessor the reader preserved work, reservations and controller state and required evidence of exclusive custody. On continuation the reader retained the healthy wake and cursors.
- In the simulated open shift, the reader established supervision and STATUS first, then checked bounded cards, active claims, live authority and a supervised delivery. It traced four 15-minute wakes and one hourly report, preserved supervision on a failed pass and escalated a repeated failure with the affected cards, proof, owner and deadline. Verify the actual host, run limits, current head and first receipts again at launch.

**Local validation.** The corrected scopes passed Astrid Dev and Otto checks, 133 lane tests and 24 release status tests per checkout. A separate generated-view refresh and check passed. The focused R19 App run also passed all 10 `EditorConnectionLocal.test.tsx` cases, including recovery guidance. Retain the [R19 hosted failure](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8264790482) as an upstream question. A focused local pass does not clear a full hosted suite.


A third reader, acting as the Lead, received the repeated A2 race failure in isolation. The simulated decision held A2/A3, kept FR-1 moving and required pins, both failed attempts and evidence of an Agent-only guard before a decision. A wider producer change goes to the owner. The lane needs `moved` without publication before clearing the hold.


### Fresh convergence verdict

**ACCEPT for owner scope review · Operational HOLD.** A second independent GPT-6.3 Astra Max reader with no prior conversation reviewed [this corrected head](https://github.com/banodoco/astrid-dev/commit/fdc0c12df8eb8b6263abb8ad889a3a31e909df92) and the companion proposal on 31 Dec 2026 using `plan_judgment`, lens 6. The review found no remaining scope blockers. One lane covers 103, 104 and 18 Phase A. The four-interface review precedes native implementation. Without 103, adapters and guarded pack work can still proceed in isolation. Keep integrated recovery and cloud claims on hold. Adopt both clarifications from the reviewer. NR-6 tests isolated callers, NR-7 owns the first aligned install and NR-8 repeats it after removal. Include the remaining Agent journey imports in the caller inventory.

The sender and receiver simulation above is separate from the independent scope review. Neither counts as product qualification. The owner still decides scope, opening and the lane go. The Lead must verify the live appointment and reconcile actual heads, dependencies, shared writers, protection and capacity before operation.


### Preparation board regression

[Documentation job 164220029753](https://github.com/banodoco/astrid-dev/actions/runs/53034838245/job/164220029753) failed `test_a_release_that_has_not_opened_a_board_declares_none`. The fixture at `scripts/test_otto_workspace.py:438–443` assumed this Lead board was still absent. The [shared fixture update](https://github.com/banodoco/astrid-dev/commit/46778012a76128403207bf12a9ee7ffc4e9f005b) retains the unopened cases and checks the exact board links, role and inactive state after appointment. It also exposed a real formatting bug. Otto read the entire linked sentence as the Lead. The release header now uses the canonical role token and keeps the appointment link separate. No runtime rule, approval or golden file changed.
