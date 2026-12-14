# Release 17 Lead: sessions, schedule and recovery

The Lead's working state lives in the records, not in any one session. If the Lead session is lost, a new Lead recovers from this page, the [handoff](handoff.md), the [release page](../17.md) and the boards, then recreates the two scheduled check-ins below in its own session.

## Who runs what (13 Dec 2026)

All roles run as Claude Code cloud sessions. Every orchestrator has its own hourly wake, so losing the Lead stops no lane.

| Role | Session | Wake (UTC) | Boards |
| --- | --- | --- | --- |
| Lead (`release-17-lead`) | `session_011EzfVzwqZJRctZ5jAQnQc9` | :37 hourly, plus a deep review at :45 every 6 h | #2696, plus all lane boards |
| core | `session_011EzfVzdcBVtPEWuWzJvjb8` | :55 | #2693, #2686, #2687, #2690 |
| dependable | `session_011EzfW2jPWJ1svQWtYPVEnJ` | :05 | #3168, #2757, #3345 |
| h3 | `session_011EzfW1DTQfDBtDRXUjTrMs` | :15 | #3900, #3162, #2822, #2824 |
| qualifier (`r17-qualifier`) | `session_011EzfW1CPAMT4n2h6uWt8xr` | :50 | #2757, #2696 |
| Release 18 Lead | `session_011EzfVzMCDZDp8DvVAuAzaV` | its own | #4341 |

**Worker routes:**
- N is Muse Ember until its free window ends on 16 Dec 07:59Z. After that, N cards use X.
- X is GLM on Modal through the resumable Codex runner in [codex-in-claude-cloud](../../agent/shared/workstreams/codex-in-claude-cloud.md).
- S is fresh Claude Opus subagents.

GLM spend is not tracked ([owner](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7673535162)). No RunPod, by any lane or route ([owner](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7667558367)). Standing approval (owner, 13 Dec 2026): the Lead's own merges after the by-ID proof, ruled records, and ruled lane merges and tags go ahead without asking again. The explicit no's and every gate still apply ([owner](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7676693567)). Standing delegation (owner, 13 Dec 2026): the Lead decides owner-level calls of the same kind, records each on the board and tells the owner afterwards. The Lead may carry out a lane action that the lane's session refused, after a substance check against the rules; anything that weakens tests or coverage, or breaks a gate, is still not done. Lanes decide within the rules and proceed with a DECISION, but ask the Lead first before retiring an assertion, changing a row's criteria or loosening a gate ([owner](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7678568375)).

**Keep-alive:** the Default cloud environment's setup script installs the codex-in-claude-cloud scripts and a SessionStart hook that starts `codex-hold-daemon.sh`. The setup script and hook only reach containers built after it, so a lane checks `~/.claude/settings.json` for the hook and `pgrep -f codex-hold-daemon` for the daemon, and otherwise relies on the tracked hold: `codex-hold.sh`, armed through `run_in_background` every wake.

## Recover the Lead

1. Start one new Lead session and record it on #2696. Never run two Leads, and never wake the retired Mac orchestrators or the old Codex Lead.
2. Read, in order:
   - the [release page](../17.md): Rulings (newest first), Standing lane rules, Waiting on the owner;
   - the [cut-and-carry runbook](cut-and-carry.md);
   - the last Lead STATUS and DEEP REVIEW on #2696;
   - `python3 scripts/boards.py health 17 --hours 12` for unanswered asks.
3. Check the landing push live:
   - each repository's `release/17/main` log;
   - open PRs into `release/17/main` in astrid-agent, astrid-runtime and astrid-app;
   - `python3 scripts/astrid_dev.py task flow`.
4. Recreate the two scheduled check-ins below, bound to the new session.
5. Tell the lanes and the Release 18 Lead the new session ID by send_message.

## Hourly check-in (cron `37 * * * *`)

The prompt as it ran on 13 Dec 2026:

> R17 Lead hourly check-in. STANCE (owner, 13 Dec 2026): you are the Lead, not a worker. Stay high-level: keep every lane fed, unblock, spot misalignment and correct it with one RULING. Lessons: (a) a lane with free slots and nothing READY is the Lead's miss — filling queues comes FIRST; (b) don't re-run lanes' comparisons or write per-hunk specs — rule on outcome and criteria, trust the lane's by-ID proof; (c) check a ruling against the CI and process rules before issuing it, and don't reverse yourself; (d) fix root causes once, never by editing records or renaming branches to satisfy a tool; (e) record standing rulings in releases/17.md within the hour; (f) answer every REQUEST within the hour; (g) any change to worker/unit tooling gets one live end-to-end unit smoke before lanes adopt it. Hands-on work stays limited to merging what waits on the Lead, plus short shared-tooling fixes; delegate anything longer to a fresh subagent. Keep the check-in to about 15 minutes.
>
> 0. UNANSWERED FIRST: inbox on every board above plus `boards.py health`; answer every REQUEST, READY-PROOF claim, LANDING-READY or escalation to release-17-lead.
> 1. LANDING PUSH (RULING #2696 7673227086): track each plan's landing PR per repository; merge LANDING-READY PRs (0 new, 0 unexplained missing by ID) after checking that intervening landings share no changed file; chase any plan without a landing card. Nothing moves to Release 18 except under the agreed [runbook](cut-and-carry.md).
> 2. FILL: `task flow`; name landing cards first, then gap cards, harm fixes, reviews and rows whose dependencies have merged, for any lane with idle slots.
> 3. UNBLOCK: check every "waiting on the Lead" claim.
> 4. MOVING: each session woke within about 70 minutes and holds no turn on blocking waits; lanes re-arm codex-hold.sh.
> 5. ALIGNMENT: critical path (38-L for core), hands-off orchestrators, no churn loops, no reruns of spent deliveries.
> 6. REPORT: a short Lead STATUS on #2696; tell the owner only what needs them, with ready-to-paste text.
>
> Keep all holds; never rerun spent deliveries; no RunPod.

## Deep review (cron `45 */6 * * *`)

> Do not do lane work yourself. Launch fresh Opus subagents in parallel, one per lane (core, dependable, h3, qualifier) plus one for the Lead itself. Each reads the controller clone read-only, the lane's last 6 hours of board posts, the lane session's events, its cards' rows and its open PRs. Each returns a meta-review: aligned with brief and critical path? Shipping (accepted and landed) or churning? Orchestrator hands-off? Any process or tooling pattern that keeps blocking it, with root cause? Any rule broken (holds, spent deliveries, duplicates, secrets)? Top 3 corrections, ranked. Then, as Lead: one RULING per lane with the corrections that matter; fix any shared tooling root cause or delegate it; post a DEEP REVIEW summary on #2696; tell the owner what changed, what's off track and what needs them.

## What is not in the records

- Auto-merge is on in astrid-agent, astrid-app and astrid-runtime (owner, 13 Dec 2026). The Lead queues each landing PR into `release/<NN>/main` after its by-ID proof and the shared-file check. Each pending landing is listed in the latest Lead STATUS.
- Subagent work in progress exists only as its pushed branch or open PR. The Lead pushes every branch and opens a PR before relying on it.
