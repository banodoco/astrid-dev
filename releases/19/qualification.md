# Release 19 qualification

Release 19 qualification is owned by `release-19-lead` ([#5140](https://github.com/banodoco/astrid-dev/issues/5140)). Its release-specific claims and cut line live in [releases/19.md#qualification](../19.md#qualification).

## Governing briefs (linked, not restated)

- **Workspace qualification bar, coverage map, phases and install/update harness:** [Release qualification](../../agent/shared/workstreams/release-qualification.md).
- **Qualifier session brief (parallel `N`-worker batch per wake, observed model provenance, exact-SHA deltas):** [Qualification session brief](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/release-lane-delivery.md#qualification-session-brief) (`banodoco/otto#855`).
- **Detached proof jobs (start receipt read back within 10 minutes before `running`):** [Detached proof jobs: running means observed](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/release-lane-delivery.md#detached-proof-jobs-running-means-observed) (`banodoco/otto#872`).
- **Launch preflight and detached-work verification (fail loudly on wrong model, missing `gh`, or unreachable proof hosts):** [Launch preflight assertions](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/start-session.md#launch-preflight-assertions-fail-loudly-never-degrade-silently) and [Detached work is running only once its receipt is read](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/start-session.md#detached-work-is-running-only-once-its-receipt-is-read).

## Release 19 qualifier launch gates

Before `release-19-lead` activates the Release 19 Qualifier (per [#5476#issuecomment-8000127555](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8000127555)):

1. **Named proof hosts and submitter authority:** The Release 19 qualifier launch request explicitly names its proof hosts and which actor(s) are authorized to submit jobs to them.
2. **One-shard end-to-end canary before fan-out:** The launch proves one shard end to end — including reading its durable start receipt back within 10 minutes — before fanning out the remaining shards.
