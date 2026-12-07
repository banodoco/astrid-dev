# Inputs — Open creative document formats — architecture and design

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Owner requested creation and landing of the aspiration, gap and investigation project in the 2026-12-07 design conversation: “Cool, could you please create that? Oh then, and then push that to main please”. Conversation is not a public source URL; this is a record of the instruction, not authorization to run or implement the investigation. Detailed design remains open.

**Prior art:** [TimelineConfig TS/Zod](https://github.com/banodoco/timeline-schema/blob/main/typescript/src/schemas.ts), [Runtime composition](https://github.com/banodoco/astrid-runtime/blob/main/contract/schemas/shot-composition.json), [Agent show](https://github.com/banodoco/astrid-agent/blob/main/astrid/packs/timeline/cli_show.py), [cut sheets](https://github.com/banodoco/astrid-agent/blob/main/astrid/sdk/timeline_sheet.py), [fixture](https://github.com/banodoco/astrid-agent/blob/main/tests/fixtures/timeline_editing/tiny.sheet), [native authoring limits](https://github.com/banodoco/astrid-agent/blob/main/docs/timeline-authoring-capabilities.md). Current main source inspection in the conversation showed one-level nesting and partial native sheet edit coverage. [Plan 100](../100-language-independent-foundation/architecture.md#creative-domains-one-resource-contract-separate-engines) already proposes shared resources with separate engines. [Plan 126](../126-timeline-statuses/plan.md) supplies status/shot-plan direction; [Plan 37](../37-generate-time-destination/plan.md) captures generation variants/destination. Further media/3D inventory is pending.

**Approach:** Compare keeping current projections, adding complete structured interchange plus text views, and lossless text serialization; avoid a competing document store. Prefer established shared resource semantics and separate domain contracts; test alternatives with timeline and writing examples. [Design notes](design-notes.md) capture the discussion.

**Challenge:** Pending — independent critique required before scope is ready to run; assess whether this is better as a bounded Plan 106 contribution and whether LS-007 remains distinct. No independent review claimed.

**Proof and limits:** Design-only deliverable with pinned source evidence, example fixtures, semantic round-trip and independent tool witness designs; no live CLI run or product qualification was performed in this conversation.

**Review rounds:** Pending — recommend one independent scope challenge and one final decision-pack review; limits to be agreed before dispatch.

**Run start:** Pending — no run authorized. Next: review scope, pin sources and obtain separate Dev-only investigation authorization.

## Owner decisions

- D1 — 2026-12-07: owner requested recording the proposed vision, gap and investigation on main, not starting implementation. Writing is context and a contrasting design case, not a request to build a writing product.
- D2 — Open: whether text is the primary interchange representation or a complete view of a structured format. Recommend testing both before choosing.
- D3 — Open: how much common variant behavior belongs in shared contracts versus domain implementations. Recommend minimizing shared assumptions and proving resource and placement cases.

## Source identities

Planning snapshot: astrid-dev main aa8032132e32741e4bf984935280e16dff256279. Source links above were inspected on main, not pinned as an integrated release tuple; before investigation record exact Runtime/Agent/App/schema and media/3D revisions, current plan states and evidence. No product branch or release assigned.

## References

[Design notes](design-notes.md) · [LS-007](../../vision/gaps/LS-007-open-creative-documents.md) · [Plan 106](../106-creative-foundation-investigation/plan.md) · [Plan 100](../100-language-independent-foundation/plan.md) · [Plan 102](../102-one-timeline-engine/plan.md) · [Plan 43](../43-nonvideo-editors/plan.md).
