# Release 16 retrospective

Run by the Release 16 Lead on 4 December 2026, following [retrospective](../../agent/roles/leader/retrospective.md). Inputs:
- the Lead's transcript, 25 November to 4 December, read by eight read-only helpers, one window each;
- the Lead, lane and Qualifier boards;
- a read-only handover audit of `releases/16.md`, `17.md` and `18.md`.

## Governing thought

Release 16 shipped safely. It ran slowly at the hand-off points: a gate that checked after merging, work moved to a release no one led, and boards and sessions that went quiet. Each cost hours, and each was patched by hand, which means the next release will hit it again unless the patch moves into a rule or a check.

## Timeline (publication day, 4 Dec, UTC)

| Time | Event | Wait |
|---|---|---|
| 10:34 | Final [#2787](https://github.com/banodoco/astrid-dev/pull/2787) merged with no owner review; the gate refused afterwards | about 1 h 40 m, waiting on the owner's review |
| 12:13 | Owner approved #2787; gate passed (source `0b922791`) | |
| 12:56 | Generated App copy merged ([astrid-app#433](https://github.com/banodoco/astrid-app/pull/433)) after its `landing reference` failure was handled | about 20 m |
| 13:19 | Producers pushed, then App `main` → `3fa332ac` (publication) | |
| 13:19 onwards | No production deployment followed the App push. astrid.haus still served release 15 at 13:39 | open: owner question 1 |

## Systemic findings, ranked

| # | Cause | Route | Fix |
|---|---|---|---|
| 1 | Work moved to a later release loses its owner: H3 sat in a release with no Lead; Plan 115 row 2e is recorded nowhere; `plan move` refuses a release with no Lead, so records were hand-edited | Rule + check + tool | [#2806](https://github.com/banodoco/astrid-dev/issues/2806); rule in [#2814](https://github.com/banodoco/astrid-dev/pull/2814) |
| 2 | Publication checks run after the step they guard: owner approval checked after the Final merge; ancestry checked for the App only | Rule + check | [#2807](https://github.com/banodoco/astrid-dev/issues/2807); rule in [#2814](https://github.com/banodoco/astrid-dev/pull/2814) |
| 3 | The deploy path was assumed: nothing checked that pushing App `main` still deploys, or named who redeploys | Rule + environment | Rule in [#2814](https://github.com/banodoco/astrid-dev/pull/2814); owner question 1 |
| 4 | Boards hit GitHub's comment cap with no warning (#2086 → #2795) | Otto, with a Dev overlay | [banodoco/otto#98](https://github.com/banodoco/otto/issues/98); Dev workaround [#2808](https://github.com/banodoco/astrid-dev/issues/2808) |
| 5 | Silences: requests unanswered past their limit, scheduled check-ins with no stop condition, messages to a retired or Codex-hosted session that went nowhere | Rule already in place (run contract item 7, check-in Hourly step): actor error | None |
| 6 | The by-id gate was argued, not computed: stale bases, partial or shard runs, renamed tests counted as new | Rule | `green.md` in [#2814](https://github.com/banodoco/astrid-dev/pull/2814) |
| 7 | Proof ran on stand-in bytes, and some proof rows could not be executed as written | Rule | `release-qualification.md` in [#2814](https://github.com/banodoco/astrid-dev/pull/2814) |
| 8 | Owner decisions had no default or date, so rows waited (Plan 38 still waits on D1) | Rule | Owner-decision home in [#2814](https://github.com/banodoco/astrid-dev/pull/2814) |
| 9 | Generated App PR body had no plan reference, and editing the body does not re-run `landing reference` | Rule | `release.md` step 3 in [#2814](https://github.com/banodoco/astrid-dev/pull/2814) |

## Already fixed during the release

- Rule homes: [#2152](https://github.com/banodoco/astrid-dev/pull/2152).
- Quiet-session signal: [#2264](https://github.com/banodoco/astrid-dev/pull/2264).
- Review-round counter: [#2487](https://github.com/banodoco/astrid-dev/pull/2487), [#2490](https://github.com/banodoco/astrid-dev/pull/2490), [#2492](https://github.com/banodoco/astrid-dev/pull/2492).
- Tier rule: [#2451](https://github.com/banodoco/astrid-dev/pull/2451).
- Extra High fallback: [#2775](https://github.com/banodoco/astrid-dev/pull/2775).

None of these recurred after its fix landed.

## Product issues filed

The three Release 16 known issues had no issue anywhere. Each now has one:
- [#2810](https://github.com/banodoco/astrid-dev/issues/2810): Linux update from a hand-started Release 15.
- [#2811](https://github.com/banodoco/astrid-dev/issues/2811): Roadmap chapter hidden, with its 16 E2E ids failing.
- [#2812](https://github.com/banodoco/astrid-dev/issues/2812): agent visualize of transitions from a host start.

## Absorbed (no issue)

- The Final PR body went stale after the last changes. The Lead corrected it before publication.
- The Lead's local astrid-dev `main` had diverged. It was reset to `origin/main`.
- An early H3 hold had no end condition. It was lifted (Lead board, 7378751416). Its cause is finding 1.
- The two vitest failures on App `3fa332ac` were inherited from `a35281c4` and recorded on astrid-app#433.
- The Lead tried to script past the missing review; the Lead's own permission check refused it, as it should. The Lead held the release instead.

## Handover

The full table is on the [Release 17 Lead board](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7412912331). The Release 17 Lead [accepted it](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7412960675): Plan 94 joins the core lane, and H3 moves to Release 17. Every other item goes to the Release 18 backlog with continue refs, but no owner or session, under the owner's six-project cut. Finding 1 applies to this: owner question 4. Each item needs a named owner there:
- Plans 90, 79, 93, 31 and 35 lose the dependable lane's owner.
- Plan 115 row 2e is recorded nowhere and conflicts with Release 17's $0 ruling.
- Plan 87, Plan 110 APD-2 and APD-6, three known issues, and three unmerged fix branches are recorded nowhere.

Retire nothing that holds this work until its new owner is confirmed.

## Previous retrospective

None. This is the first.

## Questions for the owner

1. Railway did not deploy App `main` `3fa332ac`. Does production wait for CI, or is auto-deploy off? Please redeploy, and name who may redeploy in future releases.
2. Board comment cap: filed on Otto as banodoco/otto#98 (owner, 4 Dec).
3. Plan 115 row 2e (the paid GPU witness): allow the spend in Release 17, or move it with a named owner?
4. Unshipped Release 16 work now sits in Release 18, which has no Lead, with no owner or session. Should it stay there until Release 18 has a Lead, or should the Release 17 Lead own it now despite the six-project cut?
