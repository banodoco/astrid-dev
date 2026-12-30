# Plan 80 `IP-6` — live proof on a real stack: macOS clone half (case 8) and case 7's Mac row

[Plan](../..) · [Tasks](../../tasks.md) · [Plan 80 completion cases](../../plan.md#completion)

**Date:** 30 Dec 2026 · **Host:** GitHub-hosted `macos-latest` runner — `macOS 26.7.3` (build `25G342`), Apple M1 (Virtual), **APFS**, `fclonefileat` present ·
**Lane:** Release 19 `generation-speed` · **Authority:** owner D5 GO (`$0` Mac + Linux ext4 CPU boxes; standing ruling "AWS fleet direct execution" permits a `$0` hosted run on an exact SHA / test-only proof workflow on a proof branch).
**Card:** `IP-6` — "Live proof on a real stack, on owner or orchestrator hardware: a Mac for the clone, and Linux ext4 for the fallback."

This is the **macOS clone half**. On APFS the Runtime's clone route really clones (`fclonefileat`) and the Agent
imports in place; the Linux ext4 fallback half is the [other run](../2026-12-29-ip6-linux-ext4/README.md).

## Venue (why this rides an existing CI job)

The host credential is a GitHub App installation **without the `workflows` permission**, so a push of a
`.github/workflows/*` proof file is refused. The proof therefore rides the **`astrid-runtime` repository's own
`ci.yml` `darwin-native` job**, reached by a push to the integration branch `int/ip6-macos-clone-proof`. The test is
**test-only and never merged**; the harness it drives lives on `astrid-dev`'s `proof/19-ip6-macos-clone` branch
(also never merged). `workflow/ip6-macos-clone-proof.yml` is the draft workflow this superseded.

## Run (exact)

| Field | Value |
| --- | --- |
| GitHub Actions run | [`banodoco/astrid-runtime` run 52668448308](https://github.com/banodoco/astrid-runtime/actions/runs/52668448308) (`int/ip6-macos-clone-proof`) |
| Job | `162993717572` (`darwin-native`, `macos-latest`) — **conclusion: success**, 03:08:36 → 03:12:35 UTC |
| Test | `tests/ip6_proof/test_ip6_macos_clone_proof.py::test_ip6_macos_clone_half` |
| Result | `63 passed, 11855 deselected, 1 warning in 163.96s` |

## Revisions used (exact)

| Repo | Ref | Commit | Content |
| --- | --- | --- | --- |
| `astrid-runtime` | `int/ip6-macos-clone-proof` (head) | `db2086f5f6073ac29cb3549ff33921e640b3db34` | checkout head; the **files under test** are pinned by content digest |
| `astrid-runtime` | `release/19/plan-80` (plan revision) | `cd577e90d7c0d0ae37469015839bcdb5fedd46b1` | IP-2 clone route + RS1.2–4 fixes |
| `astrid-agent` | `release/19/plan-80` | `9dccfcd5184a5608a4f02bc785c8b8cfb8e7f73b` | IP-3 "the Agent clones first" |
| `astrid-dev` | `proof/19-ip6-macos-clone` (harness) | `e32c53080b450bee9a0d013e3dd932979ea94ac1` | `run_mac_proof.py`, `stack_up.py`, probes |

`actions/checkout` is `depth: 1`, so the run proves the plan revision **by content, not history**:
`runtime_protocol/{fsclone,service,errors}.py` and `tests/test_fsclone.py` are hashed and asserted equal to the
pinned revision (`raw/99-run-revisions.txt` → `pinned_source_digests`). Contract digest under test:
`sha256:e8aa4991de8f2102f9e66dc64f23fa4a22ba8107122c6cb5b8849a1cda8dd42e` (matches `connection.json`).

## Stack

The Runtime runs **in-process on the runner's APFS scratch volume** (`stack_up.py`: fresh realm, trusted `astrid`
authoring profile, product credential, browser **door** on a second loopback listener) and the Agent CLI
(`astrid media import`, place, reopen) is driven against it with `RUNTIME_MAX_OBJECT_BYTES=200000`, so one fixture
can exceed the per-object limit. The runtime's own focused tests run in the same job:
`tests/test_fsclone.py -m darwin_native` and `tests/test_media_clone_import.py`.

## Completion cases

| Case | Result | Where |
| --- | --- | --- |
| 1 — one folder, one pass, every regular media file handled | **PASS (macOS)** | `raw/06-import-folder.json` |
| 2 — place in one commit; save, reopen; reimport adds no rows | **PASS** | `raw/13..23` |
| 3 — no second upload/copy; source digests + mtimes unchanged | **PASS** | `raw/03`, `raw/09`, `raw/16`, `raw/19`, `raw/29` |
| 7 — Mac Finder folder: `.DS_Store` + AppleDouble fork skipped | **PASS** | `raw/24..26` |
| 8 — the clone route really cloned; boundary refusals typed; door refuses the route | **PASS** | `raw/10`, `raw/27`, `raw/28` |
| 4, 5, 6 — chat-agent own-message rule, composer drop, `import_file` fields | not this half | covered by the Linux half and their own test files |
| Runtime focused tests | **PASS** | `raw/43`, `raw/44`, `raw/45`, `raw/31` |

### Case 8 — the clone route on APFS

`raw/10-clone-accepted.json`: `clone_route=accepted`, `transfer=cloned`, `identity_before == identity_after`,
`source_sha256_before == source_sha256_after`, `staging_before == staging_after == []`, and the store's allocated
size grew by `0 ≤ growth ≤ 2 × size` (a clone, not a copy).

`raw/27-boundary-refusals.json` — every refusal is typed and leaves nothing behind
(`refused=true`, `left_nothing_behind=true`, `staging_before == staging_after == []`):

| Case | Typed code |
| --- | --- |
| relative-path | `validation_error` |
| missing-file / directory / symlink / fifo / unreadable | `source-unreadable` |
| identity-mismatch | `source-changed` |
| too-large | `too-large` (`limit_bytes=200000`) |
| expected-digest | `conflict` |

### Case 8 door refusal and liveness

`raw/28-door-refusal.txt`: `POST …/media-imports/clones` through the browser door → **HTTP 404
`route_not_allowed`**, while the allow-listed `/realm` route → **HTTP 200** (`state: active`). The clone route is
deliberately off the door allowlist.

`raw/31-liveness.txt`: the door answered `alive (active)` at every phase boundary (7/7).

## Raw evidence

`raw/` holds the verbatim artifacts the run emitted (`99-run-mac-proof.stdout` is the full captured pass;
`99-stack.log` is the Runtime's log; `43`/`44`/`45` are the runtime's own focused tests). The same bytes are in the
run log named above.

## Reproduce

Push the harness to `astrid-dev`'s `proof/19-ip6-macos-clone`, then the proof test to `astrid-runtime`'s
`int/ip6-macos-clone-proof`; the repository's `darwin-native` CI job runs it on `macos-latest`:

```sh
# astrid-runtime, on int/ip6-macos-clone-proof:
python -m pytest -q -m darwin_native tests/ip6_proof/test_ip6_macos_clone_proof.py
```

The harness scripts are in [`scripts/`](scripts/) (verbatim copies of the proof branch).
