# Inputs — One safe way for packs to save their data

[Plan](plan.md) · [Design](design.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — on 31 December 2026, in the Plan 156 session, the owner asked for [this project](https://github.com/banodoco/astrid-dev/pull/6744), usable by other packs and one "that includes migrating our recorder pack as well". That accepts the outcome, not a start; see [D1](#owner-decisions) to [D3](#owner-decisions).

**Prior art:** Traced on 31 December 2026 in Plan 156's joined local branches, which build on the published [astrid-agent `b05c2da4`](https://github.com/banodoco/astrid-agent/commit/b05c2da457c85a5f41f6a4a382f7276372abcb7c) and [astrid-app `64349443`](https://github.com/banodoco/astrid-app/commit/6434944389d3bbd1cdb0379b6f501769382757d2); [design.md](design.md#1-what-exists) has the table.

- Three packs hand-write versioned saves: the Recorder, the pack starter and World Explorer. Their rules differ, and only the Recorder recognises its own save after a lost reply.
- The Recorder's review on 30 December 2026 found ways to lose or overwrite an edit. The fixes and their tests are the behaviour this plan keeps.
- The App has another serialized writer, `useStrokePersistence.ts`, which stops on any failure. It is not pack code and is left alone.
- Plan 57 already treats a revision as opaque and requires an expected version on every row change. Plan 139 IP-2 covers the Python records layer.
- Open source: collaborative-editing libraries such as Yjs and Automerge merge without asking, need their own stored history, and would replace the document format. The need here is to ask a person on a real clash. **Not searched further;** SV-1 may borrow test ideas, not a dependency.

**Approach:** Move proven code into the SDK and check it against three users. Rejected:

- *Leave it to each pack:* every new pack would repeat the mistakes the review found.
- *A set of declared collections with filters and links:* a second storage system beside Plan 57.
- *Wait for Plan 57:* 58 to 75 engineering days, and small packs will stay on documents anyway.
- *One automatic merge for everything:* it would silently change what a pack means.
- *Copyable example code only:* fixes would not reach packs already made.

**Challenge:** Reviewed — an earlier [platform judgment](evidence/platform-judgment.md) returned HOLD on a larger proposal and recommended this narrow piece. A separate [check of this plan](https://github.com/banodoco/astrid-dev/blob/471144f71cf9d8b05619529acbbead09ddbb59d2/plans/158-shared-pack-saving/evidence/sense-check.md) returned HOLD with seven blocking findings. All eight findings are applied; the changed plan has not been reviewed again.

**Proof and limits:** Completion is in [plan.md](plan.md#completion). The size of the saving is an estimate: 350 to 600 fewer lines in the Recorder, before counting what the SDK gains. The stand-in store shows that the interface does not depend on whole documents, not that SQLite or Plan 57's design works. Hosted Astrid is not covered.

**Review rounds:** Pending — Recommended: one review at the end, `R`, at most 1 round, because every later pack will copy this. No review stop: the check after SV-7 is a stop on evidence, not a review. Next: the owner confirms.

**Run start:** Pending — No run is authorized. Next: the owner starts it once Plan 156 has landed.

## Owner decisions

- **D1: Start.** Options: (a) start as soon as Plan 156's Recorder, takes and starter have landed in a release branch; (b) wait for a later release. Recommended: (a). No default; it needs the owner's go.
- **D2: Reviews.** Options: (a) one at the end; (b) none. Recommended: (a). No default; it needs the owner's answer.
- **D3: World Explorer.** Options: (a) move it too, about half a day, as proof that the shared part fits an unrelated pack; (b) leave it. Recommended: (a). Default (a) when the owner starts the run.

## Source identities

- astrid-agent `a6d8607c1` and astrid-app `31220844b` are local Plan 156 joins, read for evidence only and not published.
- Base for the work: the release branch, once it holds Plan 156's Recorder, takes and starter. The published Plan 156 branches do not hold all of it yet. Record the exact commits at the start.
- Overlap: Plan 145 TH-3 moves `explorer/library.ts` to the `threejs_worlds` pack. Wait for it, and change the file at its new path. Plan 139 IP-2 works on the Python side and does not overlap.
- astrid-runtime: read only; no change planned.

## References

- [Platform judgment](evidence/platform-judgment.md) and [plan check](evidence/sense-check.md), 31 December 2026
- [Card check](evidence/card-check.md)
- [Plan 57 design](../57-pack-database-extensions/design.md), sections 3 and 8
- [Plan 156 design](../156-recorder-and-pack-kit/design.md), sections 2 to 4
