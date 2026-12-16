# Private shutdown pause and independent crash proof

[Owner decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7652902561) · [Core handoff](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7652905005) · [Evidence and open questions](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7652873930)

**Scope.** Design and test two changes in isolation. Keep ordinary shutdown, detached launcher exit, actual helper parentage, independent coverage, all seven positive cases and raw refusals. Preserve the existing holder and source revisions. No production admission, approval to change published interfaces, deployed storage, wider access, new service, shared pin or release decision.

## Assignment and acceptance

Core coordinates through the existing Plan 38 coordinator. Each investigator returns an executable case, exact revisions, observed result and remaining assumption. Keep the tests independent of the shared Agent generation slot.

| Existing assignment | Test now | Reject the proposal if |
| --- | --- | --- |
| A · Runtime supervised shutdown | Exercise the actual initiating CLI and daemon before the SQL fence. Verify both live parties, authority, selected instance, registration, realm, support, lock and attempt. Exclude replacement and new writers atomically. Drain earlier writers within deadline. Revalidate before effects. Confirm that only verified pre-effect unwind by the same attempt restores ordinary use and permits a fresh retry. Inject cancellation by that same attempt, timeout and disconnect after commitment but before close. | A request drains itself, another attempt can cancel, replacement overlaps, any late writer or replacement enters after commitment before verified resolution, or an unverified caller can cause an effect. |
| B · Measured Agent crash path | Prove host exit after the SDK launcher has gone separately from helper exit after its actual parent dies. Require independent crash observation before invoking the exception. Pair the live orphan with two refusals, a living parent omitting its wait and ordinary exit with missing evidence. Establish which independently held evidence predates the crash, identifies every admitted member and proves final exit. Retain the normal original consuming wait for each child on clean paths. | A missing wait alone is called a crash, replacement starts with survivors, an observer invents a wait, a launcher departure is confused with parent death, or the test changes parentage to pass. |
| Recovery after controller loss · separate from the pause | Exercise down and source restart across daemon exit, controller loss and restore. Check up, attach, cleanup, replacement, update and rollback all refuse an unresolved lifetime. Name the independent source of enrollment and unresolved status, and a verifiable recovery condition. Test ordinary use after a proven recovery. | An interrupted history can be mistaken for a completed stop, a denial is treated as permission, stale success is replayed, recovery assumes an unavailable authority, or a permanent denial silently removes supported restart. |
| D · independent challenge | Reproduce each proposed positive case and its closest refusal. Interrupt before and after the first effect, after acknowledgement, before final verification and during retry. Include already admitted replacement, timeout, late members and missing or stale evidence. | A simulator is the only evidence for a real boundary, an unresolved refusal becomes success by retry alone, or a negative control replaces a supported positive case. |

## Keep the evidence separate

- The [writer patch](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7652796465) passed ten local checks. The [CLI](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7652867765) lacks the needed remote pause. Track the existing identity contention in the paired baseline separately.
- The [surviving-parent experiment](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7652744897) changed the parent and session. The [independent controls](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7652784964) used doubles. Neither supplies production proof.
- C's [Linux inventory](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7652714676) remains reusable. The approved [Agent order](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7652881629) retains a single measured writer and the exact native pair.

**Exit.** Send each finding to Core as it arrives. When evidence cannot distinguish safe and unsafe histories, preserve work, refuse replacement and name the missing observation. Independent challenge and native evidence precede a separate production decision. Experiments do not close L9, L11, L12 or L10.

## Independent scope check

A fresh Astra High reviewer returned HOLD at 99ae24a and ACCEPT at ab4efe5 for isolated design and testing. [Core received the test boundaries](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7652939918).

1. Blocking, resolved in the test plan. Distinguish safe unwind before commitment from cancellation, timeout or disconnect afterward.
2. Blocking, resolved in the test plan. Prove host exit and orphan exit separately. Preserve the two missing-wait refusals.
3. Nonblocking, incorporated. Exercise all six entry routes after interruption or restore.
4. No ordering change. Keep preparation independent and preserve the existing integration prerequisites.
