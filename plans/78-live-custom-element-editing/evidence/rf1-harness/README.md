# RF.1 harness preparation (prep, not proof)

**Owner:** `molten-workspace-orchestrator` — Lead ruling `R19-MW-RF1-HARNESS-OWNER`
([#5141/8149396065](https://github.com/banodoco/astrid-dev/issues/5141#issuecomment-8149396065), 28 Dec 2026).
**Covers:** row `78/RF.1` only (run-sheet A.0–A.5). Run-sheet B (`24/R1.28`) is the R19
qualifier's installed-candidate browser journey and run-sheet C (`D2`) is out of the run-sheet's
execution scope ([#1525](https://github.com/banodoco/astrid-dev/issues/1525)); this directory
ships no artifacts for either.
**Executes nothing here.** This directory turns the machine-local freeze-day proof
(`/root/codex/le4/…`) into repo-resident artifacts so the
[witness run-sheet](../../../../releases/19/evidence/molten-witness-run-sheet.md)
runs turnkey on the freeze-day re-pinned tuple.

## What this is

The run-sheet's step `A.0`–`A.5` commands were machine-local and are not in the
repo. This directory re-creates them as runnable artifacts. Every value the
committed evidence does not fix is marked `PIN AT FREEZE` with its source, so
nothing here reads as a verified result. Reconstructing a value from a committed
source does not make it observed on the freeze-day tuple.

## Check the harness before a proof run

```bash
plans/78-live-custom-element-editing/evidence/rf1-harness/preflight.sh
```

Offline, `$0` CPU, executes nothing on a tuple: it parses every shell artifact, syntax-checks
`capture-controller.mjs`, `page-adapter.mjs` and `page-driver.mjs`, runs the controller's
`--selftest` (the routes against a stub page on an ephemeral `127.0.0.1` port — loopback only,
no browser, no capture), runs the adapter's and the driver's `--selftest`, starts the driver's
stub CDP endpoint (loopback only, no browser) and runs the committed adapter *through* the
committed driver against it, drives the controller through the adapter
(`--selftest --page-cmd 'node page-adapter.mjs --stub'`) so the `RF1_PAGE_CMD` path `--serve`
depends on is exercised, runs the A.4 stills runner's `capture-run.sh --selftest` — the whole
capture offline against that adapter's `--stub` page (loopback only, no browser, no capture), every
check proved able to fail: a dropped 11.0 s sample, a 0-byte PNG, a stale/foreign still, a second
page, a port the controller cannot serve, an unset or un-re-pinned value — runs the A.1/A.2/A.3
runner's `acceptance-route.sh --selftest` (its
argv surface, its JSON plan, its pin refusal, the A.4 before/after stills steps it now runs around
the drive and, offline, the A.1/A.3 gate it runs at the end of
a real run — bash and python3, nothing run), runs the A.0b runner's
`pack-add.sh --selftest` (a stub stack, every check proved able to fail — bash and python3, no
stack, Runtime, pack or network), runs the A.2/A.3 pause wrapper's `window.sh --selftest` (its
real STOP/CONT path on a scratch `sleep` child of its own, every check proved able to fail — bash
and python3, no pack host of yours, no tuple, no network), runs the A.0a install runner's `install.sh --selftest` (the real `--apply` path with `git` and `node` stubbed on a prepended PATH,
every check proved able to fail — bash and python3, no clone, no launcher, no tuple, no network),
runs the A.2 four-negatives runner's `negatives-run.sh --selftest` (stub reads and stub `RF1_NEG_<NAME>_CMD`
commands, every check proved able to fail — bash and python3, no tuple, no browser, no Runtime, no network),
runs the ordered entry point's `run-sheet.sh --selftest` (every step stubbed through the runner seams, proving
the committed order — heavy A.3 before moderate A.1, row `R1.8` — the stop at the first failing step with that
step's own exit code, the un-re-pinned / missing-runner refusal that runs nothing, and B.1–B.4/C.1 printed but
never executed, each check also proved able to fail by a mutant copy — bash and python3, no tuple, no Runtime,
no browser, no pack, no network),
compiles and spec-checks
all three fixtures, runs [`outcome-checks.py`](outcome-checks.py)'s `--selftest` (the A.1/A.3
outcome checks recomputed from the committed accepted vector and then proved able to fail, one
mutated read per check — python3, no tuple, no Runtime, no browser, no network), confirms the prompt
is present, and prints every value the freeze day must re-pin. Run it on the freeze-day host after
re-pinning `env.sh` and before run-sheet A.0a. Exit 0 is prep integrity, **not** a proof result.

## Run-sheet row → artifact

