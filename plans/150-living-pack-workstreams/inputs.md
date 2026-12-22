# Inputs — Living pack workstreams

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — Triggered by Owner REQUEST `#5476/7958309314` (22 Dec 2026 16:14Z) requesting a queued post-Release 18 plan for living pack workstreams; formal scope sign-off and release placement are open. Next: owner rules on D1–D4 below and selects a target release before authorizing implementation.

**Prior art:** Otto's Markdown-first workstream convention (`workstreams/` + `parent:` + `skill: true`) as adopted in [Plan 73](../73-markdown-first-agent-skills/plan.md) and documented in [agent/README.md](../../agent/README.md) and [create-or-update-workstream.md](../../agent/shared/workstreams/create-or-update-workstream.md) provides the authoring idiom mirrored here with **zero Python import of Otto**. Pack layout, read-only installation, tree digests, and upgrade/rollback transactions come from [Plan 141](../141-steerable-motion-extraction/plan.md) (`Steerable-Motion` root `pack.yaml`, `subpacks/dials/`, `docs/`) and [Plan 142](../142-pack-relationships/plan.md) (static metadata inspection without executing provider code). User-state boundaries follow [Plan 35](../35-one-home-for-user-state/plan.md) (Runtime app-state or declared managed user state, never ad-hoc `Path.home()` side files or raw `localStorage`). Prior learning and discovery framing comes from [Plan 23](../23-agent-learning-integration/plan.md) and [Plan 49](../49-contribution-discovery/plan.md), and [Plan 140](../140-h3-reference-controls/plan.md) supplies the real post-R18 `Steerable-Motion/subpacks/dials/` target for the end-to-end discovery → field note → upstream PR → curated workstream proof.

**Approach:** Keep pack workstreams as plain git-tracked Markdown under `<pack>/workstreams/` (mirroring `parent:` and `skill: true`) paired with structured, version-pinned runnable example records (`<pack>/workstreams/examples/<id>.yaml` or `.json`, frozen in LPW-2) validated by a pure-Python Astrid pack validator (no Otto import). Keep `"Your field notes"` in a separate user-owned overlay keyed by `(pack_id, workstream_slug)` so installed pack trees remain immutable and upgrades trigger clean version-drift flags instead of merge conflicts or data loss. Keep upstream curation boring and auditable via standard git pull requests drafted by an agent on explicit creator consent and bounded by a one-screen workstream cap. Alternatives rejected: (a) editing files inside installed pack directories (wiped on upgrade, breaks tree-digest verification); (b) importing Otto inside Astrid Agent/packs (unneeded runtime coupling between workspace governance tooling and creative packs); (c) building a hosted wiki or custom community backend before git PRs prove creator demand (adds infrastructure and invites stale wiki bloat).

**Challenge:** Pending — Initial draft queued ahead of Release 18 freeze; no independent architecture or UX sense check has run yet. Next: run a bounded sense check (or LPW-1 + RS1 contract review) once D1–D4 are ruled and post-R18 `Steerable-Motion` pack pins exist.

**Proof and limits:** Observable proof requires: (1) validator unit tests passing on valid and invalid workstreams/example records (including confidence tags, licence/hash checks, and one-screen cap); (2) installed pack upgrade test showing `"Your field notes"` survive untouched and surface version drift when `installed_version > pinned_pack_version`; (3) negative safety tests proving zero Otto Python imports, no silent writes to installed pack trees, and no unconsented git/network pushes; and (4) one real end-to-end proof on `Steerable-Motion/subpacks/dials/` taking a genuine Dials discovery from local field note → agent-drafted upstream PR → curated pack workstream. Limits: this proves the single-pack git-PR curation loop and local overlay, not multi-dataset Hivemind federation ([CI-002](../../vision/gaps/CI-002-federated-knowledge.md)) or cross-pack marketplace ranking ([CA-004](../../vision/gaps/CA-004-sharing-and-discovery.md)).

**Review rounds:** Pending — Recommend 2 review stops of at most 1 round each: `RS1` after `LPW-2` (to freeze the workstream frontmatter, runnable-example schema, confidence semantics, and one-screen cap before UI/overlay/PR code builds on them) and final `R` after `LPW-8` (to verify upgrade safety, consent boundaries, zero Otto coupling, and the live Dials end-to-end proof). Next: the owner confirms the review budget before authorizing a run.

**Run start:** Pending — No run is authorized; this plan is queued post-Release 18. Next: when the owner places Plan 150 in a release and authorizes execution, record the run-start fields or lane pointer here.

### Illustrative data shapes (non-frozen candidate for LPW-2 / RS1)

Workstream frontmatter inside a pack (`<pack>/workstreams/steer-with-dials.md`):

```yaml
---
parent: steerable_motion:workstreams/index
description: Steer H3 motion with a Dials rack without washing out subject identity.
skill: true
last_verified_version: "0.4.0"
---
```

Runnable example record (`<pack>/workstreams/examples/dials-slow-orbit.yaml`):

```yaml
schema: astrid.pack_example/v1
id: dials-slow-orbit
workstream: steer-with-dials
title: Slow orbital drift with preserved face lock
creator: "@example-creator"
licence: CC-BY-4.0
pack_id: dials
pack_version: "0.4.0"
model_version: "h3-ref2va-2026-12"
last_verified_version: "0.4.0"
confidence: tested            # tested, reported, or best guess
runnable_request:
  entry: steerable_motion:h3
  params:
    rack: "orbit_slow_v1"
    mix: 0.45
    seed: 1042
output_hash: "sha256:…"
poster_frame: "assets/dials-slow-orbit.webp"
```

