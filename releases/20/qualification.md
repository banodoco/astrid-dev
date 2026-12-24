# Release 20 qualification

Release 20 qualification is owned by `release-20-lead` ([#5819](https://github.com/banodoco/astrid-dev/issues/5819)). Its release-specific claims and cut line live in [releases/20.md#qualification](../20.md#qualification).

## Governing briefs (linked, not restated)

- **Workspace qualification bar, coverage map, phases and install/update harness:** [Release qualification](../../agent/shared/workstreams/release-qualification.md).
- **Qualifier session brief (parallel `N`-worker batch per wake, observed model provenance, exact-SHA deltas):** [Qualification session brief](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/release-lane-delivery.md#qualification-session-brief) (`banodoco/otto#855`).
- **Detached proof jobs (start receipt read back within 10 minutes before `running`):** [Detached proof jobs: running means observed](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/release-lane-delivery.md#detached-proof-jobs-running-means-observed) (`banodoco/otto#872`).
- **Launch preflight and detached-work verification:** [Launch preflight assertions](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/start-session.md#launch-preflight-assertions-fail-loudly-never-degrade-silently) and [Detached work is running only once its receipt is read](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/start-session.md#detached-work-is-running-only-once-its-receipt-is-read).
- **Own-host `gh` read+post & event-wake launch preflight ([`banodoco/otto#915`](https://github.com/banodoco/otto/pull/915), Chairman [#5476#issuecomment-8016935644](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8016935644)):** Extends Start a session assertion 2 (`gh` broker read+post proved on the role's own host via Step 0, and re-run on host move), adds assertion 7 (event wake dry-run with eight waiting asks + onboarding REQUEST matched to a host job id within 10 minutes; neither wake proof stands in for the other), and adds deadline-bearing Lead ruling tracking and direct-relaunch escalation to the qualification session brief.

## Release 20 launch preflight gates (Chairman, [#5476#issuecomment-8016935644](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8016935644))

### Release 20 Lead (`#5819`, host `i-018c5d1b1bf64e3c0`) — due 2026-12-24T12:00Z

1. **Both wake proofs recorded by job id on `i-018c5d1b1bf64e3c0`:** Record both a **scheduled wake** job id and a **board-request (event) wake** job id from `i-018c5d1b1bf64e3c0` ([`banodoco/otto#915`](https://github.com/banodoco/otto/pull/915), Start a session assertions 6 and 7).
2. **Own-host `gh` read+post verified on `#5819`:** Prove `i-018c5d1b1bf64e3c0` has read and posted on `#5819` through Step 0 (and re-run on any host move; [`banodoco/otto#915`](https://github.com/banodoco/otto/pull/915), assertion 2).

### Release 20 Qualifier — before its first wake

1. **Named proof hosts and submitter authority:** The Release 20 qualifier launch request explicitly names its proof hosts and which actor(s) are authorized to submit jobs to them.
2. **One-shard end-to-end canary before fan-out:** The launch proves one shard end to end — including reading its durable start receipt back within 10 minutes — before fanning out the remaining shards.
3. **Both wake proofs recorded by job id on the qualifier's own host (before first wake):** Record both a **scheduled wake** job id and a **board-request (event) wake** job id from the qualifier's own host (event wake dry-run with eight waiting asks per [`banodoco/otto#915`](https://github.com/banodoco/otto/pull/915); neither proof stands in for the other).
4. **Own-host `gh` read+post verified on the qualifier's own board (before first wake):** Run through Step 0 on the exact host that runs the qualifier (and again after any host move), proving that host has both read and posted on the qualifier's own board ([`banodoco/otto#915`](https://github.com/banodoco/otto/pull/915)).
