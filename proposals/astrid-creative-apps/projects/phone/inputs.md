# Inputs — Review one film on a phone

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending. The request covers an architecture proposal for iteration. It does not settle implementation, placement, staffing or timing.

**Prior art:** [Routes](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/app/routes.tsx) record an earlier Safari loading regression. [Current phone layout checks](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/tests/e2e/timeline/shell-responsive-overflow.spec.ts) are useful UI evidence. [The proposed shared Runtime](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/105-one-local-cloud-runtime/plan.md) and [hosted workspace](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/26-fully-hosted-v2/plan.md) are possible suppliers for a separately approved remote path.

**Approach:** Use the same player and phone browser first. A platform decoder could improve playback or device integration. It adds a second implementation and requires precision, audio and access parity. Keep native controls optional.

**Challenge:** Could a tiny browser surface with platform playback meet the goal? Require a specific limitation and a measurable improvement before adding another host. Independent scope critique is still due before a decision. See the [review questions](../../review/DECISIONS.md).

**Proof and limits:** A simulated viewport can prove layout. Only a physical device can establish playback, memory, suspension and access recovery. This proposal schedules neither a device run nor a deployment.

**Review rounds:** Pending. Recommend one final round, at most one total, on the integrated evidence. The trial makes no platform-level design decision.

**Run start:** Pending. No run or product changes are authorized by this draft.

## Owner decisions

- **D1.** Is the phone a product now or a portability check? Recommend only a read-only trial after A. Stop when the browser meets the declared needs. Until a decision is recorded, keep the current scope unchanged. No deadline or automatic acceptance is proposed.

## Source identities

[Reviewed revisions and evidence](../../review/SOURCES.md) identify the source snapshots and the installed-version difference. Recheck the accepted base, dependency locks and any active writers before assigning work. The snapshot is a reference, never a branch reservation.

## References

[Shared architecture](../../VISION.md) · [Existing project ownership](../../ROADMAP.md) · [Test cases](../../review/ACCEPTANCE.md)
