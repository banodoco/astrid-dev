# Release 17 Lead on Codex

## Recover the Lead

Follow [Take over as Lead](../../agent/roles/leader/take-over-as-lead.md) with the [release record](../17.md) on main. Check [#2696](https://github.com/banodoco/astrid-dev/issues/2696) for later changes before acting.

1. Read the [handover and cursors](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7721322089), [final stop and merged PRs](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7721973346) and [carry decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7721998728) in order. Claude disabled both Lead triggers and reported no remaining watcher, writer or machine-only work. The old name in the release page is insufficient evidence of an active Lead. Check later claims and schedules before accepting.
2. On owner appointment update both Lead fields in one records PR. Verify main and acknowledge on #2696. Verify [lane assignments and exceptions](../17.md#lane-slots) against the current briefs, handovers, actual schedules and work receipts. The four GLM assignments do not prove four active sessions. Preserve previous work, proof, holds and spent deliveries. Keep inactive hosts off.
3. [Set and prove the two schedules](../../agent/shared/workstreams/check-in.md#host-setup-and-proof) and run the first check immediately. [Coordinate on GitHub](../../agent/shared/workstreams/check-in.md#coordinate-on-github). Read #2696 and the current issues for Core #2686, Dependable #2795, H3 #3900 and qualification #2757. Also check the source handovers and Plan 90 evidence on #2449 and #3168. A handover on a project issue does not move the lane’s address. Give each current holder its action on its issue and follow the answer there. Verify the effect. Respect Core’s coverage exception and the Release 18 pause.

## Scheduled checks

Use the [Check-ins table](../17.md#check-ins) until Release 17 closes. Verify the UTC fires even on a host in another time zone. Give each schedule only its pointer.

```text
Hourly check-in as release-17-lead: follow agent/shared/workstreams/check-in.md and the Check-ins section of releases/17.md on banodoco/astrid-dev main.
```

```text
Deep check-in as release-17-lead: follow agent/shared/workstreams/check-in.md and the Check-ins section of releases/17.md on banodoco/astrid-dev main.
```

**Hourly at :37 UTC.** [Run the Lead check-in](../../agent/roles/leader/run-a-lead-check-in.md). Check open PRs and release heads, exact tested revisions, CI and Lanes by ID against the base push, and intervening file overlap. Drive the [cut and carry](cut-and-carry.md) from the current decision. Protect the cut, check missing receipts, route unresolved work and report what changed. Verify the schedules separately from dispatcher activity.

**Deep review at 00:45, 06:45, 12:45 and 18:45 UTC.** This is the single six-hour review for this release. Use fresh independent read-only reviewers for Core, Dependable, H3, qualification and the Lead. Review six hours of posts, receipts, task rows, PRs and actual outcomes. Find blockers shared across lanes, questionable retries and authority gaps. Rank the three highest-impact corrections. Post each lane’s RULING on its issue and a DEEP REVIEW on #2696. Own and verify the corrections.

**Host capabilities.** Check the [current workers and helpers](../17.md#release-17-worker-routes) on the actual host. If required Astra High review, native S execution or the assigned helper route is unavailable, keep the affected work held, name the gap and ask the owner for a supported route. Continue authorized work. Preserve spending restrictions and exact-SHA publication approval. No RunPod or paid GPU.

**Keep-alive.** The cloud setup script and the `codex-hold-daemon.sh` SessionStart hook reach only containers built after them, so a lane that hosts Codex checks its own: `~/.claude/settings.json` for the hook, and `pgrep -f codex-hold-daemon` for a running daemon. Until both are there, it relies on the tracked hold: `codex-hold.sh` armed through the Bash tool's `run_in_background` at every wake. A process started with `&`, `nohup` or `setsid` keeps nothing alive ([why](../../agent/shared/workstreams/codex-in-claude-cloud.md#arm-the-keep-alive-as-a-tracked-background-task)).

## What is not in the records

- Auto-merge is on in astrid-agent, astrid-app and astrid-runtime (owner, 13 Dec 2026). The Lead queues each landing PR into `release/<NN>/main` after its by-ID proof and the shared-file check. Each pending landing is listed in the latest Lead STATUS.
- Subagent work in progress exists only as its pushed branch or open PR. The Lead pushes every branch and opens a PR before relying on it.
