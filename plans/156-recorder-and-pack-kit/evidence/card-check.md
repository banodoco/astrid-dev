# Card check

30 December 2026. Read-only helpers checked each card's paths, tests and commands in the Release 19 source. An independent reviewer then rated every card from the [rubric](../../../agent/shared/workstreams/assess-task-difficulty.md) before seeing these ratings, and returned **HOLD** on the cards. Its findings and results are in [sense-checks.md](sense-checks.md#third-check-the-tasks--hold). Cards outside the first release also wait for a later release and the owner's go.

## Routes

The first draft had 9 X cards out of 22, each often holding one hard part and several ordinary ones, and no T. The rubric rates how hard the remaining problem is, not how important or risky it is. The result is 27 N, 5 X, 1 T and no S.

| Work | First draft | Now | Why |
| --- | --- | --- | --- |
| Finding a declaring pack; checked writes | X | N (K-2, K-3) | Discovery, ids, versioned update and MCP generation exist |
| Build toolchain on a source install | X | N (K-6) | The file format, refusal checks and a working test example exist |
| Recoverable media import | X | N (RP-14, RP-15) | Exact replay exists; the one trap is named and has a test |
| Clocks, disk, sound and length, in one card | X | X (RP-6, RP-8), N (RP-5, RP-7) | Matching clocks and changing a container are hard; the rest is specified |
| Recording engine with recovery scope | X | X (RP-10), N (RP-9) | Event ordering is hard; exposing an existing identity is not |
| Add to Astrid with the take list | X | X (RP-18), N (RP-17) | Only the crash-safe order is hard |
| Add to timeline | X | N (RP-20, RP-21) | A refactor pinned by tests, then a specified call |
| Splitting a take by card | X | N (RP-22) | Source ranges are supported and tested |
| Pickup swap | X | N (RP-23), X (RP-24) | Exact words or no match is simple; swapping inside a clip is not |
| Layout and wording | inside N | T (RP-13) | Taste, separate from function |

**No S.** Two choices could pass locally and break a later card: what each side accepts as a valid schema, and the shape of the clip reference. Shared examples in K-1 and RP-17 settle both.

## Cards

K-1 | RUNNABLE
K-2 | RUNNABLE
K-3 | WAITING on K-1, K-2
K-4 | WAITING on K-1
K-5 | WAITING on K-3, K-4, Plan 142
K-6 | RUNNABLE
K-7 | WAITING on K-5, K-6
RP-1 | RUNNABLE
RP-2 | WAITING on K-1, RP-1
RP-3 | WAITING on RP-2
RP-4 | WAITING on RP-3
RP-5 | WAITING on RP-1
RP-6 | WAITING on RP-1
RP-7 | WAITING on RP-1
RP-8 | WAITING on RP-1
RP-9 | RUNNABLE
RP-10 | WAITING on RP-5, RP-6, RP-7, RP-9
RP-11 | WAITING on K-3, K-4, RP-3, RP-4
RP-12 | WAITING on RP-8, RP-10, RP-11
RP-13 | WAITING on RP-12, RP-18, RP-19, RP-21, RP-25
RP-14 | RUNNABLE
RP-15 | WAITING on RP-14
RP-16 | RUNNABLE
RP-17 | WAITING on RP-2
RP-18 | WAITING on RP-12, RP-15, RP-17
RP-19 | WAITING on RP-11, RP-17
RP-20 | WAITING on Plan 126
RP-21 | WAITING on RP-11, RP-15, RP-17, RP-20
RP-22 | WAITING on RP-17
RP-23 | WAITING on RP-17
RP-24 | WAITING on RP-22, RP-23
RP-25 | WAITING on RP-12
RP-26 | WAITING on RP-13, RP-16, RP-24

## Defaults for open choices

- K-1: the examples live in astrid-agent; the App reads them from the checkout it is given.
- K-2: if two packs declare one kind, refuse with both names.
- K-3: the older check-in route stays generic, and the guide says so.
- K-4: Ajv, JSON Schema draft-07, a documented subset.
- K-6: the `dev:local` launcher is the one supported mode.
- RP-1: the wrapper collects the pack's tests with `import.meta.glob`; if the alias does not resolve there, use one index file.
- RP-2: reapply a change only if the item and its position are unchanged.
- RP-9: Stop stays visible outside the panel; hiding the panel is allowed.
- RP-14: without a caller's id, the App makes its own as now.
- RP-21: if no compatible track is free, make one in the same undo step. The reviewer suggested refusing. A new timeline often has no free track, so refusing would block the common first use.
- RP-22: replace the one whole-take clip if there is exactly one; if none, build fresh; if several, ask.
- RP-24: refuse any swap that would move neighbouring clips.
