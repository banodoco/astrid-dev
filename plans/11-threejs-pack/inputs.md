# Inputs: Three.js as a pack

[Plan](plan.md) · [Tasks](tasks.md)

**Scope decision:** Accepted — a trusted clip-type pack using the Remotion host preserves current output and existing projects while removing hard-coded Three.js coupling (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Parity goldens:** Lantern Valley stills (t00/t30/t54) and the text-plane fixture. Freeze preview and export separately with tolerance fixed up front.

## Owner decisions

The pack covers worlds and text planes, excludes the website planet, and retains `rendering.threejs` as an alias. Release 17 uses an in-repo default pack, trusted-only, and completes steps 0–4. Step 5, the poms_packs route, is conditional on step 0 confirming an installed pack can run a renderer (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)). The [plan](plan.md) records the target seam and definition of done.

## Starting code

The [scope review](evidence/2026-12-02-scope-review.md) inspected `origin/release/16/main` in each repository; its paths and observations are prior art, not frozen execution inputs. Record actual identities and retained work at setup.

| Repository | Starting branch + SHA | Retained work / donor SHAs / unpublished changes | Verified predecessor output | Candidate branch | Intended destination |
|---|---|---|---|---|---|
| Agent and App | TBD at setup | TBD at setup | TBD at setup | TBD at setup | Per release and lane rules |

## Prior art and dependencies

[Plan 06](../06-packs/plan.md) provides pack discovery, trust and transaction foundations. The [scope review](evidence/2026-12-02-scope-review.md) identifies the frozen renderer contract, existing Three.js paths and the default-pinned `astrid_motion` precedent. Step 0 resolves whether an installed pack can contribute an executable renderer; current evidence does not establish that.

Reserve specific shared host functions with Plans 13 and 83 when touched, under the shared-execution-host ruling. Plan 87's real-render check is a regression gate. Preserve stored scene references and the existing focused App and Agent checks; see the scope review for other overlaps.

## Constraints

Renderer commands run with user permissions; packs are trusted-only. Follow the [shared run contract](../../agent/shared/run-contract.md) for source identity, proof and publication limits.

**Review rounds:** R at most 1 round; total review budget 1 round. Lead default pending the owner.

**Run start:** Lane [host](../../releases/17/briefs/host.md): the brief records the owner's go, authority and limits. Cancelled by the owner on 7 Dec 2026 and removed from that lane; see [Plan 128's D5](../128-pack-renderers-assembled/inputs.md).
