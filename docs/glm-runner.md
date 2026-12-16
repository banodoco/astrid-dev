# Run budgeted OMP attempts on Modal

`scripts/glm_runner.py` runs one `X` attempt on GLM through [oh-my-pi](https://www.npmjs.com/package/@oh-my-pi/pi-coding-agent) (`omp`), headless, in one isolated worktree, inside a lane's own spend ceiling. It decides nothing about the card. The orchestrator or dispatcher that holds the reservation checks scope, commits, proves and records the result against the original holder.

The same harness runs DeepSeek V4.1 Flash with `--route deepseek-flash` (owner, 16 Dec 2026): its own endpoint and versioned model ID, with the same `MODAL_PROXY_TOKEN` as GLM. The programmatic dispatcher uses it automatically for new `N` starts once the Muse Ember free window no longer fits the granted runtime; GLM stays the default route for extra-hard work. The dispatcher retains provisional GLM rates (USD 1.40 / 4.40 per million) as a conservative upper bound until the provider's bill records the real price. Every ledger guard below applies to both routes.

## Set-up per host

- `npm i -g @oh-my-pi/pi-coding-agent@19.6.1`.
- `MODAL_PROXY_TOKEN` in the worker environment only. The runner passes it to `omp` by name and never writes it.
- The runner and Codex installer use the same [catalog](../env/codex/modal-models.json). The runner copies just the selected provider into its isolated agent directory. No model environment variables are needed.

## Use

The default is GLM. Choose `--route glm`, `--route deepseek-flash`, `--route kimi`, or `--route qwen4`. A full [OMP selector](../env/codex/README.md#modal-models-in-omp) also works, for example `--model modal-qwen4/Qwen/Qwen4-35B-A3B`. Dispatcher permits still control which models can run on a card.

```sh
python3 scripts/glm_runner.py run \
  --worktree <isolated worktree> --prompt-file <task start message> \
  --ledger <lane ledger file> --ceiling <lane USD cap> --label <holder> \
  --output <final message file> --events <raw event file>
python3 scripts/glm_runner.py status --ledger <lane ledger file>
python3 scripts/glm_runner.py reconcile --ledger <lane ledger file> --attempt <id> --charge <USD> --note <bill reference>
```

Exit codes: `0` success, `1` the agent failed (charge settled), `3` refused by the ledger before launch, `4` charge uncertain.

## Ledger and reservations

- **One ledger per lane.** Keep it outside the checkout and on the host that owns the lane's dispatch. The lane's approved cap is `--ceiling`. Two lanes never share a file.
- **Reserve before launch.** Each attempt reserves `--reserve` (default USD 10) under a file lock. The runner refuses to start if settled spend plus open reservations plus this one would pass the ceiling.
- **Settle from usage.** Kimi and Qwen use the four catalog rates. GLM and the provisional DeepSeek ledger use the approved rates for reported usage, input, cached and cache-write tokens at USD 1.40 per million, output at USD 4.40 per million.
- **Hold on doubt.** A timeout, a crash or missing usage leaves the charge uncertain. Every later attempt on that ledger is refused until someone records the actual charge from the provider's bill with `reconcile`. Never retry an uncertain attempt.
- **Isolation.** Each attempt gets a fresh HOME and agent directory, and a minimal environment that carries the Modal key and proxy settings only. Stdin is closed, and the attempt's time limit defaults to 45 minutes.
