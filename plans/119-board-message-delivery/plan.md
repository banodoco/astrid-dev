# Board messages reach the right session

**Project:** Board messages reach the right session

**Goal:** A contributor can send an addressed GitHub board message and see it reach the intended agent session, with the same conversation continuing when the host can resume it.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 4–6 engineering days, plus review, release and host qualification.

**Waiting on:** Plan 117's submit and claim interfaces and a tagged Otto release carrying them for Astrid integration; Plan 114's workspace path changes before editing the same Astrid adapter and wrapper.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above define this project's [catalog](../../plans/index.md) row. Priority remains in [priority.md](../../plans/priority.md).

**Vision gaps:** [CA-005 — parallel contribution through one clear process](../../vision/gaps/CA-005-parallel-contribution.md) (primary).

## Outcome and scope

Follow [Plan 117](../117-workflow-cli/plan.md) and take up [issue #2511](https://github.com/banodoco/astrid-dev/issues/2511). Plan 117 files structured messages through `submit` and returns launch receipts. This project delivers those messages, using the existing board address. It makes no changes to board vocabulary, who can authorize work, or which role opens which board.

- Otto owns an explicit `otto board read` / `otto board watch` command family, its reusable GitHub reader, durable delivery cursors, and the adapter interface. Reuse `otto.boards.BoardMessage` and the GitHub REST access already being built for Plan 117. Astrid supplies its existing local message types through Otto's additive board vocabulary where the shared defaults do not cover them. Keep polling and process supervision out of the transition engine, core parser, and `otto check`. Support authenticated local reads and the existing Claude Cloud proxy without falling back after an authentication error.
- A binding maps a repository, issue, `run` and `to_session` to an adapter and its exact runtime session. Verify the GitHub author and explicit envelope before signaling a host. Keep runtime handles and local state on the host. The existing launch and role rules govern authority. Journal the logical message identity before any signal, then advance the recipient cursor after the adapter records acceptance. If a crash or lost response leaves the outcome unknown, reconcile it from native evidence. If it cannot be confirmed, pause that batch for deliberate recovery with no automatic second signal.
- Port supervised standalone Codex CLI and local Codex app delivery from the [prototype](evidence/prototype/README.md). Direct actionable Codex messages interrupt by default where the adapter owns or can stop the active turn. Collect one batch per poll, leave quiet STATUS/ACK and broadcast-only batches from causing interruption, and support queue-only operation. Report queued, accepted, interrupted, failed, or unknown accurately. Keep Claude-hosted Codex's reader output and keep-alive behavior. The registered Cloud path checks the explicit envelope and trusted author for wake and `last-from`; legacy alias reads stay compatible and outside the exact-delivery claim.
- Astrid's start-session workstream records a cursor watermark before the authorized launch, binds the runtime ID once the session starts, and confirms that binding at the first STATUS without resetting the cursor. Managers and orchestrators use their current boards, and separately running workers use their creator's board. Check-ins remain the fallback. The handover workstream preserves bindings on resume and retires them before a replacement takes over. Host workstreams own delivery capability and setup.

Independent Codex Cloud or ChatGPT web wake, an always-on service or GitHub App, release assignment, and changing approval or launch authority are out of scope. An adapter needs host-specific proof before it advertises a capability. This plan contributes a focused coordination proof and does not claim CA-005's scale evidence.

## Existing work and decision

Leave Plan 117's transitions responsible for guard, effect and receipt. Use Otto's existing board parser and Astrid's existing lifecycle hooks instead of shipping competing board tools. The prototype already proved same-thread CLI interruption and desktop queue delivery on a private scratch issue. It still routes by a simple recipient name and has only fixture proof for the Claude Cloud reader. [Inputs](inputs.md#planning-evidence) records the source revisions, placement tradeoffs, and owner request.

## Sequence and readiness

1. Define and test exact routing, replay, and the adapter result boundary in Otto. Review that seam before the adapters build on it.
2. Port and qualify the host adapters and release Otto through its existing release process. The Claude proxy qualification can run independently of the Codex implementation once the reader contract passes review.
3. After the Plan 117 interface and Plan 114 workspace seam land, pin the released Otto and wire the existing Astrid lifecycle steps. Run the end-to-end private board pilot and final review.

The [task list](tasks.md) carries the scopes and proof. This queued plan and its runnable prototype authorize no implementation run, release, watcher on a live board, or unattended host change.

## Interfaces and handoff

**Consumes:** Plan 117's tagged Otto transition engine and Astrid `submit` and `plan claim` interfaces; Otto's board parser and configured type vocabulary; Astrid's launch, check-in and handover; the [prototype](evidence/prototype/README.md). Record the exact dependency tags and candidate SHAs at dispatch.

**Produces:** An Otto board command and delivery adapters, one Astrid version pin and launch binding path, concise capability notes per host, and a public-safe proof report from a private test board. The rule and its documentation each have one home.

## Completion

- One manager and one separately running worker share a private scratch board. A Plan 117 `submit` to either reaches only that session. Ordered comments land in one replacement turn when busy, and the same CLI thread UUID is observed before and after interruption and after an idle wake.
- A confirmed logical message is not delivered twice. A wrong run or recipient, a stale retired session, an untrusted author, and concurrent watchers cause no signal to another session. Exercise a crash after host acceptance before cursor commit and a lost acknowledgment. Native read-back recovers confirmed acceptance, and an ambiguous batch stays pending without a second signal.
- A comment posted after the launch watermark and before first STATUS reaches the new session exactly once. Registering or confirming the binding does not skip it.
- The app route records the difference between queue acceptance and observed delivery, including the separate desktop-runtime fallback. Prove the registered Claude Cloud reader through its real proxy and holder/runner, preserving quiet and wake behavior and same-session resume. A wrong run, untrusted author or different session with the same role alias must not affect wake or `last-from`. Report unsupported host behavior as such.
- Checks pass on the pinned Otto and Astrid revisions. The final review and the integration record link the exact proof and state any claims left.
