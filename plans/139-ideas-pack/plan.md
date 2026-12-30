# Ideas pack

**Project:** Ideas pack

**Goal:** A creator keeps several ideas on a shot, each with its own assets and instructions, turns any idea into a pending task bound to a mechanism that runs it, and sees each result land on that idea, where they can filter, mark done, use one or add it to the timeline, all from a pack rather than a core feature.

**Status:** queued

**Owner:** Unassigned

**Estimate:** About 28 to 32 engineering days across Runtime, Agent and App (critical path about 20 working days with parallel workers), after Plan 126 lands; see [tasks.md](tasks.md).

**Waiting on:** The owner's decisions D1 to D8 in [inputs.md](inputs.md#owner-decisions); Plan 126 (Timeline statuses) merged into a release main; release placement (D7: design now, code in Release 19).

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [AA-001 — sustained creative work](../../vision/gaps/AA-001-sustained-creative-work.md) (primary), [F-003 — creative execution](../../vision/gaps/F-003-creative-execution.md) (supporting).

## How it works

1. **Create.** On a shot, the creator or the agent adds an idea (`astrid ideas add`, or **Add idea** in the shot inspector): a name, instructions and inputs, stored as one `ideas.idea` Runtime project document attached to that shot.
2. **Find it from the timeline.** Clicking the shot's footage selects the shot, and the inspector shows its brief card and ideas. The shot band chip and the shot's row in the Shots panel show "3 ideas · 1 running · 1 in use", and the Shots panel filters by the same states.
3. **Bind and run.** The idea is bound to a recipe, a stored request or "manual", which makes it `pending`. **Run** reserves an attempt on the idea, admits one Runtime task with a permanent idempotency key and an origin link, and records the task id; a crash or double click never makes a second task.
4. **Result.** When the task finishes, reconcile writes its outputs as results on that idea, never on the timeline. The card shows `generated`; **Use this one** or **Add to timeline** then makes one guarded timeline commit, and **Done** marks the idea finished.
5. **Move to tables.** When Plan 57 ships, a new pack version declares its own tables. The Runtime fences the pack's document kinds, copies every idea, attempt and result into rows in one transaction, keeping ids and versions, and the pack's record module switches to the tables. Nothing else in the pack changes.

## Outcome and scope

Ideas become a **pack**, `ideas`. The pack owns the data, the commands and the editor UI. Core gains only small general primitives that any pack can use, and a second small pack proves they are general. The full spec is [design.md](design.md).

When this is done:

