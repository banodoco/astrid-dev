# Inputs — Open timeline format

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — [Owner approval](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7651951585) on 12 Dec 2026 covers the entire independent R18 build, including the demo, full profile, producer witnesses, conformance, independent review and handoff. [OCD-6](https://github.com/banodoco/astrid-dev/blob/48fb9bbd69e8fc6339f2850f0a2466ae1070e603/plans/129-open-creative-documents/evidence/ocd-6.md) records the v0 decision. D13 updates the implementation host and visibility. Product work, paid usage and publication remain outside this authority.

**Prior art:** [TimelineConfig TS/Zod](https://github.com/banodoco/timeline-schema/blob/main/typescript/src/schemas.ts), [Runtime composition](https://github.com/banodoco/astrid-runtime/blob/main/contract/schemas/shot-composition.json), [Agent show](https://github.com/banodoco/astrid-agent/blob/main/astrid/packs/timeline/cli_show.py), [cut sheets](https://github.com/banodoco/astrid-agent/blob/main/astrid/sdk/timeline_sheet.py), [fixture](https://github.com/banodoco/astrid-agent/blob/main/tests/fixtures/timeline_editing/tiny.sheet), [native authoring limits](https://github.com/banodoco/astrid-agent/blob/main/docs/timeline-authoring-capabilities.md). Current main source inspection in the conversation showed one-level nesting and partial native sheet edit coverage. [Plan 100](../100-language-independent-foundation/architecture.md#creative-domains-one-resource-contract-separate-engines) already proposes shared resources with separate engines. [Plan 126](../126-timeline-statuses/plan.md) supplies status/shot-plan direction; [Plan 37](../37-generate-time-destination/plan.md) captures generation variants/destination. Further media/3D inventory is pending. The [Astrid Video checked-in timeline and renderer examples](standard-and-tooling.md#existing-evidence-to-reuse) provide concrete prior art for optional controls, media bindings, cue-driven movement and world time; the local .astrid project was not accessible.

**Approach:** One constrained OpenTimelineIO profile, a compact editable view and one Python reference implementation behind a versioned language-neutral CLI. Reassess native bindings after benchmarks. Follow [shared ownership](end-state.md) and [the acceptance cases](acceptance.md).

**Challenge:** Reviewed — independent [lane sense check](../../releases/18/evidence/timeline-format.md) and [combined check](../../releases/19/evidence/timeline-handoff.md) accepted the prepared placement on 11 Dec 2026. Findings and dispositions are linked there. The [single RS1 round](https://github.com/banodoco/astrid-dev/issues/4084#issuecomment-7646856482) closed with HOLD and two nonblocking corrections. Both findings and the comparison are in the [accepted evidence](https://github.com/banodoco/astrid-dev/tree/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence).

**Proof and limits:** Investigation and design only. Define core and complex fixtures, exact validation/round-trip and independent-tool oracles, extension negative cases and render witness. Implementation phases require separate scope and evidence; no live CLI run or product qualification performed.

**Review rounds:** Owner agreed 12 Dec 2026. RS1 at most 1 round on portable semantics and the reuse decision, then R at most 2 rounds on the integrated plan result. Total at most 3. Planning sense checks are separate.

**Run start:** Lane [timeline-format](../../releases/18/briefs/timeline-format.md): the brief records the owner's go, authority and limits. Follow the post-RS1 Go in that brief. **Check-ins:** every 15 minutes with the shared parent. Stop on pause or closure.

**Readiness:** 2026-12-12 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and recorded review usage; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:a3830faaa34e4c73471ad6c1ff9e2af847de9edbbc9069c16f3a7870323525d5
## Owner decisions

- D1 — 2026-12-07: owner requested recording the aspiration, gap and investigation on main, then narrowed the project to the open timeline format. Direct human text editing and validation, language-neutral tool interaction and extensibility are explicit goals. Writing and other domains remain vision context only; no implementation run or release is assigned.
- D2 — Resolved 12 Dec 2026. Use a compact, editable text view of the constrained profile. Preserve intent without maintaining a parallel authoring document. Refuse lossy edits.
- D3 — Technical choices delegated to the orchestrator on 12 Dec 2026. Keep identity, follow and pin semantics portable. Leave domain-specific choices to adapters and prove both placement and resource cases.

- D4 — Approved 12 Dec 2026. See D11 for scope, repository, licenses and governance.

- D5 — 2026-12-07: the owner requires the element contract to span simple timed executable sources with no exposed custom controls and progressively richer elements with optional controls, one or more typed media slots, trajectories and specialized parameters. Preserve code/data separation and investigate common spatial/time primitives without requiring all renderers to adopt them. Exact grammar, adapter protocol and v0 support remain open. See [examples and witness scope](standard-and-tooling.md#executable-elements-progressive-capability-not-a-mandatory-framework).

- D6 — 2026-12-07: the owner wants direct raw JavaScript/Python file references, optional named variables (including no exposed variables), defaults, and resource inputs addressable by ordinary local paths or host-supplied IDs such as Astrid media IDs. Keep placement identity separate from reusable resource/implementation identity. Investigate Python-like positional/named arguments and simpler named-only alternatives. Proposed document-relative default with an explicit CLI base, typed resource resolution and a lightweight name-list-to-full-schema progression are design choices to review, not a frozen grammar or ABI. See [direct file and binding examples](standard-and-tooling.md#direct-source-files-resource-identities-and-optional-named-bindings).

- D7 — 2026-12-07: owner direction is to keep the open format as pure and small as possible while allowing anything that produces image/audio to be composed via compatible output or a generic render adapter. Independent file contributions, host-specific resource resolution, optional higher-level controls and optional Astrid/Remotion packs must not impose a required framework. The timeline remains declarative; engine computation remains external. See [design principles](design-principles.md). Output profiles, ABI, transport, core feature set and renderer support remain design decisions, not accepted implementation contracts.

- D8 — 2026-12-07: owner explicitly separated the independent open timeline format and standalone implementation from Astrid adoption and migration. Plan 129 is complete on its own independent witnesses; [Plan 130](../130-adopt-open-timeline-format/plan.md) owns the later Astrid integration, data migration and retirement of superseded paths. No product implementation or release is authorized by this planning decision.

- D9 — Proposed 2026-12-09 planning revision requested by the owner after the codebase/effort discussion: make the independent library the home of general timeline semantics shared by Astrid and other tools. Reconcile Plans 129/130/102 using the [Shared end-state and ownership](end-state.md). The 40–65 day estimate and Rust/binding recommendation are provisional author proposals, not accepted scope, implementation authorization, or measured forecasts. Preserve prior owner requirements and the independent review gate.

- **D10 — Release placement (owner, 11 Dec 2026).** The owner requested the entire independent build in Release 18 and an integration lane in Release 19. This plan belongs to [Release 18 · timeline-format](../../releases/18/briefs/timeline-format.md). Placement supersedes earlier scheduling notes only. Scope, review budget and run authority remain pending.

- **D11 — Full standalone build ([Owner approval](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7651951585), 12 Dec 2026).** Use the profile and implementation above. Start with one nested level, precise clocks, ordered picture and PCM audio, gaps, local references, inspection and guarded edits. Prove an independent six-second edit and render. Retain the complete R18 scope beyond the demo, including richer composition, alternatives, Python and JavaScript producers, external consumers and interchange loss reports.

  The owner retains ownership. The orchestrator manages technical decisions, development and verified private merges pending appointment of a permanent maintainer. Apply Apache-2.0 to original code, CC BY 4.0 to original specification prose and CC0 to original synthetic fixtures where rights permit. Preserve third-party rights. No public release, publication, paid use, product change or migration.

  The independent local Git repository `open-timeline` has `main` and `release/18/plan-129` at `1b4ed268ba7c4eb10355c07421955406f36119d2` with governance and license texts. Land reviewed changes by private PR and retain an immutable candidate for the two consumers.

- **D12 — Implementation host (owner, 12 Dec 2026).** The owner supplied a replacement repository and approved changing its visibility to Private and seeding it while empty. This supersedes the proposed destination in OCD-6. Use the repository identity recorded in the shared parent handoff. Never infer the GitHub target from the local directory name.

  Require GitHub visibility `private` before uploading. The boolean `private` can also be true for `internal`. Verify the repository identity and check all remote refs before the initial push. Preserve any existing history. Confirm both hosted branches, task and PR permissions, and passing and failing focused tests with a verified no-cost runner before enabling the implementation mapping. Keep OCD-7 waiting until those checks pass.

- **D12a — Naming direction (owner discussion, 12 Dec 2026; candidate spellings, not a final name decision).** Develop the identity of the independent open creative formats as a coherent vocabulary from an imagined alternate European computing tradition: English remains the spoken language, but German-led rational spelling reform shapes the written language. Prefer recognizable words for fundamental editable creative compositions over invented product brands, arbitrary hacker-style compression, or discipline-specific names. Preserve the full word *timeline*, not merely *time*. The desired family includes general text (not just screenplays), general audio (not just music/score), layered image/canvas composition, 3D scenes, and timelines; graphs are a possible further member.

  The earlier rational-English direction used `taimlain`, `kanvas`, `saund`, `siin`, `tekst`, `graf`. Explore the German-influenced direction consistently from sound first: `ei` for the English long-I sound, `ie` for long E, `au` for the sound in *sound*, `eu` for the sound in *point*, `k` for hard C, `ks` for X, `f` for PH, `sch` for SH, and no silent letters where they add no useful distinction. Use `e` for an unstressed vowel where appropriate; retain English consonant distinctions such as V/W and initial unvoiced S. This is a proposed English orthography influenced by German, not literal German or a complete phonetic alphabet; resolve accent variation and ambiguities pragmatically.

  | Medium | Leading candidate | Example editable document |
  | --- | --- | --- |
  | Timeline | Teimlein | `film.teimlein` |
  | Image/canvas | Kanves | `portrait.kanves` |
  | Audio/sound | Saund | `soundscape.saund` |
  | 3D scene | Sien | `world.sien` |
  | General text | Tekst | `document.tekst` |
  | Node graph (possible) | Graf | `workflow.graf` |

  Other candidate words include `miks` (mix), `imidsch` (image), `scheip` (shape) and `leier` (layer). The intended convention is a readable format name with a lowercase ASCII technical spelling that can also serve as its extension, repository/package name and CLI command wherever practical (e.g. `teimlein validate film.teimlein`). Each format should describe an editable composition, not the rendered artifact, and remain independent of Astrid. A short umbrella name or common organization can be considered later; neither is selected here.

  Carry this direction into the naming discussion for the [Release 18 timeline-format lane](../../releases/18/briefs/timeline-format.md), which currently mentions the working label `.tymelyne`. Do not treat any candidate as an approved rename: follow D13 for the implementation host and retain the current task scope, implementation paths, grammar, review gates, release placement and publication authority. Before freezing a name, check pronunciation/readability, repository and package namespace collisions, extension conflicts and relevant naming rights. Non-timeline formats remain future vision context under LS-007, not Release 18 deliverables. This owner request records a design direction only; it does not authorize a new task, repository creation, rename, product change, release landing or publication.

- **D13 — Public development and free CI (owner, 12 Dec 2026).** The owner made [banodoco/teimlein](https://github.com/banodoco/teimlein) public for free GitHub Actions. Repository ID `1494226986` identifies the approved upstream. This replaces the private visibility requirement in D12 and the private development route in OCD-6. Keep the approved profile, licenses, review limits and stewardship. The repository name leaves the format and package naming decision open.

  After [upstream PR #2](https://github.com/banodoco/teimlein/pull/2) merged, both `main` and `release/18/plan-129` pointed to [27a32cede1bb2da1ca5d5bcd91aca6e71935d995](https://github.com/banodoco/teimlein/commit/27a32cede1bb2da1ca5d5bcd91aca6e71935d995). Keep planning and progress PRs in astrid-dev.

  The dispatched [focused proof workflow](https://github.com/banodoco/teimlein/blob/27a32cede1bb2da1ca5d5bcd91aca6e71935d995/.github/workflows/focused-proof.yml) ran on standard hosted `ubuntu-24.04`. [The positive run](https://github.com/banodoco/teimlein/actions/runs/49012181741) passed `tests/test_focused_proof.py`. [The negative run](https://github.com/banodoco/teimlein/actions/runs/49012231284) failed as expected for the missing selector `tests/test_focused_proof.py::test_missing`. These checks establish the proof route only. Require a successful job on the exact contract head for OCD-7. Stop if public visibility, repository identity or free execution changes.

  Authority covers public repository development and free CI only. No paid services, package publication, release, other distribution, product changes or migration.

- **D14 — Verified development merges (owner, 12 Dec 2026).** The owner authorized the orchestrator to merge verified R18 development changes into the public `release/18/plan-129` branch of `banodoco/teimlein` only. [Governance PR #3](https://github.com/banodoco/teimlein/pull/3) records that limit. [Hosted proof](https://github.com/banodoco/teimlein/actions/runs/49013880560) passed on its exact head. Independent local verification before and after merge returned the same tree `3122e2a53a5cf1dad9162417bd450fddb572967e`. Start OCD-7 from the [verified plan tip](https://github.com/banodoco/teimlein/commit/faace5a479586a94d2af2184a4432f8df1b77c16) `faace5a479586a94d2af2184a4432f8df1b77c16`. Check the task head and combined result separately. Upstream main, publication, distribution, releases and paid use remain outside the delegation.

- **D15 — Keep editing independent of OTIO internals (12 Dec 2026).** The owner requested this planning update after the comparison. Keep D2 and [OCD-6](https://github.com/banodoco/astrid-dev/blob/48fb9bbd69e8fc6339f2850f0a2466ae1070e603/plans/129-open-creative-documents/evidence/ocd-6.md) in force for v0. Expose one set of timeline operations. Isolate OTIO conversion and its duplicated fields from ordinary editing, producers and clients. Use the existing OCD-9c demo disposition to decide how much interoperability the evidence supports and whether a native document with an OTIO adapter warrants a separate proposal. See [artifact responsibilities](end-state.md#what-a-creator-edits). This changes no wire version, filename, release scope, review budget or product authority.

## Source identities

Planning snapshot: astrid-dev main aa8032132e32741e4bf984935280e16dff256279. Source links above were inspected on main, not pinned as an integrated release tuple; before investigation record exact Runtime/Agent/App/schema and media/3D revisions, current plan states and evidence. This earlier snapshot did not identify a product branch.

## References

[Design notes](design-notes.md) · [LS-007](../../vision/gaps/LS-007-open-creative-documents.md) · [Plan 106](../106-creative-foundation-investigation/plan.md) · [Plan 100](../100-language-independent-foundation/plan.md) · [Plan 102](../102-one-timeline-engine/plan.md) · [Plan 43](../43-nonvideo-editors/plan.md).
