# US-PI — history request settlement investigation (partial; blocked)

Card: Plan 63, line 26, at astrid-dev `d8a18f01c0e8e7d2cc733ebb1eaf09a40bb2b865`: “Find where a history request stops on a large project: on the 616-clip document with a 300-entry history, one browser history request is sent and never answered”. Mode X without a contract declaration is treated as R for this dispatch; writes are confined to astrid-dev. Dependencies US-1 and US-2 are marked merged in that row. Holder: core-63-US-PI-1. No product or harness edits.

## Exact reproduction and source tuple

- [Lead DECISION](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7565644584), [US-PH BLOCKED](https://github.com/banodoco/astrid-dev/issues/2692#issuecomment-7565215659), [orchestrator ruling preserving the harness](https://github.com/banodoco/astrid-dev/issues/2692#issuecomment-7565254920).
- [Direct Journey run 48386219845](https://github.com/banodoco/astrid-app/actions/runs/48386219845), [three-products job 148597348602](https://github.com/banodoco/astrid-app/actions/runs/48386219845/job/148597348602), [trace artifact 16327893163](https://github.com/banodoco/astrid-app/actions/runs/48386219845/artifacts/16327893163). Downloaded the trace ZIP; SHA-256 verified against Actions artifact metadata: `6b412349734253ffe943a7013f613caa7e9ac65109dd5b0a329fc6384088fee7`.
- Artifact summary and job log identify App `05b8da78f2f961cda10ef3cab32d05ee05a0500b` (task/63/US-PH), Runtime `d4274c6be12eda6662d64c164490edc742fdda34`, Agent `d6e0ef6334ec20598eb9a6d9c290989dde7bd727`; App and Agent vendor lock point to that same Runtime. Four CPU runner. Seed accepted: 616 parent clips, 188 child clips, 49 occurrences, 668 media, 300 history entries.

## 1. Independent trace read

Read the nested undo-performance trace.zip / 0-trace.network JSONL (2,187 resource snapshots). All counts below are snapshot counts, not necessarily distinct HTTP transactions. The only history entry is a GET to the browser door at 127.0.0.1:17340, path `/api/runtime/v1/projects/{project}/timelines/{timeline}/commits?limit=50`, started at 19:56:38.841Z. At the failure at 19:58:14Z it has status -1, time -1, send/wait/receive -1, response headers size -1, no serverIPAddress and no failure recorded. Its recorded request headers omit Host, Origin and Connection, unlike completed door requests. These are consistent with provisional request metadata, not proof of actual transmission. The probe did not manufacture a request; the independent browser trace records it. No response or late settlement is evidenced.

| Observation | Count / value |
| --- | --- |
| All snapshots by status | 1,532 x 200; 38 x 503; 617 x -1 |
| Runtime object GETs, status -1 | 616 distinct exact URLs; started 19:55:49.355–19:55:49.893Z (48.948–49.486 s before history) |
| Runtime object GETs, status 200 | 850 snapshots, 425 distinct exact URLs |
| Exact unresolved Runtime object URLs also successfully read | 425 of 616 |
| Unresolved object snapshots lacking serverIPAddress and send/wait/receive | 616 of 616 |
| Completed Runtime object snapshots with serverIPAddress | 850 of 850 |
| Successful object snapshots on /api/astrid alias | 49 |
| Same-loopback-origin requests started after history and answered | 828 x 200; 29 x 503 |
| Successful timeline inspections over trace | 21 |

Among the 616 unresolved object entries, 462 have Range and 154 lack it; none has recorded Host, Origin or Connection. All 850 completed Runtime object entries have those headers and a response content MIME type of audio/webm. This is a distinction between media-element-looking requests and completed fetch-looking requests, not a proof of their initiators. Health and other reads continue on the same origin; the last recorded composition-revisions GET at 19:58:10.102Z answers 200 in 5.267 ms. The Runtime is not globally unresponsive and at least 425 implicated objects are demonstrably readable. A browser-wide permanent connection exhaustion or a general missing-object failure is not established. Browser scheduling/transport (including media request competition or cancellation behavior) is the leading hypothesis, not a proved cause; isolated Runtime history computation or response settlement is still possible. The trace cannot distinguish them.

### Pinned source boundary

- [App dataProvider.ts:831–833](https://github.com/banodoco/astrid-app/blob/05b8da78f2f961cda10ef3cab32d05ee05a0500b/src/integrations/runtime/dataProvider.ts#L831-L833) defaults to 50 and calls the Runtime client; [933–980](https://github.com/banodoco/astrid-app/blob/05b8da78f2f961cda10ef3cab32d05ee05a0500b/src/integrations/runtime/dataProvider.ts#L933-L980) awaits the first page before cursor traversal. Therefore the sole unresolved first page is sufficient to stop the entire history load; no subsequent page is evidenced. [client.ts:1051–1057](https://github.com/banodoco/astrid-app/blob/05b8da78f2f961cda10ef3cab32d05ee05a0500b/src/integrations/runtime/client.ts#L1051-L1057) uses the session-wrapped generated client.
- [Runtime door.py:576–622](https://github.com/banodoco/astrid-runtime/blob/d4274c6be12eda6662d64c164490edc742fdda34/runtime_protocol/door.py#L576-L622) admits and dispatches browser requests in-process, after Origin, Host and credential checks. [server.py:1025–1033](https://github.com/banodoco/astrid-runtime/blob/d4274c6be12eda6662d64c164490edc742fdda34/runtime_protocol/server.py#L1025-L1033) calls list_timeline_commits_isolated when available; [server.py:1693–1707](https://github.com/banodoco/astrid-runtime/blob/d4274c6be12eda6662d64c164490edc742fdda34/runtime_protocol/server.py#L1693-L1707) dispatches isolated history and binary I/O outside the shared writer section. This is a code path, not evidence that the hung request entered it.
- Crucial capture gap: [door.py:783–799](https://github.com/banodoco/astrid-runtime/blob/d4274c6be12eda6662d64c164490edc742fdda34/runtime_protocol/door.py#L783-L799) audits only at exit and only if a status was assigned. [server.py:1768–1791](https://github.com/banodoco/astrid-runtime/blob/d4274c6be12eda6662d64c164490edc742fdda34/runtime_protocol/server.py#L1768-L1791) slow-request logging also occurs at dispatch exit. Missing completion audit is not proof of no arrival.
- [harness.ts:826–829](https://github.com/banodoco/astrid-app/blob/05b8da78f2f961cda10ef3cab32d05ee05a0500b/tests/e2e/local/support/harness.ts#L826-L829) configures the door audit; [harness.ts:1777–1801](https://github.com/banodoco/astrid-app/blob/05b8da78f2f961cda10ef3cab32d05ee05a0500b/tests/e2e/local/support/harness.ts#L1777-L1801) removes the temporary directory at teardown. Neither the trace artifact's outer archive nor the nested trace contains a door audit, browser NetLog, packet trace or Runtime entry record; decoded job log contains the seed and timeout but no matching history door receipt. Summary is not a request audit.
- [Spec:159–165](https://github.com/banodoco/astrid-app/blob/05b8da78f2f961cda10ef3cab32d05ee05a0500b/tests/e2e/local/undo-performance.spec.ts#L159-L165) waits on an empty outbox and then all recorded history reads to end. Original 90 s predicate timed out before samples. Do not remove the wait or alter the probe.

### Reproduce the trace counts locally (stdlib only)

Run with the downloaded artifact as argv[1]. This is a read-only analysis, not a product test or a substitute for the card's proof.

```python
import collections, io, json, sys, zipfile

with zipfile.ZipFile(sys.argv[1]) as outer:
    name = next(n for n in outer.namelist()
                if n.startswith("undo-performance") and n.endswith("/trace.zip"))
    with zipfile.ZipFile(io.BytesIO(outer.read(name))) as trace:
        rows = [json.loads(line)["snapshot"]
                for line in trace.read("0-trace.network").splitlines()]
status = lambda r: r["response"]["status"]
url = lambda r: r["request"]["url"]
history = [r for r in rows if "/commits?" in url(r)]
assert len(history) == 1
h = history[0]
objects = [r for r in rows if "/api/runtime/v1/objects/" in url(r)]
pending = [r for r in objects if status(r) == -1]
ok = [r for r in objects if status(r) == 200]
later = [r for r in rows if "127.0.0.1:17340" in url(r)
         and r["startedDateTime"] > h["startedDateTime"]]
assert collections.Counter(map(status, rows)) == {200:1532, 503:38, -1:617}
assert len(pending) == len(set(map(url, pending))) == 616
assert len(ok) == 850 and len(set(map(url, ok))) == 425
assert len(set(map(url, pending)) & set(map(url, ok))) == 425
assert not any("serverIPAddress" in r for r in pending + history)
assert all("serverIPAddress" in r for r in ok)
assert all(r["timings"] == {"send":-1,"wait":-1,"receive":-1}
           for r in pending + history)
assert collections.Counter(map(status, later)) == {200:828, 503:29}
print(h["startedDateTime"], h["response"]["status"], h["timings"])
```

## Next discriminating proof — needs orchestrator action

Run the unchanged harness/spec on the exact reproduction tuple once, using independent observational capture (not a change to US-PH or its probe). Capture browser NetLog or equivalent CDP transport evidence and local-door ingress and response boundary evidence on the same clock, scoped to synthetic history/object paths. Retain the existing door audit before teardown. Redact credentials and payloads; do not capture bodies or private project data. The existing D79 hung-stack facility (harness.ts:739–742, 900–911) is optional supplemental evidence if usable without changes; its lifecycle is not a wire-arrival witness. Do not substitute stack absence or completion-only logs for ingress.

Correlate the single history path and time across browser network scheduling, request transmission, door entry, response headers and finish/fail. If no ingress and the browser has a queued request, classify browser queue. If ingress precedes a stall, distinguish admission/isolated history reader from response writing; if a response was emitted but the browser failed to settle, inspect transport/consumer. Keep observing past the predicate deadline if possible to identify a late response. Only after placing the stop, authorize the smallest product-side fix and rerun the unchanged harness against the fixed product tuple; every App history request must settle and a second undo-performance.spec.ts run must reach the samples. No new sample or speed claim is made here.

## Disposition

Partial trace analysis complete; first causal-placement proof blocked by missing ingress/transport evidence. Second proof not run. R-mode dispatch permits only astrid-dev writes, so App/Runtime diagnostics or fix commits require the orchestrator to name the authorized product scope/owner and exact base. Request a no-spend observed rerun and scope ruling; do not weaken the test, change pins, merge, or book US-P's machine. No READY-PROOF.
