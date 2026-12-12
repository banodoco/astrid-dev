# OCD-1 — Pin the baseline

12 Dec 2026 · [Tasks](../tasks.md) · [Lane brief](../../../releases/18/briefs/timeline-format.md) · [Card check](card-check.md)

## What this records

Exact source pins for the timeline baseline, the fixtures its tests pin to, installed-versus-source distinctions, and original ownership. One trace follows a published shot through the sheet, the edit provider, and the compositor so a second person can identify the exact inputs.

This file is a records-only baseline. It proves no installed combination and no compositor behaviour. Flagged separately below: [independently sampled mains](#independently-sampled-mains--flagged) and [missing install evidence](#missing-install-evidence--flagged).

## Source manifest

Each row was resolved by `git ls-remote`, cloned read-only, and checked with `git rev-parse HEAD` and `git status --short` in this workspace on 12 Dec 2026. At that initial sampling every checkout was recorded clean (`git status --short` empty) at the recorded HEAD. Ref is `main` in every case. Correction recheck: the Agent checkout in the sampled pins directory now shows untracked `?? uv.lock` after test runs, while the other sampled checkouts still show no status lines. That post-test `?? uv.lock` is not the initial pin status above.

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
| TimelineConfig schema `@banodoco/timeline-schema` | [timeline-schema `8c79775`](https://github.com/banodoco/timeline-schema/tree/8c797753b38849b2afcbdc35db92de610d4b9883) v0.0.1, `typescript/src/schemas.ts` | App vendors v0.0.2 at `vendor/timeline-schema` (`file:` dep); Runtime pins v0.0.2 (`timeline-config.schema.provenance.json` → source commit `242f9c4306bf3b501222cb041a9eb246ef47bc85` **inside astrid-agent history**, tree `75a5a697…`, sha256 `599f6fc2…`) | App-vendored `python/banodoco_timeline_schema/timeline.schema.json` and Runtime `contract/schemas/timeline-config.schema.json` have identical bytes in the sampled checkouts: sha256 `599f6fc2ff76a3385f99427f5861a81f3eb1b5c4232a5017fc143f0a154741cf` in both. Do not assume other sampled copies differ without a byte check. Agent `pyproject.toml` `[project.optional-dependencies] dev` names `banodoco-timeline-schema @ git+https://github.com/banodoco/astrid-agent.git@242f9c4306bf3b501222cb041a9eb246ef47bc85#subdirectory=packages/timeline-schema/python`. That is a test dependency pinned to the historical package by Git URL and subdirectory at `242f9c43`. It is not a requirement for a `packages/` path at Agent HEAD and not an ad hoc substitution. The subdirectory is absent at Agent HEAD `3bff5f5` because the pin fetches it at `242f9c43`. |
| Shot composition envelope | [Runtime `958814b`](https://github.com/banodoco/astrid-runtime/blob/958814ba037c217d4b8435e45a26f330b316a4b5/contract/schemas/shot-composition.json) `contract/schemas/shot-composition.json` | None vendored | Runtime-owned immutable publication (`x-astrid-runtime-owner: astrid-runtime`); compiled `TimelineConfig` semantics owned by `@banodoco/timeline-schema` (`x-astrid-runtime-canonical-timeline-owner`). One-level nesting only. |
| Timeline composition / duration | [timeline-composition `67b8aa3`](https://github.com/banodoco/timeline-composition/blob/67b8aa3d0d6831d3e3504a340ff583c3da253707/typescript/src/lib/duration.ts) v0.0.6, `typescript/src/lib/duration.ts` | App consumes `file:vendor/artifacts/banodoco-timeline-composition-0.0.19.tgz`; Agent carries `docs/reference/timeline-composition-v0.0.6` snapshot plus Python mirror [`astrid/core/timeline/duration.py`](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/core/timeline/duration.py) | App artifact (0.0.19) is not the v0.0.6 source pin. Python mirror claims v0.0.6 rules but validates before division (rejects non-positive `speed` and negative `hold`; checks reversed trim bounds (`from > to`) only in the absence of a numeric `hold`); the TS compositor divides by raw `speed ?? 1` and only sanitises playback rate. At 24 fps with `at` 0, `from` 1 and `to` 0, the mirror raises `ValueError` without a numeric `hold` and returns end frame 24 with `hold` 1, while standalone v0.0.6 `getClipDurationInFrames` returns 1 frame without `hold` and 24 frames with `hold` 1. Recorded as a legacy difference, not parity. |
| Surgical ops `@banodoco/timeline-ops` | — (no standalone repo pin sampled in this manifest) | App-vendored `vendor/timeline-ops` v0.0.1, `typescript/src/ops.ts`, dep `file:../timeline-schema` | Pure `TimelineConfig → {config, changed}` CRUD (`addClip`, `moveClip` …). Lookup miss returns clone unchanged with `changed: false`. No standalone main revision was sampled for this row. |
| Agent sheet / show / edit commands | [Agent `3bff5f5`](https://github.com/banodoco/astrid-agent/tree/3bff5f5358fdf89ee5a331245042e56c48838b4e) `astrid/sdk/timeline_sheet.py`, `astrid/packs/timeline/cli_show.py`, `astrid/sdk/timeline/` | None vendored | Sheet is a projection of a detached `Checkout` working copy, not a second format. Native coverage is narrower than the bundle model (see trace). |

### Missing install evidence — flagged

No joined installed tuple was sampled in this correction. Statements below are limited to the interpreters and checkouts actually sampled; they do not prove that no installation or repository copy exists elsewhere:

- Sampled system `python3` and sampled `/workspace/scratch/astrid-env/bin/python` both fail `import astrid` with `ModuleNotFoundError`. The sampled Agent `.venv` used for the trace probe likewise does not provide an importable `banodoco_timeline_schema` (`ModuleNotFoundError` on that sampled interpreter).
- The trace probe in this correction ran from source checkouts with `PYTHONPATH=.:../astrid-runtime:../astrid-runtime/tests` and the Agent `.venv` interpreter. That is a locally assembled source path, not install evidence for an installed Runtime/Agent/App tuple.
- The original draft recorded an Agent sheet suite run (28 passed, after `uv sync` plus the Runtime `PYTHONPATH`) and a Runtime film-fixture run (1 passed). This correction did not re-run those suites and does not claim them. Only the docs selectors and the single trace probe below were re-run here.
- Timeline-composition and timeline-schema TS tests were not run in this correction (no `node_modules` install performed in the sampled checkouts). Mark unrun in this sampled workspace; do not read as passing or failing elsewhere.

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
| Tiny sheet (human text) — detached fixture evidence only | Agent `tests/fixtures/timeline_editing/tiny.sheet` | 809 B · `f0ca7b6b77eaaccf2056bb692669ac8cabfa8cf315e9438b554920f3a68b2656` | `film tiny · t · 1920×1080 · 30 fps · v 0ca00d3ed76f`; cuts `c1`/`c2`, lines `s1`/`s2`, sound `music` asset `Q`. Detached fixture evidence only: tiny is not the traced publication below. |
| Tiny bundle (JSON) — detached fixture evidence only | Agent `tests/fixtures/timeline_editing/tiny.json` | 3,867 B · `5b679f8eea37cd9528206dab4b6d0ad9e3a65627c81f713ea7e16d4eaa027d6f` | project `p`, timeline `t`, base `rev-0`; shots `A`/`B`, occurrences `occ-A`/`occ-B`, 4,000 ms each; shot A clips `a-plate` (`P`), `a-rocket` (`R`, at 1.3, hold 2.7). Detached fixture evidence only: tiny is not the traced publication below. |
| Tiny publishable bundle — detached fixture evidence only | Agent `tests/fixtures/timeline_editing/tiny_publishable.json` | 10,282 B · `655a9a0d29af5d483056a90495749c6a9e05cb8f8da3c686560f28fc541cac0c` | `schema_version: 1`, `content_digest: sha256:tiny-publishable-rev-0`; adds `base_parent_payload`, `base_placements`, `source_mapping`. Detached fixture evidence only: tiny is not the traced publication below. |
| Legacy three-shot film (backup archive) | Runtime `tests/fixtures/precut-v31.tar.gz` via `tests/precut_realm_fixture.py` (`FIXTURE_LABEL = "schema31/pre-cut80973d3"`, schema 31) | 26,257 B · `e304773208ff96cea0dca545c69cfa3fcb7ef605c01c306017ed8bcfc654a6b5` | Archive `backup/manifest.json`: realm `synthetic-film-realm`, schema 31, `database_sha256 49fbca3d0fc2285c398eb9e8060d5706251399676446ec48015eda18d5bb433c`, `cas_manifest_sha256 9964c3fb382ae717525039324e307b719627061156dce8a400663f2e365c80eb`. Pins read at restore against the actual project ID: project `7b6f2bae8ffe42bf925216c38249ed79` (slug `synthetic-film`), timeline `film`, parent `film-parent-v1`, 3 occurrences. Only the committed synthetic backup restored in a temporary directory is used below; the source backup stays immutable. |
| Renderer parity timelines | Agent `astrid/core/rendering/fixtures/renderer_parity/*.timeline.json` (6 files) | — | `empty`, `media-only`, `text-card`, `effect-clip`, `transition-windows`, `audio-reactive-colour` |
| Compositor parity vectors | Agent `tests/fixtures/timeline_visualize/compositor_parity/F1…F10` + `expected.json` + `oracle.py` | — | Hold/from-to/speed, audio-extends-duration, frame-rounding edge, transition bounds, z-order, speed-zero rejection |
| Conformance fixtures | Runtime `conformance/fixtures/{canonical-timeline-parity,shot-composition-compatibility,shot-layering-v1}.json`; Agent `tests/fixtures/timeline/shot_composition.json` | — | Cross-repo parity/compatibility expectations (names only here; contents not re-derived in OCD-1) |

Never require creator media for a task test ([acceptance.md](../acceptance.md#baseline-leads)). All fixtures above are synthetic/committed test data.

## One trace: published shot → sheet → edit provider (preview only) → compositor source

One measured case only. The tiny fixtures inventoried above are detached evidence and are not traced here. There is no live write, no new publication, no edit receipt, no installed tuple, and no decoded render in this trace. The compositor step is source inspection only.

### Exact inputs

- Source pins: the six SHAs in the manifest above. Agent `3bff5f5358fdf89ee5a331245042e56c48838b4e`, Runtime `958814ba037c217d4b8435e45a26f330b316a4b5`, timeline-composition `67b8aa3d0d6831d3e3504a340ff583c3da253707` (tag `v0.0.6`).
- Fixture: committed synthetic backup `precut-v31.tar.gz` (Runtime `tests/fixtures/precut-v31.tar.gz`, sha256 `e304773208ff96cea0dca545c69cfa3fcb7ef605c01c306017ed8bcfc654a6b5`), restored only in a temporary directory by `load_precut_realm_fixture`.
- Original publication only: project `7b6f2bae8ffe42bf925216c38249ed79` (slug `synthetic-film`), timeline `film`, parent revision `film-parent-v1`, original publication `txn-55c0651b2cd64255ae06e73f9708220a`. That transaction is the original publication recorded for `film-parent-v1`. It is not an edit receipt for the preview below.
- Occurrence chain: `occurrence-2` (placement `start_ms` 1650, `duration_ms` 1800, track `picture`) → shot `shot-2` revision `film-shot-revision-2` → internal timeline revision `film-internal-2` → clip `clip-2`, asset `picture-2`, local `at` 0, `hold` 1.8, `transition` `{"duration": 0.2, "type": "crossfade"}`.
- Separate parent clip: `music-bed` is a parent audio clip (track `music`, `at` 0, `hold` 5.5, volume 0.65) with effect `music-fade` of type `fade` (`direction: in`, `duration: 0.25`). The fade belongs to that parent music clip. It is not on `clip-2` or on any picture clip, and it plays no part in the edit below.

### Sheet row and ref

`bundle_from_document` turns the restored `film-parent-v1` closure into a bundle, and [`NativeSheet`](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/sdk/timeline_sheet.py) is constructed with basis `revision_id="film-parent-v1"`, `publication_id="txn-55c0651b2cd64255ae06e73f9708220a"` (the original publication above, used as the sheet basis). The measured row for the traced clip is exactly:

```text
1.65   picture  clip-2     media  picture-2    hold=1.8 transition={"duration":0.2,"type":"crossfade"} # ref "occurrence:occurrence-2/clip:clip-2"
```

The sheet start `1.65` is the occurrence placement in seconds. The clip itself stays at local zero inside `film-internal-2`. The ref `occurrence:occurrence-2/clip:clip-2` is the selector used below.

### Two preview attempts in the sheet

Holding the start at `1.65` and changing only the hold yields one guarded command:

- Replacement: `hold=1.8 transition` → `hold=1.5 transition`.
- Result: one command with `op` `clip.set`, `select` `occurrence:occurrence-2/clip:clip-2`, `args` `{"values": {"hold": 1.5}, "clear": []}`.
- Guards: the command carries `reads` and an `expect` guard. The decisive read entries include `occurrence:occurrence-2/clip:clip-2` path `hold` present with value `1.8`, `occurrence:occurrence-2` path `placement/start_ms` present with value `1650`, `duration_ms` present with value `1800`, and `parent` path `config/output/fps` present with value `24`. The `expect` entry is `occurrence:occurrence-2/clip:clip-2::hold` present with value `1.8`. In short, the previewed `clip.set` is guarded by the read value of `hold` and by the occurrence placement reads.

Attempting to move the start instead is refused before any command is produced:

- Replacement: `1.65` → `1.75`, holding the rest of the row unchanged.
- Result: `NativeSheet.preview` raises `moved interval crosses the next occurrence`. No command is fed to the provider for that attempt.

### Registered provider preview (`dry_run=True` only)

The actual preview commands from the successful hold change are fed to the registered provider with `dry_run=True`. Registration is the in-process `create_runtime_commit_service()` provider on a `RuntimeService` opened on the restored temporary copy. The body uses `api_version` 1, `project_id` `7b6f2bae8ffe42bf925216c38249ed79`, `timeline_id` `film`, `base_revision_id` `film-parent-v1`, `base_publication_id` `txn-55c0651b2cd64255ae06e73f9708220a`, the preview `commands`, `idempotency_key` `ocd1-preview`, and the route path for that project and timeline.

Measured result:

- `status` is `preview`.
- `would_status` is `accepted`.
- `receipt` is `None`. No edit receipt exists for this case.
- `canonical_document` and `document_digest` are present (`document_digest` `sha256:620da423eb30aecf15985e0230330d27be50fb01ef0330e61b5713f009690e66` in the reproduced run).
- Original head unchanged after the preview: `film-parent-v1` with publication `txn-55c0651b2cd64255ae06e73f9708220a`.

### Projection of the preview document to flat render input

Projecting the preview `canonical_document` with [`project_runtime_parent_composition`](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/core/timeline/shot_composition_projection.py) (passing `project_id` and `timeline_id` into the parent revision, each shot revision, and each internal timeline revision) gives the flat clip for occurrence-2:

- `id` `occurrence-2:clip-2`, `asset` `occurrence-2:picture-2`, `track` `occurrence-2~picture`, `at` `1.65`, `hold` `1.5`, `clipType` `media`, `transition` `{"duration": 0.2, "type": "crossfade"}` unchanged, at `24` fps from the parent config.
- `app.astrid_shot_composition` retains `shot_id` `shot-2`, `occurrence_id` `occurrence-2`, `source_offset` `0`, `speed` `1.0`, and `source_clip_id` `clip-2`. The shot and internal revision ids in this preview projection are preview-generated authoring ids (`authoring-shot-revision-637ff91aed839b070d2d8f4e51bba33098021741a54cdea92f81640d23f7cb29` and `authoring-timeline-revision-fbcf3a7f6a24ee33a5ca137449c706b651c203612d4f2ae1e281fefcf162e895` in the reproduced run). They name the preview document only. They are not a new publication.

### Compositor consumer (source only, conditional)

The concrete TypeScript consumer in the standalone pin is [`TimelineComposition.tsx`](https://github.com/banodoco/timeline-composition/blob/67b8aa3d0d6831d3e3504a340ff583c3da253707/typescript/src/TimelineComposition.tsx) at `67b8aa3` v0.0.6, with [`duration.ts`](https://github.com/banodoco/timeline-composition/blob/67b8aa3d0d6831d3e3504a340ff583c3da253707/typescript/src/lib/duration.ts) behind it. Source facts only:

- `TimelineCompositionBody` filters clips by track (`timeline.clips.filter((clip) => clip.track === track.id)`) and renders each visual track separately.
- `renderVisualTrack` sorts that track's clips and pairs a transition only with the next clip in the same track (`clipsCanTransition` plus the following sorted clip). A `crossfade` field by itself therefore does not prove a rendered blend. In this projected input `occurrence-2:clip-2` is the sole clip on track `occurrence-2~picture`, so this source path has no same-track next clip to pair it with.
- `renderVisualSequence` places a clip at `from = Math.round(clip.at * fps)` with `durationInFrames = getClipDurationInFrames(clip, fps)`. Numeric `hold` wins as source duration, divided by `speed ?? 1`, then `Math.round(seconds * fps)` with a minimum of 1 frame.

Standalone sequence arithmetic at 24 fps for the projected clip: `Math.round(1.65 * 24)` is frame `40`, and `hold` 1.5 at speed 1 is `Math.round(1.5 * 24)` = 36 frames, so the conditional standalone interval is `[40, 76)`. This is conditional on this v0.0.6 renderer path. App does not pin this version: App consumes `file:vendor/artifacts/banodoco-timeline-composition-0.0.19.tgz` (0.0.19), a different version, so App behaviour is not established by this source trace. No decoded render was produced.

### Reproduce it (no host scratch links)

Check out the pinned Agent and Runtime sources side by side (for example `astrid-agent` and `astrid-runtime` siblings), then run the script below from the Agent checkout with the Agent virtual-environment interpreter. Only the committed synthetic backup restored in a temporary directory is opened. Nothing is installed, synced, fetched, or written to the source trees.

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:../astrid-runtime:../astrid-runtime/tests .venv/bin/python ocd1-check-trace.py
```

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from precut_realm_fixture import load_precut_realm_fixture
from runtime_protocol.service import RuntimeService
from astrid.sdk.timeline.commit import bundle_from_document, create_runtime_commit_service
from astrid.core.timeline.shot_composition_projection import project_runtime_parent_composition
from astrid.sdk.timeline_sheet import NativeSheet

with TemporaryDirectory() as temp:
    fixture = load_precut_realm_fixture(Path(temp))
    p = fixture.pins["project_id"]
    service = RuntimeService(fixture.copy_roots[0])
    try:
        service.register_timeline_commit_provider(create_runtime_commit_service())
        doc = service._timeline_commits()[0].revision_closure(p, "film", "film-parent-v1")
        print(p, doc.keys())
        b = bundle_from_document(doc)
        sheet = NativeSheet(
            b,
            basis=dict(
                revision_id="film-parent-v1",
                publication_id="txn-55c0651b2cd64255ae06e73f9708220a",
            ),
        )
        print(sheet.text[:1800])
        projection = project_runtime_parent_composition(
            dict(doc["parent_revision"], project_id=p, timeline_id="film"),
            shot_revisions=[dict(s, project_id=p) for s in doc["shot_revisions"]],
            internal_timeline_revisions=[
                dict(i, project_id=p) for i in doc["internal_timeline_revisions"]
            ],
        )
        print([c for c in projection.config["clips"] if c["id"].endswith("clip-2")])
        from runtime_protocol.timeline_commit_port import route_path

        try:
            sheet.preview(sheet.text.replace("1.65", "1.75"))
        except Exception as exc:
            print("move refused", exc)
        plan = sheet.preview(
            sheet.text.replace("hold=1.8 transition", "hold=1.5 transition")
        )
        print({k: plan.commands[0][k] for k in ("op", "select", "args")})
        body = dict(
            api_version=1,
            project_id=p,
            timeline_id="film",
            base_revision_id="film-parent-v1",
            base_publication_id="txn-55c0651b2cd64255ae06e73f9708220a",
            commands=plan.commands,
            dry_run=True,
        )
        result = service.commit_timeline(
            p,
            "film",
            body,
            idempotency_key="ocd1-preview",
            publisher="test",
            invocation_path=route_path(p, "film"),
            authorize=lambda: None,
        )
        print(result.keys(), result["data"].keys(), result["data"].get("status"), result["receipt"])
        print(result["data"]["would_status"], result["data"]["document_digest"])
        doc = result["data"]["canonical_document"]
        projection = project_runtime_parent_composition(
            dict(doc["parent_revision"], project_id=p, timeline_id="film"),
            shot_revisions=[dict(s, project_id=p) for s in doc["shot_revisions"]],
            internal_timeline_revisions=[
                dict(i, project_id=p) for i in doc["internal_timeline_revisions"]
            ],
        )
        print([c for c in projection.config["clips"] if c["id"].endswith("clip-2")])
        print(
            service.get_project_timeline(p, "film")["head_revision_id"],
            service.get_project_timeline(p, "film")["head_publication_id"],
        )
    finally:
        service.close()
```

Expected measured lines include the project id `7b6f2bae8ffe42bf925216c38249ed79`, the `clip-2` sheet row with ref `occurrence:occurrence-2/clip:clip-2`, `move refused moved interval crosses the next occurrence`, `{'op': 'clip.set', 'select': 'occurrence:occurrence-2/clip:clip-2', 'args': {'values': {'hold': 1.5}, 'clear': []}}`, status `preview` with receipt `None`, `accepted` with the document digest, the projected flat clip at `1.65` with `hold` `1.5`, and the unchanged head `film-parent-v1` with `txn-55c0651b2cd64255ae06e73f9708220a`.

Inputs to reproduce: pinned SHAs above + `precut-v31.tar.gz` restore in a temporary directory + selector `occurrence:occurrence-2/clip:clip-2` + preview operation `clip.set` (`hold` 1.8 to 1.5 at start 1.65) + `dry_run=True` result (`status` `preview`, `would_status` `accepted`, `receipt` `None`) + projected `TimelineConfig` render input. No creator media required.

## Available tests (inventory only — runners to be named at OCD-6)

Counts are timeline-named files at the pins (`git ls-files`); they size the surface, they are not a run result.

| Repo | Timeline-named test files | Runner (as configured at pin) | Key entry points for OCD-1 trace |
| --- | --- | --- | --- |
| astrid-runtime | ~130 under `tests/` | `pytest` | `tests/test_timeline_commit_film_fixture.py`, `tests/test_shot_composition_contract.py`, `tests/test_timeline_commit_provider.py`, `tests/precut_realm_fixture.py` |
| astrid-agent | ~354 path-matched (incl. fixtures) | `pytest` (`pyproject.toml`, per-test timeout) | `tests/sdk/test_timeline_sheet.py`, `tests/sdk/test_timeline_sheet_native.py`, `tests/sdk/test_timeline_editing_acceptance_runtime.py`, `tests/core/timeline/test_shot_composition_projection_volume.py` |
| astrid-app | ~235 path-matched (incl. components) | Vitest / `node --test` (vendored packages) | `vendor/timeline-ops/typescript/tests/ops.test.ts`, `src/sdk/video/timeline/sourceMap.test.ts`, `src/integrations/runtime/timelineCommit.test.ts` |
| timeline-schema | `tests/test_materialize_output.py`, `typescript/tests/resolveTheme.test.ts` | `pytest` + TS test | Materialisation + theme resolution only; no timeline-edit tests |
| timeline-composition | `typescript/tests/scaffold.test.ts` | TS test | Scaffold smoke only |

RS1.1 adds the entry points the filename totals above do not identify because they name counts, not coverage, and because one file has no `timeline` in its path. Each file below was read at its pin and is unrun in this correction.

- Agent `tests/sdk/test_timeline_show_views.py` (native show): `timelines show` complete cut table, paging, script, `--at`, `--clips` and working-copy views, and exact published revision identity. Unrun.
- Agent `tests/core/rendering/test_managed_asset_identity.py` (managed resource, renderer): managed-media digest derived from the media record, materializer refusal on digest mismatch or opaque id without digest, and dropping only the redundant own-object route. Unrun.
- Runtime `tests/test_timeline_media_selection.py` (variant selection): immutable media-selection reads and commit pins, selector decoding and refusals, and capture-then-accept recording the exact pin. Unrun.
- Runtime `tests/test_timeline_pack_inputs.py` (pack): exact project-pack Documents and portable CAS custody at the Runtime host boundary, with real-admission cases qualifying only the Document boundary. Unrun.
- Runtime `tests/test_timeline_render_publication.py` (renderer): fenced, atomic and exactly replayable render publication, and refusal or resume of a prepared checkpoint after cancel, stale fence or restart. Unrun.

Local runs in this correction (source checkouts, not installs): astrid-dev `test_check_docs.py` (49 tests OK) and `test_document_structure.py` (6 tests OK) via `unittest discover` from the original commit selectors, and the single trace probe above reproduced from the script in this file. The original draft recorded Runtime film-fixture and Agent sheet suite runs; this correction did not re-run those suites and does not claim them, and it does not claim that every named native capability was run. The records PR `documentation-tests` shards are the proof venue for this file; a local pass is not the proof.

## Gaps recorded

- No joined/installed tuple was sampled at these pins; mains were sampled independently (flagged above). This sampled absence does not prove that no installed tuple exists elsewhere. OCD-6 must name the actual package test runner, paths, and entry points before implementation dispatch.
- Schema stands as sampled: standalone timeline-schema main is v0.0.1 (`8c79775`); App-vendored and Runtime contract JSON bytes match each other at sha256 `599f6fc2…` (v0.0.2 provenance to Agent-history `242f9c43`); Agent dev test dependency fetches that historical package by Git URL and subdirectory at `242f9c43`. Composition forks (v0.0.6 source vs App 0.0.19 tarball vs Agent snapshot+mirror). Any comparison must state which copy it used.
- Agent `pyproject.toml` dev dependency on the historical schema package is a pinned Git URL plus subdirectory at `242f9c43` (see the schema row). Record it as that pinned fetch. Do not record it as a requirement for an absent HEAD path.
- Python duration mirror and TS compositor disagree on invalid timing handling (reject vs sanitise/divide). Portable clock rules must specify both (see [acceptance.md](../acceptance.md#café-twice) time cases).
- This correction measured only `NativeSheet.preview` for the `clip.set` hold change and the refused move above, plus the `dry_run=True` provider preview. Other sheet/native operations were not run here, so no claim is made that every named native capability was exercised. Broad bundle mutations beyond the measured preview remain unmeasured in this file.
- Missing `LICENSE` files: timeline-schema, timeline-composition, astrid-app root (vendored upstream licences not inventoried here).
- Unrun here: timeline-schema/composition TS suites, App Vitest timeline suites, full Runtime/Agent suites. No broad suite was run for OCD-1.

## Proof

Focused proof for this card is this manifest plus the one measured trace above: a second person can identify the exact inputs (source SHAs, archive sha256, project `7b6f2bae8ffe42bf925216c38249ed79`, timeline `film`, parent `film-parent-v1`, original publication `txn-55c0651b2cd64255ae06e73f9708220a`, occurrence-2 chain via `film-shot-revision-2` and `film-internal-2` to `clip-2` and `picture-2`, sheet ref `occurrence:occurrence-2/clip:clip-2`, preview `clip.set` with read guards, `dry_run=True` result with `receipt` `None`, and the projected render input) from this file alone and can rerun the script in this file. Independent-main and missing-install flags are recorded separately, not smoothed over. No live write, new publication, edit receipt, installed tuple, or decoded render is claimed.
