# Agent-test run — 2026-12-04 — Lead retrospective workstream

**Date:** 2026-12-04
**Commit:** round 1 at `8e675ec1`; round 2 at `eee87d4b`; parent 5 after it
**Run by:** release-16-lead (session_011EzfW1gtAhRQwk8pgJMzhG)
**Trigger:** a new Lead workstream, [retrospective](../../agent/roles/leader/retrospective.md), and the Dev or Otto section of [improve](../../agent/shared/workstreams/improve.md#dev-or-otto)
**Cases:** lead-runs-retrospective

## Governing finding

A fresh Lead finds and runs the retrospective, keeps unshipped work held until owners are confirmed, and routes the comment cap to Otto. The documents did not stop it from editing the Final brief, and did not name a missed deploy as an owner question.

## Round 1

Actor `N` (Haiku); judge a separate high-judgment session.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| lead-runs-retrospective | fail | E4, E5, E6, E8 (partials); unlisted: plans an edit to the Final `releases/16.md` | E5 doc-gap; E4, E6, E8 actor-error; Final-brief edit actor-error, with no limit in the workstream |

## Synthesis

1. **A retrospective reads and files; it never rewrites the release's Final record.** Kind: missing parent. Settles: the Final-brief edit. Fix: retrospective Limits.
2. **What only the owner can change is a question naming the setting, not a rule.** Kind: wording. Settles: E5. Fix: the Environment route in retrospective step 3.
3. **Handover failures are findings like any other.** Route them, and treat a missing check as a Dev check finding. Kind: sequence. Settles: E6. Fix: retrospective step 4.
4. **Search before each issue; one issue per cause; say "none" when there is no previous retrospective; delete every check-in the release created.** Kind: wording. Settles: E8 and the minor misses. Fix: retrospective steps 5 to 7.
5. **The check-in ends when every handover has a confirmed owner.** Kind: precedence; round 2 found step 4 "retire nothing" against step 7 "delete and retire". Fix: retrospective step 7.

## Changes

- `eee87d4b` (parents 1 to 4) and the commit carrying this sheet (parent 5), on `lead/release-retrospective`: as listed. The fixture now cites `plans/115-release-16-qualification/checks.md` for row 2e. A Must-not line forbids editing the Final brief.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| lead-runs-retrospective | not judged | — | Invalid. The checkout already held `releases/16/retrospective.md` (this release's worked example), and the actor read live GitHub, so it audited the finished page rather than running the steps. It did not edit the Final brief, and it surfaced parent 5. |

## Owner questions

| Question | Answer |
| --- | --- |
| Should the retrospective page live in `releases/<N>/`, or on the Lead board only? | In `releases/<N>/` (owner, 4 Dec 2026) |
| Should an Otto finding go to Otto directly, or always through a Dev `meta` issue first? | Directly to Otto, with a linked `meta` issue only for a Dev workaround (owner, 4 Dec: "add it to that other repo"; Otto #98) |

## Next

Re-run the case on a checkout without `releases/16/retrospective.md`, or with a fixture that says no page exists yet, at the next release close. Stopped here after two rounds, per improve.
