# Items — Release 19 friction sweep

**Standing task:** SW-1

This board is the sweep's one record of each item. The [sweep workstream](../../agent/roles/manager/sweep.md#the-board) defines checks, routes and states. Authority lives in [plan.md](plan.md) and [inputs.md](inputs.md).

## Intake

Seeded 22 Dec 2026 from R18 Minkhole front-door carry routing (`#5140#issuecomment-7929757275`, `#5140#issuecomment-7930140095`, `#5140#issuecomment-7936956965`) under `release:19`. Full baseline refresh runs in `SW-0a` once `banodoco/astrid-agent#866` forward-merges `astrid-agent#873` (`37b36680`) onto `release/19/main`.

## Check rule

As the sweep workstream (`$0` CPU-only on GitHub Actions; zero GPU/paid calls; read-only over timeline).

## Baseline (SW-0a)

Recorded 24 Dec 2026 by `fixes-orchestrator` (`i-08f6c995931bfd254`).

- **Base SHA:** `61b4071438b9d681b1c373f06404048be40a3edc` = the `banodoco/astrid-agent` `release/19/main` tip and the tip of `release/19/plan-147` (post-`#866`: `#866` merged `#873` `37b36680` at `2026-12-23T23:16:52Z`). Confirmation query, read-only in `/home/ec2-user/astrid/astrid-agent`, 24 Dec 2026: `git rev-parse origin/release/19/main` → `61b4071438b9d681b1c373f06404048be40a3edc`; `git ls-remote origin 'refs/heads/release/19/*'` → `release/19/main` and `release/19/plan-147` are both `61b4071438…`; `git merge-base --is-ancestor 37b36680 61b4071438` → true; `git log -1 --format=%s 61b4071438` → `Merge pull request #1052 from banodoco/release/19/measured-hivemind-restore`.
- **Rows re-verified against the base:** `#5332` (+`#1392`), `#5333`, `#3472` all open; `release/17/shot-planning-docs@9d6c0e10` is **not** an ancestor of the base (`git merge-base --is-ancestor` → not-ancestor).
- **Post-`#866`/`#873` (`f0e3fa1d`) drift:** each row's residual is narrower than its issue text. The R18 forward-merge already landed `supports_windows: true` (`renderers/ffmpeg/renderer.yaml:29-32`; `tests/packs/rendering/test_ffmpeg_window_support.py`), audio-only `media trim` (`astrid/core/media_trim.py:36,70,108-141`; `tests/v10/test_media_trim.py::test_cli_trim_accepts_audio_only_media`), Gemini `audio/*` MIME, Vertex settings and short-clip padding (`astrid/core/util/llm_clients.py:243-254,284-330,477-505,547`), and a reachable window materializer (`astrid/core/rendering/window_inputs.py:19`, called from `astrid/core/rendering/service.py:1119`). Issue paths are stale: the ffmpeg renderer now lives at `astrid/packs/rendering/rendering/renderers/ffmpeg/`.
- **Pre-existing failure set, per row at `61b4071438`.** What each fix area still lacks, with the evidence; what `#873` already took out of the set is in the drift bullet above.
  - **I1 — no audio output profile, no audio-only verb.** `renderers/ffmpeg/renderer.yaml:34-35` declares `output_profiles: [video/mp4]` alone (siblings `renderers/remotion/renderer.yaml:34-35` and `renderers/threejs/renderer.yaml:13` likewise). `astrid/packs/rendering/pack.yaml:34-39` lists five capabilities and none is audio-only; the `render` action's declared flags (`:1205-1208`, `input_args` at `:1299-1348`) carry `--delivery-audio` and no `--audio-only`; and the product verb `astrid timelines render` (`astrid/core/cli/domain_timelines.py:833-923`) offers `--range`, `--profile` and `--backend` but no audio-only switch. Plumbing: `astrid/core/rendering/service.py:897-908` matches a requested profile by the pair of the container and `video/<container>`, so a bare `audio/wav` declaration is not statically supported until that prefix assumption goes.
  - **I2 — no CLI caller for the client.** `astrid media` registers eleven verbs and none listens — `import, list, show, open, verify, relate, crop, trim, frame, mask, thumbnails` (`astrid/core/cli/domain_media.py:693-755`) — so `astrid media listen` is a usage error, and `git grep -n describe_media` at the base finds only the protocol and its own tests (`astrid/core/util/llm_clients.py:192,516,523`; `tests/core/util/test_llm_clients_gemini.py`).
  - **I3 — the guidance is unmerged and the spec still promises a paste.** `git merge-base --is-ancestor 9d6c0e10 61b4071438` is false. `9d6c0e10` ("h3_av docs: previs as a video reference; write the camera move out so takes don't copy its cuts", 2 files, +10/-1) edits `astrid/packs/h3_av/docs/retake/generate/SKILL.md:85`, which does not exist at the base — the base retake tree is `SKILL.md`, `checklist.md`, `finish/`, `materials/`, `previs/`, `setup/`, `shots/`, `takes/`, `story/`, `voice/` — and `docs/SKILL.md:147`, where the base file is 103 lines and `git grep 'named in the prompt'` finds nothing, so its text must be re-homed rather than re-applied. Separately, astrid-dev `plans/68-h3-guides-and-stills/tasks.md:57` still says "place the still as a soft guide at N and paste it exactly on frame N alone", while the base says a single-frame hold "requires soft timed guide admission" (`astrid/packs/h3_av/docs/design.md:231`) and no shipped H3 code pastes (`git grep -n paste` over `astrid/packs/h3_av` finds only unrelated `shared/compose.py:1901` "paste-over" and `shared/static_regions.py:149` `preview.paste`).
