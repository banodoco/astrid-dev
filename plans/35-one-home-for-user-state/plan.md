# One home for user state

> **15 Dec 2026 (Lead under owner delegation)** — [Release 17 cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563). Carried rows continue in [Release 18](../../releases/18.md#included-plans). Continue release/18/plan-35 59b8b279ce1a4656c199a607a927d65be5ed74cc. Continue state and export work under the current holds. S35-6 remains outside scope.

> **Draft reconciliation:** The dated Release 16 proposal below supersedes conflicting historical scope or dependency wording for review only. Existing statuses, decisions and delivery authority remain the historical record until the owner accepts a change.

**Project:** One home for user state

**Goal:** User choices, project choices and project work live in the Runtime (app-state and project documents), not in side files, env variables or browser storage; machine bootstrap state stays local.

**Status:** active

**Owner:** dependable-orchestrator

**Estimate:** TBD — prepared R16 CPU queue completed (11/11); size deferred scope separately

**Waiting on:** Prepared R16 CPU implementation and reviews finished 26 Nov, all 11 packets landed in Agent/Runtime release/16/main ([Lead receipt](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7191806062); [P35 board](https://github.com/banodoco/astrid-dev/issues/2033)). Not a R15 contribution or whole-project completion. The [Lead started grant ledger and revocation work](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7320363735) on S35-4a/4b for the Plan 90 dependency. Runtime landing and the Agent lock move wait for Plan 38 Agent. The rest of the [planned follow-ups](tasks.md#later-real-hardware-qualification-not-in-release-16) remain paused.

**Vision gaps:** [Local-first projects](../../vision/gaps/F-005-local-files-cloud-assist.md) (primary) · [User control and recovery](../../vision/gaps/F-002-safe-user-control.md) (supporting).

**Contributing:** [Astrid development skill](https://github.com/banodoco/astrid-dev/blob/257a80bab15f753f1164994ca024efd01a4205e0/agent/start.md).

**Historical opening wording, 9 Nov 2026.** The plan began as a draft that was not ready for execution: user choices, project choices and project work were to have one home, the Runtime, where today they are spread over side files, environment variables and browser storage. That wording is kept as the plan's starting point and no longer describes its rows. Current state of the rows (11 Dec 2026, Lead REQUEST [7609759756](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7609759756)): Of its 32 rows, 24 are closed with their merges recorded, 6 are carried to Release 18, and 2 are open in Release 17. Neither open row is executable today. S35-4a1 waits on Plan 38's landing on astrid-agent release/17/main, and S35-6 needs a real machine with a native Pinokio install. The rows carried to Release 18 are S35-2b3, S35-2dL, S35-4w, S35-4j, S35-4r and S35-4c, each with the dependency it waits on named in its row. The XC-2 and pin order and the Plan 90 interface gates are unchanged.

## The rule

- **User choices** go to Runtime app-state (`/v1/app-state/user/{key}`).
- **Project choices and project work** go to `project_documents`, adding a document kind where one is missing.
- **Machine bootstrap state** stays a local file: anything read before the Runtime starts, or bound to one machine. Examples are install records, the data root, the realm catalog, discovery, process control, source profiles, locks and engine install receipts.
- **Secrets** go to [Plan 36](../36-one-credential-path/plan.md).
- **Files owned by another tool** stay where they are (`~/.claude`, `~/.codex`, `~/.hermes`, standalone VibeComfy's own `[library]` and ComfyUI address).
- A check flags any new `Path.home()`, XDG or `localStorage` write that is not on the keep list.
- **In the browser, one API.** The App already has one settings store (`src/shared/settings/settingsStore.ts`, `defineSetting`, `declarations.ts`). It keeps settings in Runtime app-state, with a localStorage snapshot for first paint and an unreachable Runtime, and has `user`, `timeline` and `device` scopes. Every browser key goes through it:
  - add a `project` scope, backed by `project_documents`;
  - add a `draft` scope: an IndexedDB recovery slot, cleared by a save receipt (today `timelineDraftIndexedDb.ts`);
  - add a `boot` scope: a value needed before the Runtime connects, such as the boot theme, the entry routing (`astrid:prefers-app`) and the onboarding fallback;
  - keep `device` for genuinely per-browser values, such as file-system handles and maybe preview volume.

  Raw `localStorage`, `sessionStorage` and `indexedDB` use outside that layer fails a lint, except for an explicit allowlist (for example the layer itself and the handle store).
- **Last-used generation settings are not stored at all.** They are the inputs of the latest generation in that scope (project, shot or tool), read from the Runtime's generation and task records (`generations.source_task_id`, `metadata_json`). Only explicit choices are stored, as settings: a project's defaults and a shot's "inherit project defaults" flag. Step 0 confirms that a generation's task keeps its full inputs; if not, the generation record gains them.

## Goal and scope

- **Included (from the audit):**
  - **App duplicates:** the last-opened project is kept in localStorage and in app-state `ui.preferences`, although the Runtime has `project_selections` and `/v1/projects/selection`. Extension settings are in localStorage and IndexedDB, although the App's settings layer reserves app-state `ext.*`.
  - **Project work held only in one browser:** hidden shots, inpaint strokes, effect drafts and pending join clips.
  - **Per-project last-used generation settings in localStorage** (shot, join-segment, lightbox edit and LoRA settings): replaced by reading the latest generation's inputs (see the rule). The explicit project defaults join [Plan 12](../12-multiple-inference-routes/plan.md)'s per-project generation settings.
  - **Browser keys that bypass the settings layer:** `usePersistentState`, `useEditorSettings` device keys, the extension service's own localStorage backing, the two extension stores, the media-import recovery record, and onboarding and connection flags. Each is either moved behind the layer with a scope, or deleted.
  - **Agent user choices in side files:** the skills opt-outs and setup selection (`~/.local/state/astrid/skills.json`), the pack `disabled` list (`pack-sources.json`), `~/.astrid/compute-profiles/`, and the `ASTRID_PREFERENCES_IN_PROMPT` toggle.
  - **RunPod lease state** (`<data_root>/runpod/<account>/claim.json`) moves to the Runtime's remote activation record. The file lock stays local.
  - One-time import from each old location, then the old copy is no longer read.
- **Not included:** generation settings and RunPod preferences, which [Plan 32](../32-generation-placement-targets/plan.md) T6d moves; secrets ([Plan 36](../36-one-credential-path/plan.md)).
- **Still undecided:** whether timeline draft `.current` pointers and the sync ledger move; device-only UI keys (decided key by key).

See [tasks.md](tasks.md) and [inputs.md](inputs.md).

## Completion

Every user choice and every piece of project work in the audit's MOVE list is read from and written to the Runtime, with its old location imported once and then ignored. The keep list is documented. The check fails on a new side store.

## Proposed Release 16 reconciliation — 25 November 2026

Draft pending independent review and owner scope agreement; preserve existing task progress and accepted decisions. Source: [SYN-01 original](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md).

The authority table identifies an owner for each object and custody phase; import-once deletion is not sufficient. Runtime may own portable preferences/grants; project state, hidden personal choices, URL intent, device bootstrap/receipts/locks, unique pending drafts/imports and secrets remain distinct. Known bounded app state is not a giant outbox. Retiring a store requires proof its unique work is migrated and recoverable.
