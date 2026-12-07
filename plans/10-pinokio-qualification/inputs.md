# Inputs: Pinokio qualification

> **Release 17 scope locked:** Owner decisions below supersede conflicting historical proposals and task cards.

[Plan](plan.md) · [Tasks](tasks.md)

**Scope decision:** Accepted — safe recovery under Pinokio’s actual engine behavior, with qualification proportionate to each OS (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Challenge:** Reviewed — [scope review](./evidence/2026-12-02-scope-review.md).

## Owner decisions

- **D1:** Astrid’s own Stop refuses while busy; safe-when-killed recovery replaces an engine veto promise. Record the veto limit; an upstream proposal is later and through the owner’s contact.
- **D2:** Drop PIN-3; build no separate custody provider here.
- **D3:** Full Linux coverage; Mac and Windows hosted rows and owner hand checks are must; their fully-local CI rows are should, slipping to Release 18 first.
- **D4:** `astrid-pinokio/main` ships immediately. Land launcher changes on `release/17/plan-10`, fast-forward `main` only at publication, and have Plan 31 record the exact SHA.
- **D5:** State the Pinokio version tested on the owner’s machines.

All decided as recommended (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Run start:** Pending — deferred to provisional Release 18 (owner, 2 Dec 2026); no new dispatch. Next: scope that release, reconcile the exact prior proof and existing branches, record its lane and owner launch. Earlier scope/launch records are design history, not current Release 17 authority.

## Starting code

These are historical observations from the source audit recorded 4 Nov 2026, not live execution bases. Re-resolve all identities at PIN-0.

| Repository | Recorded base / observations | Retained work / donor status | Candidate and destination |
|---|---|---|---|
| `banodoco/astrid-pinokio` (`https://github.com/banodoco/astrid-pinokio`) | Clean checkout `f8f1077eea22a729f7fe68b88acc1e4963495e18`, local `ci-smoke`, upstream `origin/codex/astrid-updater-only-20261028-pinokio`. Observed refs: `origin/main` `bbba620`; `origin/codex/astrid-updater-integration-20261028-pinokio` `34d6416`; `origin/codex/tst-pinokio-20261028` `1df7e67`; `origin/feat/pinokio` `5cea465`. | Checkout is evidence only; none of these branches is authorized as a donor. Compare chosen base with Task L environment work and retained donor heads; historical reports do not prove changes exist at `f8f1077`. | Candidate branch: `release/17/plan-10`; `main` fast-forwards only at publication. Resolve current repository and base identities before mutation. |

If composed into the Astrid product tuple, freeze then-current reviewed Agent, Runtime, and App pins. Completing Packs is not a dependency. Task L came from a separate `astrid-pinokio` checkout; its interface and validation documents are requirements/reference, not proof on this checkout.

## References and evidence

| Source | What it establishes | Identity or link | Limits |
|---|---|---|---|
| Task L interface and validation documents | Focused launcher/lifecycle contract and eventual 12 native checks | Separate historical `astrid-pinokio` checkout | Its tests/CI do not prove this checkout. At the recorded audit, `ci_journey.py` raised for non-direct modes and `journey_fully_local.py` was not wired into the workflow. Known render-smoke omission, manual-only fully-local journey, and upstream diagnostics hint are revisited only when a changed boundary or qualification owner selects them. |
| M4-4a Pinokio engine research | Internal request/event boundary | `pinokiocomputer/pterm@5be43718701c448b43daf0ce51d8935f170065bb`; `pinokiocomputer/pinokiod@add4a674ad1ba95bb62ec427fce519fe5bf0e9bf` | Queued acceptance is not settlement; disconnect or exit code zero is not success. No general terminal task readback is evidenced. Does not establish deployed version or supported action-engine invocation surface. |
| M4-6 historical Agent implementation | Source-backed, fail-closed provider report | Commit `98fc9af5752216ba298e34daa094435f8117a3b6`, on branch based on `64e18fb6b6812e04732f0bedd75e6e0f251ee6a9`; separate observer commit `4e60a4b249ddd4a4d2478ad3637127158a94aefc` | Not a reusable product release, authorization path, or proof current Q/Agent interfaces match. Reconcile with current owners/heads. Historical provider had no success-producing authorization path. |
| Plan 07 | Predecessor launcher and gate | [Plan 07](../07-pinokio/plan.md) | Start only after Plan 07 is done and from its verified launcher/gate. |

## Constraints

Native Stop/Quit refusal veto remains unproven. Adapter-side lifecycle ordering, fake kernel tests, POSIX child fixtures, and pinned historical engine source cannot establish deployed veto behavior. Historical local paths in copied material are sanitized; these references are not current evidence.


## Historical Release 16 scope reconciliation (25 November 2026)

Superseded where it conflicts with the Release 17 decisions above.

This is a proposed scoping amendment from [SYN-01](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md); scope, execution and publication remain subject to the existing independent reviews and owner decisions. Existing task progress, accepted decisions and historical evidence remain unchanged. Where historical sequencing differs, the following describes the proposed R16 task-level sequencing; it does not change existing delivery authority.

record exact supported deployed engine/version/action API, action/session/incarnation identity, authenticated custody and loss-detecting observation; name concrete NEEDS if Stop/Quit cannot veto or settle an owned live task. Capture feasibility before committing the whole implementation estimate. Existing engine authority is not inferred from a custom stop script.

**Review rounds:** R at most 1 round; total review budget 1 round. Lead default pending the owner.
