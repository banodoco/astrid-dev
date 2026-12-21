# Release 17 qualification — independent interim evidence, 15 Dec 2026

Update: full Agent archives were later recovered; the complete comparison and all ID buckets are in [2026-12-15-q1-independent-ids](2026-12-15-q1-independent-ids.md). The incomplete-read section below preserves the earlier observation and is superseded by that complete comparison. Not a frozen-candidate verdict. Current Agent release head 6f8d0f18bb2a37036cb58f3a9be9e2de2e6cf505; App 7a259204c6b40a3c49e86158b8decc1e8116b5e8; Runtime 759fa41ed83e8004abd610966379a6e942902c29. App source manifest pins Agent 363f7e5d349ab6bc029d43e217f5edf60083d216 and Runtime 35a1cda7701f0b58f0bc012efaac2e80ffb4577b; these are source pins, not an observed installation.

QP-2 signed as written: https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7678099339. Reuse its served-reference limitations. QP-4 is held for frozen tuple, QP-3 readiness, venues and separate GO. Mac and Windows unqualified pending hardware.

## Q1 Agent, incomplete independent read

Current push CI https://github.com/banodoco/astrid-agent/actions/runs/49438789050 vs served Agent https://github.com/banodoco/astrid-agent/actions/runs/47052288252. GitHub connector recovered seven of eight candidate unit logs and five of eight served logs. Direct GitHub job log redirects returned Forbidden; connector transport closed for jobs 152182584232, 144066952539, 144066952627, 144066952640. A simple verbose-progress extraction found the following failure in candidate and pass in served: `tests/core/rendering/test_transport.py::test_sigint_kills_process_group_reaps_and_reraises[None]`. This is the already reopened QG-8, routed to Dependable; the [None] variant failed with RendererProtocolError. Partial logs cannot classify all new, inherited, fixed or missing IDs or substantiate a whole-run verdict; absent IDs in incomplete logs are not missing tests. Recover all jobs and run the project's full comparator before asserting totals. The Lead reported parent comparison 0 new/0 missing; this is not independently reproduced here.

