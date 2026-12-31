# Release 22 · Scope evidence and lane rehearsal

31 Dec 2026 · [Master page](../../../22.md) · [Brief](../../briefs/cloud-activation.md) · [Handoff](../../handoff.md) · [Qualification](../../qualification.md)

**Tier 3.** This release changes authority across repositories and the full set of release claims. The [seven lenses](../../../../agent/shared/workstreams/sense-check.md#the-seven-lenses) apply. The first independent source review returned **HOLD** on the inherited draft. The [fresh convergence verdict](#fresh-convergence-verdict) accepts the corrected proposal for owner review. No operational readiness is implied.

## Intake

[Strategy](../../../../strategy.md) sets the milestone. The 0.4 minor directly targets [F-006](../../../../vision/gaps/F-006-fully-hosted-workspace.md). The [local-first principle](../../../../vision/principles/local-first-cloud-capable.md) requires an actual choice. Keep local-only use, a visible transfer decision, editable export and restored local ownership. No gap closes on placement parity alone.

No moved entries or release-tagged issue rows appeared in the release views after `scripts/release_issues.py 22`. No separate sweep is justified by that intake. [Open PR snapshot](prs.md) covers 125 proposals, including older-release work. Refresh at opening and freeze. [Lane options](https://github.com/banodoco/astrid-dev/issues/6897#issuecomment-8264518136) record the delegated grouping and the alternatives.

## Source comparison

Inspection only. R18 (0.1.2) is the published reference in [Publication](../../../18.md#publication) and App main's `public/install-manifest.json`. R19 is open and unpublished. Its App tree still points at an earlier install manifest, so that checkout cannot identify the served update baseline. R20 is a draft with [preparation work](https://github.com/banodoco/astrid-dev/pull/6300). Consult [the R20 Lead](https://github.com/banodoco/astrid-dev/issues/5819) and [the initiative board](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8264484817) for concurrent work.

| Repository | Published R18 source | Inspected main | Inspected release/19/main |
| --- | --- | --- | --- |
| astrid-runtime | `319f9492eb8ce8237cd335e706cad25509489fe3` | `bf2ee05eafed234a94e75b0b94f0549181bfb75c` | `5b6dbea4bcf18cd07d29d19625676019fb46e385` |
| astrid-agent | `3e5ee204d16b82057cf71b2476a3193448f96b43` | `2f46c6bb8d357d283bc7e41340f4efec865c4f9f` | `ffe5dcab4058388848b3b6169434a2758b4d0d2c` |
| astrid-app | `787d6f0ca109762384a478ea66fac0c8ac219dfb` | `fcbaec4fff91e7783064570d19d80219508d1899` | `8bcbb517ddc3092100bc94669a348291ddb83e41` |
| astrid-dev | Records | `b0ff7534e9c47cb4a0f51588792b57bbefedae4a` | Read release records on main |

**Plan findings and dispositions.** [Plan 105](../../../../plans/105-one-local-cloud-runtime/evidence/r22-scope.md) · [Plan 26](../../../../plans/26-fully-hosted-v2/evidence/r22-scope.md). References in each note point to the inspected heads. Accept the path, order, scope, evidence and review-limit corrections there. The proposed card counts include review rows. No product work is marked done. Treat the [148a](../../../../plans/148-personal-cloud-workspaces/plan.md) synthetic fixtures as inputs when available. They supply no published integration, spending permission or dependency on PC-4 or PC-6.

[Plan 25](../../../../plans/25-cloud-assist-v1/tasks.md) moved from [R18](../../../18/briefs/portable-generation.md) to [R19](../../../19.md). Agent [#1065](https://github.com/banodoco/astrid-agent/pull/1065) at `6fc4b509cec184b2b1ed3ab6ccba88d78280aac4` is in the inspected R19 head. See `tests/core/execution/test_remote_step.py:177,245` and `tests/integrations/` cases `test_managed_service_cpu.py:326,349`, `test_rented_render_cpu.py:261,310,331` and `test_local_cloud_roundtrip.py:248,300,378`. They cover controlled delegation and local custody. They supply no live billing, durable hosting or browser proof.

R22 Lead verifies the actual published Plan 25 execution and return receipts at C26-01. Use 100 NF-3 roles and NF-5 vectors at LC-1 and 103's signed core at LC-3. Obtain all four accepted interface versions and negative cases from R21. The Lead records the accepted LC-2 and RS1 contract for C26-03 and the landed 105 role manifest and receipts for C26-04. Reuse 130 AOT-FC as the canonical format. A Python launch import remaining in the RunPod path needs reconciliation with the public replacement before packaging.

Runtime `runtime_protocol/service.py:9832` can replay local settlement only. Compare the uncertain provider outcome in Agent `astrid/packs/runpod/h3_release.py:202,223`. The admission decision at C26-04 needs a durable provider lookup or idempotency key and must retain the reservation until the response is reconciled.

### Version alignment

The inspection heads **do not form an installable set**. App `runtime.lock.json:63` and Agent `runtime.lock.json:71` and `astrid/resources/runtime.lock.json:71` select `63bd750a4c9dd7624aef9f5b986366f552131c59`. App `src/integrations/runtime/generated-contract-metadata.ts:6` expects `3b296494…` and `contract-metadata.test.ts:13–15` checks that digest. The inspected Runtime `runtime_protocol/contract_metadata.py:5` exposes `5ccd314a…`.

Plan 105 records the accepted Runtime commit, signed artifact and schema digest, then refreshes both Agent locks and installer, then App lock and generated metadata from the same source. Test handshake and rejection of the old digest, package a clean install and verify the identity the App observes. The Lead owns final manifest alignment and any publication request. Repeat affected checks on each changed pin.

LC-1 checks that 103 resolved the Python caller inventory, including the RunPod path. At LC-3 update the aligned set, then replay both role journeys and the installer before LC-5 hands off to 26. C26-04 repeats the sequence if service integration changes the API. No new worker path may import retired private Python authority.

## Lane rehearsal

**Proposal under review.** On the corrected records `python3 scripts/astrid_dev.py release status 22 --cards` shows 105 with 7 open rows and 26 with 8. All are queued. For the first admission and controller responsibilities use [the handoff](../../handoff.md#orchestrator). The single supervised dispatcher can admit independent work after its approved first pass.

A local client could silently save the only copy while remote execution and sign-in both appear healthy. With loopback blocked on a clean device, the orchestrator creates a film, loses a reply, signs out and resumes on another device. Compare the same project, media, edit history and single billed effect. Deny a second account, then restore and edit offline. The Qualifier repeats on the frozen deployment.

1. **Surviving files and authority.** 103 retains storage, event, auth and process authority. 105 owns the native placement and worker manifest, RunPod boundary, lease and verification. 26 owns App sign-in, project creation, media access, account adapters and recovery. Serialize shared manifest and permission changes through 105. Do not fork the scheduler, keep a private Python launcher or add a second writer. Test conditional writes by epoch, authenticated ranges, backup key separation and deletion.
2. **Remove 26.** After valid admission, LC-1 through LC-5 and R can prove two placements with one core under their own prerequisites. Only a reduced placement claim could ship by owner decision. Without 105, C26-01, C26-02 and policy review can proceed. C26-03 needs the accepted placement contract and RS1. C26-06 can test recovery after C26-03 independently. C26-04 needs landed 105. Join the rendered project with recovery before R. Without 103, read-only mapping can continue but the launch gate stays closed.
3. **Change a pin.** No release or plan heads exist yet. A changed grant or manifest reopens the LC-2 contract check and the affected C26 storage, cost and recovery checks. Reconcile ancestry and rerun after forward-merge. The 104 provider handoff adds no independent activation dependency.
4. **Last HOLD or venue missing.** The lane fixes bounded findings under the rule below. If a browser, real provider or recovery venue is unavailable, exercise isolated roles and failure cases. Hold affected claims. Without billing and isolation evidence, the full hosted release stays blocked.

**Review and capacity.** Apply [the review procedure](../../../../agent/roles/manager/review.md). Within the limit use fresh review. At the limit merge each kept blocking fix with proof and replay `review verdict` using the original document and recorded round. No extra review runs. Unresolved findings go to the Lead and owner. Keep unrelated passes moving. Missing mandatory hardware, cross-repository proof or a full suite holds the affected claim. Stagger CI and isolate measurements on a quiet machine. Do not silently substitute CPU or a different tuple.

**Rehearsal boundary.** With all four clones, `scripts/release_branches.py freshness 22` checked zero open plan heads. `intersections 22` with forecast scopes compared zero pairs. Both reported four unverified repositories because `release/22/main` is absent. The path analysis above is a forecast. Repeat on actual heads with per-plan diffs, ancestry checks, merge simulation and behavioral proof. The three product refs match the landing policy under `--match-only`. Matching a name does not install protection. Verify the ruleset, broker, trusted publisher and real shadow result per repository on Day 0.

**First-message rehearsal.** With the gate closed for an hour, the appointed Lead can compare sources and reply in chat for relay by the initiative lead to [#6897](https://github.com/banodoco/astrid-dev/issues/6897). An orientation reader of [#6899](https://github.com/banodoco/astrid-dev/issues/6899) returns the assignment and waits. Neither starts a timer or worker. If the incumbent has a verified wake, preserve it. For an unreachable host reconcile custody before transfer. At launch require the actual parent wake and a distinct first worker receipt. A failed pass requires holder and log reconciliation, a repeated card failure goes to the owning Lead with evidence. Rehearse the final messages again against actual controllers before delivery.

## Browser walkthrough

31 Dec 2026 · Current product UX (lens 4), on the inspected R19 App. Build an archived copy with `npm ci --ignore-scripts` and `npm run build:hosted`. Serve the built assets to fresh Chromium 156.0.8078.79 contexts via Playwright at a synthetic HTTPS origin. Intercept all external requests, including the loopback health endpoint. No account or real data was used.

- `/tools/video-editor` opened the Lantern Valley guided demo. Its welcome text explicitly describes a replay with no generation.
- `?connect=1` and `?entry=editor` led to “Connect to Astrid on this computer”. Pressing Connect attempted `127.0.0.1:17340/api/runtime/v1/health`. With no local Runtime, the user stayed at local-network permission instructions. [Observed screen after Connect](connection-baseline.png).
- The build passed its remote-host check. Five Vitest files passed, 88 tests in total. These cover `WelcomeConnection`, its same-origin variant, `CreateProjectModal`, `useProjectCRUD.local-workspace` and `useAgentSession`. The tests use doubles and the agent-session suite reported project-element warnings. They do not prove an installed or cross-device journey.

For C26-05 make the hosted path reachable without the local permission prompt. Exercise project creation, an agent instruction, generation, editing and rendering in a clean browser with the local door blocked. Retain the local connection choice. Prove persistence from a second device and an editable local exit. The current connection failure does not establish any hosted result.

## Independent scope review

**GPT-6.3 Astra Max · plan_judgment · 31 Dec 2026.** A fresh reviewer read [the first scope commit](https://github.com/banodoco/astrid-dev/commit/b64a10b646327e9d8ed9477cd6753ea5296727e3), the companion proposal, workstreams, strategy and product sources. **HOLD** on scope and operational rehearsal, **ACCEPT** on the one-lane grouping. The planner accepted the following corrections. Review of scope does not consume any implementation review rounds.

- **Integration.** Reserve the App branch, lock sequence, generated contract and installed replay for the producing plan. Check the mismatched inspection digests above before any handoff.
- **Parallel start.** C26-01 consumes Plan 25. Require the reviewed manifest at the first consumer, then landed 105 at C26-04. Move restore tests behind C26-03 and join on a rendered project before final review.
- **Hosted witnesses.** LC-4 covers an independent remote authority. C26-03 tests foreign ranges, cursors and revocation. C26-04 accounts for ambiguous provider acceptance. C26-05 covers import and agent direction. C26-06 protects a sibling during restore.
- **Role and run records.** Point every Run start to the prepared lane with its check-in schedule. Distinguish the PR from main, return the assessment in chat, establish parent supervision before rewriting and claiming plans, and verify issuer, generation and digest before worker admission.
- **UX and handover.** Use the live App walkthrough above as a baseline only. Rehearse the four read-only messages in the isolated agent-test checkout. The first sender flagged an ambiguous pilot link and missing proposal references in the lane orientations. Name the PR and the source of each decision explicitly.


### Sender and receiver replay

Exported [the corrected proposal](https://github.com/banodoco/astrid-dev/commit/a389a759abe013ef5125fec0ce3980928e224d24) with `python3 scripts/astrid_dev.py agent-test checkout`. Adapted the first-Lead, prepared-lane and programmatic check-in scenarios to these boards. A fresh sender read the records. A separate reader received the verbatim messages, the main records and simulated events. No worker, timer or board action ran in the exercise.

- With the gate closed for an hour the Lead and lane each returned one read-only response. The reader distinguished the verified appointment from missing host identity and the proposed start order from authority on main. The receiver recovered the R19 Plan 25 dependency and the four policy choices. It identified the signed 103 build and four versioned interfaces as missing. The main brief started with LC-1 alone. This proposal permits parallel C26-01 on its own evidence, holds C26-03 for accepted contracts and C26-04 for landed 105.
- With an unreachable predecessor the reader preserved work, reservations and controller state and required evidence of exclusive custody. On continuation the reader retained the healthy wake and cursors.
- In the simulated open shift, the reader established supervision and STATUS first, then checked bounded cards, active claims, live authority and a supervised delivery. It traced four 15-minute wakes and one hourly report, preserved supervision on a failed pass and escalated a repeated failure with the affected cards, proof, owner and deadline. Verify the actual host, run limits, current head and first receipts again at launch.

**Local validation.** The corrected scopes passed Astrid Dev and Otto checks, 133 lane tests and 24 release status tests per checkout. A separate generated-view refresh and check passed. The focused R19 App run also passed all 10 `EditorConnectionLocal.test.tsx` cases, including recovery guidance. Retain the [R19 hosted failure](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8264790482) as an upstream question. A focused local pass does not clear a full hosted suite.


### Fresh convergence verdict

**ACCEPT for owner scope review · Operational HOLD.** A second independent GPT-6.3 Astra Max reader with no prior conversation reviewed [this corrected head](https://github.com/banodoco/astrid-dev/commit/a389a759abe013ef5125fec0ce3980928e224d24) and the companion proposal on 31 Dec 2026 using `plan_judgment`, lens 6. The review found no remaining scope blockers. 105 and 26 can start their inventories independently. C26-03 consumes reviewed LC-2. C26-04 requires landed 105. Final review joins the rendered project and its editable restore. Without 26, only placement parity could be proposed for a narrower release. Adopt the reviewer clarification naming Plan 26 RS1 as the pre-data policy review. No extra round is implied.

The sender and receiver simulation above is separate from the independent scope review. Neither counts as product qualification. The owner still decides scope, opening and the lane go. The Lead must verify the live appointment and reconcile actual heads, dependencies, shared writers, protection and capacity before operation.


### Preparation board regression

[Documentation job 164220040093](https://github.com/banodoco/astrid-dev/actions/runs/53034842882/job/164220040093) failed `test_a_release_that_has_not_opened_a_board_declares_none`. The fixture at `scripts/test_otto_workspace.py:438–443` assumed this Lead board was still absent. The [shared fixture update](https://github.com/banodoco/astrid-dev/commit/46778012a76128403207bf12a9ee7ffc4e9f005b) retains the unopened cases and checks the exact board links, role and inactive state after appointment. It also exposed a real formatting bug. Otto read the entire linked sentence as the Lead. The release header now uses the canonical role token and keeps the appointment link separate. No runtime rule, approval or golden file changed.
