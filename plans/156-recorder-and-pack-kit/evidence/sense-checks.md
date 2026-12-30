# Sense checks

30 December 2026. Three independent high-judgment reviews, none by the plan's author, read successive drafts against the Release 19 source. Each returned **HOLD**, and each draft was then corrected. These are summaries of the findings and what changed, using the current task ids.

## First check: the Recorder design — HOLD

| # | Blocks | Finding | Result |
| --- | --- | --- | --- |
| 1 | Yes | The shared records layer was larger than needed and had no way to reach the browser | Cut; [design](../design.md#2-the-pack-kit) |
| 2 | Yes | A bundled pack also needs the vendor list, catalog and release list | RP-1 |
| 3 | Yes | Recording an attempt closed a pickup | Status is set explicitly; RP-3, RP-19 |
| 4 | Yes | Marks lost the exact line and words | Takes keep the words shown; RP-17 |
| 5 | Yes | No rule for an agent and the panel editing together | RP-2 |
| 6 | Yes | A timeline lane would not trim correctly or survive a reload | Lane removed |
| 7 | Yes | A media digest is not always the timeline's asset key | Resolved when placing; RP-21 |
| 8 | Yes | A retry after a crash would import the video twice | RP-14, RP-18 |
| 9 | Yes | A recording could outlive its project or lose its Stop | RP-9, RP-10 |
| 10 | Yes | Saving pieces and repairing length did not make recording safe | RP-6, RP-7, RP-8 |
| 11 | Yes | Reaching the gallery was treated as reaching the timeline | RP-15, RP-16 and RP-21 are separate |
| 12 | No | Documents send no change events to other clients | Refresh on open, focus and before saving |
| 13 | No | Scope was too wide | Lane, cuts and export removed |

## Second check: the pack kit — HOLD

| # | Blocks | Finding | Result |
| --- | --- | --- | --- |
| 1 | Yes | An installed panel would still be refused for a missing publisher and license | K-5 |
| 2 | Yes | The build must match the App that is actually running, using trusted tools | K-6 |
| 3 | Yes | No rule for finding the right schema for a kind | K-2 |
| 4 | No | The change language and shared data helper were not needed | Cut; whole-document updates |
| 5 | Yes | The browser had no real schema checker | K-4 |
| 6 | No | A stylesheet would not reach an installed panel | Inline styles with Astrid's variables; K-5 |
| 7 | Yes | Claims about Plan 57 went too far, and work overlapped Plan 139 | [Design](../design.md#how-it-lines-up-with-plan-57) and [plan](../plan.md#existing-work-and-decision) |
| 8 | No | Bundle the Recorder and prove outside packs separately | RP-1, K-7 |
| 9 | Yes | Placing a take needs the checked path pulled out of file uploads | RP-20, RP-21 |
| 10 | Yes | A transcript does not prove an exact pickup swap | RP-22 to RP-24 |
| 11 | No | Stills and audio settings may not be available | Fallbacks; RP-5, RP-25 |
| 12 | Yes | Nobody owned recovery identity or Stop | RP-9 |
| 13 | Yes | The kit test could pass without real authoring, and the order contradicted itself | K-7 and the new task order |

## Third check: the tasks — HOLD

The reviewer rated every card from the rubric first. It agreed with 31 of 34 routes and changed three, all adopted: RP-8 to X, RP-23 to N and RP-24 to X.

| # | Blocks | Finding | Result |
| --- | --- | --- | --- |
| 1 | Yes | Filtering the pack's tests by name would fail the run | Run the wrapper whole; K-4 has its own checkout test |
| 2 | Yes | Tightening pack checks before fixing the starter would break it, and the guide named was the old copy | One card, K-5; both guides named |
| 3 | Yes | The builder tests lacked their settings, and an author had no way to get the toolchain path | K-5, K-6 and How proofs run |
| 4 | Yes | The App and Agent could accept different schemas and both pass | Shared schema examples in K-1, used by K-3 and K-4 |
| 5 | Yes | The critical path and some waits were wrong | Rewritten; Plan 140 no longer holds media import |
| 6 | Yes | The first release had no agent guide or cue import a person could reach | Both are in RP-11 |
| 7 | Yes | Some recording proofs could not fail, or came before the thing they tested | RP-5 and RP-7 are focused; long runs moved to qualification |
| 8 | Yes | Consent, voice-only takes and Stop were not all assigned | RP-9, RP-10, RP-12, RP-18 |
| 9 | Yes | Reusing an import id for different bytes could report the old import as success, and delete the wrong local take | Named test in RP-14 |
| 10 | Yes | Gallery length used the wrong shape, and two track rules disagreed | RP-16; RP-21 makes a track when none is free |
| 11 | Yes | The agent cards could pass while refusing everything | Each now needs a successful case |
| 12 | Yes | One review did not fit two releases | RS1 and R, one round each |
| 13 | No | No S is needed once the examples are shared | K-1, RP-17 |
| 14 | No | Some wording and counts were off | Corrected |

The reviewer suggested refusing when no track is free; [the card check](card-check.md#defaults-for-open-choices) records why the plan makes one instead.

## Re-check of the tasks — HOLD, with smaller fixes

A fresh reviewer confirmed the routes (27 N, 5 X, 1 T, no S), the two-review split and making a track when none is free. It asked for exact fixes, all applied:

- K-5 and K-6: name the builder settings, print the toolchain path, and refuse a tool changed later.
- K-7: keep authoring here and the installed run in qualification.
- RP-5, RP-9, RP-18, RP-22 and RP-24: name the missing test cases.
- RP-11: prove an agent can find the guide by itself.
- RP-21 and RP-25: record the panel each one joins.
- Starts: only the cards the owner authorizes.

These last edits were checked by the planner, not by another reviewer.
