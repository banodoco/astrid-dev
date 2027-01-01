# Release 19 app pin state and re-pin order · 1 Jan 2027

**Read-only measurement.** Taken `2027-01-01T23:30Z` by a bounded read-only sub-agent of the `timeline-integration` lane session, against `banodoco/{astrid-runtime,astrid-agent,astrid-app}` `release/19/main`. No product write, no branch, no merge, no spend follows from this record. It exists because loop `r19-runtime-app-pin-and-r112` on [#4076](https://github.com/banodoco/astrid-dev/issues/4076) was re-derived from scratch twice, and because the trio values recorded in ruling `R19-TI-1142-BEFORE-1066` are **historical landing markers, not live pin values**.

## Current `release/19/main` heads

| Repository | Head | Committed |
| --- | --- | --- |
| `banodoco/astrid-runtime` | `5b6dbea4bcf18cd07d29d19625676019fb46e385` | `2026-12-30T18:31:34Z` (PR #222, plan-80) |
| `banodoco/astrid-agent` | `ffe5dcab4058388848b3b6169434a2758b4d0d2c` | `2026-12-30T18:32:01Z` (PR #1152, plan-125) |
| `banodoco/astrid-app` | `8bcbb517ddc3092100bc94669a348291ddb83e41` | `2026-12-30T22:23:42Z` (PR #601, `stepb-app-pin`) |

## There is no `*.pin` file

Verified against the recursive tree listings of both `astrid-agent` and `astrid-app` on `release/19/main`: **no `*.pin` file exists in either repository.** A search for a pin by filename finds nothing, which is why a reader who greps for one concludes the pins are missing. The pins are committed under ordinary filenames:

| File | Pins | Value |
| --- | --- | --- |
| `astrid-agent/runtime.lock.json` | `astrid-runtime` | `source_commit 63bd750a4c9dd7624aef9f5b986366f552131c59`, `producer_version sha256:184974d9…` |
| `astrid-app/runtime.lock.json` | `astrid-runtime` | the same `63bd750a4c9d…` and `producer_version` |
| `astrid-app/config/astrid-cli-surface/vendor.lock.json` | `astrid-agent` | `ffe5dcab4058388848b3b6169434a2758b4d0d2c` — equals the agent head |
| `astrid-app/public/install-manifest.json` | app / agent / runtime | `app.sha b46360c7332311cb0f8b8690f78ba9b9e435147b` (a `2026-12-16` commit, not the app head); `agent.sha ffe5dcab40…`; `runtime.sha 63bd750a4c…` with `runtime.schema_digest sha256:3b296494…`; `source.sha fa973e20…` |

## The recorded trio is not the live pin set

Ruling `R19-TI-1142-BEFORE-1066` states the landed trio as `Runtime 7bc42ec217` (`SCHEMA_DIGEST sha256:3b296494`) / `Agent 4688eb0999` / `App c703586943`. Those three are the **landing markers** of `banodoco/astrid-agent#1142` and `banodoco/astrid-app#589` on the day they merged. **No pin file names any of the three**, and reading them as the live pin set is what made this loop look unresolvable. The committed set is `Runtime 63bd750a4c` / `Agent ffe5dcab40` / with the app's own `app.sha b46360c73323`.

**One live observation, recorded and not treated as a fault:** the runtime pin (`63bd750a4c`) sits **one merge behind** runtime head (`5b6dbea4`). That is a pin-trails-upstream fact for qualification to weigh, not a lane defect.

## `142/R1.5b` has landed

`banodoco/astrid-runtime#219` merged `2026-12-28T19:54:59Z` (merge commit `0ba56ac9`, base `7bc42ec217`); `3159d4317f` is an ancestor of `release/19/main`. The row `plans/142-pack-relationships/tasks.md:39` reads `[x] merged 3159d4317f41e6cea9ddcdb811e81fd2e54ec07d`.

So the condition the ruling attached to regenerating the trio — "after `142/R1.5b` lands" — **has been satisfied since `2026-12-28`**, and `R1.5b` is not what holds the re-pin.

## What actually holds the batched re-pin

The batched App re-pin trails the **certified product wave** (`banodoco/astrid-runtime#230`, `banodoco/astrid-agent#1165`, `banodoco/astrid-app#606`), which is still draining; re-pinning before it lands would immediately go stale. `astrid-app#606` is owner-gated on the pre-deploy `github-lead-broker` Lambda (funnel `otto-hub#1/8291704216`), and the unchanged rule still binds: an App release pin names only a **landed** `astrid-agent:release/19/main` commit, never a plan or proof branch head. No pin action is available to the lane until that wave lands; release pins remain the Lead's.
