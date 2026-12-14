# Steerable Motion scope and lane rehearsal

14 December 2026 · [Lane](../../briefs/steerable-motion.md) · [Qualification](../../qualification.md#steerable-motion) · [Ruling](../../../18.md#rulings)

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

Estimate 18–32 engineering days plus authorized live work. Extraction 5–8, relationship management 2–4, Retake 3–6 and reference controls 8–14 including 3–5 for the provider. This assumes a reusable App transport and a worker that can deliver the adapter and report actual application. Revisit affected estimates if either fails. No GPU or publication authority follows.

## Independent review and rehearsal

Pending independent review of the proposed split.
