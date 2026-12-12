# OCD-6 — Record the v0 decision

12 Dec 2026 · [Tasks](../tasks.md) · [Inputs](../inputs.md#owner-decisions) · [Lane brief](../../../releases/18/briefs/timeline-format.md) · [Acceptance](../acceptance.md#café-twice)

This record freezes the v0 representation, implementation and proof route for the independent build. It implements nothing. Test paths and CLI names below are intended contracts for OCD-7 onward; none exists yet. The six-second demo (OCD-9c) proves the small contract; it does not close the full standalone scope through OCD-12. No second RS1 is started, no scope is cut, and nothing is published by this record.

## Decision summary

- **Authoritative model:** one constrained OpenTimelineIO (OTIO) profile. A document is a versioned `SerializableCollection`: one `Timeline` film plus one `Stack` body per definition revision, with profile rules in typed `metadata.p` fields and a movable default per definition. Stock OTIO opens the file; only the profile reader resolves pins, defaults, members and conflicts.
- **One editable view:** one compact text view of that profile is the hand-editing surface. It carries the same selectors and facts once; it is not a parallel authoring document. The profile writer constructs OTIO ranges and rates; the profile checker verifies them. A view edit that cannot round-trip without inventing or discarding facts is refused, with a loss report on interchange.
- **Implementation route:** one Python reference implementation behind a versioned, language-neutral batch CLI. Python and TypeScript consumers call the same operation contract; neither reimplements editing or clock rules. Native bindings, a retained process and browser/WASM execution are deferred until measured (OCD-9).
- **Semantics frozen here:** portable identity, follow/pin precedence, digest checks and publication snapshots (OCD-3 R1–R12); rational half-open clocks composed before rounding (OCD-2, OCD-5); atomic guarded batches with scoped diagnostics; preservation-or-refusal for unknown data; no producer execution on read paths (OCD-4).
- **Scope retained in full:** D11 start set (one nested level, precise clocks, ordered picture and PCM audio, gaps, local references, inspection, guarded edits, six-second edit-and-render proof) plus richer composition, alternatives, Python and JavaScript producers, external consumers and interchange loss reports through independent review (R) and handoff (OCD-12).

## Authority trace

| Approved input | Settled by accepted evidence at `232950d85325708da30928fe3ff0ba5584982691` | Decision recorded here |
| --- | --- | --- |
| D2 — compact editable text view; preserve intent; refuse lossy edits | [OCD-2a](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-2a.md) (sheet refusal, OTIO native trim, unchecked sketch) and [OCD-5](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-5.md) (fresh-reader trial) | One editable text view over the profile; lossy rewrites refused |
| D3 — orchestrator decides technical choices; portable identity, follow and pin; adapter-owned domain choices | [OCD-2](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-2.md), [OCD-3](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-3.md) (R1–R12, Maps 1–4) and [OCD-4](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-4.md) (producer boundary) | R1–R12 precedence, per-family scope and adapter capability diagnostics adopted as v0 semantics |
| D4 — approved; scope, repository, licences and governance in D11 | [Inputs D11](../inputs.md#owner-decisions) and the lane brief Go (12 Dec 2026) | Full standalone build in the intended private repository under D11 rights and governance; see below |
| D11 — full R18 build from the D2 profile; demo first, full scope retained; private `banodoco/open-timeline`; verify before dispatch | [OCD-1](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-1.md) (pins, legacy clocks, RS1.1/RS1.2), [OCD-5a](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-5a.md) (OTIO profile vs editable JSON) | Constrained OTIO profile preferred; hosted verification gates OCD-7 dispatch |

Accepted records read for this decision (immutable SHA `232950d85325708da30928fe3ff0ba5584982691`):

- [OCD-1 — baseline, pins, legacy timing and test inventory including RS1.1/RS1.2 corrections](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-1.md)
- [OCD-2 — expected Café twice edits, clocks and failure codes](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-2.md)
- [OCD-3 — asset, placement and composition-alternative rules R1–R12](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-3.md)
- [OCD-4 — producer declaration, admission and response checks](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-4.md)
- [OCD-2a — three-representation comparison on Café twice](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-2a.md)
- [OCD-5 — fresh-reader trial, timing probes, payload costs and batch requirements](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-5.md)
- [OCD-5a — constrained OTIO profile vs editable JSON head-to-head](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-5a.md)

## Alternatives considered

| Alternative | Evidence | Disposition |
| --- | --- | --- |
| Reuse the Astrid sheet/SDK as the standalone format | OCD-2a: occurrence trim refused (`CommandError`); hold workaround kept `to` 4.0 and slot end, so window and hold disagreed; sheet text hid note, opaque data and revision. OCD-1: reopening needs the retained bundle. | Rejected as the standalone authority. Product commands stay in Astrid (Release 19); portable previews issue no receipt. |
| Stock OTIO plus conventions, with no profile checker | OCD-2a/OCD-5: trim and `Gap` native, but divergent `cafe@7` bodies, duplicate use IDs and out-of-range trims reloaded silently; shared-reference identity lost at serialisation. | Rejected. Conventions without checks cannot carry pin, conflict or stale refusal. |
| Editable JSON as the authoritative document | OCD-5a: both arms passed pin/trim/advance with two logical changes per step and zero extra revision copies; final file 881 bytes vs OTIO 14,880, combined median 47.434 ms vs 185.671 ms, one rate literal per clock vs 7–11 extra OTIO rate locations. | Not chosen as authority. OTIO stores the film and each revision once and met RS1's reuse condition. JSON clock simplicity is carried into the text-view design; raw JSON hand-editing is not a supported authoring path. |
| New custom grammar or engine chosen now | OCD-2/OCD-3/OCD-4 leave surface syntax open; OCD-5a settles no grammar or engine. | Deferred to OCD-7 (contract) and OCD-8 (view). This record fixes semantics, boundaries and proof, not punctuation. |
| Native bindings (Rust/PyO3, Node, WASM) or retained process first | OCD-5: no binding, browser startup, build size or speed was measured; batch CLI saving measured only for Café inspections. | Deferred. v0 ships one Python reference implementation behind the batch CLI; OCD-9 measures retained-process and binding options before any choice. |

## Operational semantics

### Identity, revision, member, digest, snapshot

Source, definition, placement (use), resolved asset and rendered output stay separate (OCD-2). A placement refers to a definition; it never copies it. A display name never selects: resolving `Café` returns both uses (`picture/u1`, `picture/u2`) with ranges, and a name-only write is `AMBIGUOUS_TARGET`.

Four recorded things must not be conflated (OCD-3): a **locator** (document-relative file path or opaque managed ID) finds candidate bytes; an **asset digest pin** (`sha256:` over one member's bytes) verifies them; a **definition revision** selects recorded structure and references; a **publication snapshot** freezes per-placement definition revision, family, member, digest and selection source at publication. Fixing a revision does not freeze floating bytes behind it; a snapshot records digests and locators but supplies no bytes. Reopening a publication uses its snapshot and ignores working defaults and pins; absent bytes are `UNRESOLVED`, mismatched bytes are `DIGEST_MISMATCH`, with no fall-forward in either case.

Selection precedence per placement and family is OCD-3 R2, first present wins and failure never falls through: `local-pin` > `local-selection` > `composition-selection` (recorded in the selected definition revision) > `document-selection` > `family-default`. Trim, offset, position and gain select no member and never insulate identity. Every admitted resolution reports placement, family, member, digest or none, selection source, status and basis revision, so a reader can answer “why this asset?” (R12). Conflicts at one scope are `CONFLICTING_SELECTION`, refused whole (R7). Absolute paths are invalid in the portable profile; file locators resolve against the document base, never the working directory (R3, R11). A claimed asset digest pin without a digest is `MISSING_DIGEST`: the placement stays `UNRESOLVED`, publication and complete render of that placement are refused, and parse/inspect/format still work (R5). Missing targets are `UNRESOLVED` with cause; a required unresolved placement refuses a complete render rather than being omitted (R6). Alternatives must match role and supply the requested source range or fail `RANGE_EXCEEDS_MEMBER`; nothing is clamped (R9).

Café twice anchors every rule: definition `cafe` revision 7, plate A frames [0,96), both uses enter at source 24 at 1×. Before: `u1` [0,72) source [24,96), `u2` [72,144) source [24,96), score [0,144) = 288,000 samples per channel. Trim `u2` only: [72,132) source [24,84), black gap [132,144); frames 71/72/131/132 read source 95, 24, 83, black. Pin `u1` to revision 7 member A, advance the default to revision 8 member B: `u1` stays A [24,96), `u2` follows to B [24,84); `u2` alone carries note `two visits` and opaque `vendor.extra` `{"k":[0,false,"é"]}` throughout (OCD-5a).

### Unique revision keys, including identical copies

Definitions are indexed by `(definition, revision)` before any use resolves. The key must be unique. Two bodies under one key are refused before resolution, whatever their content: differing bodies are `DEFINITION_CONFLICT` naming both paths and values; an exact repeat of the same body is still refused (trial JSON validator: `DUPLICATE_ID`; OTIO profile: `DEFINITION_CONFLICT`) and is distinguished in the diagnostic from a conflict, but never silently deduplicated or resolved by order. Duplicate use IDs in one parent are `DUPLICATE_ID`. A cycle in nested references is `REFERENCE_CYCLE`. No winner is chosen by position.

### Unknown data: preserve or refuse

Unknown optional data is preserved on rewrite or the edit is refused before rewriting (`PRESERVATION_REQUIRED`, OCD-2; OCD-4 read step). Inspection may succeed with unknown data present. An unknown *required* feature permits inspection but blocks full validation and rendering (`UNSUPPORTED_EFFECT` / `UNSUPPORTED_PRODUCER` at capability check); the declaration stays in the document. Interchange export that cannot carry profile facts reports each loss explicitly and is never labelled editable or lossless (OCD-11a matrix: exact, requires convention, export only, refused). A flattened export is never an editable document.

### Clocks and reversed bounds

Portable clocks use zero-based half-open intervals and exact rational seconds and rates. Compose `in-point + (parent time − placement start) × speed` through ancestors, intersect coverage, then quantise each shared absolute boundary once (nearest, ties toward later time; PCM samples likewise; numbered media take the floor of the mapped source frame at each active frame start, anchored to the quantised placement start). One hundred single-frame increments equal one 100-frame move. Authored, output and padded lengths stay separate; draft and guide content never extends output. Effective status is the first explicit value on clip, track, shot, else `output`; only output contributors render.

Reversed or invalid time is rejected by the portable profile as `INVALID_TIME` before any division or rounding, in all cases. This deliberately differs from both pinned legacy behaviours (OCD-1 as corrected by RS1.2; OCD-5 probes). At 24 fps with `at` 0, `from` 1, `to` 0:

| Behaviour | Without numeric `hold` | With `hold` 1 |
| --- | --- | --- |
| Portable v0 (this record) | `INVALID_TIME` | `INVALID_TIME` |
| Agent Python mirror `clip_end_frame` at `3bff5f5` | `ValueError` (reversed checked only without `hold`) | End frame 24 |
| Standalone TS 0.0.6 `getClipDurationInFrames` at `67b8aa3` | 1 frame | 24 frames |

Portable validation also rejects nonpositive speed and negative hold as `INVALID_TIME`. In the OCD-5 probes for speed zero with hold 4 and hold −1, Python raised `ValueError` and TS 0.0.6 returned Infinity and 1 respectively. Legacy clocks are preserved on import and changed endpoints are reported; a publication is never silently reinterpreted. App consumes composition 0.0.19, so no App behaviour follows from the 0.0.6 pin.

### Guarded batch edits and diagnostics

Edits run as one versioned batch against an immutable basis with profile, clock policy, dependency snapshot, ordered requests with stable IDs, and expected reads (OCD-5). The response echoes basis and request ID and returns outcome, scoped changed IDs, proposed patch or normalised result, diagnostics and omissions; rationals travel as integer-string numerator and denominator with explicit units; absent, null, zero, false and empty stay distinct. A preview issues no receipt and leaves the input untouched. Checks run against the inspected basis: a stale target is `STALE_BASIS` preserving the newer value; an invalid later operation (`INVALID_RANGE` or `MISSING_MEDIA`) refuses the whole batch with no partial write. Each diagnostic names stage, stable code, operation index, use path, field or span, expected and actual values, choices and remedy. A direct hand edit and the equivalent CLI batch must produce the same normalised diff on reopening.

## Conformance boundaries and profile limitations

Conformance is claimed per capability, never as one label (OCD-4): **reader** (parse profile and view without execution), **editor** (preserve-or-refuse rewrites, guarded atomic batches), **validator** (structural, semantic, resource and capability stages reported separately), **renderer** (declared profile subset with exact coverage checks). A reader without a producer still inspects and formats; it reports inability to render completely.

The OTIO profile inherits stock limits that the checker must close (OCD-2a, OCD-5a): stock OTIO has no shared-definition identity, digest pin, basis/stale guard or ambiguous-name refusal, so divergent bodies, duplicate IDs and over-range trims load silently without the profile; serialisation duplicates media-reference objects, so shared identity is the indexed `(definition, revision)` key, never object identity; repeated `RationalTime` rate literals (7, 7, 9, 11 extra locations across the OCD-5a stages) must be constructed by the writer and verified by the profile, since a raw clock edit must keep them consistent; black output for a `Gap` holds only for the sole picture layer in the profiled sequential track; stock readers see clips and the gap but cannot infer pin-vs-follow, selected body, black fill or conflict policy. The sampled install offered `otio_json` only; AAF/EDL/XML behaviour is unclaimed until OCD-11a proves it. Profile-specific claims therefore name the OTIO version pinned at OCD-7 and carry a loss report for every fact stock OTIO cannot represent natively.

## Producer safety and validation

Opening, parsing, inspecting, searching, formatting, editing and validating never import, probe, install, fetch or execute referenced code and never resolve media (OCD-3 R1, OCD-4). Resolution and invocation happen only in an explicitly admitted context (named resolve query, render, publish, export). Admission resolves document-relative paths from the declaring document or explicit base and managed IDs through their named resolver with no path fallback, rejects escapes including symlinks outside the authorised root, and verifies kind, grant, immutable revision and digest for code, dependencies and inputs. A reference grants no execution, filesystem or network rights; denial launches nothing and writes nothing (`EXECUTION_DENIED`).

Producer requirements stay declarative data (OCD-4): identity with separate implementation, input and output identities; independently versioned envelope, type and adapter requirements with no inference from suffix or newer version; typed implementation reference, entry, dependency closure and replay assumptions; explicit exposure (empty list exposes nothing, omission uses static metadata or none, name lists leave type checks incomplete); named bindings matched in any order with occurrence > definition > public default precedence, where zero, false, null and empty list are supplied values and required absence fails; typed ports with kind, cardinality, clock and range; declared output profile, geometry, rate, extent and access mode (frame, bounded range, whole sequence). Responses must match coverage, profile and provenance exactly; missing, extra, mistimed or malformed output is rejected without padding or truncation, and a labelled proxy never counts as a complete render. Sequence-only sources report `UNSUPPORTED_SEEK` on direct random access and require bounded replay or verified materialisation reuse.

## CLI and batch protocol (intended)

One Python reference implementation exposes one console entry point, here named `open-timeline` (package and file-extension names freeze at OCD-7; subcommand shape is fixed by this record). Intended invocations, none of which exists at OCD-6:

```text
open-timeline validate examples/cafe-twice.tly --json
open-timeline format examples/cafe-twice.tly --check
open-timeline inspect examples/cafe-twice.tly --at 72 --json
open-timeline edit examples/cafe-twice.tly --ops ops.json --dry-run --json
open-timeline render examples/cafe-twice.tly --range 0..144 --out out/
open-timeline capabilities --json
open-timeline batch examples/cafe-twice.tly
```

`batch` is the language-neutral contract: one JSON request on stdin (basis, profile, ordered requests as above), one JSON response on stdout. A fresh process serves each batch in v0. Timing evidence supports starting there (OCD-5, Café inspections only): median fresh-process costs were 11.34 ms for bare Python, 74.66 ms importing OTIO, 551.18 ms importing the Agent sheet, 843.47 ms for the Agent preview block, 81.42 ms for one batched OTIO call (8,801 bytes in, 286 bytes out) versus 329.59 ms for four separate processes — a saving of 26,403 input bytes and about 248 ms between medians for those inspections. No large-cut, browser or binding claim follows; OCD-9 re-measures with a 300-clip duplicate-name cut before choosing retained-process or binding routes. Equal transport bytes alone never prove the right edit: responses must name scoped IDs, starts and windows, because the planted wrong-target trim produced identical OTIO report bytes with the wrong placement moved.

## Demo versus full scope

The **demo** is OCD-9c only: in a clean environment with no Astrid installed, hand-edit the Café twice text view (trim `u2` by 12 frames), repeat the change through the batch CLI, reopen with a second reader, and render six seconds (144 frames, 288,000 samples per channel). Decoded boundary frames 71/72/131/132 must read 95, 24, 83, black; a selected-range render must equal the slice of the full render; a planted wrong target must be caught by IDs, starts and expected paths. The demo records timings and revises full-scope cost. Passing it closes no other card.

**Remaining full standalone acceptance** (all required before handoff; deferral delays handoff, never narrows scope):

- Contract and corpus: OCD-7 frozen core (IDs, schema version, exact time, gaps, one nested level first, effects boundary, resolver, operation results, capability table, extension envelope); OCD-7a numbered-frame/PCM corpus whose expected outputs derive from written rules, where changing frame 132 or the first use fails the checker.
- Core: OCD-8a identity and traversal; OCD-8b nested clocks at 24/25/30 and 24000/1001 fps, 48 kHz audio, speed and trim vectors; OCD-8 text-view parse/format/validate with idempotent formatting; OCD-9a inexpensive inspection with omitted-object counts; OCD-9b atomic bounded edits including Café twice end-to-end.
- Rich profile: OCD-8c composition beyond one level (order across composites, transforms, curves, scoped effects, transition handles, isolated compositing; Winter vector with grade crossing shots but not titles); OCD-8d alternatives and dependencies (follower-only default moves, pinned reopen, no silent fall-forward).
- Producers and interchange: OCD-10b capability contract with mock and refusal diagnostics; OCD-10c plain-Python and JavaScript producer witnesses (no controls, defaults, named overrides, multiple inputs, transparent/opaque, sequence-only); OCD-10d Mink trajectory/cue and world camera/time adapters; OCD-11a OTIO round-trip matrix with independent edit and divergence detection; OCD-10e relocatable examples with typed resolution and controlled missing-media rejection.
- Clients, trial and handoff: OCD-9 same batch protocol from Python and TypeScript with one implementation; OCD-10 version and support policy; OCD-11 independent consumer trial on candidate artifacts only (including refused unavailable producer); OCD-11b conformance fixes or explicitly approved limitations; OCD-11c clean-CPU rebuild of the release candidate; R review (at most 2 rounds); OCD-12 immutable handoff manifest (repository and revision, licences, maintainers, spec/schema/implementation versions, artifact digests, pinned dependencies, build instructions, supported profiles, known losses, exact CLI invocations and normalised responses, fixture hashes, timing/edit vectors, decoded results, error cases and an independent reader's implementation and run) given identically to Plans 130 and 102. Publication stays under separate owner authority.

## Repository, branches and landing route

**Records lane (this file).** Design records live in `banodoco/astrid-dev` on `release/18/plan-129`; planning PRs target `main` and the shared release branch stays untouched. This record is cut on `task/129/OCD-6` from `origin/main` at `411a4f05b76bd398315d2390edb4c854ccf22b4f`; the runner pushes the branch and opens the records PR. Draft records PRs provide hosted proof; after inspection the orchestrator integrates verified task heads on the plan branch and records exact merges for the eventual plan PR.

**Implementation repository (intended, not yet hosted).** `banodoco/open-timeline`, private. The independent local seed holds `main` and `release/18/plan-129` at `1b4ed268ba7c4eb10355c07421955406f36119d2` with governance and licence texts; both refs are **local only**. GitHub denied creation to the integration, so no hosted base is asserted. Before OCD-7 dispatch the orchestrator must verify, and record exact values for: repository exists and is private; hosted `main` and hosted `release/18/plan-129` refs (full SHAs, shown by `git ls-remote` or the API) equal the seed SHA or fast-forward it by recorded merges; dispatch identity can push task branches and open private PRs; the proof route has verified zero cost and a hard stop before any charge. A hosted runner label alone does not establish free private minutes. Until each check passes, no hosted branch mapping is enabled and no implementation card starts.

**Landing route once verified.** Implementation tasks run on `task/129/OCD-<n>` cut from hosted `release/18/plan-129`, land by private PR to that plan branch, and are merged by `timeline-format-orchestrator` only after focused proof passes on the merged tree. One immutable candidate SHA is accepted and sent unchanged to both consumers (Plans 130 and 102) at OCD-12. No Astrid product branches are cut in this lane, and the product patch need not wait for package publication. Publication, release and any visibility change remain owner decisions.

## Licences and governance

Original code is Apache-2.0, original specification prose is CC BY 4.0 and original synthetic fixtures are CC0 where rights permit; third-party rights (notably OpenTimelineIO and its dependencies) are preserved with notices (D11). The owner retains ownership and publication control. The orchestrator (`timeline-format-orchestrator`, shared parent session `timeline-parent-20261212`) manages technical decisions, development and verified private merges until a permanent maintainer is appointed; OCD-10 records maintainers, compatibility and deprecation rules, supported platforms and the change process across core and adapters. Independent reviewers conduct R (at most 2 rounds); RS1 closed with HOLD, both corrections are in OCD-1 and the comparison is in OCD-5a, and no second RS1 starts. No paid usage, product change, migration or publication is authorised by this record.

## Intended tests and proof route

No test path, package or CLI below exists at OCD-6. Each path is created by its named card in `banodoco/open-timeline`; a card's `Proof:` trailer may name a selector only after that card creates it.

| Intended pytest path (new) | Owning card | First focused selectors must prove |
| --- | --- | --- |
| `tests/test_contract.py` | OCD-7 | Validate the versioned tiny example against the contract and reject a duplicate revision key |
| `tests/conformance/test_cafe_twice.py` | OCD-7a | Corpus oracle: ranges, frames 71/72/131/132, gap, 288,000 samples; planted label change fails |
| `tests/test_identity_resolution.py` | OCD-8a, OCD-8d | R2 precedence, Maps 1–4, unique keys incl. identical copies, snapshots, cycles |
| `tests/test_clock_evaluation.py` | OCD-8b, OCD-8c | Rational nesting, 100-increment equality, rate/sample vectors, reversed `INVALID_TIME`, Winter order |
| `tests/test_text_view.py` | OCD-8 | Parse/format/validate, second format is a no-op, unknown-data preserve-or-refuse, distinct syntax vs unsupported errors |
| `tests/test_inspect.py` | OCD-9a | Scoped outline/at-frame/uses/impact results with counts, revision and stable IDs; ambiguous label returns choices |
| `tests/test_edit_batch.py` | OCD-9b | Atomic batch and dry-run; stale, ambiguous, out-of-range and failing-second-operation refusals with no partial write |
| `tests/test_render_portable.py` | OCD-10a, OCD-9c | Six-second decoded frames/audio, range-vs-full agreement, black tail; demo replay in a clean environment |
| `tests/test_producer_contract.py` | OCD-10b–OCD-10d | No execution on read paths, binding/default cases, seek refusal, Python/JS witnesses, trajectory/world scope |
| `tests/test_interchange_otio.py` | OCD-11a, OCD-9 | Exact/convention/export-only/refused matrix, 2× retime, divergence detection, Python+TS parity |
| `tests/test_relocatable_examples.py` | OCD-10e | Folder move invariance; digest mismatch, absent resource, out-of-root symlink and revoked ID rejection |

**Hosted proof expectations for the implementation repository.** Before admitting OCD-7, verify the private repository, permissions and no-cost execution. Bootstrap `.github/workflows/focused-proof.yml` through a reviewed private setup PR, verify it on the default and plan branches, then prove a small passing and a deliberately failing case. Record the verified branch mapping and selectors in the Dev brief and task rows before dispatch. Keep admission closed if any check is unavailable.

Follow the [dispatcher](https://github.com/banodoco/astrid-dev/blob/411a4f05b76bd398315d2390edb4c854ccf22b4f/scripts/task_dispatch.py) and [proof runner](https://github.com/banodoco/astrid-dev/blob/411a4f05b76bd398315d2390edb4c854ccf22b4f/scripts/ember_runner.py). Use one `workflow_dispatch` with the task branch as the event ref, exact space-separated `selectors` and no input ref override. Check out the event SHA. Match the returned run ID, repository, workflow, event, branch and SHA. Require the card and commit selectors to agree. Run each allowed pytest selector and fail on error or no non-skipped tests. Reprove the same selectors on the proposed merge tree before integrating.

**Proof for this record.** This file is proved on the astrid-dev records PR opened for `task/129/OCD-6`; its `documentation-tests` shards are the venue, so a local pass is not the proof. Intended implementation tests above are tracked separately from executed proof and must never be cited as run results.

## Effort refresh

RS1 estimated 52–75 human engineering days, central 62, for the full standalone scope. This decision **retains 52–75, central 62**. OTIO reuse removes a new grammar-and-engine build, but full scope still includes the profile checker, the editable view, rich composition, two producer witnesses, interchange, two-language clients, an independent trial and review fixes; demo timings on Café inspections do not reduce those parts. Indicative central breakdown (days): contract and corpus 8; identity and resolution 7; clocks and complex evaluation 8; text view 8; inspection and bounded edits 7; portable render and demo 6; producers and adapters 8; interchange, clients and relocatable examples 5; policy, trial, release candidate and handoff 5. Total 62. The range stands until the OCD-9c demo, which must record actual timings and revise this estimate; OCD-11b re-estimates again if conformance fixes exceed the reserve. Figures are human engineering effort, not wall-clock or agent-runtime commitments.

## Frozen at OCD-7

OCD-7 freezes, under this decision: exact text-view grammar and file/package names; profile field catalogue and OTIO version pin; schema version and capability table; diagnostic code catalogue (codes used above are stable inputs to that freeze); resolver and operation-result shapes; and the corpus runner contract. Any freeze that needs a parallel authoring document, silently drops unknown data, or allows the profile checker to accept invalid data merely because stock OTIO can open it contradicts this record and must return to the orchestrator before implementation.

## Claims left

No implementation, validator, renderer, producer execution, decoded media, installed parity or hosted `banodoco/open-timeline` access is claimed. Independently sampled mains and missing-install flags from OCD-1 stand. Grammar punctuation, package naming and binding choices remain open as stated; every other choice above is decided and traceable to D2–D4, D11 or the seven accepted records.

## Proof

Focused proof for this card is traceability: each decision above cites D2, D3, D4 or D11 in [inputs](../inputs.md#owner-decisions) and at least one accepted record at `232950d85325708da30928fe3ff0ba5584982691`; local seed (`1b4ed268ba7c4eb10355c07421955406f36119d2`, local only) is separated from hosted access, intended tests and CLI from executed proof, and the OCD-9c demo from full OCD-12 scope; effort is refreshed against RS1 with no scope cut. No implementation was written on this card.

Local venue checks for this file (the records PR documentation-tests shards own hosted proof):

```bash
PYTHONDONTWRITEBYTECODE=1 /workspace/scratch/astrid-env/bin/python -m unittest discover -s scripts -p test_check_docs.py
PYTHONDONTWRITEBYTECODE=1 /workspace/scratch/astrid-env/bin/python -m unittest discover -s scripts -p test_document_structure.py
```
