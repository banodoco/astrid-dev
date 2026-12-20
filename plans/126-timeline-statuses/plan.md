# Timeline statuses

> **15 Dec 2026 (Lead under owner delegation)** — [Release 17 cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563). Carried rows continue in [Release 18](../../releases/18.md#included-plans). Continue release/18/plan-126 0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64. Keep all three landings together. RS1 remains held at 2/2 and manual R at 1/1.

**Project:** Timeline statuses

**Goal:** A creator keeps everything a shot is made from (previs, guides, drafts, approved takes) in the timeline, sees each piece's status as a coloured tag, watches it all in the editor, and exports only what is meant to ship. They can also open any shot's plan read-only to see what it is made from and how each piece will be used.

**Status:** active

**Owner:** `steerable-motion-orchestrator` (Release 18 [steerable-motion lane](../../releases/18/briefs/steerable-motion.md); Lead reassignment 20 Dec 2026)

**Estimate:** About 11 to 14 engineering days across Runtime, Agent, App and the Retake docs: 6 to 8 for statuses, where TS-14 (editor preview) and TS-18 (placement) carry most of the uncertainty, and 5 to 6 for the plan view (TS-20 to TS-25), which does not wait on TS-1.

**Waiting on:** The Run start PR to merge, then the Lead's plan claim; Release 17 placement is ruled ([Lead ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7459686697)).

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [AA-001 — sustained creative work](../../vision/gaps/AA-001-sustained-creative-work.md) (primary), [F-003 — creative execution](../../vision/gaps/F-003-creative-execution.md) (supporting).

## Outcome and scope

Today a track's `role` is `output` or `source`, and a `source` track is dropped from both export and the editor's preview. There is no way to tag a single clip or a whole shot, no way to add a project's own kinds of material, and shots turn `source` tracks back into `output` when they are placed in a cut. So a recast's previs, anchors, masks and draft takes either sit outside the timeline as loose media ids in a shot plan, or they render.

This project replaces the two-value track role with one extendable **status**:

- **What a status is.** A record `{id, label, colour, renders, description}`. Built in: `output` (renders), `reference` (today's `source`), `previs`, `guide` and `draft` (none of these render). A project adds its own in the timeline's open `meta` namespace, and a pack can declare them, with an `x-` prefix (for example `x-temp-vo`), following the element role pattern in astrid-agent `astrid/core/element/metadata.py`.
- **Where it is set.** On a shot, a track or a single clip. A clip's effective status is its own, else its track's, else its shot's, else `output`. One status per item, so whether it renders is never ambiguous.
- **Rendering.** One shared predicate decides what renders, in the export payload builder and the audio mix; shot placement carries the status through.
- **The editor.** It shows every status: a coloured chip on clips, track headers and shot bands, with the full name and description on hover, and a faint hatch on material that will not render. A toggle switches preview between **Output only** (what export renders), which is the editor's default, and **Everything**, one click away (the default as shipped, by [Lead RULING](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7682149312), 13 Dec 2026; row R1.4). The status picker lists every status and can add a new one with a colour and a renders choice.
- **Retake.** A shot holds a previs lane, its guide material and a takes lane. Takes arrive as `draft`; approving one in the shot plan makes it `output`. The plan's `takes` point at clips. Its inputs become one list (see Plan view).
- **Plan view.** A shot's plan says what the shot is made from and how each piece will be used, in a form that works for any shot list, with H3 as one reader of it.
  - **The overall note.** The plan's existing `intent` is documented as the shot's overall note: one short paragraph on how the inputs fit together. `check` stays separate.
  - **Inputs.** One list. Each entry names one thing and says in one line how it is used: `media` (a media id), `clip` (a clip on the timeline), `from` (another shot's take, such as the next shot's approved take for a bridge, or an earlier step's output: `{shot, step}`) or `make` (text for something still to be made). It carries a required `note`, and optional `use` (a tag), `for` (which character), `at` (a time), `range` (part of a source) and `step` (for a shot made in several steps). It replaces `references`, `masks` and `voice`.
  - **Steps and the checklist.** A shot made in several passes lists them in order in `steps`, each just `{name, note}`: first this, then that using its output. An input names the step that uses it (`step`), and a take names the step it finished (`step`). Nothing else is stored: the checklist is worked out from the plan. Inputs with `make` are still to make, a step with a take is done, and the next step is ready when all its inputs exist. A one-step shot has no `steps`.
  - **Use tags.** An optional, open vocabulary in film words, not model words: start, end, keyframe, character, look, motion, source, mask, voice and layout are built in, each with a label, a colour and the extra field it asks for (keyframe asks `at`, source asks `range`, character asks `for`). Projects and packs add their own with the `x-` prefix, as for statuses. An entry with no tag is valid: an agent reads its note.
  - **How H3 reads it.** The H3 pack maps each tag to its request fields and lists, per Retake method, the tags a shot needs, as warnings, never refusals. Recipes fill their holes from inputs by tag, so `--from-shot` works for every recipe, not only the fixed-audio redub. `timelines shots plan list --assets` shows each shot's checklist: every input as have or make, every step as done, ready or waiting, and what each step needs.
  - **In the editor, read-only.** A shot with a plan shows a plan chip on its band, coloured by plan status. Selecting the shot shows a plan card: the overall note, the line, who is on screen, the method, the steps as a checklist, the inputs as thumbnails with their tag and note (things still to make as empty slots), the takes and the check. The card's footer says to ask the agent to change the plan, with a button that puts the shot's name in the chat box. The app never edits a plan; the agent stays its only writer.
- **Compatibility.** None, by the owner's rule: `role` is replaced by `status`, not aliased. A document with the old `role` is refused, including `role: "source"` and `role: "output"`.

In scope: the Runtime timeline schema, astrid-agent (data, SDK, CLI, rendering, Retake docs and shot plans), astrid-app (editor display, picker, preview toggle and the read-only plan card) and the Minkhole cut as the proving project.

Deferred: free-form multi-value tags with no render meaning; status-based permissions or locking; batch status rules; editing shot plans in the app.

## Existing work and decision

The track role already runs end to end. The Runtime schema publishes the `output`/`source` enum. astrid-agent drops `source` tracks in one function, `_exclude_source_tracks` (`astrid/core/timeline/banodoco_composer.py:127`), which visualize, Remotion and three.js all go through. astrid-app has a role picker, a "Source" chip and one projection (`data/timelineOutputProjection.ts`) used by both preview and export. So the change widens an existing contract instead of adding a parallel one. Findings and alternatives are in [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

TS-1, the Runtime schema, goes first, because astrid-agent and astrid-app both pin it. Agent data work (TS-2 to TS-6, TS-8 and TS-9), App display work (TS-10 to TS-13 and TS-15) and the Retake docs (TS-16) then run in parallel. TS-7 (shot placement) and TS-14 (editor preview) follow, then TS-17 and TS-18 (Retake placement and approval), then TS-19 (Minkhole). The plan view does not depend on TS-1 and runs alongside: TS-20 and TS-21 first, then TS-22 and TS-23, then TS-24 and TS-25. See [tasks.md](tasks.md).

## Interfaces and handoff

- **Consumes:** the Runtime timeline schema at `release/17/main` `def73d7c`, vendored into astrid-agent through `runtime.lock.json` and into astrid-app; astrid-agent `release/17/main` `93674807`; astrid-app `release/17/main` `8187f39d`.
- **Produces:**
  - a timeline schema with an open `status` on tracks and clips and a status registry in `meta`;
  - an SDK and CLI to set and select statuses (`tag(status=)`, `--status`, `status=guide`);
  - one render predicate used by every export path and the audio mix;
  - editor chips, picker and preview toggle;
  - Retake docs and shot-plan behaviour that place and promote takes by status;
  - a shot-plan input list with notes and use tags, recipe filling by tag, `plan list --assets`, and a read-only plan card in the editor.
- **Limits:** a timeline written with custom statuses is not readable by a build without this change. The schema change is a contract change across three repositories, so their pins move together.

## Completion

- **Minkhole.** The Minkhole cut holds each shot's previs, guides and takes as statuses. In the editor, Everything plays all of it with the chips visible, and Output only matches the exported render frame for frame.
- **Plan view.** Each Minkhole shot with a plan shows a plan chip on its band. Selecting it shows the overall note, the inputs with their tags and notes (things still to make as empty slots), the steps as a checklist, the takes and the check, and points to the agent for changes. Nothing in the card edits the plan. Every installed H3 recipe fills from a Minkhole plan by tag. This line is unmet at the Release 17 cut and carries to Release 18 as its own row, `R18-TAGS` in [tasks.md](tasks.md), unchanged ([Lead RULING](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7675157587) item 2; row added by [Lead RULING](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7682149312)).
- **Custom status.** An added status with `renders: false` disappears from export and stays in the editor.
- **Old documents.** A document with the old `role` is refused, not read.
- **Negative cases:**
  - a `draft` clip placed above the `output` take is absent from export;
  - an unknown status without the `x-` prefix is refused when set;
  - approving a shot whose take clip is not `output` is refused;
  - an unknown use tag without the `x-` prefix is refused when set;
  - a recipe whose tagged input is missing stops and names the tag and the shot;
  - a plan in the old `inputs` shape is refused, naming the convert command.
- **Integration.** All of this is proved on `release/17/main` with the Release 17 candidate. Qualification (Plan 124) decides whether it ships.