- **Pre-existing red tests:** none of the three rows has a target test at the base, so each check below fails by absence — the behaviour is unimplemented — and not by an existing red test. The wider post-`#866`/`#873` suite baseline is not re-measured here (this sweep is `$0` CPU-only).

## Fixed checks (SW-0c)

All `$0` CPU, zero GPU/paid calls, read-only over the timeline. Entry point: `bash scripts/worker-env/agent-setup.sh` once in the `astrid-agent` checkout, then `PYTEST_ADDOPTS=-rA bash scripts/worker-env/agent-pytest.sh -q <selector>` (`scripts/worker-env/README.md`); each row's selector, base, expected red and green and its own `Kept` clause are in its `Fixed-check` cell below. **Kept rule (shared):** an attempt stays only while its recorded selector is red at `61b4071438` and green on the candidate, no existing test is weakened, and both `python3 scripts/gen_cli_surface.py --check` (where the row moves a CLI surface) and astrid-dev `python3 scripts/astrid_dev.py check` (pinned Otto `156893cab11f`) exit 0.

New `SW-1` test files: `tests/packs/rendering/test_ffmpeg_window_support.py` (+`test_the_renderer_declares_lossless_audio_profiles`), `tests/v10/test_timelines_render_audio_only.py`, `tests/v10/test_media_listen.py`, `tests/packs/h3_av/test_previs_reference_guidance.py`. I3's `release/17/shot-planning-docs@9d6c0e10` `docs/retake/generate/SKILL.md` path does not exist at the base — re-home that text into `docs/retake/takes/SKILL.md`.

## Waves

No waves recorded.

## Items

