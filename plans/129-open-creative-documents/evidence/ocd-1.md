# OCD-1 — Pin the baseline

12 Dec 2026 · [Tasks](../tasks.md) · [Lane brief](../../../releases/18/briefs/timeline-format.md) · [Card check](card-check.md)

## What this records

Exact source pins for the timeline baseline, the fixtures its tests pin to, installed-versus-source distinctions, and original ownership. One trace follows a published shot through the sheet, the edit provider, and the compositor so a second person can identify the exact inputs.

This file is a records-only baseline. It proves no installed combination and no compositor behaviour. Flagged separately below: [independently sampled mains](#independently-sampled-mains--flagged) and [missing install evidence](#missing-install-evidence--flagged).

## Source manifest

Each row was resolved by `git ls-remote`, cloned read-only, and checked with `git rev-parse HEAD` and `git status --short` in this workspace on 12 Dec 2026. Every checkout was clean (`git status --short` empty) at the recorded HEAD. Ref is `main` in every case.

| Repository | `git rev-parse HEAD` | Ref | HEAD (UTC date · subject) | Remote |
| --- | --- | --- | --- | --- |
| [banodoco/astrid-dev](https://github.com/banodoco/astrid-dev/tree/65daebf790e81d290f97604eda204b6bcd0389db) | `65daebf790e81d290f97604eda204b6bcd0389db` | task base = `origin/main` | 2026-12-12 · Integrate clean task branches (#4094) | `https://github.com/banodoco/astrid-dev.git` |
| [banodoco/astrid-agent](https://github.com/banodoco/astrid-agent/tree/3bff5f5358fdf89ee5a331245042e56c48838b4e) | `3bff5f5358fdf89ee5a331245042e56c48838b4e` | `main` | 2026-12-10 · ci: pin the CR-9 proof runner (#776) | `https://github.com/banodoco/astrid-agent.git` |
| [banodoco/astrid-app](https://github.com/banodoco/astrid-app/tree/ee1c866a92980468bdce2b1f82c88aa5ea1a1fb7) | `ee1c866a92980468bdce2b1f82c88aa5ea1a1fb7` | `main` | 2026-12-05 · install ffmpeg and ffprobe (#434) | `https://github.com/banodoco/astrid-app.git` |
| [banodoco/astrid-runtime](https://github.com/banodoco/astrid-runtime/tree/958814ba037c217d4b8435e45a26f330b316a4b5) | `958814ba037c217d4b8435e45a26f330b316a4b5` | `main` | 2026-12-06 · Merge PR #155 (CC-13) | `https://github.com/banodoco/astrid-runtime.git` |
| [banodoco/timeline-schema](https://github.com/banodoco/timeline-schema/tree/8c797753b38849b2afcbdc35db92de610d4b9883) | `8c797753b38849b2afcbdc35db92de610d4b9883` | `main` | 2026-05-02 · Initial package extraction | `https://github.com/banodoco/timeline-schema.git` |
| [banodoco/timeline-composition](https://github.com/banodoco/timeline-composition/tree/67b8aa3d0d6831d3e3504a340ff583c3da253707) | `67b8aa3d0d6831d3e3504a340ff583c3da253707` | `main` | 2026-05-07 · v0.0.6 | `https://github.com/banodoco/timeline-composition.git` |

The four heads first resolved in [card-check.md](card-check.md) on 12 Dec 2026 still equal current `main` heads at those SHAs. They are readable inputs, not a joined release tuple.

### Independently sampled mains — flagged

These revisions were sampled independently per repository. No joined build, lockfile, or install combining them was observed. Repin before any comparison that needs a joined tuple. Source observations alone cannot establish product behaviour ([tasks.md](../tasks.md#proof-boundaries)).

## Vendored origins and installed-versus-source distinctions

| Surface | Source at pin | Vendored or installed copy | Distinction |
| --- | --- | --- | --- |
| TimelineConfig schema `@banodoco/timeline-schema` | [timeline-schema `8c79775`](https://github.com/banodoco/timeline-schema/tree/8c797753b38849b2afcbdc35db92de610d4b9883) v0.0.1, `typescript/src/schemas.ts` | App vendors v0.0.2 at `vendor/timeline-schema` (`file:` dep); Runtime pins v0.0.2 (`timeline-config.schema.provenance.json` → source commit `242f9c4306bf3b501222cb041a9eb246ef47bc85` **inside astrid-agent history**, tree `75a5a697…`, sha256 `599f6fc2…`) | Three different identities. Runtime `contract/schemas/timeline-config.schema.json` sha256 `599f6fc2ff76a3385f99427f5861a81f3eb1b5c4232a5017fc143f0a154741cf` equals App-vendored `python/banodoco_timeline_schema/timeline.schema.json` and differs from timeline-schema main (`b6e282f1…`). Agent `pyproject.toml` test dep still names `banodoco-timeline-schema @ git+https://github.com/banodoco/astrid-agent.git@242f9c43…#subdirectory=packages/timeline-schema/python`; `packages/` does not exist at Agent HEAD (fetchable only at `242f9c43`). |
| Shot composition envelope | [Runtime `958814b`](https://github.com/banodoco/astrid-runtime/blob/958814ba037c217d4b8435e45a26f330b316a4b5/contract/schemas/shot-composition.json) `contract/schemas/shot-composition.json` | None vendored | Runtime-owned immutable publication (`x-astrid-runtime-owner: astrid-runtime`); compiled `TimelineConfig` semantics owned by `@banodoco/timeline-schema` (`x-astrid-runtime-canonical-timeline-owner`). One-level nesting only. |
| Timeline composition / duration | [timeline-composition `67b8aa3`](https://github.com/banodoco/timeline-composition/blob/67b8aa3d0d6831d3e3504a340ff583c3da253707/typescript/src/lib/duration.ts) v0.0.6, `typescript/src/lib/duration.ts` | App consumes `file:vendor/artifacts/banodoco-timeline-composition-0.0.19.tgz`; Agent carries `docs/reference/timeline-composition-v0.0.6` snapshot plus Python mirror [`astrid/core/timeline/duration.py`](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/core/timeline/duration.py) | App artifact (0.0.19) is not the v0.0.6 source pin. Python mirror claims v0.0.6 rules but validates before division (rejects non-positive `speed`, negative `hold`, `from > to`); the TS compositor divides by raw `speed ?? 1` and only sanitises playback rate. Recorded as a legacy difference, not parity. |
| Surgical ops `@banodoco/timeline-ops` | — (no standalone repo pin) | App-vendored `vendor/timeline-ops` v0.0.1, `typescript/src/ops.ts`, dep `file:../timeline-schema` | Pure `TimelineConfig → {config, changed}` CRUD (`addClip`, `moveClip` …). Lookup miss returns clone unchanged with `changed: false`. No independent main revision exists to pin. |
| Agent sheet / show / edit commands | [Agent `3bff5f5`](https://github.com/banodoco/astrid-agent/tree/3bff5f5358fdf89ee5a331245042e56c48838b4e) `astrid/sdk/timeline_sheet.py`, `astrid/packs/timeline/cli_show.py`, `astrid/sdk/timeline/` | None vendored | Sheet is a projection of a detached `Checkout` working copy, not a second format. Native coverage is narrower than the bundle model (see trace). |

### Missing install evidence — flagged

No installed Astrid combination was found in this workspace:

- `python3 -c "import astrid"` fails (`ModuleNotFoundError`); `pip show banodoco-timeline-schema` reports not found in both the workspace interpreter and `/workspace/scratch/astrid-env`.
- Agent sheet tests needed `uv sync` plus `PYTHONPATH=<astrid-runtime checkout>` (`runtime_protocol` import) to run at all; with that joined path, `tests/sdk/test_timeline_sheet.py` passed (28 passed). That is a locally assembled source path, not install evidence.
- Runtime film-fixture test passed from source (`tests/test_timeline_commit_film_fixture.py::test_fixture_is_api_built_and_duplicate_contains_real_closure`, 1 passed) with only `pytest` overlaid. No installed Runtime/Agent/App tuple was exercised.
- Timeline-composition and timeline-schema TS tests were not run in this workspace (no `node_modules` install performed). Mark unrun; do not read as passing.

Any claim needing an installed tuple (edit/timing/migration parity) stays open and belongs to Release 19 ([tasks.md](../tasks.md#proof-boundaries)).

## Original ownership

| Surface | Owner at pin | Licence file at pin |
| --- | --- | --- |
| Shot-composition publication envelope | `astrid-runtime` (`x-astrid-runtime-owner`); compiled semantics `@banodoco/timeline-schema` | MIT, © 2026 Banodoco (`LICENSE`) |
| `TimelineConfig` (via `timeline-config.schema.provenance.json`) | `@banodoco/timeline-schema#TimelineConfig` v0.0.2; Runtime `meta` + appearance extensions owned by `astrid-runtime` | None in timeline-schema repo at `8c79775` — gap |
| Agent show/sheet/session + Python duration mirror | `astrid-agent` | Apache-2.0 (`LICENSE`) |
| App editor + vendored `timeline-ops`/`timeline-schema`/composition tarballs | `astrid-app` (vendored copies keep upstream package names) | None at App root — gap |
| `timeline-composition` v0.0.6 | `banodoco/timeline-composition` | None at pin — gap |
| This records file (`astrid-dev`) | `banodoco/astrid-dev` | None at repo root — gap (pre-existing) |

## Fixture inventory (what the tests pin to)

| Fixture | Path at pin | Size · sha256 | Pins |
| --- | --- | --- | --- |
| Tiny sheet (human text) | Agent `tests/fixtures/timeline_editing/tiny.sheet` | 809 B · `f0ca7b6b77eaaccf2056bb692669ac8cabfa8cf315e9438b554920f3a68b2656` | `film tiny · t · 1920×1080 · 30 fps · v 0ca00d3ed76f`; cuts `c1`/`c2`, lines `s1`/`s2`, sound `music` asset `Q` |
| Tiny bundle (JSON) | Agent `tests/fixtures/timeline_editing/tiny.json` | 3,867 B · `5b679f8eea37cd9528206dab4b6d0ad9e3a65627c81f713ea7e16d4eaa027d6f` | project `p`, timeline `t`, base `rev-0`; shots `A`/`B`, occurrences `occ-A`/`occ-B`, 4,000 ms each; shot A clips `a-plate` (`P`), `a-rocket` (`R`, at 1.3, hold 2.7) |
| Tiny publishable bundle | Agent `tests/fixtures/timeline_editing/tiny_publishable.json` | 10,282 B · `655a9a0d29af5d483056a90495749c6a9e05cb8f8da3c686560f28fc541cac0c` | `schema_version: 1`, `content_digest: sha256:tiny-publishable-rev-0`; adds `base_parent_payload`, `base_placements`, `source_mapping` |
| Legacy three-shot film (backup archive) | Runtime `tests/fixtures/precut-v31.tar.gz` via `tests/precut_realm_fixture.py` (`FIXTURE_LABEL = "schema31/pre-cut80973d3"`, schema 31) | 26,257 B · `e304773208ff96cea0dca545c69cfa3fcb7ef605c01c306017ed8bcfc654a6b5` | Archive manifest: realm `synthetic-film-realm`, `database_sha256 49fbca3d…`, CAS manifest `9964c3fb…`; pins read at restore: project `synthetic-film`, timeline `film`, 3 occurrences, `film-shot-revision-2` duration 1,800 ms, transcript + text binding media in CAS. Tests open only a restored duplicate; source backup stays immutable. |
| Renderer parity timelines | Agent `astrid/core/rendering/fixtures/renderer_parity/*.timeline.json` (6 files) | — | `empty`, `media-only`, `text-card`, `effect-clip`, `transition-windows`, `audio-reactive-colour` |
| Compositor parity vectors | Agent `tests/fixtures/timeline_visualize/compositor_parity/F1…F10` + `expected.json` + `oracle.py` | — | Hold/from-to/speed, audio-extends-duration, frame-rounding edge, transition bounds, z-order, speed-zero rejection |
| Conformance fixtures | Runtime `conformance/fixtures/{canonical-timeline-parity,shot-composition-compatibility,shot-layering-v1}.json`; Agent `tests/fixtures/timeline/shot_composition.json` | — | Cross-repo parity/compatibility expectations (names only here; contents not re-derived in OCD-1) |

Never require creator media for a task test ([acceptance.md](../acceptance.md#baseline-leads)). All fixtures above are synthetic/committed test data.

## One trace: published shot → sheet → edit provider → compositor

Exact inputs a second person can re-identify. Two published forms are traced because they are the two committed witnesses: the tiny bundle (sheet-native) and the legacy film (Runtime-published).

1. **Published shot (Runtime envelope).** Runtime stores an immutable parent composition revision (`parent_composition_heads` → `parent_composition_revisions`) plus `shot_revisions` and `internal_timeline_revisions`; the wire envelope is [`shot-composition.json`](https://github.com/banodoco/astrid-runtime/blob/958814ba037c217d4b8435e45a26f330b316a4b5/contract/schemas/shot-composition.json) requiring `project_id`, `timeline_id`, `expected_head`, `parent_composition`. Film witness: publication event `parent.composition.published` (`new_head` = parent revision) with receipt `command_idempotency[parent_composition.publish]` (`txn-…`); second occurrence `film-shot-revision-2`, 1,800 ms; first internal clip effect `fade` on asset `music-bed`. Tiny witness: `base_parent.revision_id = rev-0`, placements `A/occ-A`, `B/occ-B`.
2. **Show / sheet projection (Agent).** `timelines show` defaults to published current: [`cli_show.show_checkout`](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/packs/timeline/cli_show.py) loads the bundle into `Checkout` (readback fails unless immutable `base_parent.revision_id` matches the request). `show --as sheet` → [`timeline_sheet.render_sheet`](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/sdk/timeline_sheet.py): header `film tiny · t · … · v <sha256(document)[:12]>`, read-only gutters/narration, editable cut/layer rows. Selector example from the authoring guide: `session.move("parent/clip:opening", 1.5, idempotency_key="move-42")`.
3. **Sheet edit back.** [`timeline_sheet.apply_sheet(tl, text)`](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/sdk/timeline_sheet.py) applies rows to that same `Checkout` copy. `--native` commits only covered operations; three-way merge and detached-draft publication remain held ([authoring-capabilities.md](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/docs/timeline-authoring-capabilities.md)). Unsupported edits stay local drafts with the exact missing command named.
4. **Edit provider (Runtime door).** `TimelineSession` ([`astrid/sdk/timeline/sync.py`](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/sdk/timeline/sync.py)) captures read/expect guards once, queues registered `EditCommand`s (`clip.move`, `clip.trim`, `track.set`, `track.create`, M2 set per installed registry), and flushes through the `/v1` commit route. Runtime is neutral by default: [`timeline_commit_provider`](https://github.com/banodoco/astrid-runtime/blob/958814ba037c217d4b8435e45a26f330b316a4b5/runtime_protocol/timeline_commit_provider.py) loads the sole trusted provider only under explicit `astrid` profile (`astrid-v1`, interface 1, contract digest must match) → [`create_runtime_commit_service`](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/sdk/timeline/commit.py); otherwise 503 `not_ready`. Operation result is the Runtime receipt (`result["receipt"]["receipt_id"]`); a dry run or proposal digest is not a receipt. Repeat with the original idempotency key retries the persisted flight; new intent needs a fresh key. Ripple is explicit (grouped moves), never implicit.
5. **Projection → compositor render input.** [`shot_composition_projection`](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/core/timeline/shot_composition_projection.py) validates the graph, copies internal clips losslessly, applies occurrence placement (trim/speed via duration helpers), and retains occurrence identity in `app.astrid_shot_composition`. The flat `TimelineConfig` then feeds the compositor: TS [`duration.ts`](https://github.com/banodoco/timeline-composition/blob/67b8aa3d0d6831d3e3504a340ff583c3da253707/typescript/src/lib/duration.ts) (`getClipSourceDuration`: numeric `hold` wins, else `(to ?? 0) − (from ?? 0)`; timeline duration divides by `speed ?? 1`; frames via `Math.round(seconds × fps)`, min 1) behind `TimelineComposition`. Python mirror [`duration.py`](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/core/timeline/duration.py) mirrors v0.0.6 with JS `Math.round` (half toward +∞) but pre-validates timing. App-side surgical edits use vendored `timeline-ops` (`moveClip` rounds seconds to ms) on the same `TimelineConfig` shape — a third, separately vendored implementation of clip moves.

Inputs to reproduce: pinned SHAs above + `tiny.json`/`tiny.sheet` (or `precut-v31.tar.gz` restore) + selector `parent/clip:opening` + operation `clip.move` + receipt id from the flushed commit + projected `TimelineConfig` render input. No creator media required.

## Available tests (inventory only — runners to be named at OCD-6)

Counts are timeline-named files at the pins (`git ls-files`); they size the surface, they are not a run result.

| Repo | Timeline-named test files | Runner (as configured at pin) | Key entry points for OCD-1 trace |
| --- | --- | --- | --- |
| astrid-runtime | ~130 under `tests/` | `pytest` | `tests/test_timeline_commit_film_fixture.py`, `tests/test_shot_composition_contract.py`, `tests/test_timeline_commit_provider.py`, `tests/precut_realm_fixture.py` |
| astrid-agent | ~354 path-matched (incl. fixtures) | `pytest` (`pyproject.toml`, per-test timeout) | `tests/sdk/test_timeline_sheet.py`, `tests/sdk/test_timeline_sheet_native.py`, `tests/sdk/test_timeline_editing_acceptance_runtime.py`, `tests/core/timeline/test_shot_composition_projection_volume.py` |
| astrid-app | ~235 path-matched (incl. components) | Vitest / `node --test` (vendored packages) | `vendor/timeline-ops/typescript/tests/ops.test.ts`, `src/sdk/video/timeline/sourceMap.test.ts`, `src/integrations/runtime/timelineCommit.test.ts` |
| timeline-schema | `tests/test_materialize_output.py`, `typescript/tests/resolveTheme.test.ts` | `pytest` + TS test | Materialisation + theme resolution only; no timeline-edit tests |
| timeline-composition | `typescript/tests/scaffold.test.ts` | TS test | Scaffold smoke only |

Local runs observed in this workspace (source checkouts in `/tmp`, not installs): astrid-dev `test_check_docs.py` (49 tests OK) and `test_document_structure.py` (6 tests OK) via `unittest discover`; Runtime film-fixture node above (1 passed); Agent sheet suite (28 passed) only after `uv sync` + Runtime `PYTHONPATH`. The records PR `documentation-tests` shards are the proof venue for this file; a local pass is not the proof.

## Gaps recorded

- No joined/installed tuple exists at these pins; mains were sampled independently (flagged above). OCD-6 must name the actual package test runner, paths, and entry points before implementation dispatch.
- Schema identity forks three ways (main v0.0.1 vs App/Runtime v0.0.2 vs Agent-history `242f9c43`); composition forks (v0.0.6 source vs App 0.0.19 tarball vs Agent snapshot+mirror). Any comparison must state which copy it used.
- Agent `pyproject.toml` still references the removed `packages/timeline-schema` path at HEAD; fresh installs from HEAD need the pinned commit fetch or the App/Runtime vendored copy.
- Python duration mirror and TS compositor disagree on invalid timing handling (reject vs sanitise/divide). Portable clock rules must specify both (see [acceptance.md](../acceptance.md#café-twice) time cases).
- Sheet native path covers only registered commands; broad bundle mutations (metadata, occurrence transforms, media replacement, add/remove/reorder, whole-bundle publish) are held at this base.
- Missing `LICENSE` files: timeline-schema, timeline-composition, astrid-app root (vendored upstream licences not inventoried here).
- Unrun here: timeline-schema/composition TS suites, App Vitest timeline suites, full Runtime/Agent suites. No broad suite was run for OCD-1.

## Proof

Focused proof for this card is this manifest plus the trace above: a second person can identify the exact inputs (SHAs, fixture hashes, selector, operation, receipt, render input) from this file alone. Independent-main and missing-install flags are recorded separately, not smoothed over.
