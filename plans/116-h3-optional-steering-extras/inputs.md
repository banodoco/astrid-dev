# Inputs — H3 optional steering extras

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — the optional extras of [Plan 67](../67-h3-community-steering/plan.md) become their own plan, agreed by the owner on 30 Nov 2026 in the Lead's session, after the rule that a plan has one manager ([#2030](https://github.com/banodoco/astrid-dev/issues/2030), Lead's 7287886008).

**Prior art:** none new. Every card, its sources and its alternatives are Plan 67's, moved unchanged: see [Plan 67's inputs](../67-h3-community-steering/inputs.md) (the redesigned programme of 28 Nov 2026, [#2065](https://github.com/banodoco/astrid-dev/issues/2065), the provider boundary assessment, the pack sources and pins). This plan reads that file as its own and copies nothing, so the two cannot drift.

**Approach:** keep the cards as they were and give them their own manager, branch and cut-off. Alternatives: keep one plan with two managers (rejected by the owner: a plan has one manager), or fold the extras into Plan 67's single manager and queue them behind default NKD (rejected: it serialises work that does not overlap).

**Challenge:** Not needed — the cards, their sources and their proofs are Plan 67's, moved unchanged; only the manager, branch and cut-off change, so a separate simplification review would add nothing. The one risk, two plans writing the same functions (`install_group`, `rollback_group`), is prevented by the function reservations on the H3 board: 67-U8 is the sole writer of `install_group` until its READY-PROOF.

**Proof and limits:** each card's own focused proof, CPU only, as in Plan 67. No live GPU proof is claimed. The cut-off is Wed 2 Dec 2026, 18:00Z (owner).

**Review rounds:** None of its own; the integrated review of Plans 66 and 67 reads any extra that has merged by then. A review stop only where the plan declares one (the run contract, #2396). Agreed by the Release 16 Lead under the owner's delegation, 1 Dec 2026 (#2030 7308831362).

**Run start:** Lane [h3](../../releases/16/briefs/h3.md): the brief records the owner's go, authority and limits.

## Owner decisions

- **D1 — Split Plan 67 into two plans (decided 30 Nov 2026, owner, in the Lead's session; Lead's decision 7287886008 on #2030).** A plan has one manager and cannot be split between two; the optional extras become Plan 116 with their own manager. Plan 67 keeps default NKD. Options considered: one plan with two managers, or one manager for all; recommendation and choice: two plans.
- **D2 — Cut-off (decided 30 Nov 2026, owner).** Any card not merged into `release/16/plan-116` by Wed 2 Dec 2026, 18:00Z moves to Release 17 at that moment and keeps moving on its branch.

## Source identities

- astrid-agent `release/16/plan-116`, cut from `release/16/plan-67` at `8dd45ba697fed64838a99c73506aebda646533aa` (tree `6e489d0d9c615ce72414552f2be0c4a614cb2154`; Plan 66's merged custody repair `8ed2842a` included). Landing: this plan's merged cards go into `release/16/plan-116`, which the Lead merges into `release/16/main`.
- `116-P1`'s part 1 is `task/67/67-P1` at `7cdb08244e14d2c9d779a72a54fc1234662f5d6d`; it is being joined into `release/16/plan-67` as the CS-0 base of default NKD.
- No VibeComfy branch yet; one is cut when a unit reserves VibeComfy.

## References

- [Plan 67 tasks](../67-h3-community-steering/tasks.md) and [inputs](../67-h3-community-steering/inputs.md), the source of every card.
- [H3 lane brief](../../releases/16/briefs/h3.md) and the board [#3900](https://github.com/banodoco/astrid-dev/issues/3900).
