# How to decide whether the open timeline works

The [Release 18 lane](../../releases/18/briefs/timeline-format.md) owns the build. The [Release 19 lane](../../releases/19/briefs/timeline-integration.md) receives a versioned package. The [task table](tasks.md) owns progress. These tests are proposed expectations, with no product run implied.

## First decision

In the first five engineering days collect evidence for one decision. Which representation can preserve an independent edit with the smallest set of extra rules? In order, capture a reproducible baseline, write the expected result, compare three representations, give the same edit to a fresh reader, then challenge the recommendation. Treat missing data as an open finding. Finish design work before RS1 even if the investigation takes longer.

| Candidate | Prove | Reject or narrow if |
| --- | --- | --- |
| Existing structured data plus editable text | Preserve stable uses, opaque fields, notes and lossless text edits with standalone tools. | Reading requires the application, a visual edit destroys unrelated text or editing is limited to compiled clips. |
| OpenTimelineIO plus conventions | Use an independent reader to edit a nested use, preserve gaps, metadata, source ranges and retiming. | Two copies of a shared definition silently diverge or metadata effectively contains a second complete document. |
| Small portable model with an interchange adapter | Hand-author the minimal example and export the supported subset. | Basic edits require a pack, application database or an interpreter for embedded code. |

Prefer the simplest survivor. Each comparison records native, convention required, export only or refused for each operation and scope. Judge the working name, grammar, reference language and binding mechanism separately. Test a coarse batch interface before choosing native bindings. A mock proves only that a reader could understand the notation.

## Café twice

Generate a numbered source plate with at least 96 frames and a deterministic PCM score. Use integer frames at 24 fps and 48 kHz audio, half-open ranges, one reusable definition at revision 7, two distinctly identified uses named Café and an opaque optional field. Each use starts at source frame 24. Display the input, dry-run the operation against its original basis, hand-edit a separate copy and compare the normalized results.

> Trim twelve frames off the end of the second café placement. Keep the start, source, first placement, music and total duration unchanged. Leave black in the gap.

| Object | Before | After |
| --- | --- | --- |
| First placement | [0,72) | [0,72), source [24,96) |
| Second placement | [72,144) | [72,132), source [24,84) |
| Gap | empty | [132,144) |
| Score | [0,144) | identical 288,000 samples per channel |

Frames 71, 72, 131 and 132 must show source labels 95, 24, 83 and black. Compare decoded samples throughout, the first 132 frames and the last 12 black frames. Verify a selected-range render against the full render. Change one expected label to prove the checker detects a mismatch.

