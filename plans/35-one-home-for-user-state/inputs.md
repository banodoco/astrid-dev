# Inputs: one home for user state

> **Draft reconciliation:** The dated Release 16 proposal below supersedes conflicting historical scope or dependency wording for review only. Existing statuses, decisions and delivery authority remain the historical record until the owner accepts a change.

[Plan](plan.md) · [Tasks](tasks.md)

**Run start:** Lane [fixes](../../releases/18/briefs/fixes.md): the brief records the owner's go, authority and limits. The Release 17 carry covers S35-2a to 4b only. The [owner’s handoff](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7413464855) and [Lead’s launch decision](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7415083902) authorize the manager. Preserve the existing grants writer and the unresolved custody decisions. Release 18 custody of the carried rows is the [Lead RULING on carried-row custody](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7754774211) (16 Dec 2026): the fixes lane holds S35-2b3, S35-2dL, App and CLI, agent-green holds S35-4a1, portable-generation holds S35-4j and S35-4r, and timeline-format holds Export.


## Planning evidence

**Scope decision:** Accepted — Release 17 carries S35-2a through S35-4b under the [owner handoff](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7413464855) and [Lead record ruling](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7418176135). Existing writers, Plan 38 dependencies and the no-spend limit apply.

**Prior art:** Reuse the shipped Runtime app-state and project-document contracts and the Release 16 migration and grant work. Plan 38 owns startup custody, Plan 36 credentials, and Plan 90 the grant consumer. [Release 16 receipt](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7191806062)

**Approach:** Complete the bounded App migrations behind the existing Runtime APIs. Preserve bootstrap and acquisition authority until the Plan 38 dependencies resolve. Keep the sole grant writer and verify the HTTP, generated-client and restore joins on exact bases.

**Challenge:** Reviewed — the [SC-35 severity correction](./evidence/release-16-scoping/SC-35-severity-correction-01.md) separates portable state, custody and pending work. The Lead requires independent security review at the next already-declared Plan 35 or Plan 90 review stop. [Receiving boundary](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7332582068)

**Proof and limits:** The Release 16 CPU queue landed all 11 items. Runtime candidate `b1ba26e8` passed 127 focused tests, including 17 revocation cases, and reproduced its generated clients. Current-base and consumer joins, App proof and installed proof remain open. [Grant receipt](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7322098222)

**Review rounds:** Accepted — zero new rounds for the Release 17 carry. The historical [Runtime RS1](https://github.com/banodoco/astrid-dev/issues/2033#issuecomment-7182454772) and [Agent R](https://github.com/banodoco/astrid-dev/issues/2033#issuecomment-7183416613) each ran once and closed. Reviews run only at declared stops: a fresh reviewer's re-check of a card is a round and counts against the plan's rounds ([review](../../agent/roles/manager/review.md); Lead correction, 5 Dec 2026, retracting "independent per-task review"). Receiving-security review uses the declared Plan 90 stop. The pre-approved spare remains available if a finding requires it. The [Lead clarified](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7432955242) that the S35-2a0 replay re-check is an independent task readiness check, not an RS/R round; no new review row is needed. (Retracted 5 Dec 2026: that re-check was a review round and counts as the plan's pre-approved spare.) [Lead disposition](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7419695346)

**Readiness:** 2026-12-04 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:fe77d9bfec60ec24cd3238297f4a18629e9f2956d7729c3e17fc204ea8f63ccb
## Owner decisions

The owner and Lead accepted the named carry and the managed-only Runtime custody ownership below. No live RunPod run or spend is authorized. [Owner handoff](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7413464855) · [Release 17 limits](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7413487073)

- **Release 18 lane and carried-row custody (Lead, 16 Dec 2026, under the owner's standing permission):** the plan runs in Release 18's [fixes lane](../../releases/18/briefs/fixes.md), which holds S35-2b3, S35-2dL, App and CLI. Agent-green holds S35-4a1, portable-generation S35-4j and S35-4r, and timeline-format Export. Exact heads, holders, spent limits, holds, venues and paid bans are preserved, and nothing lands in `release/17/main`. [Lead RULING](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7754774211)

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

- **Accepted — managed-only Runtime custody.** Plan 35 owns the typed Runtime operation store, atomic journal/currentness and retained restore witness; Plan 90 owns fresh managed Agent issuer isolation. Exact cards, issuer interface, writer reservations and focused proof remain to be recorded before edits. Apply stays fail-closed until both sides land. [Lead decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7441478381)
- **Managed restore and recovery.** Ordinary managed realm restore detection requires the retained independent witness. Whole-host rollback and total witness loss keep automatic admission and resume closed; recovery remains manual. Exact restore hooks, enrollment and proof remain to be recorded. Preserve the existing grant writer and Plan 38 landing dependency. [Lead decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7441478381)
- The [Agent issuer decision](../90-workflow-setup-exact-plan/inputs.md#open-release-17-custody-decisions) stays with Plan 90. The dependable orchestrator owns the Plan 35/TR-1 grant-write boundary. Independent security review runs at the next declared Plan 35 or Plan 90 review stop. The Release 17 Lead owns carrying these scope decisions to the owner.
