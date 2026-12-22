# Run budgeted OMP attempts on Modal

`scripts/glm_runner.py` runs one budgeted attempt on a Modal model through [oh-my-pi](https://www.npmjs.com/package/@oh-my-pi/pi-coding-agent) (`omp`), headless, in one isolated worktree, inside a lane's own spend ceiling. It decides nothing about the card. The orchestrator or dispatcher that holds the reservation checks scope, commits, proves and records the result against the original holder.

The same harness runs DeepSeek V4.1 1216 with `--route deepseek-flash` (owner, 16 Dec 2026): its own endpoint and versioned model ID, with the same `MODAL_PROXY_TOKEN` as GLM. The programmatic dispatcher uses it automatically for new `N` starts once the Muse Ember free window no longer fits the granted runtime; `X` runs Claude Sonnet 5.5 on the supervising parent. The dispatcher retains provisional GLM rates (USD 1.40 / 4.40 per million) as a conservative upper bound until the provider's bill records the real price. Every ledger guard below applies to both routes.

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
  --output <final message file> --events <raw event file> --detach
python3 scripts/glm_runner.py status --ledger <lane ledger file>
python3 scripts/glm_runner.py reconcile --ledger <lane ledger file> --attempt <id> --charge <USD> --note <bill reference>
python3 scripts/glm_runner.py recover --ledger <lane ledger file>
```

Exit codes of a run: `0` success, `1` the agent failed (charge settled), `3` refused by the ledger before launch, `4` charge uncertain, `128 + <signal number>` when a stop signal ended the attempt (charge uncertain). A signal the runner inherits as ignored stays so, as `nohup` leaves SIGHUP: a hangup then does not end the attempt.

Workers must outlive your turn: always pass `--detach` to execute passes and `glm_runner run`. A harness that ends a tool call kills the process tree that ran it, and with it a runner started in the foreground and its omp worker. `--detach` starts the run in a session of its own and returns at once with exit 0 and one JSON line, `{"detached": true, "pid": <runner>, "log": <file beside the ledger, in `<ledger>.logs`>}`. The attempt then reserves, runs, settles and writes its exit record exactly as a foreground one does. The run's summary line and exit code, and any `REFUSED`, `STOPPED` or `HOLD` message, are in that log; the ledger row and the exit record are where they always were.

## Ledger and reservations

- **One ledger per lane.** Keep it outside the checkout and on the host that owns the lane's dispatch. The lane's approved cap is `--ceiling`. Two lanes never share a file.
- **Reserve before launch.** Each attempt reserves `--reserve` (default USD 10) under a file lock. The runner refuses to start if settled spend plus open reservations plus this one would pass the ceiling.
- **Settle from usage.** Kimi and Qwen use the four catalog rates. GLM and the provisional DeepSeek ledger use the approved rates for reported usage, input, cached and cache-write tokens at USD 1.40 per million, output at USD 4.40 per million.
- **Hold on doubt.** A timeout, a crash or missing usage leaves the charge uncertain. Every later attempt on that ledger is refused until someone records the actual charge from the provider's bill with `reconcile`. Never retry an uncertain attempt. `reconcile` also settles an attempt still `reserved` because its runner never settled it.
- **Exit records.** Every way an attempt ends writes `<ledger>.exits/<attempt>.json` beside the ledger: exit code, end time, the usage if known, and the signal or error for an interrupted one. A stop signal ends the attempt through the runner, so omp is stopped and the record is still written. A runner that is killed leaves none.
- **Dead runners.** Each reservation names the process that made it and, once launched, the worker it runs. `recover` settles at the reserve each attempt whose charge is still open and whose runner and named worker are gone with no exit record, writes its record as `DIED`, and prints one `RECOVERED <label>` line: an unknown charge is booked at the reserve (R61/R68), so the ceiling accounts for it and no later attempt is held. A runner killed while omp runs leaves an orphan: `recover` prints `ORPHAN <label>` and settles nothing while that worker lives; stop it, then settle the charge by hand. An open attempt that cannot be judged on this host is printed as `UNVERIFIED`: its runner died before naming the worker it launched, which may still run; it predates reservations naming a runner; its runner is on another host or PID namespace; or this host cannot read its process. Settle it by hand with `reconcile`.
- **Isolation.** Each attempt gets a fresh HOME and agent directory, and a minimal environment that carries the Modal key and proxy settings only. Stdin is closed, and the attempt's time limit defaults to 45 minutes.
