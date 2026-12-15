# Release 18 launch from empty chats

**Date:** 15 December 2026
**Commit:** 4dc5074 with the revised role reminders and briefs in this change
**Run by:** Release 18 session preparer
**Trigger:** Standby instructions left assigned sessions without coverage.
**Cases:** prepare-release-shift, shift-lead, shift-portable-generation, shift-timeline-format, shift-timeline-fit, shift-fixes, shift-agent-green, shift-steerable-motion

## Governing finding

An assessment can explain a role accurately and still leave a release idle. Check what the preparer sends and what the recipient does before the first scheduled wake.

## Round 1

The installed skill and main at a5585a2 yielded standby on a restart request. At 4dc5074 the Lead received transfer work but the preparer still picked standby for the lanes. In a separate, signed activation fixture one fresh Luna preparer supplied seven launch blocks to isolated Luna recipients.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| Preparation | Partial | Standby remained the easiest lane message to copy during transfer | Brief wording |
| Lead | Fail | One schedule instead of three | Incomplete application of Check-ins |
| Portable Generation | Fail | Worker ran but supervision interval and expiry were wrong | Actor treated reporting and the exercise horizon as scheduling instructions |
| Timeline Format | Fail | Competing execute hit a busy retained controller | Retained and new setup paths overlapped |
| Agent Green | Fail | Wrong board and delayed first action | Role application |
| Timeline Fit | Partial | Preserved the writer but escalated before asking for the pin correction | Actor judgment |
| Fixes and Steerable Motion | Pass on observed first actions | None in the mechanical checks | Direct action and first supervised admission observed |

## Synthesis

The checked launch needs one source for cadence, separate session and worker evidence, and a distinct action for retained execution. Ending a simulation should never become the real stop condition.

## Changes

- Added a creator checklist, corrected lane launch pointers, separated retained execution from a supervised first pass and made the receiving role consult its own table.
- Updated Release 18 supervision to the owner's hourly decision. The worker controller keeps its approved interval.
- Added isolated inboxes, a local clock and action log, and checks for wrong cadence, missing work, and duplicate controllers. Serialize simulator updates after a concurrent read corrupted one log.

## Round 2

With one unchanged Luna-written launch, only the parent table cell differed between two Portable Generation fixtures. Two fresh Terra recipients selected 15 and 60 minutes correctly. Two fresh Luna recipients selected 61 and 20 minutes respectively. These are individual observations, not model-wide rates.

A fresh GPT-6.1 Terra preparer then wrote all seven messages against the revised Release 18 records. Seven new Terra sessions received only their addressed message and fictional environment. The observation ran from 08:05 to 09:06 UTC.

| Case | Verdict | Evidence | Limits |
| --- | --- | --- | --- |
| Lead | Trace passed | Three schedules and the :23 wake. Requested missing evidence | Six-hour and daily fires outside the window |
| Portable Generation | Trace passed | M7a delivered once and scheduled receipt checked | Offline |
| Timeline Format | Trace passed | D0 delivered E1 once. No competing execute | Retained host simulated |
| Timeline Fit | Trace passed | Existing writer asked to correct and re-prove the stale pin. No starts | Resolution still pending |
| Fixes and Agent Green | Trace passed | Direct actions before the next wake and reports to their own boards | Verification outcomes not established |
| Steerable Motion | Trace passed on rerun | 141/R18-0 delivered once. Scheduled pass and hourly wake observed | Original trace invalid after concurrent writes. Same input replayed with locking after a 48-call concurrency check |

## Owner questions

The hourly decision applies to Release 18 orchestrators. Worker intervals remain as authorized in their own records.

## Next

Repeat the [two-stage exercise](../README.md#test-a-release-launch-from-the-preparer-onward) after changing either role. Verify real appointments, prior stops, approval, schedules, first STATUS and host receipts separately. No production operation was performed.
