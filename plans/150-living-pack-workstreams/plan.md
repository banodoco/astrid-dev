# Living pack workstreams

**Project:** Living pack workstreams

**Goal:** Creators and agents get version-pinned runnable examples beside every Astrid pack workstream, durable local field notes that survive pack upgrades with drift detection, and an explicit upstream PR flow that turns proven local discoveries into curated pack workstreams.

**Status:** queued

**Owner:** Unassigned

**Estimate:** TBD

**Waiting on:** Owner decisions D1–D4 in [inputs.md](inputs.md#owner-decisions) (release placement, local overlay storage boundary, one-screen cap enforcement, and upstream PR submission path) plus post-Release 18 Steerable Motion and Dials pack pins.

**Start:** [Contributor guide](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Inputs](inputs.md) · [Tasks](tasks.md)

**Vision gaps:** [CI-001 agent learning loop](../../vision/gaps/CI-001-agent-learning-loop.md) (primary), [F-004 pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (supporting) and [CA-004 sharing and discovery](../../vision/gaps/CA-004-sharing-and-discovery.md) (supporting).

## Outcome and scope

A creator opens a pack workstream such as Dials steering inside Astrid or asks an agent how to use it. Beside the concise one-screen workstream, both see **version-pinned runnable examples** backed by real receipts (who created it, under what licence, on which pack and model versions, the runnable request, output hash, poster frame, last-verified version, and an explicit confidence tag: `tested`, `reported`, or `best guess`). When the creator or their agent discovers a nuance during real work—for instance, a Dials rack range or seed sensitivity—they save it to **"Your field notes"**, a local overlay stored outside the read-only installed pack tree so pack upgrades never overwrite it. When the installed pack advances past the version a note was pinned against, Astrid surfaces explicit **version drift** rather than silently pretending the note still holds. When a local field note is backed by reproducible run evidence, the creator or agent can trigger an explicit **`Propose PR`** flow that drafts a tight, one-screen-capped upstream pull request against the pack's git repository; maintainers curate and promote it into the shipped pack workstream.

**Convention boundary (zero Otto Python dependency).** Astrid packs mirror Otto's Markdown-first authoring convention—`workstreams/` directories, `parent:` links for hierarchy, and `skill: true` frontmatter for independent agent discovery—as pure data and pack-side/Agent-side tooling. Neither Astrid Agent, Astrid Runtime, Astrid App, nor any creative pack imports Otto Python modules at runtime or build time.

**Included deliverables:**

1. **Pack workstream convention and version-pinned runnable example records.** A small, versioned schema and validator for pack `workstreams/*.md` (mirroring `workstreams/`, `parent:`, `skill: true`, plus a one-screen length cap that forces sharpening over wiki bloat) and co-located runnable example records carrying `creator`, `licence`, `pack_version`, `model_version`, `runnable_request`, `output_hash`, `poster_frame`, `last_verified_version`, and `confidence` (`tested`, `reported`, or `best guess`). Surface workstreams and examples consistently to both the App UI and Agent skill/tool discovery.
2. **Local "Your field notes" overlay with upgrade survival and version-drift flags.** A user-owned local overlay stored outside read-only installed pack trees so pack install, upgrade, and rollback never delete or corrupt creator notes. Surface notes beside the matching pack workstream in both Agent and App, and flag version drift whenever the installed pack version exceeds the note's `pinned_pack_version` (with a one-click re-verify or dismiss action).
3. **Explicit `Propose PR` upstream flow and end-to-end Dials proof.** A creator-triggered, explicit-consent workflow where an agent drafts a proposed upstream edit (sharpening the workstream within its one-screen cap and attaching a validated runnable example record from verified run receipts) and opens or stages a PR against the pack's git repository (no background telemetry, no silent pushes, no unreviewed auto-merges—maintainers curate and promote). Verified end to end by taking one real Dials discovery from local field note → upstream PR against `banodoco/Steerable-Motion` (`subpacks/dials/`) → curated pack workstream.

**Boundaries and deferrals:**

- **Post-Release 18 only.** Not a Release 18 gate, card, or review stop. Adds no changes to Release 18 briefs or branches.
- **No Hivemind federation prerequisite.** Local field notes and git PRs work directly against a pack's declared source repository without waiting for [Plan 22](../22-hivemind-protocol/plan.md) or [Plan 49](../49-contribution-discovery/plan.md). Example records stay clean, structured files that future search indexes can read later.
- **No silent knowledge capture or auto-publication.** Writing a field note is explicit and private by default; opening an upstream PR always requires explicit creator consent and shows the exact diff and sanitized assets before anything leaves the machine.
- **No second pack installer or marketplace.** Consume the pack installation, tree-digest, and upgrade transaction contracts owned by [Plan 141](../141-steerable-motion-extraction/plan.md) and [Plan 142](../142-pack-relationships/plan.md).

## Existing work and decision

Build on [Plan 73](../73-markdown-first-agent-skills/plan.md) for the Markdown-first `workstreams/` + `skill: true` authoring idiom, [Plan 141](../141-steerable-motion-extraction/plan.md) and [Plan 142](../142-pack-relationships/plan.md) for read-only installed pack trees, `pack.yaml` metadata, and source provenance, [Plan 35](../35-one-home-for-user-state/plan.md) for user-owned state boundaries, and [Plan 140](../140-h3-reference-controls/plan.md) for the installed Dials subpack (`Steerable-Motion/subpacks/dials/`).

Keeping the workstream format as plain Markdown with frontmatter (`parent:`, `skill: true`, `description:`) and co-located JSON/YAML example records is the smallest sound approach: pack authors edit ordinary git-tracked files, Astrid validates them without importing Otto, and every pack gets both human-readable UI help and agent-discoverable skills from one source. Storing `"Your field notes"` outside installed pack directories prevents pack upgrades from wiping local learning while avoiding mutable writes inside content-addressed pack trees. Putting maintainers in charge of PR curation—backed by a hard one-screen workstream cap—prevents pack documentation from turning into an unmaintained wiki.

See [inputs.md](inputs.md#planning-evidence) for prior-art details, alternatives compared, and the four open owner decisions (D1–D4). This plan is a queued draft and is not yet accepted for execution.

## Sequence and readiness

1. **Contract and schema freeze (LPW-1 → LPW-2 → RS1).** Reconcile post-R18 installed pack paths, `pack.yaml` source metadata, and user-state homes (`LPW-1`), then define the standalone workstream + runnable-example schema, confidence enum, one-screen cap rule, and validator (`LPW-2`). Hold an early contract review (`RS1`) before building UI, overlay persistence, or PR automation on top of the persisted format.
2. **Parallel vertical slices (LPW-3, LPW-4, LPW-5).** After `RS1`, implement read-only pack workstream + example surfacing in Agent and App (`LPW-3`), local `"Your field notes"` overlay storage with upgrade-survival and version-drift detection (`LPW-4`), and the `Propose PR` diff/sanitization/submission flow (`LPW-5`) with clean contract boundaries.
3. **Editorial polish and real-world Dials proof (LPW-6 → LPW-7 → LPW-8 → R).** Refine workstream, drift-banner, and PR-preview copy for plainness and conciseness (`LPW-6`, route `T`), author initial living workstreams on `subpacks/dials/` (`LPW-7`), execute the end-to-end proof from a real Dials discovery through local field note → upstream PR → curated pack workstream (`LPW-8`), and close with an integrated review (`R`).

Recording this plan does not authorize implementation, release placement, or spend. See [tasks.md](tasks.md) for task scopes, dependencies, routes, and focused proofs.

## Interfaces and handoff

| Upstream / downstream | Consume and return |
| --- | --- |
| [Plan 141](../141-steerable-motion-extraction/plan.md) & [Plan 142](../142-pack-relationships/plan.md) | Consume installed `pack.yaml` identity, `pack_version`, tree digest, source repo URL, and read-only install/upgrade transaction guarantees. Produce validated `workstreams/` and example-record discovery without modifying the installer transaction. |
| [Plan 140](../140-h3-reference-controls/plan.md) (`Steerable-Motion/subpacks/dials/`) | Consume a qualified installed Dials subpack and real generation receipt for the end-to-end `Propose PR` proof. Return a curated one-screen Dials workstream and version-pinned runnable example record. |
| [Plan 35](../35-one-home-for-user-state/plan.md) | Conform `"Your field notes"` storage to Astrid's user-state boundary (no ad-hoc `Path.home()` or raw `localStorage` leaks; decision D2 confirms exact backing store). |
| [Plan 23](../23-agent-learning-integration/plan.md) & [Plan 49](../49-contribution-discovery/plan.md) | Return structured, version-pinned, licence-tagged example records and sanitized local notes that future learning loops and contribution indexes can ingest without re-parsing prose. |
| [Release 19](../../releases/19.md) / [Release 20](../../releases/20.md) | Unplaced until owner ruling D1 assigns a target release. |

Before implementation, record pinned Agent, Runtime, App, and `Steerable-Motion` SHAs in [inputs.md](inputs.md#source-identities). Link product PRs and the final integrated completion PR here per [contribution workflow](../../docs/contribution-workflow.md#submit-a-completed-project).

## Completion

All three deliverables work together on an installed Astrid build with zero Otto Python imports:

1. **Runnable examples:** A pack ships `workstreams/*.md` (`parent:`, `skill: true`, within the one-screen cap) plus validated runnable example records carrying creator, licence, pack + model versions, runnable request, output hash, poster frame, last-verified version, and confidence (`tested`, `reported`, or `best guess`). Both App UI and Agent skill discovery surface them; invalid records (missing licence, unknown confidence tag, mismatched hash, or over-cap workstream) fail validation clearly.
2. **Local field notes & drift:** A creator or agent saves a local note in `"Your field notes"` outside the read-only installed pack tree. Upgrading the pack preserves the note intact and flags version drift against the new installed `pack_version`, while keeping private notes strictly local.
3. **Explicit `Propose PR` end-to-end Dials proof:** Starting from a real Dials discovery on an installed `Steerable-Motion` (`subpacks/dials/`) build, the creator/agent captures a local field note with run evidence, previews the sanitized diff and one-screen workstream update, explicitly approves `Propose PR`, opens a real upstream PR against the pack repository, and verifies that the curated workstream and version-pinned example load cleanly after pack update.

Negative proofs required: unconsented network/git push is refused; missing/invalid auth falls back cleanly to a local patch/PR bundle without losing the draft; unverified claims cannot be tagged `tested`; and uninstalling/upgrading a pack never deletes local field notes.
