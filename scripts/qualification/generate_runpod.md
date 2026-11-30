# Qualification item 2e — one real `astrid generate` on a GPU

**BLOCKED, prepared only.** The owner has ruled that the Qualifier runs one RunPod generation on the frozen candidate, on her explicit go and named budget of a few dollars at most, and releases the pod immediately. No paid run is authorized by this preparation. The [Release 16 bar](../../releases/16/qualification.md) and [Release 14 receipt](../../releases/14/evidence/publication-checklist.md) apply.

The [preparation script](generate_runpod.py) is deliberately fail-closed. `python3 scripts/qualification/generate_runpod.py --dry-run` prints an offline plan. Even with `--go` and `RUNPOD_API_KEY`, it refuses to execute: the Agent's `astrid machines --json` reads its local lease journal, not a full account pod census, so it cannot detect all foreign pods or prove the account empty afterward. An unknown allocation may lack a pod ID and be absent from the journal. Do not use the script as a paid-run wrapper until the Agent exposes a reliable account census through an authorized interface, the wrapper is completed and tested, and the frozen Agent is checked again. Do not interpret an empty journal as a census.

## Changes since Release 15

The Agent at `b9e7ea4b9b6b0fb39a42dfd6c70b8e31986d8578` has `generate defaults` and image parsers in source. Offline installed `astrid generate image --help` succeeded; `astrid generate defaults --json` was blocked by a missing Runtime installer source profile in the isolated home. The generate command no longer accepts the recipe's rental controls: `--gpu`, `--max-hourly-usd`, `--max-usd`, `--preparation-seconds`, `--execution-seconds`, `--idle-seconds`, or `--consent paid`. `--entry` and `--placement runpod` remain. Generation consent is for `user_env` or `code=<token>`; paid consent belongs to a separate `astrid machines claim`. A claim supports `--gpu`, `--max-hourly-usd`, `--max-usd`, `--deadline`, `--for`, `--no-wait-for-capacity` and `--consent paid`. The old command must not be used.

Claim creates a pod through the Agent's pinned lifecycle package; generation uses that claimed machine. A successful job or a verified failed job may leave it warm and billing. The caller must request immediate release by the exact owned machine ID. Release is reconciled by the Agent; an uncertain create or cleanup can leave custody unresolved and a pod potentially billing. Keep the owning host running and escalate unresolved custody; never release a foreign pod. The provider deadline and pod watchdog are safeguards, not proof of termination or a guaranteed invoice cap. `astrid machines` is a local journal and its estimated cost is not measured spend.

`z-image` text-to-image is a plausible small candidate: its catalog requires only a prompt and its local template is Z-Image Turbo. The built-in default has higher-priority `qwen-image-2.1-turbo`; default does not mean smallest. Relative model size and VRAM requirements are not established by the checked-in catalog. Confirm entry, model assets, fit, setup and generation on the frozen installed candidate before claiming.

## Proposed limits, pending verification

Use a single RTX 4090 (24 GB nominal VRAM), the pinned lifecycle's default GPU, subject to a verified fit and live offer. This is a candidate, not a proven minimum or cheapest suitable GPU. Propose an hourly ceiling of $1, `--max-usd 3`, a 60-minute absolute deadline, 30-minute initial idle retention, and one capacity observation (`--no-wait-for-capacity`). Plan roughly 40 minutes for cold preparation, 10 for execution and 10 for cleanup; these are unmeasured planning allowances, not supported phase flags or promises. At the ceiling, 60 minutes estimates $1 of GPU time; the $3 machine cap allows margin and is not a guaranteed provider invoice limit. Storage, billing granularity, delayed termination, availability and current rates are unverified. The pinned lifecycle README names the 4090 but gives no suitable GPU prices, so no cheapest-price estimate can be derived from it.

## At the freeze, after the blocker is fixed

1. Record and verify installed Agent, Runtime, VibeComfy, App and lifecycle frozen SHAs, Runtime schema digest and served manifest digest; verify the owner's go names this tuple and budget. The owner supplies `RUNPOD_API_KEY` through the credential flow and says go. Do not store or print it.
2. On the installed candidate, run `astrid generate defaults --json` and `astrid generate image --help`; verify the entry, machine claim, GPU, caps and output. Check account access and balance without disclosing secrets. Obtain a complete account census through the resolved authorized interface. If any foreign pod is present or custody is uncertain, leave it untouched and stop.
3. Run the completed wrapper once. It must claim once with fresh paid consent and limits, run one image generation, release the exact owned pod immediately in a finally path, and obtain a full after-census. Verify release and investigate any unknown allocation; never retry a potentially successful create. A usable image and confirmed absence of our pod are required.
4. Save `receipt.md` and `receipt.json` under `releases/16/evidence/qualification-<agent-sha8>/generate/`. Open and judge the output; record actual account spend, not just the journal estimate. Mark unknowns and failures honestly; no real run has happened yet.

## Receipt (real evidence only)

| Field | Value |
| --- | --- |
| Frozen SHAs, schema digest, manifest digest | Pending |
| Run owner, authorization link, spend ceiling, balance before | Pending |
| Credential and account access check (no secrets) | Pending |
| Full pod census before | Pending |
| Chosen entry, GPU, the exact command | Pending |
| Job id, output URI and digest; output opened and judged usable | Pending |
| First failure reason, if any; receipt path and cleanup | Pending |
| Stop and terminate acknowledgements; full pod census after | Pending |
| Balance after, measured spend, remaining cap | Pending |
