CONFIRM-WITH-CHANGES

**1. Does the old line contradict the test?** Yes, by inference from the code I was allowed to read.
- Test: `assert any("c1.card ends at 6.00 s, after its shot ends at 4.00 s" in line for line in lines), lines` and `assert report.valid is False`.
- Old line: `if self._length_findings():` then `base_checkout = Checkout(base_bundle(candidate))`.

The test's `tiny()` candidate (as far as the function shows) pins no `before`, so `base_bundle(candidate)` fell back to the candidate itself per the new helper's docstring. The base then equalled the candidate, so the overrun could only be classified as existing (a warning), leaving `valid` true. I did not read `tiny()` or `_length_problems`, so this is [INFERENCE]; the verifier's FIXED result supports it.

**2. Is it minimal and strict?** It is minimal and narrow, and I see no loosening.
- **Unchanged:** when the candidate pins a `before` (non-empty `source_mapping`, or any shot with `base_internal_timeline` or `base_payload`), the line behaves exactly as before.
- **Changed:** when the candidate pins nothing and there are length findings, `base_checkout` is now `None` instead of a checkout of the fallback base. That is the same state the existing `except` branch produces, whose comment says "with no readable base every overrun counts as new". The direction is therefore stricter, not looser.
- **Unverified [INFERENCE]:** that `_length_problems(None)` really blocks every overrun, and that the three keys the helper checks are exactly the ones `base_bundle` reads. I could not read either under the read restriction; a mismatch would silently route a pinned candidate down the all-blocking path.

**3. Other tests on the changed lines.** I stayed within the allowed ranges, so I could not grep for callers. Every `check()` call with length findings now passes through the changed condition. Candidates I saw in passing in `tests/sdk/test_timeline_film_length.py`:
- `test_audio_past_the_end_is_not_flagged`
- `test_save_writes_the_synced_placement`
- `test_save_repairs_a_source_backed_music_bed_ending_before_the_film`

None of these three appears to assert length blocking. The risk is any test, in this file or in the publish path, that uses a fixture without a pinned base and expects a length overrun to be only a warning with `valid` still true. Such a test would now fail, and would need updating to the new stricter behaviour rather than the fix being reverted.

**Requested change:** none to the diff. Before merge, confirm the helper's keys against `base_bundle` and run the length and publish test files once.