| Run-sheet row | Artifact | State |
| --- | --- | --- |
| harness itself (pre-run) | [`preflight.sh`](preflight.sh) | offline self-check of every artifact below; runs no row |
| A.0–A.5 the run-sheet's **order** | [`run-sheet.sh`](run-sheet.sh) | the ordered entry point, and the one committed home of the running order: `--apply` runs the steps in it — `preflight` → `install` (A.0a, `--dry-run` then `--apply`) → `pack-add` (A.0b) → **`heavy` A.3** → **`moderate` A.1** → `negatives` A.2 → `chat` A.5 — and stops at the first non-zero exit, naming the failing step and that step's own exit code. Row `R1.8`'s "heavy fixture first" is why A.3 precedes A.1: RF.1's own (1)–(5) is the sub-check *list*, not a running order, and (4) sits inside step 5 (the route runs A.1 step 5's reads, A.4's before/after stills and the 14-check gate itself). It composes the committed runners — it re-implements no step — and `--print-plan` prints the ordered plan as JSON (each step's id, run-sheet row, exact argv and its runner's `--selftest`) and runs nothing, while `--dry-run` (the default with no mode flag) prints that plan and then refuses exit 2 naming the first un-re-pinned `PIN_AT_FREEZE…` value or missing runner, so a half-re-pinned host fails loudly instead of sequencing the wrong tuple. It prints the out-of-scope rows — B.1–B.4 (Plan 24 `R1.28`, Release 19 Qualification, `TO BE PINNED AT FREEZE`) and C.1 (D2, [#1525](https://github.com/banodoco/astrid-dev/issues/1525)) — and never runs them: they have no step command and the pre-flight refuses an unknown step id. `--selftest` (33 assertions, offline, run by [`preflight.sh`](preflight.sh)) stubs every step and proves the order, the stop, the refusal and the printed-not-run rows, with its own six mutants as the reachability proof |
| A.0a isolated install | [`install.sh`](install.sh) | drives astrid-app's committed Linux launcher `scripts/save-loop/start-isolated-linux.sh` at `RF1_APP` (foreground, owns `$RF1_STACK`); `--dry-run` prints the sequence, `--apply` refuses placeholder pins, then compares the checkout's committed `public/install-manifest.json` with the pinned Agent and Runtime — `pin.mjs --check` prints the manifest's own pins and compares them to nothing, so the row's "three commits match the tuple" observable is checked here. `--selftest` (47 assertions, offline) drives the real `--apply` path with `git`/`node` stubbed on a prepended PATH — under the interpreter running the self-test, by path, so a stub PATH without `bash` on it cannot fail the scenario for the wrong reason — and proves every check fails when its fact is wrong. **`PIN AT FREEZE`:** the tuple's three heads (`RF1_APP`, `RF1_AGENT`, `RF1_RUNTIME`), the stack path `RF1_STACK`, and the A.0b pack-add argv |
| A.0b pack add | [`pack-add.sh`](pack-add.sh) | runnable runner for the row's own observable: it first requires the installed tuple's own `public/install-manifest.json` to pin this pack commit and digest (a stale pin fails before anything runs), records the Runtime's identity as (pid, start time), runs the committed `packs add` argv, then requires the same Runtime identity (no restart), the pinned `pack-tree-v1` digest — called from the tuple's own `astrid/core/pack/identity.py:pack_digest`, never recomputed here — and `.group.json` `admissions` plus `refresh: null`. `--dry-run` prints the sequence, `--apply` refuses placeholder pins, `--selftest` (9 assertions, offline) proves every check fails when its fact is wrong. **`PIN AT FREEZE`:** `RF1_APP` (the app checkout whose `public/install-manifest.json` pins the pack), the Runtime pid (`RF1_RUNTIME_PID`/`RF1_RUNTIME_PID_FILE`) and the stack path |
| A.1/A.2/A.4 capture (`/capture?phase=before\|after`) | [`capture-controller.mjs`](capture-controller.mjs) | runnable, zero-dependency Node module (Node 20 built-ins): `--selftest` exercises `/capture?phase=before\|after`, `/seek?t=<seconds>` and `/marker` offline against a stub page on an ephemeral `127.0.0.1` port and is run by `preflight.sh`; `--serve --port <p> --root <dir>` is the real route. The 11.0 s after-sample (`AFTER_SAMPLES_RF1`) and the `/seek` route (same page, no new page) implement A.4 — route + sample list reconstructed from [report-small.md §"Visual retakes"](../live-proof-final/report-small.md). The page adapter is [`page-adapter.mjs`](page-adapter.mjs), run as `--page-cmd` or `$RF1_PAGE_CMD`; its driver is [`page-driver.mjs`](page-driver.mjs), and what no committed source fixes is that driver's reach into the open editor page, so `--serve` refuses rather than guessing when none is given |
| A.4 the 11.0 s still | [`capture-run.sh`](capture-run.sh) | the committed command behind run-sheet A.4: `--phase before\|after --apply` starts the committed controller ([`capture-controller.mjs`](capture-controller.mjs) `--serve --port $RF1_PORT --root $RF1_RUN --page-cmd $RF1_PAGE_CMD`) as a child, waits a bounded, named time for it to serve (`RF1_CAPTURE_READY_TIMEOUT_S`), issues that phase's capture request itself (`GET /capture?phase=…`, Node built-ins only, `RF1_CAPTURE_REQUEST_TIMEOUT_S`), stops the child on every exit path, and then checks this row's own observable before writing anything: the phase's **recorded** sample list is on disk under `$RF1_RUN` (`after_list_complete` — incl. `still_11_0_present`, the 11.0 s still named explicitly), every still is non-empty **and** a PNG (`stills_non_empty_png`), the served page is the run's one page (`one_page`: the marker the controller reported at startup and the marker the run document already recorded — a new page breaks the row's same-page rule), every still in the run root was written inside this run's window (`this_run_own`: a stale or foreign still is refused, exit 3, named), and the controller's own `AFTER_SAMPLES_RF1`/`BEFORE_SAMPLES` still equal the lists this runner checks against (`controller_sample_list_matches_run_sheet`, so drift between the two is a red check rather than a silent agreement). Each check prints one JSON object naming the check, its result and the read it came from; the exit code is the gate, and `$RF1_CAPTURE_JSON` (`$RF1_RUN/capture.json`) is written **only** after every check passes — exit 3 writes nothing, so a document in the run root is always a run whose stills passed. `--print-plan`/`--dry-run` start nothing, `--selftest` (22 assertions, offline, run by `preflight.sh`) proves every check able to fail. Why it exists: A.4 named `capture-controller.mjs --serve …`, a **blocking** server (`serve()` ends `return null; // keep serving`) that nothing committed ever sent a request to — the route printed the step and never ran it, and would have hung if it had |
| A.1/A.2/A.4 page adapter (`RF1_PAGE_CMD`) | [`page-adapter.mjs`](page-adapter.mjs) | the committed command behind `RF1_PAGE_CMD`: `<cmd> marker` / `<cmd> seek <seconds>` / `<cmd> still <seconds> <outfile>`, one process per call, attaching to the page that is already open (never launching one — the one-page rule). `--stub` is offline (placeholder stills, no browser) and `--selftest` proves the argv surface, the exit codes and marker stability; `preflight.sh` runs both, then drives the controller through the adapter. Real mode takes the page driver from `$RF1_PAGE_DRIVER` (or `--driver <module>`), which must export `openPage() -> { marker, seek(t), still(t, file) }`, and refuses an un-re-pinned `PIN_AT_FREEZE…` value |
| A.1/A.2/A.4 page driver (`RF1_PAGE_DRIVER`) | [`page-driver.mjs`](page-driver.mjs) | the committed `openPage()` module the adapter imports: attaches over the browser's DevTools Protocol, `/json/list` only (never launches a page — the one-page rule), marker = the CDP target id (stable across calls without reading the editor DOM), seek from `$RF1_SEEK_JS`, still from `Page.captureScreenshot`. `--selftest` (19 assertions) proves it against the `--stub-server` CDP endpoint offline; `preflight.sh` then runs the committed adapter through it. `env.sh` defaults `RF1_PAGE_DRIVER` to it; real mode refuses an un-re-pinned `$RF1_CDP_URL`/`$RF1_SEEK_JS` |
| A.1/A.2/A.5 the editor chat drive (`RF1_CHAT_CMD`) | [`chat-driver.mjs`](chat-driver.mjs) | the committed runner `RF1_CHAT_CMD` names: attaches over CDP (through [`page-driver.mjs`](page-driver.mjs)'s client) to the already-open editor page, types the prompt into the composer (React-safe native setter + `input`), presses the app's own Send anchor and polls until the agent settles **and** the transcript or tool-call count grew. `--selftest` (20 assertions, offline, run by `preflight.sh`) runs it as a child process against its own `--stub-server` endpoint and covers the refusals: un-re-pinned pins, no/ambiguous composer, read-only or disabled Save, an agent that never settles, and a chat that stops without a new turn. `--print-pins` prints the resolved pins. **Committed defaults:** the composer and Send selectors are the app's committed editor-tour anchors (`data-editor-tour="chat-composer"` / `"chat-send"`, astrid-app `src/tools/video-editor/tour/anchors.ts` at `release/19/main`); the freeze day supplies reach (`RF1_CDP_URL`, `RF1_EDITOR_URL`) and re-pins the selectors only if the tuple moves them. It sends and waits — it does not read the receipt, the history row or the stills |
| A.1/A.2/A.3 chat + SDK acceptance | [`acceptance-route.sh`](acceptance-route.sh) | runnable runner: `<moderate\|heavy> [--chat\|--sdk]` prints the exact JSON plan (fixture, mode, drive, prompt + `sha256`, tuple, project, steps, the reads, receipt observables) and then runs it; `--print-plan` stops after the plan; `--selftest` (27 assertions, bash + python3, offline) is run by `preflight.sh`. It refuses exit 2 naming the pin while any value the route needs is a `PIN_AT_FREEZE…` placeholder, so a half-re-pinned host fails loudly. **The route runs run-sheet step 5, then gates itself:** between the drive and the gate it runs [`read-run.sh`](read-run.sh) `--apply` to write this run's own three reads at the gate's inputs, and a read that is not one run's own stops the route with `read-run.sh`'s exit code and no gate document. The gate recomputes the 14 A.1/A.3 booleans with [`outcome-checks.py`](outcome-checks.py) over **this run's own** three reads (`RF1_RECEIPT`/`RF1_HISTORY`/`RF1_REFS`, defaulted into `$RF1_RUN` under the accepted run's names — the run's own outputs, never `PIN AT FREEZE` values), writes the document to `RF1_OUTCOME_OUT` and returns its code: 0 only when all 14 are true, 3 when any is false, 2 when this run wrote no read (naming the file — the committed accepted vector is never read in its place). Its `--selftest` drives that gate offline over the committed accepted reads and over a false one, a missing one and a failing drive. **`PIN AT FREEZE`:** the drive itself — `RF1_CHAT_CMD`, `RF1_CHAT_COMPOSER_SELECTOR` (chat) and `RF1_SDK_CMD` (SDK/CLI) — plus the tuple and page-capture pins. No committed source drives `AgentChatComposer`, so none is invented here; the chat path stays the acceptance route and is never substituted with the SDK run |
| A.2/A.3 pack-host pause | [`window.sh`](window.sh) | the runnable wrapper `<window-id> <command…>` of [report-small.md §"Pause windows"](../live-proof-final/report-small.md), with its three freeze-day hazards removed: the pack host is identified as **(pid, start time)** (`/proc/<pid>/stat` field 22, the same record [`pack-add.sh`](pack-add.sh) uses) and a pid whose identity does not match the pin is refused before any signal, so a stale or recycled pid cannot be stopped; CONT runs on every path (command failure, `timeout` cap, signal, wrapper exit) and the wrapper then asserts the host is **not** in state `T`, failing non-zero under `resumed_after_window` if it is; the watchdog is killed and joined as soon as the window closes, so a short command costs no dead time. `--selftest` (34 assertions, offline, run by `preflight.sh`) drives its real STOP/CONT path on a scratch `sleep` child of its own — stopped inside the window, running after it — and covers the refusals (an un-re-pinned or dead pin, a recycled pid), a command that overruns the cap, a command that fails, a target that does not come back, and the log's window id/pre-state/post-state. **`PIN AT FREEZE`:** the pack host's identity — `RF1_PACK_PID` (recorded as `554`; or `RF1_PACK_PID_FILE`) and `RF1_PACK_PID_START` — plus the owner/Lead permission rule for SIGSTOP of the pack host (report-small.md §"Open items" item 1) |
| A.1 prompt | [`prompt/le4-prompt.txt`](prompt/le4-prompt.txt) | verbatim |
| A.2 four LE-4 negatives | [`negatives-run.sh`](negatives-run.sh) | the committed runner behind run-sheet A.2: it issues each negative through its own pinned `RF1_NEG_<NAME>_CMD`, captures that run's own refusal document at `$RF1_RUN/negative-<name>.json`, and checks the row's own observable — the refusal names the failing step, the run's own pre-negative head read (`RF1_READ_CMD`) is still the head afterwards with every one of its history rows still present (the run's own row set, never a hard-coded six), and the failed commit names a recoverable pending record that is there. It prints the four results as JSON with the read each came from and the failing step/head/row count, and exits 0 only when every requested negative passes · 3 when any fails · 1 when the reach failed · 2 on an un-re-pinned value, so the witness gates on `rc`; `--print-plan` prints the exact commands and runs nothing; `--selftest` (23 assertions, offline, run by `preflight.sh`) stubs the reads and the four commands and proves EVERY check able to fail. **`PIN AT FREEZE`:** one invocation per negative (`RF1_NEG_STALE_HEAD_CMD`, `RF1_NEG_UNADMITTED_REVISION_CMD`, `RF1_NEG_FAILED_COMPILE_CMD`, `RF1_NEG_FAILED_COMMIT_CMD`), each of which must exit non-zero and print one JSON object naming the failing step, the failed-commit one also naming its pending record |
| A.1 step 5 (the reads the gate consumes) | [`read-run.sh`](read-run.sh) + the adapter's `reads` verb | the committed command behind the run-sheet's step 5: `bash read-run.sh --apply` runs `RF1_READ_CMD` (default: the committed page adapter's `reads`, i.e. `page-adapter.mjs reads` → [`page-driver.mjs`](page-driver.mjs)'s `reads()` over CDP, pinned by `RF1_READS_JS`), requires one JSON object `{receipt,history,refs}`, proves it is **this run's own, mutually consistent** set (the shape `outcome-checks.py` consumes; the last history row must be the accepted publication *and* the accepted revision), and only then writes `RF1_RECEIPT`/`RF1_HISTORY`/`RF1_REFS`. Exit 0 ok · 1 the reach failed · 2 un-re-pinned reach or unset output path · 3 refused reads, **nothing written**. `--selftest` (19 assertions, offline) runs the committed accepted reads as the reach, proves each of the six checks fails on its own mutation, feeds the written reads to `outcome-checks.py`, and runs the committed default reach to show it refuses rather than inventing reads; `preflight.sh` runs it. **`PIN AT FREEZE`:** `RF1_READS_JS` (the page expression), the same class of pin as `RF1_SEEK_JS` |
| A.1/A.3 14 outcome checks | [`outcome-checks.py`](outcome-checks.py) | runnable recomputation of the run-sheet's 14 booleans from a run's **own** reads (`--receipt`, `--history`, `--refs`) — the committed [`outcome-small1.json`](../live-proof-final/outcome-small1.json) is the *accepted run's* output, and reading its `checks` object as a freeze run's result is a wrong pass. Prints the recomputed document (the 14 checks, the reads each came from, the history rows/head, the motion clips, the control clip and the added title) and exits 0 only when all 14 are true, 3 when any is false, so a witness gates on `rc`; `--expect <vector>` additionally fails loudly naming every check whose recomputed value differs (exit 4). `--selftest` (27 assertions, offline, run by `preflight.sh`) recomputes the committed accepted vector, requires the document to equal `outcome-small1.json` on every key that file carries, and then mutates one of the three reads per check (20 mutations) so no check here is one that cannot fail. **`PIN AT FREEZE`:** nothing — the three reads are the run's own, taken from the row's own commit response, its post-commit history read and its admitted-refs read |
| A.1/A.3 fixtures | [`fixture-specs/`](fixture-specs/README.md) + [`generate-fixtures.py`](fixture-specs/generate-fixtures.py) | runnable generator (`--plan` offline spec check; `--apply` on the tuple) for the 4-clip seed, 40-clip moderate and 136-clip heavy specs. `--selftest` (18 assertions, offline, run by `preflight.sh`) drives every finding in its `check()` with a mutant plan and the CLI with a mutant spec, so a check that cannot fire — or one that raised instead of reporting: the empty-plan finding was unreachable behind an `IndexError`, and a spec naming zero clips or shots died in `build_plan` before any finding — fails the self-test. It also requires each of the three fixtures to carry its **own** commit idempotency key: `Timeline.commit` replays an acknowledged keyed commit without re-evaluating its function, so a key the fixtures shared would land the first fixture and silently skip the others, and run-sheet A.3 orders exactly that sequence (heavy first, moderate after) on one stack |

Verified `$0` CPU on this host, 2 Jan 2027: `preflight.sh` → `preflight: OK`, all 38 checks green
(10 `bash -n`, four `node --check`, `capture-controller --selftest` (6 assertions),
`page-adapter --selftest` (14 assertions), `page-driver --selftest` (19 assertions),
`chat-driver --selftest` (20 assertions, `RF1_CHAT_CMD`), `acceptance-route --selftest` (32 assertions,
incl. the A.4 before/after stills steps and the A.1/A.3 gate over this run's own reads),
`capture-run --selftest` (22 assertions, A.4's stills — its own five perturbations are its
reachability proof: a dropped 11.0 s sample, a 0-byte PNG, a stale/foreign still, a second page, a
port the controller cannot serve, and an unset/un-re-pinned value), `read-run --selftest` (19 assertions, A.1 step 5's
reads — six checks each proved able to fail by its own mutation, the written reads fed to
`outcome-checks.py`, and the committed default reach shown to refuse rather than invent reads),
`pack-add --selftest` (8 assertions, the A.0b checks), `window.sh --selftest` (34 assertions, the
A.2/A.3 pause window), `install.sh --selftest` (47 assertions, the A.0a install checks),
`run-sheet --selftest` (33 assertions, the ordered entry point — its own six mutants are its
reachability proof: `STEPS` with heavy and moderate swapped, the step-failure test inverted, the
pre-flight disabled, the out-of-scope rows emptied, the failing step's exit code swallowed, and an
out-of-scope row put in the order, which the pre-flight refuses rather than runs), the
`capture-controller ↔ page-adapter` contract (10 assertions), the `page-adapter ↔ page-driver`
contract (stable marker and a written still, plus `reads` → the three reads as one JSON object,
`RF1_READ_CMD`'s default reach), `generate-fixtures --selftest` (18 assertions, the A.1/A.3 spec checks and the three
per-fixture commit keys), `outcome-checks --selftest` (27 assertions, the A.1/A.3 outcome checks —
its own 20 read mutations are its reachability proof, so no `/tmp` mutant was needed for it), three
`spec check: OK`, prompt non-empty, `install.sh --dry-run`,
`pack-add.sh --dry-run` planning the committed `packs add` argv, and the assertion that `pack-add.sh`'s
digest seam is the tuple's own `pack_digest`).

**A.0 cannot hang.** Six end-to-end runs on `main@fc1a4f36` (two of them with `stdout` a pipe, the
rest a file) all returned `preflight: OK`. The `rc=124` at 200–260 s reported from this host earlier
on 2 Jan — the run stopping after 19 checks, inside `capture-run --selftest`, and never returning —
did **not** reproduce on the identical tree, so nothing here claims the cause; what changed is that
A.0 no longer depends on it. Every self-test below runs under `bounded`
(`RF1_SELFTEST_TIMEOUT_S`, default 300 s), so a runner that never returns is named as its own red
check instead of stalling A.0 and the freeze-day sequence behind it. Proved by mutation: with a
`capture-run.sh` that sleeps forever and the cap at 15 s, `preflight.sh` reports `FAIL capture-run
--selftest` and exits 1 in ~54 s, where the un-bounded copy hung (`rc=124`, killed at 60 s) with its
output stopped after the same 19 checks. `capture-run.sh`'s own self-test additionally reaps its
case-16 port holder from a trap on every exit path, bounds the stub capture request
(`RF1_CAPTURE_REQUEST_TIMEOUT_S`, 60 s there rather than the runner's 600 s default), and gives that
holder no inherited `stdout`/`stderr`, so a self-test killed mid-run can neither hold a caller's pipe
open nor leave a listener behind.
`acceptance-route.sh --selftest` was then shown to fail (exit 1, naming the assertion) on a
`/tmp` copy mutated three ways — placeholder detection disabled, real mode returning before the
drive, and the prompt pointed at another file — so it is a self-test that can fail. Two more `/tmp`
copies mutate the post-run gate it now runs: with the gate removed from real mode (the drive still
runs, five assertions name the missing gate) and with a missing read silently falling back to the
accepted run's committed vector (`1 of 27 assertions failed`, naming the refusal), while the
unmutated copy stays green. `chat-driver.mjs
--selftest` was shown to fail the same way on three `/tmp` copies — the ambiguity refusal disabled
(runs against two composers), the un-re-pinned-reach refusal disabled, and the "the agent settled"
completion check kept but the growth check dropped. `pack-add.sh --selftest` was shown to fail the
same way on three `/tmp` copies — the no-restart identity comparison disabled, `refresh_consumed`
forced green, and the placeholder refusal disabled — each naming its scenario, while the unmutated
copy stays green. `window.sh --selftest` was shown to fail the same way on three `/tmp` copies —
the (pid, start time) identity comparison disabled (`identity-mismatch`), the resumption assertion
forced green (`target-gone`), and the placeholder refusal disabled (`placeholder-refusal`) — each
naming its scenario, while the unmutated copy stays green. `install.sh --selftest` was shown to fail
the same way on three `/tmp` copies — the manifest-vs-tuple comparison deleted (`manifest-agent`,
`manifest-runtime`), the launcher-executable assertion forced green (`launcher-missing`,
`launcher-noexec`), and the 40-hex SHA loop deleted (`placeholder`, `short-sha`) — each naming its
scenario, while the unmutated copy stays green. `generate-fixtures.py --selftest` was shown to fail
the same way on three `/tmp` copies — `check()` returning no findings (`clips-spec-says`,
`produced-no-clips`), the empty-plan guard removed so the check raises `IndexError`
(`produced-no-clips`), and the CLI returning 0 after printing its `FAIL:` lines
(`cli-self-disagreeing-spec`, `cli-clips-zero`) — each naming its scenario, while the unmutated copy
stays green. `capture-controller.mjs --selftest`, `page-adapter.mjs --selftest` and
`page-driver.mjs --selftest` were shown to fail the same way on nine `/tmp` copies — three each —
and `preflight.sh` itself was shown to fail (exit 1, naming the check that caught it) on three
mutated copies of this directory, so the runner is not a check that cannot fail either.
`capture-run.sh --selftest` was shown to fail the same way on five mutated copies of this
directory — a bare `/tmp` copy is caught first by its own byte-identity guard, so the mutation
goes into a copy of the directory — `still_11_0_present` forced green (`2 bad`), forcing green the
two checks the dropped-sample scenario owns, `stills_non_empty_png` forced green (`2 bad`),
`this_run_own` forced green (`1 bad`, the stale still), `one_page` forced green (`1 bad`, the
second page), and the un-re-pinned-value refusal disabled (`1 bad`, `exit 2 naming the pin`) —
each naming its scenario, while the unmutated copy stays green. `capture-run.sh --selftest`
also carries its own proof that its checks can fail: five perturbations — a dropped 11.0 s
sample, a 0-byte still, a stale/foreign still, a second page, and a port the controller cannot
serve — each require the named check to come back red **while the checks the perturbation does
not touch stay green**, so a run that stopped early (and so never ran the rest) fails the
self-test instead of passing it. A mutated copy of this directory (`this_run_own` forced green)
sends `preflight.sh` red as well — exit 1, `FAIL capture-run --selftest`.
`outcome-checks.py --selftest` carries its own proof that it can fail: it recomputes the accepted
vector, then mutates one of the three reads per check — 20 mutations, each named with the read it
perturbs — and requires the named check to come back false while the recomputation still runs, so a
check that could not fail, or one that raised instead of reporting, ends the self-test on `bad`.

Three of those mutants found a check that could not fire, or could not pass on a valid host, and
all three were repaired at source and re-audited (1 Jan 2027):

- **A.4's sample list was checked against itself.** `after writes … incl. after-11.0.png` built its
  expectation from `AFTER_SAMPLES_RF1`, the same constant the `/capture` route writes from, so
  removing A.4's 11.0 s still left the self-test green (`after writes 7 PNGs …` — the row's whole
  observable). The assertion now compares the written files with the recorded run9 lists re-stated
  as literals (`RECORDED_BEFORE_SAMPLES`, `RECORDED_AFTER_SAMPLES_RF1`); the mutant now fails
  `capture-controller --selftest` and the two `RF1_PAGE_CMD` checks.
- **`still()` never proved it sought before it captured.** `still() seeks before it captures and
  captures once` read `state.seeks.at(-1) === 11`, which the explicit `seek(11)` just above it
  already satisfied, so a `still()` that dropped its `Runtime.evaluate` and captured whatever frame
  was current stayed green — the A.1/A.4 still would not be the still it claims. The check now
  counts the seeks inside the `still()` call.
- **A.0a's absent-tool scenario could not pass under the system bash.** `run_apply` runs the
  subject with `PATH=$NOBIN`, which has no `bash` on it — that is how the scenario makes `node`
  absent — and bash before 5.3 resolves a bare command name through that new PATH, so the literal
  `PATH=$NOBIN bash install.sh --apply` died with 127 before the tool loop ran, so only the two
  `no-node` assertions failed (`install.sh selftest: 45 assertions, 2 bad`) — **only under
  `/usr/bin/bash` (5.2.21)**, the interpreter `#!/usr/bin/env bash` selects, i.e. exactly the
  `./rf1-harness/preflight.sh` invocation the run-sheet names; it passed under bash 5.3. The
  subject now always runs under the interpreter already running the self-test, by path (`$BASH`),
  so the scenario tests the tool loop and not the caller's PATH. Proved on both interpreters (`/usr/bin/bash` 5.2.21 and bash 5.3:
  `install.sh selftest: 47 assertions, 0 bad`, and `preflight.sh` → `preflight: OK — 28 checks
  green` under each), and by two `/tmp` mutants — the tool loop no longer requiring `node`, and the
  refusal disabled — each failing both `no-node` assertions by name on 5.2.21.

## Prior art to adapt at freeze

The `PIN AT FREEZE` steps are not without a repo-resident route. Plan 77's head-busy repro holds
two runnable pieces of the same shape, which the freeze-day commands adapt rather than re-derive:

- **A.0a's venue is committed, not machine-local.** [`install.sh`](install.sh) calls astrid-app's
  [`scripts/save-loop/start-isolated-linux.sh`](https://github.com/banodoco/astrid-app/blob/release/19/main/scripts/save-loop/start-isolated-linux.sh)
  (Linux-qualified foreground stack: owns `program/`, `data/`, HOME/XDG, logs and ports under `SL1_SCRATCH`,
  installs from the App checkout's own `public/install-manifest.json`, checked by `scripts/installer/pin.mjs --check`).
  macOS/APFS qualification stays with `astrid-app/scripts/astrid-release/astrid-release`; its README requires macOS.
- [`recipe/build-isolated-stack.sh`](../../../77-saving-holds-on-a-heavy-timeline/evidence/2026-11-23-head-busy/recipe/build-isolated-stack.sh)
  — clone the Agent head, App checkout, `pin.mjs` manifest, `install-bootstrap.sh --root … --data-root …`,
  then `astrid-runtime up --profile astrid --data-root … --json`. Kept as the historical shape of an isolated
  install (HOME/XDG isolation, `--root`/`--data-root`, Runtime `up`); A.0a no longer re-derives it by hand.

- [`generate.py`](../../../77-saving-holds-on-a-heavy-timeline/evidence/2026-11-23-head-busy/generate.py)
  — `Timeline.open(PROJECT, TIMELINE)` → `add_text(...)` on four title tracks → one `tl.commit`, driven by
  `LE4_PROJECT`/`LE4_TIMELINE`/`LE4_PANELS`. This is the source for A.3's fixture generator, now adapted in
  [`fixture-specs/generate-fixtures.py`](fixture-specs/generate-fixtures.py) and spec-checked offline (31 Dec 2026:
  seed 4 clips/1 shot/0.768 s, moderate 40/3/149.8 s, heavy 136/8/479.8 s, all `spec check: OK`).

Both were proven on the Plan 77 stack, **not** on the pinned R19 tuple: adapting them is prep, not proof. The
adapted fixture generator has run only its offline `--plan` check and its `--selftest` — which prove the spec,
the plan arithmetic and the counts, not that the fixture it builds matches the recorded run's per-clip geometry;
its `--apply` path and both prior-art scripts have not run on the pinned R19 tuple.

## Pins to set at freeze

- `RF1_APP`, `RF1_AGENT`, `RF1_RUNTIME` — the exact `release/19/main` heads
  ([run-sheet §"Pinned R19 tuple"](../../../../releases/19/evidence/molten-witness-run-sheet.md)).
- `RF1_PACK_PID` (or `RF1_PACK_PID_FILE`) **and `RF1_PACK_PID_START`** — the
  pause window's pack host as (pid, start time): the pid (report-small.md
  §"Files, PIDs, ports"; recorded as `554`) and its `/proc/<pid>/stat` field 22.
  `window.sh` refuses a placeholder or a mismatch with exit 2 naming the pin,
  and SIGSTOP of the pack host still needs the owner/Lead permission rule.
- `RF1_CDP_URL`, `RF1_EDITOR_URL`, `RF1_SEEK_JS` — the committed driver's reach
  into the open editor page: the CDP endpoint, the page URL, and the playhead
  expression containing the literal `__RF1_T__` (report-small.md §"Visual
  retakes"; the driver refuses a `PIN_AT_FREEZE…` value).
- `RF1_CHAT_CMD`, `RF1_CHAT_COMPOSER_SELECTOR`, `RF1_CHAT_SEND_SELECTOR`, `RF1_SDK_CMD` — the A.1/A.2/A.3/A.5
  drive itself, reconstructed from the machine-local run9 commands the run-sheet
  names (`w1-online.sh` for the chat route). `acceptance-route.sh` refuses a
  `PIN_AT_FREEZE…` value and names the pin, in both `--print-plan` and real mode.
  `env.sh` and `preflight.sh` both list them. The four A.2 negatives are no
  longer re-invented from that report either: their invocations are
  `RF1_NEG_STALE_HEAD_CMD`, `RF1_NEG_UNADMITTED_REVISION_CMD`,
  `RF1_NEG_FAILED_COMPILE_CMD` and `RF1_NEG_FAILED_COMMIT_CMD` (the same
  `PIN AT FREEZE` class), and [`negatives-run.sh`](negatives-run.sh) is the
  committed runner that issues them and checks the row's own observable.
 - **Not pins either — the A.4 stills runner.** `RF1_CAPTURE_CMD` (the row's own command,
  `capture-run.sh --phase after --apply`), `RF1_PAGE_CMD` (the committed page adapter the
  controller drives) and `RF1_CAPTURE_JSON` (the run document, default
  `$RF1_RUN/capture.json`) are committed defaults in `env.sh`, like `RF1_READ_CMD`; the two
  bounded waits (`RF1_CAPTURE_READY_TIMEOUT_S`, `RF1_CAPTURE_REQUEST_TIMEOUT_S`) are
  committed too. The only thing A.4 still needs from the freeze day is that adapter's
  reach — `RF1_CDP_URL`, `RF1_EDITOR_URL` and `RF1_SEEK_JS` — the same class of pin as
  A.1 step 5's `RF1_READS_JS`. `capture-run.sh` refuses an un-re-pinned `RF1_PAGE_CMD` with
  exit 2 naming it rather than guessing.
 - **Not pins — the run's own three reads.** `RF1_RECEIPT`, `RF1_HISTORY` and
  `RF1_REFS` are this run's own outputs (the accepted response, the post-commit
  history read and the admitted-live-refs read), so `env.sh` defaults them into
  `$RF1_RUN` under the accepted run's names rather than to a placeholder, and
  `RF1_OUTCOME_OUT` names the gate's document. Override them if the freeze-day
  reads land elsewhere; a read the run did not write is refused with exit 2
  naming the file, and the committed accepted vector is never read in its place.
  [`read-run.sh`](read-run.sh) is the committed command that writes them
  (step 5) and refuses a set that is not one run's own, so the gate's inputs are
  checked before the gate runs. Its reach `RF1_READ_CMD` **is** a pin, and
  `env.sh` defaults it to committed code — the page adapter's `reads` verb.

## Decisions outstanding (owner / Lead)

1. **Pack-host pause window — committed and offline self-tested; superseded on the
   pinned tuple.** The run9 wrapper was denied by the permission system before any
   window ran (report-small.md, §"Open items" item 1). On the pinned R19 tuple the
   Runtime `fb305cc0` carries the Plan 77 SV-2 `head_busy` fence, so a long read
   no longer needs a pack-host pause: run-sheet A.2 runs the negatives **on the
   fixed Runtime**, not inside a window. If a freeze-day step still wants a window
   the fixed Runtime does not cover, [`window.sh`](window.sh) is the committed
   runner — not the machine-local script — and the only thing it still needs is
   the pack host's (pid, start time) and the owner/Lead permission rule for its
   SIGSTOP. Its three run9 hazards (a stale/recycled pid stopped, no assertion
   that the host came back, the full watchdog delay paid on every window) are
   removed and proved able to fail by its `--selftest`.
2. **11.0 s capture route — runnable, offline self-tested, adapter committed.** `capture-controller.mjs`
   is a runnable zero-dependency module: `--selftest` starts it on an ephemeral
   `127.0.0.1` port with a stub page (no browser, no capture, one page) and
   `preflight.sh` runs that self-test; `--serve --port <p> --root <dir>` is the real
   route (A.1/A.2/A.4), and `AFTER_SAMPLES_RF1` adds the 11.0 s sample on the same
   page. The command that drives the real editor page is now committed too:
   [`page-adapter.mjs`](page-adapter.mjs) implements the controller's declared
   `<cmd> marker | seek <seconds> | still <seconds> <file>` interface, its `--stub`
   runs offline, and `preflight.sh` drives the controller through it so the
   `RF1_PAGE_CMD` path is exercised before freeze day rather than first on it. What
   stays **`PIN AT FREEZE`** is the driver's *reach* — `$RF1_CDP_URL`,
   `$RF1_EDITOR_URL` and `$RF1_SEEK_JS` (see item 4 below), which fix the page
   URL, the CDP port and the playhead expression — because the run9
   controller is machine-local and no committed source fixes those
   ([report-small.md §"Visual retakes"](../live-proof-final/report-small.md)).
   `--serve` exits 2 naming the pin rather than guessing, and the adapter refuses an
   un-re-pinned `PIN_AT_FREEZE…` value so a half-re-pinned host fails loudly.
   Run-sheet A.4 reconciles the driver's reach with the run9 controller at freeze.
   A.4's own command is committed too: [`capture-run.sh`](capture-run.sh) starts that
   controller, waits for it to serve, issues the phase's capture request itself, stops it and
   checks this run's own stills (the phase's recorded sample list — incl. the 11.0 s still —
   non-empty PNGs, one page, this run's own stills) before writing `$RF1_RUN/capture.json`,
   and [`acceptance-route.sh`](acceptance-route.sh) runs it for the **before** phase
   immediately before the drive and for the **after** phase after the gate, propagating its
   exit code — so step 7 is a runnable step now, not a command that blocks or a line that
   prints and never runs. Self-testing
   the routes here is prep, not proof: nothing in this directory has run on the
   pinned R19 tuple, and no still it writes is a tuple result.
3. **Chat-agent run — runner and drive committed.** [`acceptance-route.sh`](acceptance-route.sh)
   is the runnable A.1/A.2/A.3 runner: it builds and prints the exact plan as JSON
   (fixture, mode, drive, prompt bytes + `sha256`, tuple, project, steps, receipt
   observables), refuses exit 2 naming the pin while any value it needs is a
   `PIN_AT_FREEZE…` placeholder, and `--selftest` (27 assertions) proves the argv
   surface, the exit codes, the JSON plan, the prompt file it sends, that
   refusal and the post-run gate — offline, bash + python3, run by `preflight.sh`.
   After the drive a real run no longer prints a "check the observables" line: it runs
   [`outcome-checks.py`](outcome-checks.py) over **this run's own** three reads
   (`RF1_RECEIPT`/`RF1_HISTORY`/`RF1_REFS`) and exits with that result — 0 only when all
   14 booleans are true, 2 when the run wrote no read (naming the file), never falling
   back to the accepted run's committed vector. [`chat-driver.mjs`](chat-driver.mjs)
   is the committed runner `RF1_CHAT_CMD` names: it attaches over CDP to the
   already-open editor page, types the prompt into `AgentChatComposer` and presses
   the app's own Send anchor, refusing an un-re-pinned pin, no or two composers, a
   not-writable composer and a Send control that is disabled before the prompt is
   typed. Its two selectors default to the app's committed editor-tour anchors, so
   the chat route is turnkey once the page-capture reach is pinned. The chat step
   stays recorded `re-run when Codex returns` and is never substituted with an
   SDK/CLI run (run-sheet A.5); `RF1_SDK_CMD` stays `PIN AT FREEZE`.
4. **Page driver — committed.** [`page-driver.mjs`](page-driver.mjs) implements the
   `openPage() -> { marker, seek(t), still(t, file) }` interface `page-adapter.mjs`
   declares, over the browser's DevTools Protocol, and `env.sh` now defaults
   `RF1_PAGE_DRIVER` to it. It attaches to the page already open (`/json/list`
   only) and never launches one; the marker is the CDP target id, so it is stable
   across calls without reading the editor DOM. `--selftest` (19 assertions)
   proves it against the offline `--stub-server` endpoint, and `preflight.sh`
   runs the committed adapter *through* it. What stays `PIN AT FREEZE` is the
   driver's reach — `$RF1_CDP_URL`, `$RF1_EDITOR_URL` and the playhead
   expression `$RF1_SEEK_JS`. The client needs a global `WebSocket`
   (Node >= 20.10) and the driver refuses loudly without one.
5. **A.0a install — committed runner; the manifest-vs-tuple check is new.** [`install.sh`](install.sh)
   is the runnable A.0a runner. Its `--apply` checked only that the checkout was at `RF1_APP`
   (`rev-parse HEAD`) and then ran the App's `pin.mjs --check`, which prints the manifest's own
   Agent, Runtime and schema-digest pins and compares them to nothing — so the row's observable,
   "three commits match the tuple and the process stays up", was unprovable: a host pinned to agent
   X/runtime Y with a checkout whose manifest names other commits proceeded and reported success.
   `--apply` now reads the checkout's committed `public/install-manifest.json` with the `python3` it
   already requires and refuses (exit 1, naming the manifest value and the pin) unless `.agent.sha`
   and `.runtime.sha` equal `RF1_AGENT` and `RF1_RUNTIME`; a directory that exists but is not a git
   checkout is refused by name instead of by git's own text. That checks that the checkout names the
   pinned Agent and Runtime — it is not a coherence proof of the release. `--selftest` (47
   assertions, offline, run by `preflight.sh`) drives the real `--apply` path with `git` and `node`
   stubbed on a prepended PATH and proves each check able to fail: a placeholder pin, a short SHA, a
   manifest naming another commit, a checkout at another commit, a failing pin check, a missing or
   non-executable launcher, an absent tool, a directory that is not a checkout — plus that
   `--dry-run` invokes nothing. **`PIN AT FREEZE`:** the tuple's three heads (`RF1_APP`,
   `RF1_AGENT`, `RF1_RUNTIME`), the stack path `RF1_STACK`, and the A.0b pack-add argv (`--apply`
   prints its command environment rather than guessing arguments). Nothing here has run on the
   pinned R19 tuple: this is prep, not proof.

## What this does not do

`preflight.sh` is the same: it validates artifacts and prints pins, and no artifact here has run
on the pinned R19 tuple.

It does not execute the proof, does not mutate `release/19/main`, does not
touch `plans/24-liquid-workspace` or the Runtime, and spends nothing. It is
`$0` CPU-only prep under the lane's `R19-MW-COMPLETE-PENDING-FREEZE` standing
ruling.

Signed: molten-workspace-orchestrator