- **Scope.** Resolving the display name alone must return the choices. Change the shared plate instead of trimming. Both following uses change. Pin one use to the original, move the default and verify only the follower changes. Reopen an older publication with the original dependencies.
- **Conflicts.** Change the target after inspection. The stale edit must leave the new value intact. Follow a valid operation with a failing one and verify no partial write. Exercise a cycle, missing media, duplicate identity and a required unknown effect. Preserve unknown optional data or explicitly refuse the edit.
- **Time.** Compare 100 increments at 24 fps with one absolute 100-frame move. For a 21 ms start and 1,021 ms hold distinguish separately rounded duration and start (exclusive end 26) from a rounded end (25). Exercise 0.019999999999999997 seconds at 25 fps, half ties, 24000/1001 fps, trim offsets, render tails and audio sample boundaries. A 96-frame source at 2× occupies 48 output frames. Check source labels, not just container duration. Specify both the portable rule and legacy mapping where they differ.
- **Complex case.** Build [Winter](design-notes.md#timeline-notation-and-complexity) with three shots, global sound, local time, overlapping layers, title above picture, alpha, scoped grade, transition handles and an unsupported producer. Include the [declared script, cue, media and world cases](standard-and-tooling.md). Cover raw JS and Python, zero controls through typed slots, defaults, named overrides, local and managed inputs, camera and trajectory, transparent and opaque output, sequence-only output and sync. No execution on parse, format, inspect or validation. Verify missing capabilities, undeclared inputs and refused execution.

## Decide what OTIO earns at the demo

Keep the [v0 decision](https://github.com/banodoco/astrid-dev/blob/48fb9bbd69e8fc6339f2850f0a2466ae1070e603/plans/129-open-creative-documents/evidence/ocd-6.md) and [contract](https://github.com/banodoco/teimlein/blob/20f5a6537f0402b6d1bc69a664514d45ac35d750/spec/contract.md) in force. The profile defines one document. Its editable JSON and OTIO file are two serializations. A user edits one representation at a time. Regenerate derived ranges, gaps and references from the accepted revision. Never ask a caller to synchronize both files.

Use the existing OCD-9c demo disposition to test the boundary before extending composition and clients. Reuse the Café fixture above. This adds no review round, worker, new language or product dependency.

| Existing work | Evidence to bring back |
| --- | --- |
| OCD-9b, bounded edits | From the same basis, compare a hand trim to one guarded operation on `C0/picture/u2`. Record the semantic diff and touched IDs. The agent supplies the placement, expected state and new end or duration. It never patches `metadata.p`, a derived gap or repeated OTIO rates. |
| OCD-9c, common behavior | Run the same files through read, format, inspect, validate, edit and render where supported. Reuse one strict document reader once the parallel branches join. A duplicate key cannot select a different value by command. Preserve an opaque high-precision decimal or refuse the rewrite. An unknown required operation remains inspectable and blocks full validation and render. Opening a file never runs a producer. |
| OCD-9c, interchange check | Open and resave the projected cut in stock OTIO 0.18.1. Reopen with the profile checker. Compare native timing, media choices, score and gaps separately from stable IDs, exact clocks, pin versus follow, notes and opaque data. Pinning the first use changes no pixels today. Advancing the default tomorrow must change only the second use. |
| OCD-9c, conflicting edits | On a copy, change only the second native clip duration from 60 to 48 frames, leaving profile metadata untouched. Separately strip the pin metadata. A stock reader may still open either file. Report disagreement or lost intent before replacing any authored revision. A refused external trim is a limitation on round-trip editing, even when it safely preserves the original. |
| OCD-8c, OCD-8d and OCD-10b/c | Carry one Winter overlay through nested timing and a default change. Compare a pre-rendered local input and admitted Python and JavaScript producers with equivalent output. Verify which controls and dependencies survive. A flattened picture alone cannot prove editable producer support. |
| OCD-11a and OCD-11 | Have an independent consumer make an edit. Record what a stock reader alone can use and what needs the profile. Exercise a supported trim, a retime and a missing capability. Classify each fact as exact, requires convention, export only or refused. Keep untested editor formats unclaimed. |

**Decision rule.** At OCD-9c record the smallest successful edit, extra facts maintained by hand, any divergence between tools, independent readback, losses and time to verified preview. Separate the cost of parsing and conversion from rendering. The [earlier trial](https://github.com/banodoco/astrid-dev/blob/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence/ocd-5a.md) measured different example files. File size alone cannot decide this.

- Keep the profile if one edit suffices, the stock reader recovers a useful cut and profile readback preserves intent. Limit interoperability claims to demonstrated operations.
- If the only failure is an unsupported external rewrite, keep the safe refusal and name the limitation. Do not silently import the changed cut over the original.
- If ordinary edits require duplicate maintenance, clients need OTIO-specific rules, or preserving a required feature needs a second complete document in metadata, compare a native document with an OTIO adapter on the same failing case. Record costs and a migration path before proposing a change to D2 and OCD-6. Hold only work that depends on the disputed decision. Silent loss or a wrong-target edit always blocks acceptance.

**Client boundary.** At OCD-9 expose the same location, inspection, edit, preview, conflict and capability results to both clients. At OCD-12 give Plans 130 and 102 the versioned operations, fixtures, exact timing and loss matrix. A receiver should be able to explain a frame, submit a guarded trim and undo it through the owning runtime without parsing OTIO metadata. The handoff leaves Astrid storage, migration and writes to the receiving plans and their approvals.

## Evidence for agent use

Use the same pinned model, permissions, time budget, input and fresh copy per attempt. Test frame explanation, local trim, shared replacement, a stale proposal, a missing producer, a guide plus draft audio, and duplicate labels in a 300-clip cut. Compare the current SDK/sheet with the candidate. Start with one paired case, then propose three attempts per interface per task within approved budget. Alternate order. Record raw attempts, correct IDs, unrelated mutations, refusals, tool outputs, tokens, retries and time to verified preview. A safe refusal to perform a supported edit is incomplete. Any silent loss or wrong-target write blocks acceptance. Retain raw counts and separate portability from productivity claims.

## Baseline leads

These are independently sampled source revisions, not a joined build. Repin before dispatch. Start at the [Runtime envelope](https://github.com/banodoco/astrid-runtime/blob/958814ba037c217d4b8435e45a26f330b316a4b5/contract/schemas/shot-composition.json), [historical film check](https://github.com/banodoco/astrid-runtime/blob/958814ba037c217d4b8435e45a26f330b316a4b5/tests/test_timeline_commit_film_fixture.py), [Agent authoring guide](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/docs/timeline-authoring-capabilities.md), [tiny sheet](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/tests/fixtures/timeline_editing/tiny.sheet), [Python rounding mirror](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/core/timeline/duration.py), [App move helper](https://github.com/banodoco/astrid-app/blob/ee1c866a92980468bdce2b1f82c88aa5ea1a1fb7/vendor/timeline-ops/typescript/src/ops.ts) and [TypeScript clock](https://github.com/banodoco/timeline-composition/blob/67b8aa3d0d6831d3e3504a340ff583c3da253707/typescript/src/lib/duration.ts). Compare the [schema](https://github.com/banodoco/timeline-schema/blob/8c797753b38849b2afcbdc35db92de610d4b9883/typescript/src/schemas.ts) with the authored graph. Record versions, original paths, source or installed provenance and the smallest failing case. Never require creator media for a task test.

## OCD-12 receipt

Give both receiving plans the same immutable manifest. Record the repository and full revision, license, maintainers, spec and schema versions, implementation and adapter versions, artifact digests, pinned dependencies, clean build instructions, supported profiles, known losses and issue owners. Include exact CLI invocations and normalized responses for both clients, examples and fixture hashes, timing and edit vectors, decoded render results, error cases and an independent reader's implementation and run. Two bindings to the same code do not prove independent interpretation.

Require an independently obtainable versioned artifact before adoption. Keep publication under separate owner authority. A candidate may support an isolated comparison only. An absent dependency, failed required case, unresolved loss or changed hash keeps the handoff open. Reissue the manifest and rerun affected comparisons after any change.