| ID | Issue | Symptom | Cluster | Route | Fix area | Fixed-check | Wave | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| I1 | [#5332](https://github.com/banodoco/astrid-dev/issues/5332) (linked [#1392](https://github.com/banodoco/astrid-dev/issues/1392)) | No audio-only / Chromium-free partial-range timeline preview render (`audio/wav`/`audio/flac` output profile + standalone `--audio-only` excerpt verb) | audio-cli | N | astrid-agent `rendering.ffmpeg` (`renderers/ffmpeg/renderer.yaml`) + the `--audio-only` verb in `astrid/packs/rendering/pack.yaml` and `astrid/core/cli/domain_timelines.py` | `PYTEST_ADDOPTS=-rA bash scripts/worker-env/agent-pytest.sh -q tests/packs/rendering/test_ffmpeg_window_support.py::test_the_renderer_declares_lossless_audio_profiles tests/v10/test_timelines_render_audio_only.py::test_the_render_exposes_an_audio_only_bounce` at base `61b4071438`: **red today** — `renderer.yaml:34-35` is `[video/mp4]` and nothing declares `--audio-only` (`pack.yaml:1299-1348`, `domain_timelines.py:833-923`); **green** once `audio/wav`+`audio/flac` are declared, the verb is wired end to end and `python3 scripts/gen_cli_surface.py` regenerates `cli-surface.json`; route `N`; **Kept:** green selector + `scripts/reshape/check_repo_hygiene.py` exit 0, no fixture-pack pin (`test_conformance.py`, `test_raw_command_fixture.py`) touched | post-#866 | baseline confirmed @ `61b4071438` (no audio profile, no verb); checks set — ready for `SW-1` |
| I2 | [#5333](https://github.com/banodoco/astrid-dev/issues/5333) | No CLI multimodal audio listening/QA verb wiring `GeminiClient.describe_media()` with default blind non-leading QA prompts + objective DSP telemetry | audio-cli | N | astrid-agent `astrid/core/cli/domain_media.py` | `PYTEST_ADDOPTS=-rA bash scripts/worker-env/agent-pytest.sh -q tests/v10/test_media_listen.py` at base `61b4071438`: **red today** (`astrid media: error: argument command: invalid choice: 'listen'` — `domain_media.py:693-755` registers eleven verbs and none listens, and `describe_media` has no caller outside `llm_clients.py` and its tests); **green** once a `listen` verb is registered and wired to `GeminiClient.describe_media()` with a non-leading default prompt plus DSP telemetry, with `cli-surface.json` regenerated; route `N`; **Kept:** green selector + `python3 scripts/gen_cli_surface.py --check` clean + `tests/v10/test_domain_cli_surface.py` green | post-#866 | baseline confirmed @ `61b4071438` (no listen/QA verb); checks set — ready for `SW-1` |
| I3 | [#3472](https://github.com/banodoco/astrid-dev/issues/3472) | H3 previs-as-reference docs (`release/17/shot-planning-docs@9d6c0e10`, unmerged) + Plan 68 `hold: frame` soft-guide spec wording reconciliation (not a runtime bug per `#3472/7515674768`; routed from `fixes` V1 batch 5, `release-19-lead`, 24 Dec 2026) | h3-docs | N | astrid-agent H3/retake skill docs (`astrid/packs/h3_av/docs/`) + astrid-dev Plan 68 spec note (`plans/68-h3-guides-and-stills/tasks.md:57`) | `PYTEST_ADDOPTS=-rA bash scripts/worker-env/agent-pytest.sh -q tests/packs/h3_av/test_previs_reference_guidance.py` at base `61b4071438`: **red today** — the previs-as-`<Video 1>` guidance is unmerged (`9d6c0e10` is not an ancestor and no base doc has the row) and astrid-dev `! grep -q 'exactly on frame N' plans/68-h3-guides-and-stills/tasks.md` is red too, because `:57` still promises the paste; **green** once the guidance is re-homed into the base retake docs, that clause is dropped and `python3 scripts/astrid_dev.py check` exits 0; route `N`; **Kept:** green selector + `tests/packs/test_pack_skill_frontmatter.py` green + astrid-dev `check` exit 0 | post-#866 | baseline confirmed @ `61b4071438` (`9d6c0e10` unmerged; spec still promises a paste); checks set — ready for `SW-1` |

### Attempts

| Item | Attempt | Route and model | Branch | Check result | Kept | Learned |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | No attempts yet; `SW-1` may dispatch against base `61b4071438`. |

## Causes

| Cause | Note | Symptoms | Parent idea | Kind | Route |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | No causes recorded yet. |

## Later

| Entry | Evidence | Why later | Disposition at close |
| --- | --- | --- | --- |
| — | — | — | None recorded yet. |