Local `"Your field notes"` overlay entry (outside the read-only pack tree):

```yaml
schema: astrid.field_note/v1
id: fn_01j…
pack_id: dials
workstream: steer-with-dials
pinned_pack_version: "0.4.0"
updated_at: "2026-12-22T16:14:00Z"
confidence: tested            # tested, reported, or best guess
body: |
  Above mix 0.60 with two character refs, foreground hand motion smears on
  24 fps clips; keep mix <= 0.50 or add a framing reference.
evidence:
  generation_id: "gen_…"
  output_hash: "sha256:…"
  poster_frame_ref: "media://…"
```

## Owner decisions

Open decisions to resolve before `LPW-2` / implementation start:

- **D1 Release placement:** Where should Plan 150 land after Release 18?
  - Options: (a) Release 19 follow-on (right after R18 Steerable Motion + Dials extraction stabilizes), or (b) Release 20 (bundled with broader creator-workspace / native-runtime work).
  - Recommendation: Option (a) Release 19 follow-on, because the `workstreams/` + field-notes overlay is lightweight, zero-GPU-budget except for one Dials run, and immediately starts compounding real pack knowledge from R18 packs.
  - Default if unanswered: keep `queued` and unplaced until Release 19 scoping (recheck by 15 Jan 2027).
- **D2 Local `"Your field notes"` storage backing:** Where do local field notes live under Astrid's [Plan 35](../35-one-home-for-user-state/plan.md) state rules?
  - Options: (a) Runtime user app-state (`/v1/app-state/user/pack_field_notes/...`) with local Markdown export/edit support, or (b) dedicated user-data directory under Astrid's managed user state root (`<user_state>/field-notes/<pack_id>/<workstream>.md`) registered on Plan 35's keep list and exposed via Agent/Runtime APIs.
  - Recommendation: Option (b) Markdown files under Astrid's managed user state root, exposed through one Agent/Runtime service, so creators and external agents can inspect or back up notes as plain Markdown while keeping installed pack trees read-only and honoring Plan 35's single-owner boundary.
  - Default if unanswered: prototype the storage interface behind a single adapter in `LPW-2` and confirm Option (b) at `RS1` (recheck by 15 Jan 2027).
- **D3 One-screen workstream cap:** How strict should the one-screen cap be?
  - Options: (a) Hard validator error above a concrete budget (recommended: `<= 60` non-empty body lines or `<= 3,000` characters excluding frontmatter, with examples and posters stored in co-located example records rather than pasted inline), or (b) soft warning only.
  - Recommendation: Option (a) hard validator error in `pack check` and `Propose PR` preflight, with an explicit maintainer override flag only if ever justified—because a soft warning quickly decays back into wiki bloat.
  - Default if unanswered: apply Option (a) (`<= 60` non-empty body lines / `<= 3,000` chars) in the `LPW-2` candidate schema for `RS1` review (recheck by 15 Jan 2027).
- **D4 `Propose PR` submission path:** How should `Propose PR` handle git/GitHub authentication for creators?
  - Options: (a) Support direct PR creation via configured GitHub CLI/token (using the creator's fork or branch) **and** always offer an offline/auth-free fallback that exports a clean branch/patch + PR body bundle, or (b) require GitHub OAuth inside Astrid App first.
  - Recommendation: Option (a), so creators and agents can propose PRs immediately using existing git/GitHub credentials without blocking on a new App OAuth flow, while creators without CLI auth still get a ready-to-submit patch bundle.
  - Default if unanswered: build Option (a) in `LPW-5` (recheck by 15 Jan 2027).

## Source identities

Pending — Record exact repository refs and 40-character SHAs before code work starts (at `LPW-1`):

- `banodoco/astrid-agent`: target release branch (TBD by D1) — pack schema, validator, skill/workstream loader, field-notes service, and `Propose PR` command.
- `banodoco/astrid-runtime`: target release branch (TBD by D1) — user-state API exposure if D2 routes through Runtime.
- `banodoco/astrid-app`: target release branch (TBD by D1) — workstream + runnable-example drawer, `"Your field notes"` editor/drift banner, and `Propose PR` preview UI.
- `banodoco/Steerable-Motion`: post-Release 18 `main` / release pin (`subpacks/dials/`) — host pack for the initial Dials workstream and the end-to-end `Propose PR` proof.

## References

- Owner REQUEST `#5476/7958309314` (22 Dec 2026 16:14Z): draft Plan 150 — Living pack workstreams as a post-Release 18 follow-on plan.
- [Plan 73 — Markdown-first agent documents and generated skills](../73-markdown-first-agent-skills/plan.md)
- [Plan 141 — Steerable Motion extraction](../141-steerable-motion-extraction/plan.md)
- [Plan 142 — Pack relationships](../142-pack-relationships/plan.md)
- [Plan 140 — Steerable Motion reference controls](../140-h3-reference-controls/plan.md)
- [Plan 35 — One home for user state](../35-one-home-for-user-state/plan.md)
- [Plan 23 — Agent learning integration](../23-agent-learning-integration/plan.md)
- [Plan 49 — Contribution discovery](../49-contribution-discovery/plan.md)
- [Create or update a workstream](../../agent/shared/workstreams/create-or-update-workstream.md)
