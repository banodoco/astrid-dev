# Inputs — Bring editorial changes back into Astrid

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — the owner requested future project proposals on 13 December 2026 after the R19 review. Next: confirm a demonstrated gap, scope, owner and release. Neither R19 nor Plan 129 waits for this.

**Prior art:** [Interchange tests](https://github.com/banodoco/teimlein/blob/095072aa23570241e07e2b5f87631229329bd285/tests/test_interchange.py), [OCD-9c](../129-open-creative-documents/evidence/ocd-9c.md) and [OCD-11a](../129-open-creative-documents/tasks.md) separate stock readability from edit safety.

**Approach:** Reuse the verified export and compute a bounded difference inside interchange. Never infer identity from display name or timeline position. Unsupported changes stay in a report. A contradictory profile cannot enter the normal restore path.

**Challenge:** See the [independent planning review](../../releases/19/evidence/first-cut.md). Repeat the card check when the actual interfaces are known.

**Proof and limits:** Accept an unambiguous supported trim, retry once, reopen and undo. Require one commit before undo. Reject missing or duplicated IDs, stale bases, conflicting metadata and unapproved ripple without mutation. Preserve the original and the returned file. Record exact tool versions and expected losses. No real project data or paid service is required for the proposed example.

**Review rounds:** Propose one independent final R at most on the bounded example. A new interchange or storage contract requires a separate design decision and review limit before implementation.

**Run start:** Pending — unscheduled proposal. Next: confirm the actual authority, release base, lane, venue, paths, proof and limits before starting.

## Owner decisions

D1. Prefer one explicitly supported return workflow. Alternative is export-only with a readable loss report. Do not promise arbitrary editor round trips. Default on 13 December 2026 is to leave unsupported cases unchanged and keep the project queued.

D2. Proposed on 13 December 2026 for [0.3, Extensible foundations](../../strategy.md). Consider this for the next suitable release after R19 once a named editor can reproduce the gap. The first useful delivery is one external trim through the shared edit provider. This can proceed independently of Plan 139. Release placement remains open.

## Source identities

The [Teimlein investigation snapshot](https://github.com/banodoco/teimlein/blob/095072aa23570241e07e2b5f87631229329bd285/spec/contract.md) is evidence only. Recheck the accepted package, release pins, installed adapters and overlapping writers. Record actual base and branch per repository only after placement. No destination has been allocated.

## References

[Integration and deferral rules](../130-adopt-open-timeline-format/first-cut.md) · [Shared edit provider](../102-one-timeline-engine/plan.md)
