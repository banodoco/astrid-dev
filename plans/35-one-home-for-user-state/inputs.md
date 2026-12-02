# Inputs: one home for user state

> **Draft reconciliation:** The dated Release 16 proposal below supersedes conflicting historical scope or dependency wording for review only. Existing statuses, decisions and delivery authority remain the historical record until the owner accepts a change.

[Plan](plan.md) · [Tasks](tasks.md)

## Audit, 9 Nov 2026 (code-read, unverified)

Three read-only sweeps covered astrid-agent (core and packs), VibeComfy, astrid-app and astrid-runtime. Each finding names a file and line on astrid-agent `int/32-one-generation-path` (about `e81beb439`), VibeComfy `main`, astrid-app `main` and astrid-runtime `29a338a`.

| Area | Location | Verdict |
|---|---|---|
| App | localStorage `lastSelectedProjectId` (and app-state `ui.preferences.lastOpenedProjectId`), `useProjectSelection.ts:139-214` | Move to `project_selections` |
| App | localStorage `astrid.ext.*` and IndexedDB `astrid.extension-state`, `extensionSettingsService.ts:99`, `extensionStateRepositoryProvider.ts:116` | Move to app-state `ext.*`; one store |
| App | localStorage `astrid-hidden-shots:*`, inpaint strokes, `video-editor:draft-effects`, pending join clips | Move to `project_documents` |
| App | localStorage `last-active-shot-settings-*`, `last-active-join-segments-*`, `lightbox-edit-last-used-*`, `last-edited-lora-*` | Move to `project_documents` and app-state (with Plan 12) |
| Agent | `~/.local/state/astrid/skills.json` (`disabled_defaults`, `setup_selection`), `skills/state.py:25-136` | Move the choices; keep `installs` |
| Agent | `~/.local/state/astrid/<profile>/pack-sources.json` `disabled`, `pack/source_setup.py:153-193` | Move `disabled`; keep `active` and `cached` |
| Agent | `~/.astrid/compute-profiles/*.json`, `compute_profile.py:73-210` | Move to app-state |
| Agent | `ASTRID_PREFERENCES_IN_PROMPT` (env only), `agent_context.py:56` | Move or delete |
| RunPod | `<data_root>/runpod/<account>/claim.json`, `packs/runpod/target_selection.py:294-571` | Move lease state to the remote activation record; keep the lock |
| Keep | install records, data root, realm catalog, discovery, process control, source profiles, locks, engine receipts, `vibecomfy.toml`, `custom_nodes.lock`, harness-owned files | Stay files |

Also reported, and sent to Plan 29 on 9 Nov: the saved-autostart guard reads `preferences.autostart`, but no code in astrid-agent or astrid-runtime writes that key (installer writes `choices.autostart`), and `ASTRID_ALLOW_UNQUALIFIED_GPU` is a no-op.

## Proposed Release 16 reconciliation — 25 November 2026

Draft pending independent review and owner scope agreement; preserve existing task progress and accepted decisions. Source: [SYN-01 original](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md).

Preservation covers the SC-35 correction, proposed D-SYN-3 grant revoke/restore, identity/actor/writer scope, current-host credential references and explicit default/tombstone policy. Keep acquisition journal before activation; do not equate lease intent, process custody and Runtime activation ownership. Explicit environment override remains an override, not a preference copied globally.

**D-SYN-3 — proposed, owner decision pending:** reusable grant revocation and restore must preserve current authorization and prevent revoked approvals from being revived. P35 owns the protected grant seam consumed by P90; do not treat a persisted hint as current consent.

## Open Release 17 custody decisions

The [Lead assigned Runtime/restore receiving to Plan 35 alongside S35-4b](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7332582068), with the dependable orchestrator accountable. The [Plan 90 paper proposal](../90-workflow-setup-exact-plan/evidence/rs1-5-custody-receiving-design.md) is evidence for the scope decision.

- **Open — typed operation storage.** Decide whether and where the Runtime realm operation store, retained witness and their recovery contract enter Release 17.
- **Open — restore hooks.** Decide managed realm restore, enrollment and explicit recovery responsibilities and their proof. Ordinary realm restore detection requires the retained independent witness. Whole-host rollback and total witness loss keep automatic admission and resume closed.
- The [Agent issuer decision](../90-workflow-setup-exact-plan/inputs.md#open-release-17-custody-decisions) stays with Plan 90. The dependable orchestrator owns the Plan 35/TR-1 grant-write boundary. Independent security review runs at the next declared Plan 35 or Plan 90 review stop. The Release 17 Lead owns carrying these scope decisions to the owner.
