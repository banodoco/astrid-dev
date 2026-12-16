# Release 17 deep review, 16 December 2026 at 18:45 UTC

**Date:** 16 December 2026, 12:45–18:45 UTC
**Commit:** Dev `744f88cf8151692ed94859f8fa26e8086d00d603`
**Run by:** Release 17 Lead with five independent Astra High reviewers and separate Luna helpers
**Trigger:** [Six-hour schedule](../../releases/17/lead-schedule.md). Manual coverage after the scheduled wake could not be verified.
**Cases:** Lead, Core, Dependable, H3 and Qualification

## Governing finding

The two fixes were waiting on one shared review decision. The owner resolved helper availability after the window. Release readiness still requires comparison with the actual served builds and installed proof.

## Round 1

| Duty | Verdict | Evidence |
| --- | --- | --- |
| Lead moves eligible work and checks the result | Partial | Six hourly reports and owner updates. [Scoped repair](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7774357084) after an overbroad review hold. The [last report](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7781823152) still awaited the review helper decision. |
| Core respects coverage and holds | Met under Lead coverage | No eligible start missed. The [prior ruling](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7771180553) reserves the inactive slot. Keep 38-11 at three of four and 94-G subject to WS-16. |
| Dependable proves the venue | Met | Six reports. [Debian service manager offline](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7780683509). The synthetic receipt cannot prove installed behavior. Keep the three host-only failures visible. |
| H3 reconciles paired evidence | Met after correction | Six reports. [Sender corrected](https://github.com/banodoco/astrid-dev/issues/4831#issuecomment-7778418367). Runtime #174 remained at 94aa41bb with 20 new IDs. [Renderer review](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7781702325) stands. |
| Qualification accounts for missing IDs and installed evidence | Met for staging | Six reports. [Reconciliation](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7780458181) followed the [fresh install](https://github.com/banodoco/astrid-agent/actions/runs/49835906430) and [rollback and re-update](https://github.com/banodoco/astrid-agent/actions/runs/49848648782). Final updater disappearance remains unobserved. |

## Synthesis

1. **Restore independent review.** Expiry of the free helper route delayed the shared landing. The [owner decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7781944710) covers independent review helpers only.
2. **Check the actual served sources.** Use the [served App push](https://github.com/banodoco/astrid-app/actions/runs/47465485096) for E2E. Record any historical substitute explicitly. A passing test on an earlier run cannot erase a later failure.
3. **Separate venue limits from product results.** Qualification recorded the [Linux CPU witness](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7781991693) as unrun. Keep installed editor, rendering, Q7, repeated timing and cleanup checks open.

## Changes

[Release records #5004](https://github.com/banodoco/astrid-dev/pull/5004) record the new source heads and helper route. The [unverified scheduled return](https://github.com/banodoco/astrid-dev/issues/4831#issuecomment-7782436967) is with the Optimiser. Zero dispatcher starts, proofs or acceptances in the window. Both displayed ready rows were carried.

## Round 2

After the window, [both independent reviews passed](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7782038386). I verified the [re-cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7782088062) on GitHub and sent the [unpushed forward results](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7782096455). The [Windows timeout](https://github.com/banodoco/astrid-dev/issues/5006) blocks the green decision. The first 12 opt-in failures match controls. The five completed App E2E summaries match served, including all 36 timeline failure entries with multiplicity.

I verified all four rulings by readback. [Core](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7782392446) remains covered. [Dependable](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7782392448) watches service impact. [H3](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7782392451) checks E2E IDs. [Qualification](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7782392462) reconciles the actual tuple.

## Owner questions

Existing known issues remain limited to the tested pair. No additional exception assumed. Native Mac and Windows remain unqualified pending hardware. Publication requires separate owner approval.

## Next

Lead rechecks at 19:37 UTC or sooner on failure. Qualification reports by 19:50 UTC. The next deep check is scheduled at 00:45 UTC on 17 December.
