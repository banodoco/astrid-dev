# Inputs — Share and fork a creative app

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending. The request covers an architecture proposal for iteration. It does not settle implementation, placement, staffing or timing.

**Prior art:** [The current demo](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/examples/embed-demo/vite.config.ts#L5-L18) and [extension example](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/tools/video-editor/examples/extensions/flagship-local/index.ts) exercise host and extension APIs. [SDK governance](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/sdk/examples-governance.test.ts) tests public use. [149](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/149-composable-signals-and-modulation/tasks.md#L13-L17) has signal timing fixtures on a separate development branch. [137](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/137-predictable-timeline-archives/plan.md) is the path for separately sharing selected work.

**Approach:** A documented forkable starter is simpler than a marketplace or new package registry. A data-only configuration is easier to inspect but cannot express arbitrary new interface code. Use existing trusted packaging when code is needed.

**Challenge:** Try to deliver both variants with ordinary source templates and the existing pack manifest. Do not introduce a second package manager. Independent scope critique is still due before a decision. See the [review questions](../../review/DECISIONS.md).

**Proof and limits:** A clean local build, two interfaces, one fixture and a second author establish a narrow developer path. They do not prove safety of arbitrary code or rights to redistribute every dependency.

**Review rounds:** Pending. Recommend one intermediate round at RS1 to protect the boundary between a shareable template and private workspace state and one final round, at most two total.

**Run start:** Pending. No run or product changes are authorized by this draft.

## Owner decisions

- **D1.** Should the first fork allow untrusted downloadable code? Keep the example limited to pinned reviewed dependencies and existing trust grants. Treat general distribution and isolation as separate decisions. Until a decision is recorded, keep the current scope unchanged. No deadline or automatic acceptance is proposed.

## Source identities

[Reviewed revisions and evidence](../../review/SOURCES.md) identify the source snapshots and the installed-version difference. Recheck the accepted base, dependency locks and any active writers before assigning work. The snapshot is a reference, never a branch reservation.

## References

[Shared architecture](../../VISION.md) · [Existing project ownership](../../ROADMAP.md) · [Test cases](../../review/ACCEPTANCE.md)
