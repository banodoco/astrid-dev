# Inputs — Recorder, and a simple way to make packs with their own data

[Plan](plan.md) · [Design](design.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — The owner set the direction on 30 December 2026 (decisions D1 to D7 below) and asked for this plan to be written, checked and recorded. Next: the owner's go on this version and its release placement (D8).

**Prior art:** Traced in the Release 19 source on 30 December 2026.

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

**Challenge:** Done twice by independent high-effort reviewers who wrote none of the plan.

- **First check, on the Recorder design: HOLD.** All 11 blocking findings adopted, including reliable retries, script edits that cannot rewrite old takes, pickups that stay open until marked, and dropping the cue lane.
- **Second check, on the pack kit: HOLD.** All findings adopted. It cut the change language and shared helper, found two more install blocks (publisher and license fields; matching the running App's shared modules), split ownership with Plan 139, made the kit test harder to pass by accident, and replaced claims about Plan 57 that went too far.
- This version contains those changes. It has not been checked a third time.

**Proof and limits:** Completion is in [plan.md](plan.md#completion). The probe ran real pack, document and MCP commands on an isolated copy. No panel was seen rendering, no recording was made and no timeline edit was run. Still unproven: writing a 20-minute recording to disk without dropped frames, repairing the length of real browser recordings, preparing the toolchain on a source install, and matching a pickup's words in a real transcript.

**Review rounds:** Pending — Recommend one, at the end, before shipping: consent, ownership, recovery and placement are where a late mistake reaches users. Next: the owner confirms.

**Run start:** Pending — No run is authorized. Next: the owner's go.

## Owner decisions

- **D1: Shape.** Decided 30 December 2026: a panel in the video editor with full screen, not a separate app.
- **D2: Pickups.** Decided 30 December 2026: in the first version.
- **D3: Adding takes to Astrid.** Decided 30 December 2026: only when the creator chooses.
- **D4: Long and short versions.** Decided 30 December 2026: left out.
- **D5: Separate WAV for camera takes.** Decided 30 December 2026: left out unless it has a meaningful effect on quality.
- **D6: Who manages the data.** Decided 30 December 2026: mostly the agent, with few editing buttons; a first-class way onto the timeline; visuals on cards, at lower priority.
- **D7: Pack data.** Decided 30 December 2026: a simple version others can copy, broadly in line with Plan 57 and not a build of it.
- **D8: Go and release placement.** Open. Recommendation: start K-0, K-3, RP-2, RP-3 and RP-4b together. No default; nothing starts without the owner.

## Source identities

Pending — Pin each repository's release branch and plan branch when a run is authorized. The planning evidence read an installed Release 19 checkout that had local uncommitted changes, so every line reference is re-checked first.

## References

- [Plan 57 design](../57-pack-database-extensions/design.md), sections 3, 8 and 9
- [Plan 139 design](../139-ideas-pack/design.md), core primitives and table-ready rules
- [Plan 18](../18-timeline-editing/plan.md)
