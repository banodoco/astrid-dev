# Handoff — Release 16 friction sweep

[Plan](plan.md) · [Board](items.md) · [Inputs](inputs.md) · [What's next](next.md)

This page lets a new session take over Plan 112 and run it to the end. It was written on 30 November 2026 by the session that ran waves 1–3 (`session_011EzfVz1fxxQPePJoDyr17s`). Read it top to bottom once, then work from the [board](items.md).

## Where it stands

- **Landed on the plan branches** (pushed, verified against `release/16/main` with no regressions):
  - wave 1: the frictions from the *Into the Minkhole* run, FFmpeg as the default renderer, the restart deadlock;
  - the render-overhead work (I17b): a warm render of the 2,500-frame film went from 181 s to 18 s;
  - visualize (I19): a new composed frame went from about 50 s to about 9 s;
  - two regression fixes (I16b, I17e);
  - the latest `release/16/main`, merged in.
- **Also landed on 30 November (the first slot of the small fixes):** F1 (#1413), F2 (#1503), F3 (#1504) and F4 (#1234), each proved with `sweep-check`; astrid-agent's plan branch head is `2c998310`. The owner then stopped the run so the session could be handed over: F5 onward are not started.
- **Next:** the remaining small fixes (F5 onward), in four rolling slots. The owner chose on 30 November 2026 to do them all in Release 16. The board's Items table holds every one, with its fix area, fixed-check and Kept decision.
- **Freeze:** Thursday 3 December 2026, 09:00 Europe/Berlin. Stop dispatching then and route what is open, as the [sweep workstream](../../agent/roles/manager/sweep.md) says.
- **Nothing reaches `release/16/main`** until the plan PRs, which the Release 16 Lead merges.

| Repository | Plan branch | Head at handoff |
| --- | --- | --- |
| astrid-agent | `release/16/plan-112` | `2c998310` |
| astrid-runtime | `release/16/plan-112` | `e9c5fd3` |
| astrid-app | `release/16/plan-112` | `9b66ffab` |

Earlier task branches (`task/112/*`) are pushed and already merged; they are history, not work.

## Read first

1. [The sweep workstream](../../agent/roles/manager/sweep.md): slots, check-ins, branches and worktrees, the issue lifecycle. It is the procedure; this page only adds the run's facts.
2. [The board](items.md): Items (what to fix), Causes and Later (what goes elsewhere).
3. [What's next](next.md): the measurements, what each wave found, and the Release 17 hand-offs.
4. The attempt records in `attempts/`, for any item you touch again.

## Take over

1. Record yourself in [inputs.md](inputs.md#planning-evidence), under **Run start**: Accountable (your session), Check-ins. The owner's go for this part is the decision of 30 November 2026 to do the remaining small fixes in Release 16.
2. Post on the plan's board issue, [banodoco/astrid-dev#2314](https://github.com/banodoco/astrid-dev/issues/2314), that you have taken over.
3. Set up the check-in: a scheduled task in your session every 30 minutes, or hourly if the platform's minimum is an hour. Its prompt is "Plan 112 check-in: follow the sweep workstream's check-in steps".

## Rebuild the workspace

A new session starts in a fresh container: clone, install and link.

1. **Clone** each repository at its plan branch, plus a second checkout of `release/16/main` for the regression baseline:

   ```bash
   git clone -b release/16/plan-112 https://github.com/banodoco/astrid-agent.git agent
   git clone -b release/16/plan-112 https://github.com/banodoco/astrid-runtime.git runtime
   git clone -b release/16/plan-112 https://github.com/banodoco/astrid-app.git app
   git -C agent worktree add --detach ../main-agent origin/release/16/main
   git -C runtime worktree add --detach ../main-runtime origin/release/16/main
   git -C app worktree add --detach ../main-app origin/release/16/main
   ```

2. **Python** (3.13): one venv, with CI's extras. Without the `dev` extra, RunPod's tests do not even load (see next.md, "Wave 3, verified"):

   ```bash
   python3 -m venv .venv && . .venv/bin/activate && pip install -e 'agent[dev]'
   ```

3. **Node 20** for Remotion and the App: `npm ci` in `agent/remotion` and in `app`. Each new agent worktree gets a `remotion/node_modules` symlink to `agent/remotion/node_modules` before its worker starts.
4. **CI's variables** for agent tests: `PYTHONPATH=<agent checkout>:<runtime checkout>`, `ASTRID_CHECKOUT=<agent checkout>`, `ASTRID_RUNTIME_CHECKOUT=<runtime checkout>`.
5. **Codex** for the workers: `codex exec`, with the models bound to the run contract's routes (N, X, S, high-judgment). Workers start at `N`.
6. **astrid-dev** for the board and `sweep-check`: `python3 scripts/astrid_dev.py sweep-check --help`.

A scratch Runtime with a real project is needed only to re-measure render or visualize live. The board's fixes do not need one.

## Run a slot

Each item on the board, taken in order, becomes one slot:

1. **Cut the worktree** from the plan branch's head:

   ```bash
   git -C agent worktree add -b task/112/<ID> ../<ID> release/16/plan-112
   ```

   Then link `remotion/node_modules`. App items use `app`. Two items are not on the product plan branches:
   - astrid-dev items (F15, F16) use a branch in astrid-dev and land by pull request to `main`;
   - F12 (VibeComfy) needs a VibeComfy plan-branch row in the Release 16 brief first.
2. **Brief the worker.** Use the template below, filled from the board row.
3. **Start it in the background,** one writer per worktree:

   ```bash
   codex exec --skip-git-repo-check -s danger-full-access -C ../<ID> -m <model for N> -o <ID>.out.txt < <ID>.txt
   ```

4. **At the check-in,** read its `sweep-check` verdict and its diff, then land it or send it back, as the workstream says.

**Worker brief template:**

> You are sweep item `<ID>` of astrid-dev Plan 112. Your route is N. Issue(s): `<#n: title>`. Lead: `<Fix area from the board>`. Fixed-check: `<from the board>`. Kept: `<from the board>`.
>
> Worktree: `<path>` (branch `task/112/<ID>`, cut from `release/16/plan-112` at `<sha>`). Commit there, with the fix and, if Kept is yes, the test. Never push. Never use `git stash`. You are the only writer. Do not start or restart any Runtime.
>
> Steps:
> 1. Read the issue (`gh api repos/banodoco/astrid-dev/issues/<n>`) and confirm it is still real at `<sha>`. If it is already fixed, prove it and stop.
> 2. Write the fixed-check so that it fails at `<sha>` for the issue's reason, then make the smallest fix that turns it green. Fix the product, not the test, unless the issue is a stale test.
> 3. Prove it:
>
>    ```bash
>    python3 <astrid-dev>/scripts/astrid_dev.py sweep-check --repo astrid-agent --worktree <path> --base <sha> --release <main-agent> --runtime-for-worktree <runtime> --runtime-for-release <main-runtime> --check <test id> --keep <yes|no> --out <ID>.verdict.md
>    ```
>
>    Hand back only with its verdict.
> 4. Commit once, "Fix #<n>: <what>".
>
> Report: whether it was still real, the change and its SHA, the verdict table, and anything that should be a follow-up instead.

## Finish

1. When the board is done, or at the freeze, merge the latest `release/16/main` into each plan branch and run the wide comparison against it, as the workstream says.
2. Open one plan PR per repository, from `release/16/plan-112` into `release/16/main`, for the Release 16 Lead to merge. Describe each with the board's verified rows. **Order matters:** the agent's `runtime.lock.json` pins a Runtime commit (`24765710` on the plan branch), which is far behind the Runtime plan branch. Land the Runtime PR first, then bump the agent's lock to the merged Runtime commit in the agent PR, then the app PR.
3. When the PRs land, close each `verified` issue with its evidence and mark its row `landed`.
4. Close the [Later list](items.md#later) through the [follow-up workstream](../../agent/shared/workstreams/follow-up.md):
   - file the cause notes and the bigger items as `release:17` issues;
   - add the Plan 79 evidence note;
   - label anything still open `release:17`, for the Release 17 Lead's sweep.
5. Mark the plan done, through a progress PR to astrid-dev `main`.

## Lessons from the first slot (F1–F4)

- **Narrow means narrow.** `sweep-check` once ran every test file that imports the changed module, which took 8 minutes on a bootstrap file. It now runs only the check, the same-named test files and the boundary test. The wide comparison before the plan PR is where everything else runs.
- **Errors shared with `release/16/main` do not block.** Setup errors (for example the missing `vibecomfy` module) that also occur on the release branch count as pre-existing.
- **Comparison is per test file.** A file that already fails on `release/16/main` hides a new failure in the same file: read the worker's own run of that file.

## Lessons from waves 1–3

Each lesson below is now in the workstream; they are listed here so you recognise them.

- **Judge regressions against `release/16/main`,** never against an earlier Plan 112 commit. Comparing with our own branch hid two regressions.
- **Test in CI's environment.** A missing `dev` extra silently skipped 44 RunPod test files.
- **Some bugs only show inside a real task.** The visualize frame grab passed every test but never fired live, for two reasons no fixture had. Turn each one into a check.
- **Run narrow tests per item, and one wide comparison** after about four merges. Four full suites at once on four cores stalled everything.
- **Give each new worktree its environment links** before the worker starts, or the worker may stop on a missing dependency.
- **Codex has usage limits.** If workers stop with a limit error, save their partial work as a commit on their branch and resume when the limit resets.

## Lessons from the second slot (F5 onward)

- **Commit before `sweep-check`.** It builds its narrow run (same-named test files and the boundary test) from the committed diff, `base...HEAD`. Run on an uncommitted tree, the diff is empty and the narrow run covers only the boundary file, yet the verdict still says `ready`. The first verdicts of this slot (F5, F8, F9, F10, F13, F14) were run that way. The worker brief now says to commit first, to amend and run again after any change, and to list the files the narrow run covered. Read that list at every check-in.
- **A same-named file may not exist.** A changed module whose tests live in a differently named file (for example `_delete_commands.py` and `test_recipe_clip_delete.py`) gets no mapped test. Name the file that guards it as an extra `--check`, or run it by hand.
- **A file that already fails on `release/16/main` hides new failures inside it.** Compare per test id, not per file (`env/baseline-diff.py`), for the files an item touches.
- **Read the issue's repository.** The board's "(astrid-app)" says where the fix goes, not where the issue is. Both #930 and #1433 are astrid-dev issues.
- **An item can stop on purpose.** A fix that needs a contract change (F15) stops and is reclassified. A check that cannot start in this container (F11: the kernel has no `/proc/net/tcp6`) becomes `needs-env`.

## Where it ended (30 November 2026, late)

All four plan PRs are open (see the board's "Plan PRs"). Nothing was merged by the sweep. Items routed to Release 17 carry the `release:17` label: #621 (F11), #603 (F15), #966 (U7), #1253 (U15), #637 (U2), #785 (U3), #1397 (U9), #1307 (U16), #1396 (F9), #1408, #1433, #1412. #1507 and #2269 still carry `release:16` and are the Lead's to move. Open follow-ups the PRs state: the App's `runtime.lock.json` and `public/install-manifest.json` still pin the earlier Runtime (`scripts/regenerate_runtime_pins.py` previews the refresh); the Runtime PR must be merged with a merge commit because the Agent pins its head.
- **Do not clean `/tmp` by age.** `/tmp/code-sign` (git commit signing) lives there; a cleanup by age deleted it and every commit failed until the environment restored it. Remove only what you created.
- **Disk:** write test temp trees to `/dev/shm` (`--basetemp`, `TMPDIR`) and check `df`; one run exhausted the write allowance with 3.3 GB of pytest trees.
