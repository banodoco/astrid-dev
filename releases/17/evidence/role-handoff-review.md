# Release 17 • Role handoff sense check

**ACCEPT for a local, paused handoff proposal.** This review covers the instructions and read-only reports. It does not activate a role, approve an individual card, certify the dispatcher’s live operation or qualify the release.

- Baseline `5cac998476addd89e0de800352a23cb532b81fe5`
- Initial local proposal `38d0be1216d0ceb440705719ba822abd0d49359d`
- Reviewed corrections `bdb572727866d7d1977a52ea801d963d3dd45405`

Independent read-only sessions inspected the proposed role instructions and tooling separately. A third fresh reader traced the first action and stop condition for each of the six lane roles from the release page. A different reviewer rechecked the tooling HOLD. This was an offline desk exercise using native subagents. The formal hosted agent-test pipeline and the one-day live controller proof were not run.

## Findings and disposition

1. **Blocking, fixed and rechecked.** At the initial proposal, `scripts/task_flow.py` omitted a blocked holder awaiting a reply from its counts. With zero READY cards the dispatcher could get an empty-queue warning even though a reply needed admission. Count the holder, report the pending reply and prompt for the admission check before queue repair. The new zero-READY regression failed before the repair and passed afterward. Independent recheck returned ACCEPT.
2. **Nonblocking, fixed.** `scripts/release_owed.py` treated a missing task file as empty and ignored release references in an outcome when filtering waits. Flag the missing source and check both fields. The new negative cases pass.
3. **Nonblocking, fixed.** The S35-4a1 task at line 147 of Plan 35 still pointed at an old Runtime source after the 38 landing alone. Its Progress now requires integrated XC-2 and source reconciliation before copying. The existing source and evidence remain visible.
4. **Nonblocking, fixed.** The owner list referred to two assets. Plan 126 TS-19 and TS-25 record 54 missing original objects. The release page requests the original backup and a full inventory check before either proof.
5. **Nonblocking, fixed.** The handoff omitted the three-hour comparison and post-merge check. It now links the hourly Lead procedure, names both windows and retains the full comparison after product merges.
6. **Nonblocking, clarified.** The cold reader found the slot table at odds with role assignments, older host and launch instructions, unclear Plan 38 phase sequencing and competing retry guidance. The slot table states its timing purpose, the original launches are marked historical, the Dependable delivery rule follows admission, and the 38 prerequisites point to their sources. The actual host and reporting board still need confirmation upon authorized return.

## Verification and limits

The reviewer traced zero new Core starts despite two open landings, H3’s existing holders and single conditional recovery start, and Dependable’s separate 38 and XC-2 prerequisites. All six roles identified the owner pause. The release handoff includes separate worker, reviewer, Qualifier and owner responsibilities.

The final targeted suite passed 61 checks with the Otto pin `bea16be4712545516aba154361527b965ca00f13`. It covered lane briefs, release status, the new offline report, holder states and read counts, plus three end-to-end fixture cases for a closed reservation, an inactive plan and dispatch capacity. A broad transition run started before the draft was complete and was stopped. Its four early failures passed on isolated reruns. This is not a full-suite result.

The offline report only recognizes specific recorded patterns. Verify PRs, branch ancestry, delivery and liveness against fresh sources before acting. The existing reader does not encode every board exception. In particular, RS1.12–15 remain behind the actual RS1.11 start and a later capacity check. The Lead must also resolve S35-6 scope, Plan 79 assignment and the frozen-build questions in the briefs. No owner decision was inferred.
