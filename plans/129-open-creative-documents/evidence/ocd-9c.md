# OCD-9c demonstration and D15 disposition

**Card:** OCD-9c, demonstrate the portable edit without Astrid (route N, Muse Ember 1.1 Standard, holder `timeline-format-129-OCD-9c-e1`).

**Merged:** Teimlein `release/18/plan-129` at [`3772b64d`](https://github.com/banodoco/teimlein/commit/3772b64d2093e66d99b0bc4cddaa5710b12ceea2), [Teimlein #12](https://github.com/banodoco/teimlein/pull/12). Task head [`18cd55ee`](https://github.com/banodoco/teimlein/commit/18cd55ee9127931cebc9aa5bccd3613962e578ac).

**Proof:**
- Focused hosted run [49047423834](https://github.com/banodoco/teimlein/actions/runs/49047423834).
- Accepted after an independent check: [ruling on #4084](https://github.com/banodoco/astrid-dev/issues/4084#issuecomment-7663094629).

**Sources:** the demonstration, reproducible commands, timings and limits are in [`examples/portable-edit-demo/`](https://github.com/banodoco/teimlein/tree/3772b64d2093e66d99b0bc4cddaa5710b12ceea2/examples/portable-edit-demo) and its [RESULTS.md](https://github.com/banodoco/teimlein/blob/3772b64d2093e66d99b0bc4cddaa5710b12ceea2/examples/portable-edit-demo/RESULTS.md).

## What was shown

No Astrid was installed. Stock OpenTimelineIO 0.18.1 was used only in a throwaway virtual environment, and only for the OTIO comparisons.

- **Edit agreement.** A hand edit of `C0/picture/u2` from 72 to 60 frames and the same trim through `python3 -m open_timeline.edit` produce byte-identical files. Each differs from the basis by one line, and the client patch equals the semantic diff.
- **Second reader and render.** A second, independent reader sees u2 at 60 frames and a derived 12-frame trailing gap. Rendering gives black frames 132–143, and the score's PCM hash is unchanged.
- **Refusals.** A stale `expected_duration` and a replayed trim are refused with the file untouched.
- **Strict reader.** Duplicate keys and NaN are refused as `INVALID_SCHEMA`.
- **OTIO comparisons, kept separate.**
  - *Stock readback:* stock OTIO sees the trimmed cut, including the trailing gap and the untouched music track.
  - *Preserved intent:* `metadata.p` round-trips every authored field, including through a stock round trip.
  - *Native-only trim:* an external native-only trim is diagnosed as a native mismatch, and the original is preserved.
  - *Stripped pin:* a stripped pin is diagnosed as missing, and is not recoverable without a profile reader.

## Limits

- The §5 mapping is a demonstration-only prototype for three fixed documents, written inside `run_demo.py`. It handles no selections, does not check pin digests and does not run §7/§8.
  - No production profile writer or reader exists yet.
  - The preserved-intent result rests on that prototype's reconstruction of `metadata.p`, not on a profile reader.
- The hosted proof skips the two OTIO test cases, because hosted CI installs only pytest. They pass locally with stock OTIO 0.18.1.
- **Wrong target.** The client applies a coherent wrong-target trim, `target: C0/picture/u1`, with exit 0. It does so even when `expected_reads` still guards u2.
  - Only a caller-side check of scoped `changed_ids` and patch paths catches it. This is consistent with §12, which requires scoped IDs because the bytes alone cannot prove the target.
- **Stripped pin wording.** RESULTS.md slightly understates the stripped-pin case. Stock `source_start` still carries u1's in-point here.

## D15 disposition

Recorded by the orchestrator, `timeline-format-orchestrator`, on 13 Dec 2026, under [D15](../inputs.md#owner-decisions) and the [demo choice](../end-state.md#what-a-creator-edits).

**Keep the D2 OTIO profile. The comparison against a native-model adapter is not triggered.**
- Stock OTIO saw a useful cut.
- One view edit kept all authored intent through the demonstrated `metadata.p` reconstruction.
- No routine edit needed duplicate manual maintenance, a second embedded document or OTIO-specific client logic. Every edit is made on the editable view, and the profile is derived from it.
- The compatibility claim is limited to the Café shapes shown.

**Conditions carried into the dependent cards:**

1. The profile-reader work must implement the §5.2 recompute-and-refuse checker. The native-only trim and stripped-pin cases (8ci and 8cii) are its acceptance probes.
2. No card treats "stock OTIO opens it" as "profile-valid".
3. Clients and operation consumers must check scoped `changed_ids` and patch paths.
   - Whether to bind `expected_reads` to the operation target is an open input for the client or operations card.
   - The v0 wire catalogue is unchanged.
4. If the profile reader proves that routine edits need OTIO-specific client logic, that is the D15 trigger to reopen the adapter comparison.

**Revised remaining standalone estimate:** 11–20 person-days for the profile writer, reader and checker, entry point, loss reports and conformance extension. This comes from the demonstration's own breakdown, which the independent check judged plausible. It refines the earlier RS1 range for the remaining work only; it does not reduce scope.
