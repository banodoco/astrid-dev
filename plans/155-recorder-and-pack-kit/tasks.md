# Tasks — Recorder, and a simple way to make packs with their own data

[Plan](plan.md) · [Inputs](inputs.md) · [Design](design.md)

A draft, not yet dispatchable. Exact proof commands and the test inventory are added in the card check, against the source at the time.

**Task ids:** `K-n` for the kit, `RP-n` for the Recorder. **Critical path:** RP-4b, RP-5, RP-6, RP-7, RP-9, RP-12a, RP-12b, RP-11, R. The kit milestone is K-0 to K-5. **Test inventory:** Pending.

**Can start together:** K-0, K-3, RP-2, RP-3 and RP-4b. RP-1 starts once K-0 is agreed.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| K-0 One starter schema, content envelope and shared good and bad examples | N | none | astrid-agent examples and schema fixtures, shared with astrid-app | The same kind, marker and version on both sides; unknown versions and bad fields fail | [ ] |
| K-1 Find a kind's declaring pack and check whole-document create and update, on the CLI and MCP | X | K-0 | astrid-agent `astrid/sdk/documents.py`, `astrid/core/cli/domain_documents.py`, `astrid/mcp_server.py`; reason for X: identity across bundled and installed packs that no test pins | A pack outside the source; stale write refused with the draft kept; MCP round trip; undeclared kinds unchanged | [ ] |
| K-2 A narrow schema check for panels, with no data SDK | N | K-0 | astrid-app `src/sdk/`, its validator dependency and public export records | The K-0 examples pass and fail as in K-1; an unsupported schema is refused; a schema file imports under the real pack builder | [ ] |
| K-3 Trusted build preparation on a source install, and the same panel checks in validate and add | X | none | astrid-app launcher and shared-module export; astrid-agent `astrid/core/pack/cli_manage.py`, `validate.py`; reason for X: trust and version matching across two repositories | A matching App loads an installed panel; a changed tool, wrong host or incomplete manifest is refused; released-install checks unchanged | [ ] |
| K-4 The working starter, storage module and author guide | N | K-0, K-1, K-2 | astrid-agent `astrid/core/pack/cli_basic.py`, pack docs and pack-builder skill; astrid-app extension author contract | The generated pack validates and builds; the panel activates, saves and is readable in light and dark | [ ] |
| K-5 Outside-author test | N | K-1, K-2, K-3, K-4 | evidence only | The kit test and negative cases in [plan.md](plan.md#completion); every stumble fixed or listed | [ ] |
| RP-1 Thin script and pickup model with its storage module | N | K-0 | astrid-agent new `astrid/packs/recorder/` | One agent edit and one panel pickup in both orders; missing anchors; joined with K-1 and K-2 when they land | [ ] |
| RP-2 Bundled sidebar panel and admission | N | none | astrid-agent recorder pack and catalog generator; astrid-app vendor list and release controls | Loads in development and the vendored build; full screen and back; an installed outside pack stays out of the bundled catalog | [ ] |
| RP-3 Recoverable panel media import | X | none | astrid-app `src/integrations/runtime/dataProvider.ts` and the panel adapter; reason for X: retries after a lost reply | The same id replays; changed input is refused; video and WAV reach the gallery with the right length; the timeline is unchanged | [ ] |
| RP-3b A saved take dragged from the gallery keeps its length | N | RP-3 | astrid-app gallery drop path, coordinated with Plan 18 | Saved placement within one frame of the true length | [ ] |
| RP-4a Paste, card, line and pickup logic | N | RP-1 | recorder pack | Cards with several lines; overrides; reopen; ids stay fixed | [ ] |
| RP-4b Capture clocks, writing to disk, file repair and the sound comparison | X | none | recorder pack; reason for X: streaming under load and partial files | A 20-minute recording; a cut-off file; WAV sample count; same-speech WAV comparison with reported settings | [ ] |
| RP-5 Capture engine, verified recovery scope and a Stop that is always reachable | X | RP-4b | recorder pack; astrid-app host scope and navigation guard; reason for X: interruption and ownership across tabs | Forced close, late permission, lost camera, full disk, two tabs, wrong person or project, hidden panel | [ ] |
| RP-6 The panel: write, rehearse, record, review, pickups and download | N | RP-1, RP-2, RP-4a, RP-5 | recorder pack | Sidebar and full-screen journeys; keyboard; light and dark | [ ] |
| RP-7 Add to Astrid and the saved take list | X | RP-3, RP-5, RP-6 | recorder pack; reason for X: crash recovery across two writes | Interrupt every step and retry: one gallery item and one take | [ ] |
| RP-8 Pickups joined to saved takes | N | RP-7 | recorder pack | A failed attempt stays open; an agent edit leaves past wording alone | [ ] |
| RP-9 Add to timeline | X | RP-3, RP-7 | astrid-app verified placement path; reason for X: placement checks that several callers share | Video and WAV on another timeline after reopening; one undo; the reference survives trim and split; refusals change nothing | [ ] |
| RP-10 One-way import of existing cue files | N | RP-4a | recorder pack | A generated example with several cards, lines and pickups; a list of anything dropped; originals unchanged | [ ] |
| RP-12a Agent splits a take by card | X | RP-1, RP-7 | recorder pack guide and helper over native media commands; reason for X: neighbouring clips must not move | Source ranges that do not start at zero; repeated cards; one approved commit; nothing placed twice | [ ] |
| RP-12b Agent proposes and applies a pickup swap | X | RP-12a, RP-8 | as RP-12a; reason for X: uncertain text matching | A real transcript; unclear, stale and different-length cases change nothing | [ ] |
| RP-13 Visuals on cards | N | RP-1, RP-6 | recorder pack; astrid-app media still and playback access | Missing still; missing media; range limits; nothing plays during capture | [ ] |
| RP-11 Agent guide and the joined journey | N | K-5, RP-3b, RP-8, RP-9, RP-10, RP-12b, RP-13 | evidence and guide | A fresh agent with only the guide; the owner's camera and mic; another timeline; reload | [ ] |
| R Review rounds (at most 1, pending the owner's agreement) | S | all other tasks | read-only | The [review workstream](../../agent/roles/manager/review.md): consent, ownership, recovery and placement; findings become rows `R1.<n>` | rounds used: 0 of 1 |
