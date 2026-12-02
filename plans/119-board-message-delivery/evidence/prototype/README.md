# Board delivery prototype

This is the tested prototype carried with the [project scope](../../plan.md). It is a runnable donor for Otto, outside Astrid's installed tools, workflows and checks. The archived Python and shell files are the prototype as tested. They contain no runtime bindings, credentials, private board links or trace logs.

| File | Role |
| --- | --- |
| [board_watch.py](board_watch.py) | Poll and watch entry points, recipient matching, per-watcher cursor and batch delivery |
| [github_board.py](github_board.py) | GitHub fetching, first-12-line header parsing and the legacy Cloud stdout shape |
| [codex_exec_delivery.py](codex_exec_delivery.py) | Start an owned standalone CLI process, interrupt it and resume its saved session |
| [codex_app_server.py](codex_app_server.py) | Queue onto the shared Codex daemon or interrupt a turn the daemon owns |
| [board-read.sh](board-read.sh) | Compatibility shim for the existing Cloud holder and runner |

## Reproduce on a scratch issue

Authenticate `gh` with access to a scratch repository. Start the watcher with a disposable session and a new cursor path. The file given to `--exec-prompt` is the starting prompt; make it clear that the agent may acknowledge the specific test markers and should leave intentionally interrupted work stopped. The CLI must be signed in.

```sh
python3 board_watch.py watch --repo OWNER/REPO --issue NUMBER \
  --recipient test-worker --allow-author YOUR_LOGIN --cursor ./scratch-cursor.json \
  --init latest --interval 5 --exec-prompt ./test-prompt.txt
```

Post an ordinary `type: QUESTION` to `test-worker` from the allowlisted account. Observe the cursor and the CLI events in the adjacent `.exec` directory. Compare the `thread_id` in the initial and resumed JSONL before claiming same-session delivery. Use `--no-interrupt` to test delivery after the process finishes. Stop the foreground watcher with Ctrl-C when finished and close the scratch issue. Reusing the cursor reuses the saved CLI session.

Use `--desktop-thread UUID` instead for the daemon/app path; the interrupt path needs `websockets>=12`, and the daemon's CLI must support `codex queue --resume`. Test with a disposable thread. For the Cloud reader, the shell shim selects the cloud proxy by default. The existing runner supplies the wake mechanism. The same reader can use local authenticated `gh` via `BOARD_GITHUB_TRANSPORT=gh`.

## Observed evidence, 1 December 2026

- **Standalone CLI on macOS, Codex CLI 0.162.1:** an independently started CLI held a writer lock. The watcher then supervised its own real `codex exec`. A question automatically interrupted a running 90-second command and got a marker reply in about eight seconds. A second question woke the parked session. The startup and both resumes emitted the same thread UUID and distinct turns; replay did not redeliver.
- **Local daemon and desktop on macOS, daemon 0.172.0:** a real question and decision produced one interrupt and one replacement turn on the daemon-owned session. In the separate desktop runtime, a timed comment entered the exact chat after its active turn ended. The shared daemon could queue the comment while the app held the writer lock.
- **Claude compatibility:** six fixture cases matched the original reader's stdout and exit status, including pagination and a failed page. The unchanged holder stayed quiet for status and woke for a question. A live Claude proxy round trip remains open.

The prototype filters by issue, recipient name and GitHub author. It has not qualified exact multi-recipient `run` and `to_session` routing, the existing Otto parser, at-least-once recovery across arbitrary host crashes, or broad deployment. Those are implementation tasks in this project. [Public issue](https://github.com/banodoco/astrid-dev/issues/2511).
