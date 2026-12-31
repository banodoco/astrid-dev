# Recorder, and a simple way to make packs with their own data

**Project:** Recorder, and a simple way to make packs with their own data

**Goal:** Anyone, or their agent, can make an Astrid pack with an editor panel and its own project data by adapting a working starter, and creators get a Recorder panel for scripts, takes and pickups built on the same path.

**Status:** active

**Owner:** recorder-pack-kit-20261230

**Estimate:** TBD

**Waiting on:** owner resume of `recorder-pack-kit-20261230` (or Lead `RS1` authorization, [#6711/8254409633](https://github.com/banodoco/astrid-dev/issues/6711#issuecomment-8254409633)), `banodoco/astrid-app#602` (`recorder-add-live.yml` `Workflows: write` + `RS1` first-release review) and `banodoco/astrid-agent#1159` clean CI; work after the first release waits for a later release and the owner's go.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [LS-003 — Frontend and backend extension composition](../../vision/gaps/LS-003-full-stack-contributions.md) (primary), [LS-005 — Agent-created tools that stay maintained](../../vision/gaps/LS-005-agent-managed-tools.md) (supporting), [F-003 — creative execution](../../vision/gaps/F-003-creative-execution.md) (supporting).

## Outcome and scope

**In plain words.** Making a pack today looks possible and then stops. We tried it as an outsider: the generated panel is refused by Astrid's own builder, a pack from outside the Astrid source cannot be installed with a panel, an agent cannot save an edit through MCP, and malformed data is accepted silently. This project removes those blocks in the simplest way, then uses the result to build a real tool.

1. **The pack kit.** A working starter for a small pack with an editor panel and project data. On a supported installation, a user or an agent with local authoring tools adapts it outside Astrid's source, installs it with the user's consent, and edits the same data from the panel and the agent. The author does not edit or rebuild Astrid.
2. **The Recorder.** The first bundled example, using the same public data and panel conventions. It is a sidebar panel in the video editor with full screen, like World Explorer. A creator pastes or asks for a script, rehearses, records on camera or voice only, re-records weak lines as pickups, then downloads the take, adds it to Astrid or places it on the timeline. The agent does most of the data work. The Recorder also needs host support for recovery, media and placement; a notes pack does not.

**This is not [Plan 57](../57-pack-database-extensions/plan.md).** We use existing project documents and choose names, ids, references and versions that make a later migration easier. Moving to tables still takes a schema, a migration and a change of storage client. There is no new database, permission boundary, history or live feed here.

**Left out:** a change language for documents, a shared data SDK, Runtime schema enforcement, cross-pack access, live updates, panels calling their own pack's Python, a pack store; and in the Recorder, long and short versions, a cue lane, chosen-read tracking, screen capture, trimming and MP4 conversion.

## Existing work and decision

The editor panel host, installed-pack build, project documents, the manifest's `documents` section and media import already exist. The kit joins them up. [design.md](design.md) has the detail and [inputs.md](inputs.md#planning-evidence) the evidence.

- [Plan 41](../41-agent-managed-tools/plan.md) and [Plan 47](../47-pack-stress-tests/plan.md) are done. They cover render elements, live swapping and pack updates, not a panel pack with its own data made outside the source.
- [Plan 139](../139-ideas-pack/plan.md) designs a records layer (its IP-2). This project owns looking up a pack's declared format and checking writes against it. IP-2 reuses that and adds subjects, filters and archive rules.
- Plan 57 keeps pack tables. Its import path is why the kit fixes names, ids and references now.

## Sequence and readiness

The kit is the first milestone, not a gate. A thin Recorder slice, script and pickups only, starts as soon as the shared example is agreed, so a poor fit shows early. The kit is done only when the outside-author test passes; the bundled Recorder cannot stand in for it. The riskiest Recorder work, safe long recordings and correct media length, starts early as separate pieces.

It can ship in two steps. The [first release](tasks.md#first-release) is the kit plus the script, rehearsal and pickup panel; recording follows. The first release is in Release 19 and authorized; see [inputs.md](inputs.md#owner-decisions) and [tasks.md](tasks.md).

## Interfaces and handoff

**Consumes:** the admitted pack build and inventory route, project documents with expected versions, the Runtime's exact replay of a media import, and the editor's verified media placement.

**Produces:** declared-format lookup and checked document writes for Plan 139 IP-2; a schema check for panels; a supported source-install build; the starter and guide; recoverable panel media import and whole-take placement; a populated example that Plan 57 can use to test its import.

**Coordinates with:** [Plan 18](../18-timeline-editing/plan.md) on placement, [Plan 137](../137-predictable-timeline-archives/plan.md) on archives, Plan 139 on IP-2.

## Completion

- **Kit test.** A fresh agent gets a supported clean installation and one sentence: "Make a field-notes pack with a location, a checklist and an editor panel." Location is not in the starter. With normal installation consent and no coaching, it creates and installs the pack outside Astrid's source, creates a note, ticks an item in the real panel, and edits the location through MCP without losing the tick. Both changes survive reopening. The author makes no Astrid source edit, hand-built toolchain file or App rebuild.
- **Negative cases for the kit.** Malformed data, a stale edit, an unknown format version, a changed build tool and a wrong host are each refused with a useful reason.
- **Recorder journey.** The agent drafts a script and a pickup. The owner records with a real camera and mic, recovers from an interrupted take, adds one take to Astrid, places it on a different timeline with the right length, undoes it in one step, and finds everything after a reload.
- **No lost or doubled takes.** Interrupting any step of Add to Astrid and retrying leaves one gallery item and one take.
- An independent review before each release ships.

Cards prove their own part. The joined build, the 20-minute recording and the real camera and mic are proved in [release qualification](tasks.md#left-for-release-qualification).
