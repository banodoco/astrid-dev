# Faster cloud takes

> **15 Dec 2026 (Lead under owner delegation)** — [Release 17 cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563). Carried rows continue in [Release 19](../../releases/19.md) under the [generation-speed lane](../../releases/19/briefs/generation-speed.md); the Release 18 binding `release/18/plan-132` (`f7b2a7df`) is superseded. Continue `release/19/plan-132` at `895d7695` ([R19 rebase record](../../releases/19/evidence/generation-speed-plan132-r19-rebase-finding.md)). Preserve the branch and holder. Paid GPU and rented-machine live measurement stay held. Agent #798 remains held on 40 new Lanes IDs.

**Project:** Faster cloud takes

**Goal:** A warm take on a rented machine drops from about 290 seconds to about 130–150 seconds, by changing only how Astrid moves files to and from the machine and what it re-checks between jobs.

**Status:** active

**Owner:** generation-speed-orchestrator

**Estimate:** About 3–4 engineering days.

**Waiting on:** the [generation-speed lane](../../releases/19/briefs/generation-speed.md) routes and its eligible cards; CT-1 and CT-9 are `N`, and M additionally waits for the owner's go on spend.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it.

**Vision gaps:** [Portable generation](../../vision/gaps/F-008-portable-generation.md) (primary). [Platform reliability](../../vision/gaps/F-001-platform-reliability.md) (supporting).

## Outcome and scope

On 8 Dec 2026 a warm H3 take on a rented RTX 5090 took about 290 seconds, and the GPU sampled for 36 of them ([round 0](../54-warm-latency/evidence/2026-12-08-h3-remote-round0/README.md), from [#3637](https://github.com/banodoco/astrid-dev/issues/3637)). Most of the rest is file transfer and repeated checks around the job.

This project takes the changes from that round's ranked list that need no change to the agent running on the machine, and that therefore need no re-pin and no new design:

- **Fetch less:** the result manifest first, then only the files it lists, with no second copy of the take (about 55–60 s).
- **Upload in one go:** one archive, with no `sha256sum` or `mkdir` call per file (about 37 s).
- **Don't re-check an unchanged machine:** the attestation stamp the owner approved as D2 on 14 Nov 2026 (about 35 s).
- **Settle first, reset after:** the task settles before the per-job reset runs (about 13 s).
- **Smaller wins:**
  - a vectorised mask check (40–55 s on masked edits);
  - one delivery verification instead of two, and one process for the logs instead of five (7–17 s);
  - one liveness call per job, with no source digest recomputed at admit (about 6 s);
  - no re-upload of an input already on the machine (about 3 s per still).

**Out of scope, staying in [Plan 54](../54-warm-latency/plan.md):**
- parallel downloads and a single polling request, which change the agent on the machine;
- staging the next job's inputs during the current one, which needs a custody design;
- Plan 54's resident execution and its sub-second targets.

**Every change keeps the custody chain:**
- the manifest digest the pod printed equals the downloaded manifest;
- every fetched file matches its digest and size;
- each file left on the pod is recorded as `not_fetched` with its digest;
- `terminal["machine"]` keeps the manifest sha and the file list.

## Existing work and decision

Round 0 ([evidence](../54-warm-latency/evidence/2026-12-08-h3-remote-round0/README.md)) measured the phases and ranked the changes; [Plan 54](../54-warm-latency/plan.md) held them as rows SP-35 to SP-40 inside its resident design. The owner judged that design too much for this need on 8 Dec 2026 and asked for the cloud changes alone, as their own project in this release ([inputs](inputs.md#planning-evidence)). The attestation stamp is the owner's D2 of 14 Nov 2026, approved and not yet built.

## Sequence and readiness

CT-1 first, since a failed fetch must leave nothing before the fetch changes; CT-2 follows it. CT-3 to CT-9 are independent and can run side by side. CT-10 follows CT-4. Card R reviews the set; card M, the measured round, needs the owner's go on spend. [Tasks](tasks.md) holds the cards; the [dependable lane brief](../../releases/16/briefs/dependable.md) says when they start.

## Interfaces and handoff

All changes are in astrid-agent's remote runpod path, on `release/17/plan-132`. Nothing changes the agent running on the rented machine, so no re-pin is needed. The custody chain above is the interface every card keeps. The changes left out stay in Plan 54.

## Completion

- Every card is merged on `release/17/plan-132` with its focused proof, and the runpod test inventory shows no new failures by test id against the base.
- **Measured round:** one warm round on a rented machine, the same setup as round 0, timed with round 0's tracer (`prof.py`), shows the new warm median. It needs the owner's go on spend, because the release runs with no paid GPU. Without that go, the plan completes on its CPU proofs and the measured round is listed as a claim left.

Limits: the time saved is estimated from round 0's phases until the measured round.