- **Ideas on a subject.** A creator or the agent adds any number of ideas to a shot. Each idea has a name, general instructions and its own inputs (assets, using Plan 126's input rows), and it inherits or overrides the inputs in the shot's brief. An idea can also attach to a clip, media, the project, a task or another record. Each idea keeps a revision, and every run records the revision it ran.
- **Two stages.** First, what we want: the idea. Second, how to run it: a **binding** to an `h3` recipe (filled from the shot and the idea, as `--from-shot` does today), to a generation entry with a stored request, or to "manual". A bound idea with no run is a **pending task**.
- **One run per click.** `astrid ideas run` (or **Run** in the panel) reserves an attempt and submits it with an idempotency key, and stamps the task with an origin link back to the idea. Refreshing, double-clicking or crashing between submit and record cannot create a second task for the same attempt. A run made by hand is linked with `ideas link`.
- **Results land on the idea.** When a task finishes, its outputs are recorded on that idea and so appear on that shot. Failures and retries are recorded on the same attempt. This writeback never edits the timeline; only an explicit "use" or "add to timeline" does. That answers the Plan 66 critique.
- **States and done.** Each idea shows one derived state:
  - `draft`
  - `pending`
  - `submitting` (briefly, while a run is reserved)
  - `queued`
  - `running`
  - `unknown` (a reserved run whose task cannot be confirmed)
  - `failed`
  - `generated`
  - `on timeline`
  - `chosen`
  - `archived`

  Separately, the creator can mark an idea **done**, with a note, and undo it. Lists and the panel filter by state, by completed, and by done or not done.
- **Use this one; add to timeline.** From a result, **Use this one** places it if needed and makes it the shot's `output` take (Plan 126 TS-17). **Add to timeline** places it as a `draft` take on the shot's takes lane (Plan 126 TS-18). Both are one guarded timeline commit and reuse Plan 126's code.
- **In the editor.** The shot inspector shows the brief card (Plan 126's TS-23 card, moved into the pack) and the shot's ideas, with a filter bar, input and result thumbnails, attempt status, and the Run, Retry, Use this one, Add to timeline and Done actions. A chip on the shot band summarises the shot's ideas, and an asset-panel list shows ideas across the timeline. It follows the editor's own styling and is proven with screenshots.
- **The shot plan moves into the pack.** The shot plan's code, CLI, docs and App card leave core for the pack, and the shot plan becomes the pack's **brief**. Old timelines and `.astrid` archives that carry `metadata.plan`, in either Plan 126 shape, are read as they are and converted by an idempotent `ideas migrate`.
- **Second pack.** `review_notes` attaches notes, optionally at a frame, to clips, media, tasks and idea results, using the same primitives and no ideas code.

**Core primitives** (details and evidence in [design.md § 2](design.md#2-core-primitives)):

- **P1, pack records attached to a subject.** These are Runtime project documents typed by the pack manifest's existing `documents` section, queryable by subject and carried in `.astrid` archives.
- **P2, an origin link on tasks.** A defined `generation_intent.metadata.origin` plus `--origin` and `--idempotency-key` on `astrid generate`. There is no Runtime schema change.
- **P4, App access for pack UI.** Extensions learn the inspected subject and can read task state. A shot badge lets a pack show its summary on the shot band and in the Shots panel. A bridge lets an extension run its own pack's commands.
- **P5, pack-declared CLI commands** for `astrid <pack> …`.
- **P6, a fill-context seam,** so recipe filling no longer imports shot-plan code into core.

A core completion hook (P3) is **rejected**: the pack reconciles from durable task state whenever ideas are read.

**Shared with [Plan 155](../155-recorder-and-pack-kit/plan.md) (proposed):** it would own finding a pack's declared format and checking document writes. IP-2 would reuse that and add subjects, filters and archive rules.

**Storage:** no new table or database for now. Records are Runtime project documents, typed by the manifest. When [Plan 57](../57-pack-database-extensions/plan.md) gives packs their own tables, the pack moves its records there through Plan 57's documents-to-tables import, keeping ids, versions and references (decision D1; [design.md § 3](design.md#how-the-move-to-tables-works)). Shot metadata stays only as a compatibility read. The comparison is in [design.md § 3](design.md#3-storage-options-and-recommendation).

**Deferred:**

- side-by-side comparison of results;
- placement at a timeline time or track ([Plan 37](../37-generate-time-destination/plan.md), paused to Release 19);
- automatic placement after generation;
- a typed Runtime `origin` field;
- multi-device sync, which exists for no project data today.

Review comments are covered by the second pack.

## Existing work and decision

This plan builds on existing work.

- **[Plan 126](../126-timeline-statuses/plan.md)** built shot-plan input lists, steps, take clips, approval to `output` (TS-17), placement on the takes lane (TS-18) and the read-only plan card (TS-23). All of these are merged into the Plan 126 integration branches, but not yet into `release/17/main` or `release/18/main`, which still carry the older shape. This plan reuses that code unchanged and moves its entry points into the pack.
- **[Plan 66](../66-h3-composable-core/plan.md)** built the recipes that a binding uses. It cut automatic take recording until writeback rules existed; [design.md § 5](design.md#writeback-rules) defines them, and they never touch the timeline.
- **[Plan 131](../131-media-short-ids-follow-up/plan.md)**'s `run:` and `task:` handles already exist on Release 18 and are accepted as idea inputs.
- **[Plan 137](../137-predictable-timeline-archives/plan.md)** owns the `.astrid` writer, so archive carriage of records goes through it.

Most of the storage and UI plumbing already exists: Runtime project documents with compare-and-swap, the Agent `documents` CLI "for pack authors", App extensions' `ctx.creative.documents`, the editor-extension catalog that already scans every pack, and the generation pack's extension points. That is why the core changes are small. The draft this replaces put ideas into the core shot plan. The owner asked for a pack instead (13 Dec 2026). Evidence, alternatives and decisions are in [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

1. **IP-1 (now, read-only).** Settle the items design.md leaves Pending: document size limits, whether old document versions are kept, idempotent replay after 24 hours, and the App registration and allowlist path.
2. **Core primitives, in parallel.** Records (IP-2, then archives in IP-3 with Plan 137), pack CLI (IP-4), origin (IP-5), fill context (IP-6), App subject and task reads (IP-7), and the command bridge (IP-8, if D3 says so).
3. **RS1.** A review stop on the core primitives, because every pack builds on them.
4. **The pack.** Skeleton (IP-9), brief migration (IP-10, which waits for Plan 126 to land), ideas (IP-11), run and link (IP-12) and writeback (IP-13).
5. **RS2.** A review stop on writeback, the risk the Plan 66 critique named.
6. **Timeline actions and UI.** Use and place (IP-14), migrate (IP-15), docs (IP-16), the editor extension (IP-17 and IP-18) and visualize labels (IP-19).
7. **Second pack** (IP-20), the end-to-end proof (IP-21), and the final review rounds.

Code needs release placement (D7). The recommendation is Release 19 for code, with IP-1 as Release 18 preparation. Recording this plan authorises no implementation. Details are in [tasks.md](tasks.md).

## Interfaces and handoff

**Consumes:**

- Plan 126's shot-plan code, timeline statuses and placement, at its accepted commit on the release that carries it (now Agent `release/17/plan-126` 0f9bbc82 and App `release/17/plan-126` 0e302f04; to be re-pinned at IP-10);
- Plan 66 recipe fill (`generate … --template … --from-shot`);
- Runtime project documents, tasks, events and generations (Runtime `release/18/main` 889a4159);
- the App extension SDK (App `release/18/main` ddea1744);
- Plan 137's archive writer, for record carriage.

**Produces:**

- the general primitives P1, P2, P4, P5 and P6 (design.md § 2; P3 is rejected), each with an SDK or contract test another pack can build on;
- the `ideas` pack: the `ideas.idea` and `ideas.brief` record formats, the `astrid ideas …` commands, and the `haus.astrid.ideas` editor extension;
- `ideas migrate` for old `metadata.plan`;
- the `review_notes` pack.

Later plans can build on idea ids and result links, for example post-generation placement, comparison views, or Plan 37 destinations.

**Limits:**

- Records have no history beyond their version counter: the Runtime overwrites documents in place. Each attempt keeps the request it ran, and tables add a revision history.
- Records travel in `.astrid` only after IP-3.
- Nothing is synced between devices.

## Completion

On a Minkhole-structured fixture (Plan 126 TS-19's), one shot has a migrated brief and three ideas: an image-only generation bound to a recipe, a masked variation bound to an `h3` recipe, and one run by hand.

- **Before compute.** All three show `pending`; the third is bound to `manual`.
- **Runs land.** The two are run and the manual run is linked. Each result appears on its own idea with its task id and the revision it ran. The timeline is unchanged.
- **Failure and retry.** One run is made to fail. It shows `failed`; a retry re-queues the same task, and its result replaces the failure.
- **Filters.** "Completed" lists exactly the ideas with results. Marking one done and filtering by done lists only that idea.
- **Use and place.** "Use this one" makes the result the shot's `output` take, and the idea shows `chosen`. "Add to timeline" on another result shows `on timeline`.
- **Archive round trip.** Exporting to `.astrid` and importing into a clean project keeps every idea, attempt, result and done flag on the re-id'd shot.
- **Second pack.** A `review_notes` note on the chosen result's clip survives the same round trip.
- **Screenshots.** The panel is captured in light and dark themes.

**Negative cases:**

- a second `ideas run` on the same revision is refused, and a crash between reserving and recording replays one task, not two;
- concurrent writeback and a panel edit to the same idea both land;
- a result whose shot was deleted is listed as an orphan and never moved to another shot;
- a run without `--origin` is accepted and simply has no link;
- an old archive with v1 `metadata.plan` imports, displays read-only and migrates once; a second migrate changes nothing.

The proof is local, plus one hosted generation per route used. It says nothing about multi-device use or comparison views. Qualification follows the release that carries the code.
