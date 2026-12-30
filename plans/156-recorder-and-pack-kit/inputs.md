# Inputs — Recorder, and a simple way to make packs with their own data

[Plan](plan.md) · [Design](design.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — The owner set the direction on 30 December 2026 (decisions D1 to D7 below) and asked for this plan to be written, checked and recorded. Next: the owner's go on this version and its release placement (D8).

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

**Challenge:** Reviewed — [three independent checks](evidence/sense-checks.md), two of the design and one of the tasks, each returned HOLD on an earlier draft. A re-check of the tasks confirmed the routes and asked for smaller fixes, now applied but not reviewed again. The [card check](evidence/card-check.md) records each route and wait.

**Proof and limits:** Completion is in [plan.md](plan.md#completion). The probe ran real pack, document and MCP commands on an isolated copy. No panel was seen rendering, no recording was made and no timeline edit was run. Still unproven: writing a 20-minute recording to disk without dropped frames, repairing the length of real browser recordings, preparing the toolchain on a source install, and matching a pickup's words in a real transcript.

**Review rounds:** Pending — Recommend two in total: `RS1`: maximum 1 round before the first release ships, and `R`: maximum 1 round before the rest ships. RS1 protects everyone who installs or copies a pack; a late mistake there would reach other authors. If it all ships together, `R` alone is enough. Next: the owner confirms.

**Run start:** Pending — No run is authorized. Next: the owner's go.

## Owner decisions

- **D1: Shape.** Decided 30 December 2026: a panel in the video editor with full screen, not a separate app.
- **D2: Pickups.** Decided 30 December 2026: in the first version.
- **D3: Adding takes to Astrid.** Decided 30 December 2026: only when the creator chooses.
- **D4: Long and short versions.** Decided 30 December 2026: left out.
- **D5: Separate WAV for camera takes.** Decided 30 December 2026: left out unless it has a meaningful effect on quality.
- **D6: Who manages the data.** Decided 30 December 2026: mostly the agent, with few editing buttons; a first-class way onto the timeline; visuals on cards, at lower priority.
- **D7: Pack data.** Decided 30 December 2026: a simple version others can copy, broadly in line with Plan 57 and not a build of it.
- **D8: Go, review count and release placement.** Open. A plan that changes product code needs a release before anyone can claim it.
  - (a) Release 19, as an added plan. It is open and its subject is close, but it is moving towards its freeze and this work could slow it.
  - (b) A later release. Release 20's scope is fixed and it is not open yet, so this means waiting.
  - (c) Release 19 for the [first release](tasks.md#first-release): the pack kit and the script, rehearsal and pickup panel. Recording follows later.

  Recommendation: (c). It is useful on its own and leaves the recording work out of the freeze. No default; nothing starts without the owner.

## Source identities

Release 19 tips on 30 December 2026, to refresh when a run is authorized:

- astrid-agent `release/19/main` at `cc5778085942a375810a530af07790a8ede92bb4`
- astrid-app `release/19/main` at `6e006a5a786b13e4624b82b6593c053aa7add33c`
- astrid-runtime `release/19/main` at `63bd750a4c9dd7624aef9f5b986366f552131c59`; no Runtime change is planned

The evidence was read on slightly newer App and Agent commits, named under Prior art. Overlaps with active plans, and the base to use for each, are in [tasks.md](tasks.md#active-work-to-join).

## References

- [Plan 57 design](../57-pack-database-extensions/design.md), sections 3, 8 and 9
- [Plan 139 design](../139-ideas-pack/design.md), core primitives and table-ready rules
- [Plan 18](../18-timeline-editing/plan.md)
