# Qualification item 2e — one real `astrid generate` on a GPU

**SAFETY HOLD: `--go` is disabled. Do not attempt a paid run.** R16-Q-27 is incomplete. The following describes the previous proposal, not an approved or currently executable procedure.

The offline partial repair recognizes the Agent's serialized `error: null`, `task_id` and `image_paths`, and tests with `GenerationResult.to_dict()`. Cleanup now attempts termination of an observed ID independently of a final census and ignores repeated SIGINT/SIGTERM during cleanup. It does not act on an ID that failed the account observation. Dependency logs are suppressed at the lifecycle boundary and free-form generation payloads are excluded from receipts. These changes do not establish lease ownership, account identity or release; they are not authorization to spend.

Still open from the review: (2) a complete inventory and exact 404 plus list absence; the owner's recorded console checks before and after are required as compensating attestations, but the flags do not yet exist; (3) exact ownership and confirmed Agent release evidence; (4) durable pre-submission attempt identity and recovery from the matching host journal, including late allocation; (5) binding the shell key, host, lease and generation; (6) atomic single-use budget authorization and storage/billing headroom; (7) the requested preconfigured-handler and echoing-provider tests and full allowlisting; (8) installed tuple and cleanup-interface verification, input validation and complete pre-claim evidence. Receipt durability and the requested fault matrix also remain open. Nothing has been proven live. In particular a console attestation does not turn a partial SDK list into an authoritative listing.

The inspected Agent CLI creates its own consent invocation ID internally (`astrid/core/machines_cli.py`, `_claim`) and exposes no option to supply it; the host separately generates the journal operation ID. A safe solution must bind a caller-created attempt to the actual host journal through a supported interface before submission, and demonstrate recovery; a census difference cannot establish ownership. The Agent's SDK/host path may provide a route but has not been implemented or verified here.

**Prepared and tested offline; not run or validated live.** The owner has ruled that the Qualifier runs one RunPod generation on the frozen candidate, on her explicit go and named budget of a few dollars at most, and releases it immediately. This preparation authorizes no paid run. The [Release 16 bar](../../releases/16/qualification.md) and [Release 14 receipt](../../releases/14/evidence/publication-checklist.md) apply.

The [wrapper](generate_runpod.py) defaults to an offline dry run: `python3 scripts/qualification/generate_runpod.py` (or `--dry-run`) calls no Agent or lifecycle operation and writes nothing. Real execution requires `--go`, a positive owner-named `--budget-usd` no smaller than `--max-usd`, and `RUNPOD_API_KEY` in the environment. The pinned `runpod_lifecycle` package must be importable by that Python interpreter. Use a new receipt directory for each attempt; existing receipts are never intentionally overwritten. Never put the credential in a command argument or receipt.

## Proposed limits and unresolved checks

Propose `z-image` for one text-to-image job, one NVIDIA GeForce RTX 4090, `$1/hour`, `--max-usd 3`, an absolute deadline 60 minutes after the claim starts, `--for 30m` and `--no-wait-for-capacity`. These are proposals, not verified choices or prices. GPU fit, current price and capacity, entry choice and assets, installed machine-claim flag set, host setup, and all live behavior remain unverified. The deadline and cap are safeguards, not a guaranteed invoice ceiling. The pinned lifecycle package exposes no account balance or actual-spend API: record the owner's RunPod console balance before and after and compare it with the Agent's estimated machine cost. Storage, rounding and delayed termination may add costs.

Before any live attempt verify the frozen Agent, Runtime, VibeComfy, App and lifecycle SHAs, Runtime schema and served manifest digests, the owner's authorization and budget, the host's saved RunPod account and credential configuration, and that the shell credential accesses that same account. The wrapper checks that the returned machine ID appears in its account census before generating, but cannot independently establish the retained host's credential identity. `--placement runpod` selects the retained RunPod machine kind; the CLI does not bind generation to an explicit ID. Verify the host's retained claim is the returned machine and that no other actor can change it during this run. The Agent's `astrid machines --json` is a local journal, not an account census.

The lifecycle `api.list_pods` interface is the sanctioned account-wide listing, but the pinned implementation can prefer SDK membership, including an empty SDK list, over REST membership. Its post-termination verification uses the same listing. Validate that listing against the owner's console and account at the freeze; repeated calls are not independent proof against a systematic provider or SDK omission. Any unknown create outcome remains uncertain even if a later listing is empty. Never retry a possibly successful create and never terminate an ID inferred from a census difference.

## Sequence for an owner-authorized run

1. Check installed `astrid generate defaults --json`, `astrid generate image --help`, `astrid machines claim --help`, saved machine settings and host readiness; independently validate the account, balance, entry, fit, price and proposed limits above. Supply the key through the owner's credential flow in the environment. No secret belongs in argv or output.
2. Run `python3 scripts/qualification/generate_runpod.py --go --budget-usd <owner-named-usd> --max-usd 3 --receipt-dir releases/16/evidence/qualification-<agent-sha8>/generate`. Choose `--max-usd` no greater than the named budget. `--gpu`, `--entry`, `--prompt`, and `--max-hourly-usd` can be adjusted to the verified proposal. The receipt directory must be fresh.
3. The wrapper calls `runpod_lifecycle.api.list_pods` for an account-wide pre-census and refuses all existing pods. It then runs exactly once (deadline is generated as an absolute UTC timestamp):

   ```text
   astrid machines claim --gpu 'NVIDIA GeForce RTX 4090' --max-usd 3.0 --max-hourly-usd 1.0 --deadline <absolute-UTC> --for 30m --no-wait-for-capacity --consent paid --json
   astrid generate image 'A small red lighthouse on a rocky coast at sunrise.' --entry z-image --mode t2i --placement runpod --json
   astrid machines release <exact-claimed-machine-id> --json
   ```

   The wrapper checks the claim ID against a fresh census before generation, releases that ID in the cleanup path, and takes an after-census. If that exact ID remains, `runpod_lifecycle.api.terminate_pod` is the last resort, followed by another census. Other IDs are never terminated. An unsuccessful release, missing or malformed response, unknown claim, foreign pod, failed census or uncertain cleanup produces a nonzero result. A killed process or lost host can still leave a pod; inspect the persisted receipt and account immediately. The wrapper never retries a claim.
4. Open the delivered image and judge usability. Fill the receipt's owner, frozen identities, authorization, console balances and actual spend fields. A readable image digest and an absent owned ID are necessary, but human judgment and the independent live checks above remain required. No real receipt is fabricated by this preparation.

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
