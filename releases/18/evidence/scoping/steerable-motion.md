# Steerable Motion scope and lane rehearsal

14 December 2026 · [Lane](../../briefs/steerable-motion.md) · [Qualification](../../qualification.md#steerable-motion) · [Ruling](../../../18.md#rulings)

See the [combined architecture review](steerable-motion-architecture.md) for the expanded authoring scope, changes and naming recommendation.

## Inspection pins

| Source | Release 17 or source main | Release 18 |
| --- | --- | --- |
| astrid-agent | `cc6087efb49bfa600beeaaff7907ee87570df1bf` | `104514d22d08c4533f7c78c0736168b990ec87d8` |
| astrid-app | `1fbfb40da6101a281aba240601195f97b09bedfa` | `b4bd88b4d09b6dc8be533cc3abe499867e829f9c` |
| Steerable-Motion | `1b18a647f70528076156d6b9867d4684bab0e148` | pack PR landing |
| poms_packs | `81dcf0b499217532140b3392b723b28575e6f7af` | pack PR landing |

These are observed remote heads on the planning date. Refresh on resume. The Agent release heads differ. Reconcile the integrated generator and shot data before cutting over. Sampled add-on and shot donors in the plan inputs are independent of these heads.

## Scope

The owner selected one Release 18 lane over two release windows. Splitting the work across existing H3, portable generation and timeline lanes would divide ownership of one installed bundle and its rollback. The current H3 lane continues to own its existing plans. This lane consumes its handoff. No change to prior holds or running assignments.

Estimate 38–67 engineering days plus authorized live work. Extraction 11–20 (includes 1–2 for [cleanup and parity](../../../../plans/141-steerable-motion-extraction/evidence/cleanup.md), 2–4 for [workflow isolation and author proof](../../../../plans/141-steerable-motion-extraction/evidence/vibecomfy.md), 1–2 for NKD and Dials source changes and 2–4 for retiring the old namespace, reorganizing the source and coordinating add-on migration), relationships and independent authoring 12–20 including 2–3 for staging bundled sources, 2–3 for the production selection transaction and 3–5 for [Runtime and App integration](steerable-motion-readiness.md#settings), Retake 3–6 and reference controls 12–21 including 3–5 for RAMP and 4–7 for the blend and remaining defaults. See the [subpack amendment](steerable-motion-subpacks.md) for proof and scope. This assumes reuse of the authenticated Runtime connection and a worker that can deliver the adapter and report actual application. Revisit affected estimates if either fails. No GPU or publication authority follows.

## Independent review and rehearsal

**ACCEPT for prepared scope only.** An independent read-only reviewer compared the [proposal](https://github.com/banodoco/astrid-dev/commit/a112df72540dd9b21cf3cace5376e704706d0a94) with [main at intake](https://github.com/banodoco/astrid-dev/commit/a55244eb2cfe9bddd24926541ae2fd0878574fc7). No blocking findings. All three nonblocking findings were adopted.

1. **Nonblocking · recipe ownership.** [126 R18-TAGS](../../../../plans/126-timeline-statuses/tasks.md) still targets the donor recipe and template paths. Record the EX-1 move and rebase owner at R18-0. Plan 126 keeps its broader proof. SM-7 now replays tag fill and missing-tag refusal.
2. **Nonblocking · individual decline.** [CLI confirmation](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/cli_manage.py#L339-L363) covers a group and [transaction skips](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/transaction.py#L1521-L1529) reflect removals. Check for an independent first-install decline before PK-2 and PK-3. Test an upgrade after choosing NKD while declining RAMP. Estimate any missing operation separately.
3. **Nonblocking · avoid a false wait.** PK-4 uses PK-1's caller fixture. Only the lane demonstration requires real Retake. RT-3 can use PK-1 without waiting for PK-4.

**Rehearsal.** Withhold the integrated H3 donor. After activation and reconciliation EX-2, EX-9, PK-1, RT-1/2 on recorded inputs and SM-4 remain available. EX-1 waits for the donor. Remove a worker and SM-3 and live proofs wait. Remove the App transport and PK-3 waits. Change the EX-5 pin and repeat the installed PK-4, RT-3 and SM-10 checks. Plan 47 retains installer fixtures, 107 retains pass behavior and 126 retains shot semantics.

**Counterexample.** Two independent passing default snapshots could restore embedded Retake or lose opt-outs. Serialize the manifest changes, regenerate from one combined tree, and have the orchestrator compare clean and upgraded installs on that exact candidate. Check direct and Retake results after duplicate-media reorder, independent audio edits and removal. Withhold unverified live results and the RAMP default. A scope cut remains an owner decision.

These checks rehearse the written plan. Product testing and launch remain outstanding.

## Identity amendment

The original review preceded the owner's decision to retire the old identity. An isolated metadata check with Agent's validator and the donor manifest renamed to `steerable_motion` with trial API 2.0 accepted both the new ID alone and the new ID with the old ID present. The old duplicate-ID check therefore cannot protect the cutover. Reject simultaneous selectable hosts before activation.

The NKD, Experiments and Dials dependency fixtures failed with `missing_dep` against the new host until retargeted. A synthetic staged contribution passed under `steerable_motion.provider` and failed as an unknown point under `h3_av.provider`. Discovery accepted an explicit pack root named `steerable_motion`. These probes exercise metadata and discovery only. EX-7 and EX-4 must verify full provider admission, upgrades, collisions and rollback. Direct discovery of the same fixture in a checkout called `Steerable-Motion` failed the directory-name check. Staging that root as `steerable_motion` succeeded. The [installer](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/transaction.py#L1486-L1506) stages by pack ID. A pinned root install remains a required EX-3 check.

**Amendment review — ACCEPT for scope.** The independent reviewer compared [the revised layout](https://github.com/banodoco/astrid-dev/commit/1e20a81e888b88727eac5bae61c6a2f1e8c1269f) with [the first lane proposal](https://github.com/banodoco/astrid-dev/commit/767d239b333095417fb749b90532ebe084a4fbed) and confirmed EX-3 and EX-7 can run separately before EX-4. All three nonblocking findings were adopted.

1. EX-3 now names the pinned repository root and compares its installed identity to the distribution copy.
2. EX-5 and SM-10 now re-pin the group as a unit, comparing migrated NKD and unchanged unrelated subtree digests.
3. EX-1 and EX-7 explicitly cover the [old point predicate](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/contributions.py#L523), renamed workflow assets and [source provenance](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/generation.py#L124). Historical provenance remains immutable.
