# Run the Astrid S-worker comparison

Start with the [pilot results](worker-replay-pilot.md) and [fair comparison protocol](worker-replay-fairness.md). This is an opt-in experiment. It changes no production routing and publishes no worker changes.

**Run fresh pairs.** Historical Astra work calibrates the tests. Comparing that work directly with file-only Kimi would mix model effects with different tools, helpers and feedback. The matched experiment runs both workers through OMP at high effort. It measures performance under that controller. A production substitution decision also needs a trial with normal worker environment access, native supervision, review and helper policy.

The [case list](../scripts/worker_replay/cases.json) links each launch to proof, model and effort. The S label alone does not establish who worked. Use [actual route evidence](../agent/shared/run-contract.md#actual-route-provenance) and check the author, not just the deployer. The briefs reconstruct task instructions from the cards and decisions. They are not verbatim session transcripts.

## Select models and isolate OMP

The default pair stays Astra and Kimi. Add `--models deepseek,qwen` for a new comparison or `--models deepseek` for a single arm. Single arms do not establish comparative quality. Only the selected providers are checked. The historical S harness still requires macOS for its Agent grading sandbox and private temporary directories. The Linux support described here covers the OMP provider adapter, including its use from a separate Linux campaign.

- **DeepSeek.** Use the OMP `modal-deepseek` entry or set `REPLAY_DEEPSEEK_URL` to the approved HTTPS endpoint ending in `.modal.direct/v1`. Supply `REPLAY_MODAL_API_KEY` through the trusted supervisor environment or use the existing OMP Modal helper. The Kimi URL is separate. OMP must report `modal-deepseek/deepseek-ai/DeepSeek-V4.1-Flash-1214` on every assistant response. The endpoint can report the unsuffixed Flash family and default weight version. Treat 1214 as a configured route, with the exact served revision unverified. Usage-based costs are estimates.
- **Qwen.** Set `REPLAY_OLLAMA_MODEL` to an exact installed local Qwen tag including the colon suffix. Start Ollama on the same VM at `127.0.0.1:11434`. The live adapter checks the local tag list. It never pulls weights or chooses a hosted fallback. The offline probe validates only OMP configuration. The Qwen adapter disables OMP's explicit reasoning effort because support varies by tag. Compare this as a route configuration with DeepSeek at high effort.
- **Linux.** Use a dedicated machine. Install OMP and Bun on PATH in the system tree or the standard user Bun installation. Install bubblewrap and enable unprivileged user namespaces. Alternatively set `REPLAY_OMP_IMAGE` to a trusted local Docker image ID of the form `sha256:<64 lowercase hex digits>` containing OMP, Bun, cat and ls. The Docker path mounts only the candidate and a disposable home. It runs with a read-only root filesystem, no container capabilities and no image pulls. Dry probes disable networking. Live runs use the host network for loopback Ollama and provider access. Keep the supervisor, cache, private grades and other workers outside the candidate and system runtime mounts. Do not mount credentials or a Docker socket into the image. Only the selected provider key enters the OMP environment. The model receives file tools only. Use separate isolated copies to execute checks.

## Prepare a fresh batch

Use macOS, Python 3.13, Git 2.39 or later, authenticated GitHub CLI, uv, ffmpeg and OMP in `~/.bun/bin` (tested with 17.4.0). Run from the repository root. Choose a new directory outside the checkout. The default is all ten cases. Append the same space-separated IDs to each command for a smaller batch.

```bash
batch="$(mktemp -d "$HOME/astrid-replay.XXXXXXXX")"
python3.13 -B -m unittest scripts.worker_replay.test_replay
python3.13 -B -m scripts.worker_replay --out "$batch/inputs" --cache "$batch/cache"
```

This first step fetches pinned Git objects and two Linux test reports, checks every input digest and probes local OMP settings without a model call. Use the existing `modal-kimi` section in `~/.omp/agent/models.yml`, or supply `REPLAY_MODAL_URL` ending in `.modal.direct/v1`. The local model catalogue verifies configuration only. It cannot confirm account entitlement, model availability or the model served behind an endpoint.

The cache includes reference code. Keep it private and outside the worker trees. Retain the two verified XMLs in `cache/fixtures/38-reports` if repeating after GitHub artifact expiry. Missing or changed evidence blocks the case. The 38-RS1a variant gives both reviewers the same available consumer and explicitly limits their verdict to the producer.

## Calibrate before spending

Build the Agent environment once. For 38-L7, use an existing local Docker engine with a Unix socket. Select its context before building and use that same context during replay. No VM is created by the script. Skip the Docker commands if omitting 38-L7.

```bash
python3.13 -B -m scripts.worker_replay.setup "$batch/env"
docker build -t astrid-l7:replay - < scripts/worker_replay/Linux.Dockerfile
export ASTRID_REPLAY_LINUX_IMAGE="$(docker image inspect astrid-l7:replay --format '{{.Id}}')"
python3.13 -B -m scripts.worker_replay --calibrate --seed 1213 \
  --cache "$batch/cache" --env "$batch/env" --out "$batch/controls"
```

For each code case the unchanged tree must fail and the historical solution must pass with the same held-out checks. For rebased tasks every touched path must match its original parent. CS-16.1 reconstructs the conflict from both parents and the merge base. Its independent engine probe remains hidden. Linux runs without network or host mounts. The local image checks Runtime only. It does not reproduce the hosted Agent integration job. Check worker-visible baseline failures separately, especially absent Agent dependencies on Linux.

## Launch intentionally

Confirm both accounts can serve the exact models before committing quota. Kimi uses Modal with `REPLAY_MODAL_API_KEY` or the existing local Modal key helper. Astra uses the OpenAI Responses API with `OPENAI_API_KEY` and explicit model ID `gpt-6.3-astra`. A Codex desktop login alone does not configure this arm. Never substitute a similar model if access fails. Keep credentials outside files in the batch.

```bash
python3.13 -B -m scripts.worker_replay --live --seed 1213 \
  --cache "$batch/cache" --env "$batch/env" --out "$batch/results"
```

This repeats all controls before inference. A full batch sends project material to both providers for **20 worker runs**, sequentially, with up to 45 minutes each plus setup and grading. Read-only reviews and design get one turn. Coding workers can request an interim run with a line containing only `CHECK`. Otherwise the controller returns visible failures automatically. Each continuation receives the current tree, identical assignment, previous handoff and bounded visible feedback. It stops on green submission, a third occurrence of a failing case ID, eight turns or the deadline. Auxiliary check names or exit codes identify failures without test IDs. A new OMP context starts on every turn. Neither worker gets an interactive shell or a helper.

## Read the evidence and clean up

- `manifest.json` records order, seed, versions, package list, input and harness hashes. Verify the provider/model recorded for every assistant turn in the per-turn audit summaries. The runner rejects unverified completions and unexpected tools.
- Each task has a `pair.json`, submission patches, handoffs, visible results and, for coding, first and last held-out results. Historical tests replace the entire worker test tree with the original tests plus the historical test delta. Exact case outcomes are a compatibility measure. **Do not turn this flag into the acceptance decision.**
- Review only the randomized `blind/` copies with the brief. Check for self-identification and remove any identifying text and metadata from review copies first. Keep `private-key.json`, provider logs and run order away from reviewers. Record independent judgments with the [case rubrics](worker-replay-fairness.md) before unblinding.
- A missing pair is incomplete. Keep its receipts, resolve the infrastructure issue and rerun both arms with the same seed and case IDs in a new results directory. Never combine one new arm with an old one.
- Temporary source copies and OMP homes are deleted on normal exit and handled exceptions. Preserve the small results privately. Remove the dedicated environment and cache after use. Remove the image you built if no longer needed. No cleanup of other projects, caches or VM profiles is necessary.
