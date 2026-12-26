# Inputs — Update everywhere: remaining setups

> **Release 17 scope locked:** Owner decisions below supersede conflicting historical proposals.
>
> **12 Dec 2026:** Release 18 scope is locked and cut down in the [fixes lane](../../releases/18/briefs/fixes.md); see Owner decisions.

[Plan](plan.md) · [Tasks](tasks.md)

**Run start:** Lane [fixes](../../releases/18/briefs/fixes.md): the brief records the owner's go, authority and limits.

## Owner decisions

- **Release 18 lane and cut-down:** lane option A, four lanes. Plan 30 runs in a new `fixes` lane with the Release 18 friction sweep (Plan 135), beside portable-generation, timeline-format and openshell. It is cut down to UR-15 (old-systemd Update now) and truthful update direction, the scope review's cards B and C. Those absorb Plan 29's Settings and Fully rows. Plan 29 row A stays with Release 17's Plan 09. UR-16a, the rest of UR-16b, UR-18a, UR-18b and LA-1 to LA-7 leave Release 18. UR-15 starts after Release 17's freeze. The lane orchestrator first rewrites the cards to this scope as R18-0 (owner, 12 Dec 2026, [Release 18 Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **Early start:** Release 18 opens now while Release 17 is unpublished. Land only into `release/18/main`, with Release 17's CI and machines first. Merge `release/17/main` forward at Release 17's publication and rerun the affected proofs (owner, 12 Dec 2026, [Release 18 Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **Owner only:** plan scope, money, machines beyond GitHub Actions' hosted runners, credentials and publication (owner, 12 Dec 2026, [Release 18 Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **Release 19 `$0` CPU-only GO for `UR-16a…LA-7` (owner, 26 Dec 2026, [#5140#issuecomment-8094598406](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8094598406), [#4423#issuecomment-8094613179](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-8094613179)):** Approve Plan 30 `UR-16a…LA-7` in `fixes`, `$0` CPU-only, within existing capacity on Release 19 after verifying carried bases, prerequisites and writer ownership; keep the Release 18 landed slice frozen untouched. No GPU, new machine or paid work.


## Planning evidence

### Release 17 scope decisions

**Scope decision:** Accepted — Keep old-systemd support and deliver truthful update actions with the following decisions (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)):

1. One Ubuntu 22.04 hosted row follows the probe.
2. Debian 12 gets a focused VM check, not a hosted row.
3. UR-16a moves to Release 18 with Plan 09 IU-8.
4. Plan 30 writes the App update decision before Plan 31 RL-3.
5. Cards A, B and C are not custody-gated.
6. Old-systemd support below 254 stays in scope.

**Challenge:** Reviewed — [scope review](./evidence/2026-12-02-scope-review.md).

This plan holds Plan 29's second phase, split out so it can have its own priority. Its evidence is shared with Plan 29.


**Prior art:** shared with [Plan 29](../29-update-and-release/inputs.md#planning-evidence), including the ambiguity reviews for UR-15 to UR-18.

**Approach:** finish the setups Plan 29 leaves, reusing its `self_update` status, reasons and hosted rows.


**Review rounds:** R at most 2 rounds; total review budget 2 rounds, as agreed by the owner on 8 Nov 2026.

**Proof and limits:** see [plan.md](plan.md#completion). The share of users on systemd below 254 is unknown; there is no install telemetry.

## Source identities

Record the exact base SHAs when each task starts.


## Proposed Release 16 scope reconciliation (25 November 2026)

This is a proposed scoping amendment from [SYN-01](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md); scope, execution and publication remain subject to the existing independent reviews and owner decisions. Existing task progress, accepted decisions and historical evidence remain unchanged. Where historical sequencing differs, the following describes the proposed R16 task-level sequencing; it does not change existing delivery authority.

record actual old and modern manager capability evidence; preserve no-manager/autostart-off direct foreground behavior where supported, special-character paths and exact worker receipt. Adopt P10's engine proof and P09/P38 ownership boundaries. Disposition recovered closed/unmerged PR#178 as historical task source, not automatic implementation.
