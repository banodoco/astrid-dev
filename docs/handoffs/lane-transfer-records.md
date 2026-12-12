# Lane transfer records

Keep the existing lane board and current brief. Replace brackets with verified values, including explicit unknowns. Keep proof in durable approved storage. Use a link for detailed inventory so STATUS stays within the board limit.

## Source record

The departing orchestrator sends one HANDOVER to the successor on the lane board. If already stopped, the serving Lead records observed evidence under their own signature. Do not contact a stopped session.

```text
HANDOVER [release/lane] from [actual sign-off] to [incoming sign-off] at [UTC]
Brief [path@SHA] | owner go and restrictions [links] | last signed STATUS [URL]
Moving [duties] | staying [parent, managers and siblings] | held [reasons]
Board cursors [links and IDs] | unanswered [URL, decider, action, due UTC]
Holders [inventory link] | shared state owner [name] | capacity and charges [receipt]
Source [host/session] | stop evidence [per-depth record] | pending effects [list]
Next safe decision [actor, action, evidence, due UTC] | rollback owner [name]
```

For each holder record plan/card, holder ID, original parent and worker, last event, branch, checkout and dirty state, base and pushed SHA, local tests, hosted run, proof URI and hash, claims left, approval scope and spent status, charge, review round, waiting reply, hold and authorized approver. Include any unverified originals as gaps.

For each duty record source and destination, status, timer ID, rule, time zone, last result, pending fire, external process, actual stop evidence and cutoff UTC. Re-read late posts at the boundary. Keep shared timers serving unaffected lanes.

## Standby comparison

Complete this table before cutover, using the same scope and cutoff on both sides. Attach evidence links. An unexplained difference blocks the affected duty. A missing snapshot stays unknown.

| Check | Incumbent decision and source receipt | Zero-worker preview | Match or blocker, owner and UTC deadline |
| --- | --- | --- | --- |
| Holders, in-flight work and shared slots | … | … | … |
| Pending replies, reviews and late proof | … | … | … |
| Next card, route, base and approval, or reason to wait | … | … | … |

Re-read events after the snapshot. Include any changes in the cutoff record. If the current mode produces no handoffs, compare the lack of candidates with the named manager or deployer's actual next decision and explain the difference.

## Incoming first STATUS

Use the board's normal addressing and flags format. Carry over the old cursors and link the inventory.

```text
STATUS [lane] from [successor] to [Lead] at [UTC]
Accepted [duties] on [host/session] | source stop [link] | registration [SHA]
HANDOVER [URL] | comparison [URL and result] | cursors [IDs] | late replies [IDs and actions]
Dispatch [mode, host, parent, retained duties] | existing holders [link]
Routes [approved evidence and held routes] | budget and limits [link]
Next [eligible decision or blocker, owner and UTC deadline]
Check-ins [depths, times, next wake, end condition]
flags: [counts from the current flags procedure]
```

## Lead verification

Record the registration, owner launch, addressed STATUS, actual wake for each depth, next scheduled pass, outstanding holds, sibling coverage and the authorized rollback path. If execution moved separately, attach preflight, one reservation, tests, hosted run, one acceptance and release, duplicate-free restart and timer retirement. If execution stayed, name the retained parent. Never report dispatch transferred on orchestrator evidence alone.
