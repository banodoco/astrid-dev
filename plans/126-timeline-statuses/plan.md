# Timeline statuses

**Project:** Timeline statuses

**Goal:** A creator keeps everything a shot is made from (previs, guides, drafts, approved takes) in the timeline, sees each piece's status as a coloured tag, watches it all in the editor, and exports only what is meant to ship.

**Status:** queued

**Owner:** `retake-session` (`session_011EzfW4BJ221kXBNRB4xQcG`), manager and run owner; requested by the owner on 6 December 2026 for Release 17

**Estimate:** About 6 to 8 engineering days across Runtime, Agent, App and the Retake docs; TS-14 (editor preview) and TS-18 (placement) carry most of the uncertainty.

**Waiting on:** The Run start PR to merge, then the Lead's plan claim; Release 17 placement is ruled ([Lead ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7459686697)).

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [AA-001 — sustained creative work](../../vision/gaps/AA-001-sustained-creative-work.md) (primary), [F-003 — creative execution](../../vision/gaps/F-003-creative-execution.md) (supporting).

## Outcome and scope

Today a track's `role` is `output` or `source`, and a `source` track is dropped from both export and the editor's preview. There is no way to tag a single clip or a whole shot, no way to add a project's own kinds of material, and shots turn `source` tracks back into `output` when they are placed in a cut. So a recast's previs, anchors, masks and draft takes either sit outside the timeline as loose media ids in a shot plan, or they render.

This project replaces the two-value track role with one extendable **status**:

- **What a status is.** A record `{id, label, colour, renders, description}`. Built in: `output` (renders), `reference` (today's `source`), `previs`, `guide` and `draft` (none of these render). A project adds its own in the timeline's open `meta` namespace, and a pack can declare them, with an `x-` prefix (for example `x-temp-vo`), following the element role pattern in astrid-agent `astrid/core/element/metadata.py`.
- **Where it is set.** On a shot, a track or a single clip. A clip's effective status is its own, else its track's, else its shot's, else `output`. One status per item, so whether it renders is never ambiguous.
- **Rendering.** One shared predicate decides what renders, in the export payload builder and the audio mix; shot placement carries the status through.
- **The editor.** It shows every status: a coloured chip on clips, track headers and shot bands, with the full name and description on hover, and a faint hatch on material that will not render. A toggle switches preview between **Everything** (the editor's default) and **Output only** (what export renders). The status picker lists every status and can add a new one with a colour and a renders choice.
- **Retake.** A shot holds a previs lane, its guide material and a takes lane. Takes arrive as `draft`; approving one in the shot plan makes it `output`. The plan's `takes` point at clips; its generation `inputs` stay media ids.
- **Compatibility.** None, by the owner's rule: `role` is replaced by `status`, not aliased. A document with the old `role` is refused, including `role: "source"` and `role: "output"`.

In scope: the Runtime timeline schema, astrid-agent (data, SDK, CLI, rendering, Retake docs and shot plans), astrid-app (editor display, picker, preview toggle) and the Minkhole cut as the proving project.

Deferred: free-form multi-value tags with no render meaning; status-based permissions or locking; batch status rules.

## Existing work and decision

The track role already runs end to end. The Runtime schema publishes the `output`/`source` enum. astrid-agent drops `source` tracks in one function, `_exclude_source_tracks` (`astrid/core/timeline/banodoco_composer.py:127`), which visualize, Remotion and three.js all go through. astrid-app has a role picker, a "Source" chip and one projection (`data/timelineOutputProjection.ts`) used by both preview and export. So the change widens an existing contract instead of adding a parallel one. Findings and alternatives are in [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

TS-1, the Runtime schema, goes first, because astrid-agent and astrid-app both pin it. Agent data work (TS-2 to TS-6, TS-8 and TS-9), App display work (TS-10 to TS-13 and TS-15) and the Retake docs (TS-16) then run in parallel. TS-7 (shot placement) and TS-14 (editor preview) follow, then TS-17 and TS-18 (Retake placement and approval), then TS-19 (Minkhole). See [tasks.md](tasks.md).

## Interfaces and handoff

- **Consumes:** the Runtime timeline schema at `release/17/main` `def73d7c`, vendored into astrid-agent through `runtime.lock.json` and into astrid-app; astrid-agent `release/17/main` `93674807`; astrid-app `release/17/main` `8187f39d`.
- **Produces:**
  - a timeline schema with an open `status` on tracks and clips and a status registry in `meta`;
  - an SDK and CLI to set and select statuses (`tag(status=)`, `--status`, `status=guide`);
  - one render predicate used by every export path and the audio mix;
  - editor chips, picker and preview toggle;
  - Retake docs and shot-plan behaviour that place and promote takes by status.
- **Limits:** a timeline written with custom statuses is not readable by a build without this change. The schema change is a contract change across three repositories, so their pins move together.

## Completion

- **Minkhole.** The Minkhole cut holds each shot's previs, guides and takes as statuses. In the editor, Everything plays all of it with the chips visible, and Output only matches the exported render frame for frame.
- **Custom status.** An added status with `renders: false` disappears from export and stays in the editor.
- **Old documents.** A document with the old `role` is refused, not read.
- **Negative cases:**
  - a `draft` clip placed above the `output` take is absent from export;
  - an unknown status without the `x-` prefix is refused when set;
  - approving a shot whose take clip is not `output` is refused.
- **Integration.** All of this is proved on `release/17/main` with the Release 17 candidate. Qualification (Plan 124) decides whether it ships.
