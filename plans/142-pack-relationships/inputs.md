# Inputs — Pack relationships

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — On 14 December 2026 the owner requested the four projects in one Release 18 lane. See [Rulings](../../releases/18.md#rulings). Scope covers relationships, discovery and selection across App and CLI. Execution remains on hold.

**Prior art:** Agent [owner validation](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/pack_validation.py#L546-L565) checks a contribution against its point and direct dependency. A controlled fixture targeting two hosts passed with both dependencies and failed with one omitted. Sibling manifests were discovered. An inner manifest required an explicit root. [Default selection](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/defaults.py#L70-L108) uses pins and removal history. [CLI consent](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/cli_manage.py#L339-L365) shows selected and skipped companions before confirming the staged group.

**Approach:** Derive grouping from the admitted inventory and show preview data separately. A direct dependency alone cannot distinguish a caller from a provider. A folder hierarchy would misrepresent a toolkit serving two hosts. Publish small author examples for both relationships and use the same transaction for both clients. Keep the existing default policy and source of truth for opt-outs.

**Challenge:** Reviewed — [Combined architecture review](../../releases/18/evidence/scoping/steerable-motion-architecture.md) covers the amended scope. [Lane review](../../releases/18/evidence/scoping/steerable-motion.md) covers scope overlap and the App handoff. PK-8 covers first-install decline and persistence. PK-9 covers the missing client transport.

**Proof and limits:** The App [editor manager](https://github.com/banodoco/astrid-app/blob/376b69d175e9d609934237f5e747a1fed4a0a9e0/src/tools/video-editor/components/ExtensionManager/ExtensionManager.tsx#L1-L10) only manages supplied packages. [Settings](https://github.com/banodoco/astrid-app/blob/376b69d175e9d609934237f5e747a1fed4a0a9e0/src/shared/components/SettingsModal/sections/ExtensionsSection.tsx#L1458-L1483) offers a trusted local install. Neither proves Agent pack transaction support. Demand a real Agent transaction and a reload of installed state before claiming App install parity. Never route external packs through the local test loader.

**Review rounds:** Agreed by the owner on 14 Dec 2026 ([ruling](../../releases/18.md#rulings)). R at most 1 round on consent across clients, failure recovery and independent authoring.

**Run start:** Lane [steerable-motion](../../releases/18/briefs/steerable-motion.md): the brief records the owner's go, authority and limits. **Check-ins:** hourly after activation until plan completion or hold.

**Readiness:** 2026-12-16 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:77d2bfc2c66c4af5b022bd0a62c52abbbc3365488eb5c92cb1d71b67a84f0eea
## Owner decisions

- 14 December 2026 · [Owner, Release 18](../../releases/18.md#rulings) · Include public discovery, optional feature requirements, point documentation, install and removal semantics and independent author proof. Planning estimate includes 2–4 days for management, 2–3 for describing and querying supported operations and 1–2 for author materials and the independent exercise, plus an estimated 2–3 for persisting choices through the existing production installer. Add 3–5 days for the [missing Settings connection](../../releases/18/evidence/scoping/steerable-motion-readiness.md#settings), subject to reuse of the existing authenticated channel. Confirm the Runtime producer with the Lead before PK-9. Add 2–3 days for PK-10, the [bundled source amendment](../../releases/18/evidence/scoping/steerable-motion-subpacks.md), including direct, local and release parity.

## Source identities

Agent `cc6087efb49bfa600beeaaff7907ee87570df1bf` and App `376b69d175e9d609934237f5e747a1fed4a0a9e0` above are inspection snapshots. Record actual `release/18/main` bases, retained changes, transaction operation and client transport in R18-0. Target `release/18/plan-142` in astrid-agent, astrid-runtime and astrid-app for Lead integration into each release line. Pin Plan 141's landed host and NKD release manifest at the installed check. No product branch or source replacement is authorized here.

## References

[Point metadata](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/extensions/model.py#L79-L98) includes schema, optional documentation, harness and template. [H3 capabilities and intent](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/generation.py#L329-L389) already distinguish executable operations from human guidance. Reuse those surfaces. A compatibility probe accepted a Retake fixture requiring both host and provider, rejected a missing provider and caught a cycle. These checks cover installation metadata only.

[Plan 47 installer fixtures](../47-pack-stress-tests/tasks.md) · [Plan 116 provider scope](../116-h3-optional-steering-extras/plan.md) · [H3 default and dependency](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/pack.yaml#L27-L31) · [Extension use case #4790](https://github.com/banodoco/astrid-dev/issues/4790)
