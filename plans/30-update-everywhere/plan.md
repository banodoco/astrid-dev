# Update everywhere: remaining setups

> **Release 17 scope locked:** The [scope review](evidence/2026-12-02-scope-review.md) and owner decisions supersede the historical proposal below (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Project:** Update everywhere: remaining setups

**Goal:** On every supported setup, Update now works through the action the creator sees or explains truthfully why it cannot and what to do; direction and up-to-date status reflect both installed halves.

**Status:** active

**Owner:** the Release 18 fixes lane orchestrator (session `session_011EzfW16ibb8RYtBH7rbQCN`, board [#4423](https://github.com/banodoco/astrid-dev/issues/4423))

**Estimate:** About 8–11 engineering days of must work plus two review rounds; 13–16 days including should work.

**Waiting on:** R17-0, old-systemd probe and cards B/C can start now; UR-15 code follows the probe and 38-08U settling. Hosted proof waits for the Release 16 announcement; LA-5 waits on Plan 38. Follow the [hardening lane](../../releases/17/briefs/core.md).

**Start:** [Astrid contributor skill](https://github.com/banodoco/astrid-dev/blob/257a80bab15f753f1164994ca024efd01a4205e0/agent/start.md) and [domain map](https://github.com/banodoco/astrid-dev/blob/257a80bab15f753f1164994ca024efd01a4205e0/agent/shared/domains.md). Project owner, priority, status and estimate live **only** in the [catalog](../../plans/index.md).

**Vision gaps:** [Platform reliability](../../vision/gaps/F-001-platform-reliability.md) (primary).

## Outcome and scope

On every supported setup, Update now either works through the action the creator sees or truthfully explains why not and what to do. It never offers a downgrade as an update or calls Astrid up to date when either half is old. The [scope review](evidence/2026-12-02-scope-review.md) records the evidence and decisions. (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9))

**Release 17 must:** old-systemd support below 254, including a pre-change update and safe path expansion; truthful behind/equal/ahead/unknown direction on refused, Settings and pill cards, including safe refusal of unknown fields without changing the schema digest; fully-local status based on both halves and release number; and real-action Pinokio and fully-local proof, with Linux required and other OSes slipping first.

**Should:** full UR-16b, LA-4, UR-R2.3 and LA-1. **Release 18:** UR-16a, UR-31, non-Linux Pinokio witnesses, LA-5, LA-6, LA-7 and UR-R2.2. Plan 30 writes the App decision logic before Plan 31 RL-3. Cards A, B and C are not custody-gated.

## Existing work and decision

The scope, evidence and reviews are in [Plan 29's inputs](../29-update-and-release/inputs.md#planning-evidence). This plan has its own catalog row so it can be prioritised separately.

## Sequence and readiness

R17-0 rewrites the cards; probe disposable systemd 249 and 252 hosts and run cards B and C in parallel. UR-15 code follows the probe and 38-08U settling. Hosted proof follows the Release 16 announcement; Plan 10's Linux witness gates UR-18a. The [lane brief](../../releases/17/briefs/core.md) governs execution and collisions.

## Interfaces and handoff

Reuse Plan 29's status, reasons and hosted rows. The minimal update-status handling keeps the schema digest unchanged; the Runtime-owned helper schema is Release 18 work.

## Completion

After the announcement, an Ubuntu 22.04 hosted row clicks Update now, with 24.04 as control; Debian 12 gets a focused disposable VM check. Focused Agent tests cover captured 249/252 output, pre-change updates and special paths; an App matrix covers behind, equal, ahead and unknown on installer, Pinokio, local and source installs; a launcher test covers Runtime-older/App-current. Plan 10's Linux witness exercises Pinokio's Update, and the existing fully-local fixture is rerun. UR-R has at most two review rounds.

## Proposed Release 16 scope reconciliation (25 November 2026)

This is a proposed scoping amendment from [SYN-01](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md); scope, execution and publication remain subject to the existing independent reviews and owner decisions. Existing task progress, accepted decisions and historical evidence remain unchanged. Where historical sequencing differs, the following describes the proposed R16 task-level sequencing; it does not change existing delivery authority.

Independent work starts on existing typed action/status interfaces; only affected landings join the P29 contract. Keep old Linux systemd, fully-local pairing and actual Pinokio. One resolver, no parallel refusal system.
