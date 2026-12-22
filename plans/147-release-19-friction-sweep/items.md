# Items — Release 19 friction sweep

**Standing task:** SW-1

This board is the sweep's one record of each item. The [sweep workstream](../../agent/roles/manager/sweep.md#the-board) defines checks, routes and states. Authority lives in [plan.md](plan.md) and [inputs.md](inputs.md).

## Intake

Seeded 22 Dec 2026 from R18 Minkhole front-door carry routing (`#5140#issuecomment-7929757275`, `#5140#issuecomment-7930140095`, `#5140#issuecomment-7936956965`) under `release:19`. Full baseline refresh runs in `SW-0a` once `banodoco/astrid-agent#866` forward-merges `astrid-agent#873` (`37b36680`) onto `release/19/main`.

## Check rule

As the sweep workstream (`$0` CPU-only on GitHub Actions; zero GPU/paid calls; read-only over timeline).

## Waves

No waves recorded.

## Items

| ID | Issue | Symptom | Cluster | Route | Fix area | Fixed-check | Wave | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| I1 | [#5332](https://github.com/banodoco/astrid-dev/issues/5332) (linked [#1392](https://github.com/banodoco/astrid-dev/issues/1392)) | No audio-only / Chromium-free partial-range timeline preview render (`audio/wav`/`audio/flac` output profile + standalone `--audio-only` excerpt verb) | audio-cli | N | astrid-agent `rendering.ffmpeg` (`renderer.yaml`) + `astrid/packs/rendering/pack.yaml` | Set in `SW-0c` against post-`#866`/`#873` `release/19/main` | post-#866 | waiting on `#866` (`#873`) |
| I2 | [#5333](https://github.com/banodoco/astrid-dev/issues/5333) | No CLI multimodal audio listening/QA verb wiring `GeminiClient.describe_media()` with default blind non-leading QA prompts + objective DSP telemetry | audio-cli | N | astrid-agent `astrid/core/cli/domain_media.py` | Set in `SW-0c` against post-`#866`/`#873` `release/19/main` | post-#866 | waiting on `#866` (`#873`) |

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