QG-9: current CI [shard 5](https://github.com/banodoco/astrid-agent/actions/runs/49438789050/job/152182583932) passed `tests/test_vibecomfy_production_engine.py::test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result`; [shard 6](https://github.com/banodoco/astrid-agent/actions/runs/49438789050/job/152182584188) passed `tests/v10/test_domain_cli_projects_timelines.py::test_first_run_timeline_journey_uses_selection_recent_history_and_project_list`. The Lead's disposition closes QG-9 on watch; two passes are not proof of full comparison.

[#812](https://github.com/banodoco/astrid-agent/pull/812) merged into release/17/main at 6f8d0f18. Its targeted FX-1 selector `tests/packs/h3_av/test_native_v2_contract.py::test_v2_audio_only_fails_before_graph_composition_on_actual_video_port` passed on frozen Agent `6f8d0f18` in [Lanes shard 3](https://github.com/banodoco/astrid-agent/actions/runs/49438788982/job/152182583053); the shard itself remained red. It is not in the App's Agent source pin.

## Q1 App failure-summary comparison

Current E2E [49448469179](https://github.com/banodoco/astrid-app/actions/runs/49448469179) vs previous release-branch push [49221001621](https://github.com/banodoco/astrid-app/actions/runs/49221001621). Parsed final Playwright failure summary by exact printed project/title ID, job by job: 87 inherited, zero new, zero fixed. This is a failure-summary comparison to a previous R17 push, not a served-R16 whole-run comparison: passing/missing IDs are unverified, and identical failures are not passes. Each job's final failure IDs follow.

### Job 152215671880 vs 151428163551 — 9 inherited

- [chromium] › tests/e2e/extension-accessibility.spec.ts:114:1 › the bundled extensions expose state and retain keyboard focus through disable and re-enable
- [chromium] › tests/e2e/extension-accessibility.spec.ts:156:3 › bundled extension states remain reachable at tablet size
- [chromium] › tests/e2e/extension-accessibility.spec.ts:156:3 › bundled extension states remain reachable at phone size
- [firefox] › tests/e2e/extension-accessibility.spec.ts:114:1 › the bundled extensions expose state and retain keyboard focus through disable and re-enable
- [firefox] › tests/e2e/extension-accessibility.spec.ts:156:3 › bundled extension states remain reachable at tablet size
- [firefox] › tests/e2e/extension-accessibility.spec.ts:156:3 › bundled extension states remain reachable at phone size
- [webkit] › tests/e2e/extension-accessibility.spec.ts:114:1 › the bundled extensions expose state and retain keyboard focus through disable and re-enable
- [webkit] › tests/e2e/extension-accessibility.spec.ts:156:3 › bundled extension states remain reachable at tablet size
- [webkit] › tests/e2e/extension-accessibility.spec.ts:156:3 › bundled extension states remain reachable at phone size

### Job 152215672216 vs 151428163479 — 36 inherited

- [timeline-devices] › tests/e2e/timeline/audio-reactive-colour-export.spec.ts:229:3 › audio-reactive-colour browser export proof › loads and plays the managed source_audio asset after a user gesture
- [timeline-devices] › tests/e2e/timeline/command-outbox.spec.ts:48:1 › persists and excludes native browser command outbox claims across restart
- [timeline-devices] › tests/e2e/timeline/data-lane-viewport.spec.ts:16:1 › dense data lane paints late viewport items with bounded DOM and real geometry
- [timeline-devices] › tests/e2e/timeline/desktop-interaction.spec.ts:19:3 › timeline desktop interaction › renders and responds to mouse interaction on desktop
- [timeline-devices] › tests/e2e/timeline/editor-tour.spec.ts:232:3 › editor tour › runs the whole tour once, leaves the real editor with the composer focused, and never restarts
- [timeline-devices] › tests/e2e/timeline/editor-tour.spec.ts:323:3 › editor tour › Esc leaves mid-tour, and a reload mid-tour does not bring it back
- [timeline-devices] › tests/e2e/timeline/editor-tour.spec.ts:357:3 › editor tour › a skip at the welcome is remembered by the Runtime: with the browser flag gone, the tour stays away
- [timeline-devices] › tests/e2e/timeline/editor-tour.spec.ts:375:3 › editor tour › Settings > Replay tour runs the whole tour again, and a reload after it does not restart it
- [timeline-devices] › tests/e2e/timeline/extension-performance-budget.spec.ts:67:3 › extension performance and resource budgets › bounds startup, activation, command search, virtualization, DOM, and heap
- [timeline-devices] › tests/e2e/timeline/layout-geometry.spec.ts:261:7 › timeline layout geometry › desktop › desktop: geometry snapshot matches baseline
- [timeline-devices] › tests/e2e/timeline/layout-geometry.spec.ts:261:7 › timeline layout geometry › desktopFirstRun › desktopFirstRun: geometry snapshot matches baseline
- [timeline-devices] › tests/e2e/timeline/layout-geometry.spec.ts:261:7 › timeline layout geometry › phone › phone: geometry snapshot matches baseline
- [timeline-devices] › tests/e2e/timeline/layout-geometry.spec.ts:261:7 › timeline layout geometry › tabletPortrait › tabletPortrait: geometry snapshot matches baseline
- [timeline-devices] › tests/e2e/timeline/layout-geometry.spec.ts:261:7 › timeline layout geometry › tabletLandscape › tabletLandscape: geometry snapshot matches baseline
- [timeline-devices] › tests/e2e/timeline/phone-gestures.spec.ts:32:3 › timeline phone gestures › phone browse, Inspector and armed gestures survive real touch input
- [timeline-devices] › tests/e2e/timeline/viewing-parity/cases.ts:240:5 › ordinary media: mounted App Player versus real task export › normal App Render action downloads a valid native-size MP4 without a parity comparison
- [timeline-devices] › tests/e2e/timeline/viewing-parity/cases.ts:257:5 › ordinary media: mounted App Player versus real task export › fixture readiness seeks actual managed Player video and captures native frames without export
- [timeline-devices] › tests/e2e/timeline/viewing-parity/cases.ts:278:5 › ordinary media: mounted App Player versus real task export › compares native-size actual Player frames with decoded real CPU Remotion task output
- [timeline-devices] › tests/e2e/timeline/viewing-parity/cases.ts:288:5 › ordinary media: mounted App Player versus real task export › captures the actual Player page as one native-PTS VP8/Opus tab stream without a physical-mix claim
- [timeline-devices] › tests/e2e/timeline/viewing-parity/cases.ts:328:5 › ordinary media: mounted App Player versus real task export › picture-only one-host patch is reported as a mismatch after the full passing baseline
- [timeline-devices] › tests/e2e/timeline/viewing-parity/cases.ts:240:5 › ordinary media: mounted App Player versus real task export › normal App Render action downloads a valid native-size MP4 without a parity comparison
- [timeline-devices] › tests/e2e/timeline/viewing-parity/cases.ts:257:5 › ordinary media: mounted App Player versus real task export › fixture readiness seeks actual managed Player video and captures native frames without export
- [timeline-devices] › tests/e2e/timeline/viewing-parity/cases.ts:278:5 › ordinary media: mounted App Player versus real task export › compares native-size actual Player frames with decoded real CPU Remotion task output
- [timeline-devices] › tests/e2e/timeline/viewing-parity/cases.ts:288:5 › ordinary media: mounted App Player versus real task export › captures the actual Player page as one native-PTS VP8/Opus tab stream without a physical-mix claim
- [timeline-devices] › tests/e2e/timeline/viewing-parity/cases.ts:328:5 › ordinary media: mounted App Player versus real task export › picture-only one-host patch is reported as a mismatch after the full passing baseline
- [timeline-devices] › tests/e2e/timeline/seeded-preview-samples.spec.ts:21:3 › seeded browser preview samples › asserts eight distinct observed frames across zoom and blend boundaries
- [timeline-devices] › tests/e2e/timeline/shell-responsive-overflow.spec.ts:42:5 › desktop › keeps composed editor shell inside the desktop viewport
- [timeline-devices] › tests/e2e/timeline/shell-responsive-overflow.spec.ts:42:5 › tablet-portrait › keeps composed editor shell inside the tablet-portrait viewport
- [timeline-devices] › tests/e2e/timeline/shell-responsive-overflow.spec.ts:42:5 › phone › keeps composed editor shell inside the phone viewport
- [timeline-devices] › tests/e2e/timeline/tablet-gestures.spec.ts:41:5 › timeline tablet gestures (portrait) › tablet portrait: Inspector, armed gestures and drag under touch
- [timeline-devices] › tests/e2e/timeline/tablet-gestures.spec.ts:41:5 › timeline tablet gestures (landscape) › tablet landscape: Inspector, armed gestures and drag under touch
- [timeline-devices] › tests/e2e/timeline/toolbar-reachable.spec.ts:27:5 › condensed desktop › starts with the right panel closed, so the preview and the timeline are reachable
- [timeline-devices] › tests/e2e/timeline/toolbar-reachable.spec.ts:27:5 › phone › starts with the right panel closed, so the preview and the timeline are reachable
- [timeline-devices] › tests/e2e/timeline/toolbar-reachable.spec.ts:89:5 › thumb bar on phone › thumb bar reachable without scrolling
- [timeline-devices] › tests/e2e/timeline/toolbar-reachable.spec.ts:89:5 › thumb bar on tablet portrait › thumb bar reachable without scrolling
- [timeline-devices] › tests/e2e/timeline/toolbar-reachable.spec.ts:89:5 › thumb bar on tablet landscape › thumb bar reachable without scrolling

### Job 152215672312 vs 151428163314 — 3 inherited

- [timeline-chrome-export] › tests/e2e/timeline/audio-reactive-colour-export.spec.ts:304:3 › audio-reactive-colour browser export proof › renders the pinned Astrid marker fixture with exact decoded frame boundaries @chrome-h264
- [timeline-chrome-export] › tests/e2e/timeline/audio-reactive-colour-export.spec.ts:412:3 › audio-reactive-colour browser export proof › keeps marker frames clip-relative when the colour clip starts after a global gap @chrome-h264
- [timeline-chrome-export] › tests/e2e/timeline/preview-scrub-evidence.spec.ts:231:3 › preview scrubbing pixel evidence › correlates cold/repeat, drag, pause, and replacement seeks with real pixels @chrome-h264

### Job 152215672322 vs 151428163341 — 32 inherited

- [chromium-desktop] › tests/e2e/extension-harness.spec.ts:273:3 › Extension Harness — Integrated Manager Cycle › disable/enable persists and re-renders installed-extension activation without page refresh
- [chromium-desktop] › tests/e2e/production-widget-scope.spec.ts:53:1 › production Gallery refuses to add a route-project item to a dialog of another project
- [chromium-desktop] › tests/e2e/production-widget-scope.spec.ts:64:17 › production Gallery targets selected dialog in the same project and captures pending load
- [chromium-desktop] › tests/e2e/production-widget-scope.spec.ts:89:2 › production Tasks selects dialog query and captured managed-output action (same project)
- [chromium-desktop] › tests/e2e/production-widget-scope.spec.ts:89:2 › production Tasks selects dialog query and captured managed-output action (different project)
- [chromium-desktop] › tests/e2e/production-widget-scope.spec.ts:111:1 › production Tasks recovers same admitted task after Widgets and editor close/reopen with background completion
- [chromium-desktop] › tests/e2e/public-astrid-integrated.spec.ts:124:1 › A04/A05/A06/A07/A08 daylight palettes, resize, disclosure and live motion
- [chromium-desktop] › tests/e2e/video-editor-instance-lifecycle.spec.ts:6:1 › full and dialog editor lifetimes keep independent roots, commands, selection and renderers
- [chromium-desktop] › tests/e2e/video-editor-workflow-parity.spec.ts:27:1 › full/dialog save, reopen, canonical import, selected agent CAS and host Tasks recovery share authorities
- [chromium-desktop] › tests/e2e/video-editor-workflow-parity.spec.ts:133:1 › the explicitly supported local browser renderer exports real media from the same editor
- [chromium-condensed] › tests/e2e/extension-harness.spec.ts:273:3 › Extension Harness — Integrated Manager Cycle › disable/enable persists and re-renders installed-extension activation without page refresh
- [chromium-condensed] › tests/e2e/public-astrid-integrated.spec.ts:124:1 › A04/A05/A06/A07/A08 daylight palettes, resize, disclosure and live motion
- [chromium-condensed] › tests/e2e/public-astrid-vision-content.spec.ts:393:1 › project goals respect the responsive line budget and fade the overflow line
- [chromium-condensed] › tests/e2e/public-astrid-vision-hierarchy.spec.ts:175:1 › principle cards use four reserved sigil colors, tinted panels and border-only hover feedback
- [chromium-condensed] › tests/e2e/public-astrid-vision-hierarchy.spec.ts:381:1 › aspiration hover animates only its arrow without underlining the title
- [chromium-condensed] › tests/e2e/public-astrid-vision-hierarchy.spec.ts:435:1 › every joined principle, including interior cards without physical left borders, gains a full hover box
- [chromium-condensed] › tests/e2e/public-astrid-vision-sigils-nav.spec.ts:52:1 › each principle animates a different part of its sigil on hover and respects reduced motion
- [chromium-condensed] › tests/e2e/public-astrid-vision-sigils-nav.spec.ts:73:1 › technical wrangling takes three seconds to resolve and one second to return
- [chromium-condensed] › tests/e2e/public-astrid-vision-sigils-nav.spec.ts:354:1 › principle sigils use softer faded page colors while their readable cue stays solid
- [chromium-condensed] › tests/e2e/video-editor-workflow-parity.spec.ts:27:1 › full/dialog save, reopen, canonical import, selected agent CAS and host Tasks recovery share authorities
- [chromium-condensed] › tests/e2e/video-editor-workflow-parity.spec.ts:133:1 › the explicitly supported local browser renderer exports real media from the same editor
- [chromium-mobile] › tests/e2e/extension-harness.spec.ts:273:3 › Extension Harness — Integrated Manager Cycle › disable/enable persists and re-renders installed-extension activation without page refresh
- [chromium-mobile] › tests/e2e/public-astrid-integrated.spec.ts:124:1 › A04/A05/A06/A07/A08 daylight palettes, resize, disclosure and live motion
- [chromium-mobile] › tests/e2e/public-astrid-vision-content.spec.ts:393:1 › project goals respect the responsive line budget and fade the overflow line
- [chromium-mobile] › tests/e2e/public-astrid-vision-hierarchy.spec.ts:175:1 › principle cards use four reserved sigil colors, tinted panels and border-only hover feedback
- [chromium-mobile] › tests/e2e/public-astrid-vision-hierarchy.spec.ts:381:1 › aspiration hover animates only its arrow without underlining the title
- [chromium-mobile] › tests/e2e/public-astrid-vision-hierarchy.spec.ts:435:1 › every joined principle, including interior cards without physical left borders, gains a full hover box
- [chromium-mobile] › tests/e2e/public-astrid-vision-sigils-nav.spec.ts:52:1 › each principle animates a different part of its sigil on hover and respects reduced motion
- [chromium-mobile] › tests/e2e/public-astrid-vision-sigils-nav.spec.ts:73:1 › technical wrangling takes three seconds to resolve and one second to return
- [chromium-mobile] › tests/e2e/public-astrid-vision-sigils-nav.spec.ts:354:1 › principle sigils use softer faded page colors while their readable cue stays solid
- [chromium-mobile] › tests/e2e/video-editor-workflow-parity.spec.ts:27:1 › full/dialog save, reopen, canonical import, selected agent CAS and host Tasks recovery share authorities
- [chromium-mobile] › tests/e2e/video-editor-workflow-parity.spec.ts:133:1 › the explicitly supported local browser renderer exports real media from the same editor

### Job 152215672347 vs 151428163065 — 1 inherited

- [chromium-visual] › tests/e2e/extension-visual-regression.spec.ts:154:5 › desktop composed timeline › matches the composed extension timeline at desktop size

### Job 152215672360 vs 151428163423 — 6 inherited

- [chrome-stable] › tests/e2e/extension-cross-browser.spec.ts:76:1 › combined extension surfaces compose and expose keyboard semantics
- [chrome-stable] › tests/e2e/extension-cross-browser.spec.ts:97:1 › combined extension controls remain visible and operable at phone width
- [firefox] › tests/e2e/extension-cross-browser.spec.ts:76:1 › combined extension surfaces compose and expose keyboard semantics
- [firefox] › tests/e2e/extension-cross-browser.spec.ts:97:1 › combined extension controls remain visible and operable at phone width
- [webkit] › tests/e2e/extension-cross-browser.spec.ts:76:1 › combined extension surfaces compose and expose keyboard semantics
- [webkit] › tests/e2e/extension-cross-browser.spec.ts:97:1 › combined extension controls remain visible and operable at phone width

Current App Tests [49448469193](https://github.com/banodoco/astrid-app/actions/runs/49448469193) and prior [49221001619](https://github.com/banodoco/astrid-app/actions/runs/49221001619) each report `src/integrations/runtime/workflowPins.test.ts > App workflows pin the Agent and Runtime from the install manifest > no workflow hard-codes a 40-character SHA`. This is inherited from the preceding push; full passing/missing-ID equivalence is not established. Current App [Lanes 49448469108](https://github.com/banodoco/astrid-app/actions/runs/49448469108) has all five jobs successful, including quick-journey. This is hosted interim evidence, not installed frozen proof.

## QP-3 readiness and next proof

- Q1: incomplete; Qualifier to recover missing complete job logs and compare exact current heads against signed reference and approved stand-ins; list each new, inherited, fixed and missing ID. Recheck heads and release PRs.
- Q2/Q3: CPU evidence recorded; installed fresh install, update, rollback, re-update and removal are not run on the frozen tuple. Lead names venues and GO; Qualifier executes authorized proof on exact bytes. Mac/Windows owner names machines; remain unqualified pending native.
- Q4: source pack pins are not installed generation/output proof. Qualifier needs exact tuple and installed receipt.
- Q5: real editing, save/reopen and large-project proof open; Qualifier maps landed claims and runs exact-candidate proof; large-media route remains unqualified.
- Q6: 36 timeline and 3 export failures on current vs previous App push match by ID; real-project render/export remains unrun. Qualifier must reconcile their cut/served history and exact-candidate result; owning product manager diagnoses actionable regressions.
- Q7: eight inherited witness reds recorded in 13 Dec evidence; current exact-head classification and frozen recovery receipt missing. Qualifier rechecks; owning lane handles product defects.
- Q8: N/A to this release as recorded in checks.
- Q9: code-path evidence and four historical inherited failures; live paid/GPU safety unqualified. Qualifier maps no-spend witnesses to named risks; no paid run.
- Q10: joined end-to-end journey unrun; quick-journey passed on interim App. Lead freeze/venues/GO and Qualifier exact-tuple receipts needed.
- Q11: QP-2 readback retained, final identity and owner exact-SHA GO outstanding. Lead/owner decide; Qualifier independently reads final bytes.
- Q12: no prior-release speed comparison; Qualifier records limit and candidate measurement when authorized.

Source: https://github.com/banodoco/astrid-dev/blob/main/plans/124-release-17-qualification/checks.md and https://github.com/banodoco/astrid-dev/blob/main/releases/17/evidence/qualification/qp3-verdict-lines-2026-12-13.md. Prior results are historical; no new run or spend was initiated.

## App comparison with cut stand-in

Current E2E [49448469179](https://github.com/banodoco/astrid-app/actions/runs/49448469179) vs [cut E2E 47132893920](https://github.com/banodoco/astrid-app/actions/runs/47132893920): final failure-summary sets show 87 inherited and zero new failure titles. Sixteen cut failure titles are absent from the current failure summary, listed below. A separate current-job read mapped all 16 identities to revised line numbers. Six hover/tablet passes are inferred from inclusion and the complete 601-passed/32-failed/zero-skips job because the dot reporter does not enumerate successes; ten capture cases also have PNG artifacts after their assertions. The spec remained selected on both projects: two hover-only tests per project used a desktop pointer profile, while the tablet test and five capture states per project remained touch. Ten capture artifacts were produced. The job had 601 passed, 32 failed and no skips. This hosted emulation does not prove a native device. Cut is an approved stand-in, not an observed served App run.

- [chromium-condensed] › tests/e2e/public-astrid-vision-roadmap.spec.ts:34:1 › releases lead into their milestone, with compact hover and keyboard details
- [chromium-condensed] › tests/e2e/public-astrid-vision-roadmap.spec.ts:136:1 › scrolling a long release list stays stable when release hover details change
- [chromium-condensed] › tests/e2e/public-astrid-vision-roadmap.spec.ts:220:1 › tablet exposes an explicit horizontal scroll control and keeps cards inside the viewport
- [chromium-condensed] › tests/e2e/public-astrid-vision-roadmap.spec.ts:241:3 › capture real Vision roadmap: release-group
- [chromium-condensed] › tests/e2e/public-astrid-vision-roadmap.spec.ts:241:3 › capture real Vision roadmap: release-drilldown
- [chromium-condensed] › tests/e2e/public-astrid-vision-roadmap.spec.ts:241:3 › capture real Vision roadmap: milestone
- [chromium-condensed] › tests/e2e/public-astrid-vision-roadmap.spec.ts:241:3 › capture real Vision roadmap: individual-release
- [chromium-condensed] › tests/e2e/public-astrid-vision-roadmap.spec.ts:241:3 › capture real Vision roadmap: future-milestone
- [chromium-mobile] › tests/e2e/public-astrid-vision-roadmap.spec.ts:34:1 › releases lead into their milestone, with compact hover and keyboard details
- [chromium-mobile] › tests/e2e/public-astrid-vision-roadmap.spec.ts:136:1 › scrolling a long release list stays stable when release hover details change
- [chromium-mobile] › tests/e2e/public-astrid-vision-roadmap.spec.ts:220:1 › tablet exposes an explicit horizontal scroll control and keeps cards inside the viewport
- [chromium-mobile] › tests/e2e/public-astrid-vision-roadmap.spec.ts:241:3 › capture real Vision roadmap: release-group
- [chromium-mobile] › tests/e2e/public-astrid-vision-roadmap.spec.ts:241:3 › capture real Vision roadmap: release-drilldown
- [chromium-mobile] › tests/e2e/public-astrid-vision-roadmap.spec.ts:241:3 › capture real Vision roadmap: milestone
- [chromium-mobile] › tests/e2e/public-astrid-vision-roadmap.spec.ts:241:3 › capture real Vision roadmap: individual-release
- [chromium-mobile] › tests/e2e/public-astrid-vision-roadmap.spec.ts:241:3 › capture real Vision roadmap: future-milestone



## Follow-up after complete archive recovery

Agent CI 49438789050 vs served 47052288252: 1 new, 982 inherited, 119 fixed, 66 missing; Lanes 49438788982 vs cut 47111121695: 0 new, 843 inherited, 12 fixed, 1 missing. Exact bucket IDs and source links are in [the independent comparison](2026-12-15-q1-independent-ids.md). All eight historic Q7 witnesses remain red and are inherited by the complete CI comparator. FX-1 `test_v2_audio_only_fails_before_graph_composition_on_actual_video_port` passed in [Lanes shard 3](https://github.com/banodoco/astrid-agent/actions/runs/49438788982/job/152182583053). This does not prove the older App pin includes it.

Of the 66 CI missing IDs, 43 exactly match the retained historical absences. Of the 23 additional IDs, the `test_preview_parser_repeated_inputs_and_no_apply` retirement was approved in [Lead ruling 7683642196](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7683642196); its replacement `test_preview_parser_repeated_inputs_and_apply_help` and Linux, Darwin and Windows `test_actual_apply_refuses_without_custody_digest_or_code_consent` parameters passed on current CI. Ten old cardinality IDs plus the placement-client refusal ID are documented as replaced for multi-sink admission in [Agent #808](https://github.com/banodoco/astrid-agent/pull/808); its two-sink admission replacement passes on current CI. This identifies the change and a witness, not a complete proof that each removed assertion has an adequate replacement. Eleven H3 reference/fixture IDs are mapped in the later Lead rulings and independently checked against the current CI witnesses; see below.

The one Lanes missing ID `test_multiple_outputs_without_filename_prefix_fail_closed` has [Lead-approved retirement and two specified replacement conditions](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7704336295). In current Lanes both `test_multiple_outputs_without_filename_prefix_attribute_each_node` and `test_ambiguous_output_producer_fails_closed` passed; source inspection against both conditions is recorded below.

[App error clusters](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7724911713) were routed to Core/Lead for diagnosis. Local `astrid_dev.py check --base origin/main --body-file` passed on the first records head; hosted checks are tracked on [PR #4832](https://github.com/banodoco/astrid-dev/pull/4832).

## Further missing-ID evidence

For the Lanes retirement, I inspected Agent `6f8d0f18` `tests/packs/vibecomfy/test_local_server_run.py`: the attribution replacement asserts producing node 3 at ordinal 1 and `second.png` at ordinal 1; the ambiguity replacement sends one descriptor under nodes 2 and 3, asserts an attribution refusal and no managed result or manifest. Both tests passed on the current Lanes run. This satisfies the two conditions of [ruling 7704336295](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7704336295) at test level.

The missing unparameterized `test_skill_guards_reject_bad_prose` was split into 16 parameterized cases covering eight negative controls in two contexts; all 16 passed in the current Agent CI. Source inspection confirms the old eight controls are included. The two missing `test_continuation_host_lock_provenance_preserves_graph_and_absent_entry_admission` cases have current renamed counterparts, both passing, but the missing-lock branch changed from admitting an absent entry to refusing a missing destination before preparation. This is a semantic change, not a pure rename; the Lead's explicit ruling and mapping are recorded below. The remaining H3 IDs and owner request are on [#3900](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7725057332).

## Lead rulings and independently checked replacements

The 11 #808 cardinality and placement IDs remain missing in the raw comparison. Their assertion retirement was explicitly approved in [Lead ruling 7701928039](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7701928039), answering the [exact 11-ID request](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7701893910). This includes the missing/malformed companion parser and former mixed fixture; equivalent coverage is not claimed. All ten new E8 IDs passed in current Agent CI 49438789050: six selector cases, the two-output placement-store witness, the two-sink managed-publication witness, and both undeclared-extra-output refusal cases. The placement witness stops at store lookup.

The 11 H3 missing IDs remain absent in the raw comparison. Their individual mappings, supported by 47 distinct current CI passing IDs, were independently checked against [Lead answer 7725202435](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7725202435). They comprise seven REF-1 IDs (16 supporting passes), one LF-9 ID (13), two R1.1 IDs (2), and one CC-18 ID (16). Relevant authority includes [REF-1 approval](https://github.com/banodoco/astrid-dev/issues/2824#issuecomment-7672502480), [LF-9 ledger](https://github.com/banodoco/astrid-dev/issues/2824#issuecomment-7651242347), and [R1.1 ruling](https://github.com/banodoco/astrid-dev/issues/2824#issuecomment-7582670254) and [acceptance](https://github.com/banodoco/astrid-dev/issues/2824#issuecomment-7584141562). This mapping does not change the raw missing count or establish a frozen-candidate pass.

The Lanes replacement source was inspected: node 3 and second.png are tied to ordinal 1 in the attribution case; the ambiguity case uses one descriptor under two node IDs and requires refusal with no result or manifest. Both replacement cases passed on the current Lanes run, satisfying the source-level conditions of [ruling 7704336295](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7704336295).

## App roadmap outcome reconciliation

The 16 cut failure identities listed above map to revised line numbers in current [App E2E job 152215672322](https://github.com/banodoco/astrid-app/actions/runs/49448469179/job/152215672322). Six hover/tablet passes are inferred from selection and the complete job results: the dot reporter does not list successes individually. Ten capture cases also have PNG artifacts produced after their assertions; see [detailed read](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7725277120). Both condensed and mobile projects selected the spec. Two hover-only tests per project used a desktop pointer profile; the tablet test and five capture states per project remained touch. Ten capture artifacts were produced. The job recorded 601 passed, 32 failed and no skips. These are hosted emulation results, not native Mac or Windows qualification. The failure-summary comparison remains separate from full passing/missing-ID equivalence.
