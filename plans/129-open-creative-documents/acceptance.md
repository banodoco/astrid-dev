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

## Evidence for agent use

Use the same pinned model, permissions, time budget, input and fresh copy per attempt. Test frame explanation, local trim, shared replacement, a stale proposal, a missing producer, a guide plus draft audio, and duplicate labels in a 300-clip cut. Compare the current SDK/sheet with the candidate. Start with one paired case, then propose three attempts per interface per task within approved budget. Alternate order. Record raw attempts, correct IDs, unrelated mutations, refusals, tool outputs, tokens, retries and time to verified preview. A safe refusal to perform a supported edit is incomplete. Any silent loss or wrong-target write blocks acceptance. Retain raw counts and separate portability from productivity claims.

## Baseline leads

These are independently sampled source revisions, not a joined build. Repin before dispatch. Start at the [Runtime envelope](https://github.com/banodoco/astrid-runtime/blob/958814ba037c217d4b8435e45a26f330b316a4b5/contract/schemas/shot-composition.json), [historical film check](https://github.com/banodoco/astrid-runtime/blob/958814ba037c217d4b8435e45a26f330b316a4b5/tests/test_timeline_commit_film_fixture.py), [Agent authoring guide](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/docs/timeline-authoring-capabilities.md), [tiny sheet](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/tests/fixtures/timeline_editing/tiny.sheet), [Python rounding mirror](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/core/timeline/duration.py), [App move helper](https://github.com/banodoco/astrid-app/blob/ee1c866a92980468bdce2b1f82c88aa5ea1a1fb7/vendor/timeline-ops/typescript/src/ops.ts) and [TypeScript clock](https://github.com/banodoco/timeline-composition/blob/67b8aa3d0d6831d3e3504a340ff583c3da253707/typescript/src/lib/duration.ts). Compare the [schema](https://github.com/banodoco/timeline-schema/blob/8c797753b38849b2afcbdc35db92de610d4b9883/typescript/src/schemas.ts) with the authored graph. Record versions, original paths, source or installed provenance and the smallest failing case. Never require creator media for a task test.

## OCD-12 receipt

Give both receiving plans the same immutable manifest. Record the repository and full revision, license, maintainers, spec and schema versions, implementation and adapter versions, artifact digests, pinned dependencies, clean build instructions, supported profiles, known losses and issue owners. Include exact CLI invocations and normalized responses for both clients, examples and fixture hashes, timing and edit vectors, decoded render results, error cases and an independent reader's implementation and run. Two bindings to the same code do not prove independent interpretation.

Require an independently obtainable versioned artifact before adoption. Keep publication under separate owner authority. A candidate may support an isolated comparison only. An absent dependency, failed required case, unresolved loss or changed hash keeps the handoff open. Reissue the manifest and rerun affected comparisons after any change.
