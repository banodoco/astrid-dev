# Items — Release 19 friction sweep

**Standing task:** SW-1

This board is the sweep's one record of each item. The [sweep workstream](../../agent/roles/manager/sweep.md#the-board) defines checks, routes and states. Authority lives in [plan.md](plan.md) and [inputs.md](inputs.md).

## Intake

Seeded 22 Dec 2026 from R18 Minkhole front-door carry routing (`#5140#issuecomment-7929757275`, `#5140#issuecomment-7930140095`, `#5140#issuecomment-7936956965`) under `release:19`. Full baseline refresh runs in `SW-0a` once `banodoco/astrid-agent#866` forward-merges `astrid-agent#873` (`37b36680`) onto `release/19/main`.

## Check rule

As the sweep workstream (`$0` CPU-only on GitHub Actions; zero GPU/paid calls; read-only over timeline).

## Baseline (SW-0a)

Recorded 24 Dec 2026 by `fixes-orchestrator` (`i-08f6c995931bfd254`).

- **Base SHA:** `61b4071438b9d681b1c373f06404048be40a3edc` = `banodoco/astrid-agent` `release/19/main` tip (`git ls-remote` and `.git/refs/remotes/origin/release/19/main` agree). `release/19/plan-147` is cut from it.
- **Rows re-verified against the base:** `#5332` (+`#1392`), `#5333`, `#3472` all open; `release/17/shot-planning-docs@9d6c0e10` is **not** an ancestor of the base (`git merge-base --is-ancestor` → not-ancestor).
- **Post-`#866`/`#873` (`f0e3fa1d`) drift:** each row's residual is narrower than its issue text. The R18 forward-merge already landed `supports_windows: true`, audio-only `media trim`, Gemini `audio/*` MIME + Vertex settings + padding, and a reachable window materializer. Issue paths are stale: the ffmpeg renderer now lives at `astrid/packs/rendering/rendering/renderers/ffmpeg/`.
- **Pre-existing failure set:** none for these rows — no target test exists on the base, so each red command below fails by absence (behaviour unimplemented), not by a pre-existing red test. The wider post-`#866` suite baseline is unchanged from `f0e3fa1d`'s certified run and is not re-measured here.

## Fixed checks (SW-0c)

All `$0` CPU, zero GPU/paid calls, read-only over the timeline. Entry point: `bash scripts/worker-env/agent-setup.sh` once, then `PYTEST_ADDOPTS=-rA bash scripts/worker-env/agent-pytest.sh -q <selector>` (`scripts/worker-env/README.md`). `Kept` rule: a fix stays only while its green selector passes and `python3 scripts/astrid_dev.py check` (pinned Otto `156893cab11f`) is exit 0.

| ID | Red (today, base `61b4071438`) | Green (after the fix) | Kept |
| --- | --- | --- | --- |
| I1 | `…/agent-pytest.sh -q tests/packs/rendering/test_ffmpeg_window_support.py::test_the_renderer_declares_lossless_audio_profiles tests/v10/test_timelines_render_audio_only.py::test_the_render_exposes_an_audio_only_bounce` (manifest assertion fails) | same selector after adding `audio/wav`+`audio/flac` to `renderer.yaml` `output_profiles` and an `--audio-only` render verb, with `python3 scripts/gen_cli_surface.py` regenerated | green selector + `scripts/reshape/check_repo_hygiene.py`; no fixture pack pins touched (`test_conformance.py`, `test_raw_command_fixture.py` are fixture packs) |
| I2 | `…/agent-pytest.sh -q tests/v10/test_media_listen.py` (proof today: `astrid media: error: argument command: invalid choice: 'listen'`) | same selector once `astrid/core/cli/domain_media.py` gains a `listen` verb wired to `GeminiClient.describe_media()`, with `cli-surface.json` regenerated | green selector + `scripts/gen_cli_surface.py --check` |
| I3 | `…/agent-pytest.sh -q tests/packs/h3_av/test_previs_reference_guidance.py`; astrid-dev `! grep -q 'exactly on frame N' plans/68-h3-guides-and-stills/tasks.md` | same selector once the previs guidance is in `astrid/packs/h3_av/docs/retake/takes/SKILL.md` and the Plan 68 clause is dropped | green selector + `scripts/reshape/check_doc_references.py` |

New SW-1 test files: `tests/packs/rendering/test_ffmpeg_window_support.py` (+`test_the_renderer_declares_lossless_audio_profiles`), `tests/v10/test_timelines_render_audio_only.py`, `tests/v10/test_media_listen.py`, `tests/packs/h3_av/test_previs_reference_guidance.py`. I3's `release/17/shot-planning-docs@9d6c0e10` `docs/retake/generate/SKILL.md` path does not exist at the base — re-home that text into `docs/retake/takes/SKILL.md`.

## Waves

No waves recorded.

## Items

| ID | Issue | Symptom | Cluster | Route | Fix area | Fixed-check | Wave | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| I1 | [#5332](https://github.com/banodoco/astrid-dev/issues/5332) (linked [#1392](https://github.com/banodoco/astrid-dev/issues/1392)) | No audio-only / Chromium-free partial-range timeline preview render (`audio/wav`/`audio/flac` output profile + standalone `--audio-only` excerpt verb) | audio-cli | N | astrid-agent `rendering.ffmpeg` (`renderers/ffmpeg/renderer.yaml`) + `--audio-only` render verb in `core/cli/domain_timelines.py` | §Fixed checks I1 | post-#866 | checks set (`SW-0c`); ready for `SW-1` |
| I2 | [#5333](https://github.com/banodoco/astrid-dev/issues/5333) | No CLI multimodal audio listening/QA verb wiring `GeminiClient.describe_media()` with default blind non-leading QA prompts + objective DSP telemetry | audio-cli | N | astrid-agent `astrid/core/cli/domain_media.py` | §Fixed checks I2 | post-#866 | checks set (`SW-0c`); ready for `SW-1` |
| I3 | [#3472](https://github.com/banodoco/astrid-dev/issues/3472) | H3 previs-as-reference docs (`release/17/shot-planning-docs@9d6c0e10`, unmerged) + Plan 68 `hold: frame` soft-guide spec wording reconciliation (not a runtime bug per `#3472/7515674768`; routed from `fixes` V1 batch 5, `release-19-lead`, 24 Dec 2026) | h3-docs | N | astrid-agent H3/retake skill docs + Plan 68 spec note | §Fixed checks I3 | post-#866 | checks set (`SW-0c`); ready for `SW-1` |

### Attempts

| Item | Attempt | Route and model | Branch | Check result | Kept | Learned |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | No attempts yet (queued behind `#866`). |

## Causes

| Cause | Note | Symptoms | Parent idea | Kind | Route |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | No causes recorded yet. |

## Later

| Entry | Evidence | Why later | Disposition at close |
| --- | --- | --- | --- |
| — | — | — | None recorded yet. |
