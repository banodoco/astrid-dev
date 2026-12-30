# Inputs — Recorder, and a simple way to make packs with their own data

[Plan](plan.md) · [Design](design.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — on 30 December 2026 the owner answered yes to three questions on [this version of the plan](https://github.com/banodoco/astrid-dev/pull/6710): Release 19 in two steps, two reviews, and starting the first step. See [D8](#owner-decisions).

**Prior art:** Traced on 30 December 2026 in [astrid-app `e1015b86`](https://github.com/banodoco/astrid-app/commit/e1015b8658039c832092ba27e8923eb57d92d1cc), [astrid-agent `fe0b3f07`](https://github.com/banodoco/astrid-agent/commit/fe0b3f073b97e7b44313601b78f151aefe49ffba) and [astrid-runtime `0ba56ac9`](https://github.com/banodoco/astrid-runtime/commit/0ba56ac989dba31c8d731a980f5e59f0e87708be).

- **Panels.** Editor panels already get a sidebar place, full screen, error handling and persistence across tab changes. World Explorer and the transcript panel are the models.
- **Data.** World Explorer keeps one project document per project; transcripts keep one per media item, timed in source seconds. The manifest's `documents` section exists and nothing uses it to check saved data (`docs/packs/data-storage.md:26` in astrid-agent).
- **Media.** Imported media is identified by its content digest, which timelines, transcripts and World Explorer already use.
- **Recorder.** A standalone browser recorder supplies the script, cue, mic and camera-check logic. It keeps takes only in memory and saves no link between a take and its script.
- **Plans.** Plan 41 and Plan 47 are done and do not cover an outside panel pack with its own data. Plan 139 IP-2 and Plan 57 are queued.

**Approach:** Join up existing parts and prove them with one real tool. Rejected:

- *Wait for Plan 57:* 20 to 40 days, and these records are small.
- *A records or data SDK now:* larger than any current pack needs; Plan 139 designs one.
- *A change language for editing one item:* whole-document updates with an expected version are enough at first, and Plan 57's format will differ.
- *Timeline metadata:* lost when switching timeline, and it mixes pack data into undo.
- *Browser storage only:* invisible to agents and to project backups.
- *The Recorder as an installed pack:* it would wait on the install work. Bundling gets it to creators sooner, and a separate outside-author test proves installation.

**Challenge:** Reviewed — [three independent checks](https://github.com/banodoco/astrid-dev/blob/af4b078a4e7553a57bd8afedc829c3dabbb1e831/plans/156-recorder-and-pack-kit/evidence/sense-checks.md), two of the design and one of the tasks, each returned HOLD on an earlier draft. A re-check of the tasks confirmed the routes and asked for smaller fixes, now applied but not reviewed again. The [card check](evidence/card-check.md) records each route and wait.

**Proof and limits:** Completion is in [plan.md](plan.md#completion). The probe ran real pack, document and MCP commands on an isolated copy. No panel was seen rendering, no recording was made and no timeline edit was run. Still unproven: writing a 20-minute recording to disk without dropped frames, repairing the length of real browser recordings, preparing the toolchain on a source install, and matching a pickup's words in a real transcript.

**Review rounds:** Agreed by the owner on 30 December 2026, two in total. `RS1`: maximum 1 round before the first release ships. `R`: maximum 1 round before the rest ships. RS1 protects everyone who installs or copies a pack.

**Run start:** The first release only, outside a lane, in one accountable session.

- **Go:** The owner answered "yes to all three" on 30 December 2026 in the planning session, to Release 19 in two steps, two reviews and starting the first step of [this plan](https://github.com/banodoco/astrid-dev/pull/6710).
- **Covers:** K-1 to K-7, RP-1 to RP-4, RP-11 and RS1. No recording, media import or timeline card.
- **Plan SHA:** `af4b078a4e7553a57bd8afedc829c3dabbb1e831`, refreshed against main before each landing.
- **Accountable:** `recorder-pack-kit-20261230`, the owner's local OMP session, which wrote this plan and manages it in workspace-write mode. One session holds the whole plan and its proofs.
- **Workers:** Native OMP subagents on the run's configured routes, in separate worktrees. The model sign-ins were working when the run started.
- **Release and landing:** `release/19/plan-156` in astrid-agent and astrid-app, cut from `release/19/main`. The manager lands tasks there. The Release 19 Lead lands the plan branches.
- **May do alone:** Write and test the covered cards, merge them into the plan branches, open pull requests and run free hosted checks.
- **Needs the owner:** Landing in the release branch, publication, paid machines, any card not covered, and a change to the outcome.
- **Advisor:** none.
- **Check-ins:** Hourly while the session is open and at each finished group of cards, until the first release is ready for RS1.

**Readiness:** 2026-12-30 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:538ee3dba50a3b923b65d496b8003b3b53d229c2ddd2c3f5f0f78c0713eda220
- **Board:** https://github.com/banodoco/astrid-dev/issues/6711

## Owner decisions

- **D1: Shape.** Decided 30 December 2026: a panel in the video editor with full screen, not a separate app.
- **D2: Pickups.** Decided 30 December 2026: in the first version.
- **D3: Adding takes to Astrid.** Decided 30 December 2026: only when the creator chooses.
- **D4: Long and short versions.** Decided 30 December 2026: left out.
- **D5: Separate WAV for camera takes.** Decided 30 December 2026: left out unless it has a meaningful effect on quality.
- **D6: Who manages the data.** Decided 30 December 2026: mostly the agent, with few editing buttons; a first-class way onto the timeline; visuals on cards, at lower priority.
- **D7: Pack data.** Decided 30 December 2026: a simple version others can copy, broadly in line with Plan 57 and not a build of it.
- **D8: Go, review count and release placement.** Decided 30 December 2026: the [first release](tasks.md#first-release) joins Release 19 and starts now, with one review before it ships and one before the rest ships. Recording, media import and timeline cards wait for a later release and a separate go.

## Source identities

The plan branches are cut from these Release 19 tips:

- astrid-agent `release/19/main` at `cc5778085942a375810a530af07790a8ede92bb4`
- astrid-app `release/19/main` at `6e006a5a786b13e4624b82b6593c053aa7add33c`
- astrid-runtime, read only, `release/19/main` at `63bd750a4c9dd7624aef9f5b986366f552131c59`; no Runtime change is planned

The evidence was read on slightly newer App and Agent commits, named under Prior art. Overlaps with active plans, and the base to use for each, are in [tasks.md](tasks.md#active-work-to-join).

## References

- [Plan 57 design](../57-pack-database-extensions/design.md), sections 3, 8 and 9
- [Plan 139 design](../139-ideas-pack/design.md), core primitives and table-ready rules
- [Plan 18](../18-timeline-editing/plan.md)
