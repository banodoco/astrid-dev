# PG-4 local output comparisons — synthetic oracle and rules

Plan 138 · [Tasks](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) ·
[Journey](../journey.md) · [Timeline fit lane brief](../../../releases/18/briefs/timeline-fit.md)

13 December 2026. This file records the reproducible comparison rules and
synthetic samples for PG-4: a Dev-only oracle that decides whether a local
output sample matches its expected sequence, whether its copy may be
presented as current, and whether its timing record is complete. The
[comparison script](compare_local.py) implements the rules with the Python
standard library only; [samples.json](samples.json) pins the synthetic
fixture; [test_local.py](test_local.py) re-derives every frame, runs the
negative controls and checks this record against the fixture. No product
command ran from Dev for this record, no producer was invoked, and nothing
here is an installed claim. Task base on Dev main:
`346882f11155fa2c7a3aa420a13de6c0826ff52c`.

The rules follow the [local checks](../journey.md#local-checks): the PG-4
source matrix from check 2, the stale-copy and final-output gate from
check 3 (only those two parts of it; see "What the script does not model"),
and the cost accounting from check 4. Check 1, the PG-1 inventory, is not
re-run here: this file consumes the accepted PG-1 pins in
[capabilities.md](capabilities.md) (the `astrid.clip-copy.v1` identity
fields, the baseline square shape and the missing paths) and adds no
inventory of its own. Installed playback and measurements on the frozen
build belong to TF-3 and stay claims left below.

**No installed Python producer exists at the pinned shas.** PG-1 found
zero `adapter: python` elements registered in a shipped pack at the tuple
and provider pins ([capabilities.md](capabilities.md), Example 2, Missing
paths and its Decision-needed paragraph). Under the Lead's
[RULING](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7673092869)
the Python RGBA variant here is the `py_fixture` adapter test fixture
(`packId: py_fixture`, element `py-square`, in Agent
`tests/packs/rendering/test_python_element_adapter.py`), never an installed
example. The case ids `py-fixture-rgba` and `py-fixture-rgba-B` name that
fixture.

## Source matrix and recipe

Each sample carries two distinct ideas from the journey: a source variant
and an instance revision. The synthetic fixture holds four good cases:

| Case id | Variant | Instance | Tint (RGBA) |
| --- | --- | --- | --- |
| `managed-file` | managed file, no producer | rev-A | `[0, 0, 255, 128]` |
| `py-fixture-rgba` | `py_fixture` adapter test fixture (Python RGBA; not an installed example) | rev-A | `[0, 0, 255, 128]` |
| `remotion-js` | registered JavaScript composition via Remotion shape | rev-A | `[58, 123, 213, 128]` |
| `py-fixture-rgba-B` | `py_fixture` adapter test fixture (Python RGBA; not an installed example) | rev-B (tint changed) | `[255, 64, 0, 128]` |

All variants use the same timed half-transparent square over the same
moving, numbered plate, so one expected-sequence recipe serves the matrix.
The recipe in [samples.json](samples.json) is a scaled-down synthetic
analogue of the PG-1 baseline receipts (not the 160x90 PG-1 canvas):

- canvas 16x12 at 10 fps (declared in the profile and recorded on both
  the expected and actual sequences), 6 frames (768 RGBA bytes per frame, 4608 retained
  bytes for the sequence);
- plate pixel at `(x, y)` on frame `f` is
  `[(x + 8f) mod 256, (y + 8f) mod 256, (x + y + 8f) mod 256, 0]`, so the
  plate visibly moves under a fixed graphic;
- square `x` 4..7, `y` 3..6, active on frames 1, 2, 3, 4 only; inside the
  square the pixel is the instance tint with alpha 128, outside alpha 0
  (the PG-1 baseline shape: square alpha 128 inside, 0 outside);
- first active frame 1, interior active frames 2 and 3, last active
  frame 4 are inspected explicitly, alongside the inactive frames 0 and 5.

Hand probes pinned by the tests, independent of the generator: frame 1
pixel `(4, 3)` is `[0, 0, 255, 128]`, edge pixel `(3, 3)` is `[11, 11, 14, 0]`;
frame 2 pixel `(0, 0)` is `[16, 16, 16, 0]`; frame 4 pixel `(15, 11)` is
`[47, 43, 58, 0]`; frame 5 pixel `(0, 0)` is `[40, 40, 40, 0]`. The
`py-fixture-rgba` expected frame 1 digest is
`727b93d228d51e1fbeda948c4ec0b36a75e757a3a77397c4391036ecd26bfb4f`.

## Declared profile (declared before comparison)

Every sample declares its profile before any frame is compared:
format `rgba8`, conversion `none`, name `lossless-rgba-v1`, tolerance `0`.
Tolerance 0 means exact lossless pixels. A sample with no tolerance field
reports `undeclared_tolerance` and never silently compares exactly or
leniently. A declared tolerance of 1 admits a one-step channel delta and
still rejects larger ones; the tests pin both directions. Installed
TF-3 outputs that arrive composited (for example a Remotion frame with no
alpha plane) must declare their conversion to `rgba8` here before the
same rules apply; that declaration is TF-3 work, not assumed by PG-4.

The profile also declares `fps` (a positive number, else
`invalid_profile:fps`), and the expected and actual sequences each record
their own `fps`. An absent sequence rate reports `missing_fps:<side>`; any
sequence rate that differs from the declared one reports `fps_mismatch`,
so a wrong frame rate with the right frame count fails even though
`frame_count_mismatch` does not fire. The tests pin the good cases
(no fps problem) against an actual 25 fps sequence, an expected 12 fps
sequence and a 25 fps profile, each reporting exactly `fps_mismatch`.

## Pixel rules

Frames are stored as hex RGBA bytes with a SHA-256 digest per frame; a
digest or size disagreement is reported before content comparison
(`frame_digest_mismatch:<side>@<index>`, `frame_size_mismatch:<side>@<index>`).
Content rules, each with its own problem code so a failure names its cause:

| Code | Meaning |
| --- | --- |
| `frame_count_mismatch` | Actual frame count differs from expected (extra or missing frame). |
| `pixel_mismatch@<index>` | Any channel beyond tolerance on that frame. |
| `shifted_alpha@<index>` | Alpha plane differs and equals the expected alpha plane translated by a non-zero spatial shift (searched over dx, dy in -3..3); the RGB tint moved with it. |
| `temporal_shift@<index>` | Alpha plane differs, is not a spatial shift, and equals the expected alpha plane of the previous or next frame: the graphic is offset in time. |
| `tint_change@<index>` | Alpha planes match and RGB differs: the graphic geometry is right and the colour is wrong. |
| `flat_actual@<index>` | Actual frame is a single repeated pixel while expected is not flat. |
| `active_frame_mismatch@<index>` | Added when a first, interior or last active frame carries any pixel problem. |

The tests build each negative control from the good `py-fixture-rgba` case:
square shifted one pixel right on every active frame reports
`shifted_alpha@1` through `shifted_alpha@4` and no problem on inactive
frames; the same shift on interior frame 2 only still reports
`shifted_alpha@2`; recolouring the square reports `tint_change@<index>`
with no `shifted_alpha@` code; a flat frame 2 reports `flat_actual@2`;
an appended or dropped frame reports `frame_count_mismatch`. Offsetting
the square one frame late (absent on frame 1, present on frame 5, plate
unchanged) reports `pixel_mismatch@1` with `temporal_shift@1` and
`active_frame_mismatch@1`, and `pixel_mismatch@5` with `temporal_shift@5`
(frame 5 is inactive, so no active-frame code), with no `shifted_alpha@`
code and no `frame_count_mismatch`; a spatial shift is never reported as
`temporal_shift@`. The temporal check looks one frame each way only; an
offset of two or more frames is still caught, but only as
`pixel_mismatch@<index>`.

## Status rules (current, stale, reopened, unavailable)

A copy record is `{status, identity}`. The identity fields are the
`astrid.clip-copy.v1` fields pinned for PG-3 in `capabilities.md`
(PG-1 evidence, on the plan-138 branch): `contract`,
`timeline`, `revision`, `clip`, `renderer`, `snapshot`, `checked_sources`.
Parameters, inputs and profile enter through the snapshot digest
(`snapshot_digest` in the script), never through a filename, so a tint
change at the same revision string still changes the identity.

The copy is final-ready only when status is `current` and every identity
field equals the saved revision identity. Otherwise:

| Code | Meaning |
| --- | --- |
| `identity_mismatch:revision` | Copy revision (or that field) differs from the saved revision. |
| `identity_mismatch:snapshot` | Snapshot digest differs: parameters, inputs or profile changed. |
| `stale_presented_as_current` | Identity mismatch labelled `current`: a late-finishing older copy must not stand in for the current revision. |
| `copy_stale` | Identity mismatch correctly labelled `stale`: visible, but final output stays denied until a current copy exists. |
| `copy_reopened` | The product labels the copy `reopened` (the App's `CLIP_COPY_STATUSES` value for the last approved copy denied at reopen): visible, but final output stays denied. |
| `copy_unavailable` | No usable copy: inspection may continue, final output is denied. |
| `unknown_status` | Status outside `current`, `stale`, `reopened`, `unavailable`. |

Pinned scenario: saved revision B (`py-fixture-rgba-B`) with the revision A
copy finishing late and labelled `current` reports
`identity_mismatch:revision`, `identity_mismatch:snapshot` and
`stale_presented_as_current`. Relabelling the same copy `stale` reports
`copy_stale` instead. Cancellation semantics stay with the provider
(PG-3): lookup keeps the last approved copy, and this oracle only judges
the record that lookup presents.

## Timing and cost record rules

Every sample carries one timing record. Absent and null measurements are
missing; a measured zero is present and passes. The journey check 4 fields
are required as follows:

| Field | Rule |
| --- | --- |
| `elapsed_s`, `cpu_s`, `setup_s`, `machine_wait_s` | Numbers at least 0; setup and machine wait are recorded separately from elapsed. |
| `peak_rss_bytes`, `scratch_high_water_bytes`, `retained_bytes` | Integral byte counts at least 0. |
| `cache_hits`, `retries` | Integral counts at least 0; 0 is a measured value, not a gap. |
| `command`, `host` | Non-empty strings. |
| `versions` | Non-empty mapping of surface to pinned value. |
| `cache_state` | `cold` (empty disposable cache) or `warm`, recorded per run. |

Codes: `missing_timing:<field>` for an absent or null numeric field,
`missing_measurement:<field>` for an absent or null context field, and
`invalid_timing:<field>` for a boolean, a non-number, a fractional count
or a negative value. The tests remove or null every numeric field in turn
and require `missing_timing:` for each, then pass a record whose
`machine_wait_s`, `cache_hits` and `retries` are measured zeros.

## Synthetic sample cost record

The fixture timing records are synthetic samples of the accounting shape,
not measurements: no producer ran and no host is described. They pin the
cold and warm distinction and the retained-bytes arithmetic only.

| Case | Cache | elapsed_s | cpu_s | setup_s | machine_wait_s | peak_rss_bytes | scratch_high_water_bytes | retained_bytes | cache_hits | retries |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `managed-file` | cold | 1.25 | 1.0 | 0.4 | 0.0 | 16777216 | 8192 | 4608 | 0 | 0 |
| `py-fixture-rgba` | cold | 1.25 | 1.0 | 0.4 | 0.0 | 16777216 | 8192 | 4608 | 0 | 0 |
| `remotion-js` | warm | 1.25 | 1.0 | 0.4 | 0.0 | 16777216 | 8192 | 4608 | 3 | 0 |
| `py-fixture-rgba-B` | warm | 1.25 | 1.0 | 0.4 | 0.0 | 16777216 | 8192 | 4608 | 1 | 0 |

TF-3 replaces every number in this table with a measured cold run and a
measured warm run on the frozen installation, one input changed for the
invalidation check, setup and machine wait measured separately, and raw
samples retained. Missing measurements stay missing there too.

## Commands

From the Dev root:

```text
python3 -m unittest discover -s plans/138-portable-producers-in-the-stage/evidence -p test_local.py
python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py --fixture plans/138-portable-producers-in-the-stage/evidence/samples.json
python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py SAMPLE.json
python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py --emit-fixture plans/138-portable-producers-in-the-stage/evidence/samples.json
```

The fixture command prints one `OK <case>` line per good case and exits 0;
the tests assert that `--emit-fixture` regenerates the committed
[samples.json](samples.json) exactly, so the fixture cannot drift from the
generator recipe. PG-5 extends the same script and test with landed
fixture receipts; TF-3 feeds it extracted installed frames after declaring
any profile conversion.

## How downstream cards consume this file

| Card | Pins taken from here |
| --- | --- |
| PG-5 | Problem codes, identity fields, timing fields, fixture regeneration rule and CLI exit contract; landed receipts replace the synthetic actual frames. |
| TF-3 | Source matrix, recipe, declared-profile rule and first/interior/last active-frame inspection; installed extraction, conversion and host measurements are supplied there. |
| R19 (via the lane brief) | Exact comparison commands, small synthetic fixtures and the missing-versus-zero timing rule. |

## What the script does not model

The oracle judges one presented record at a time. From journey check 3 it
covers only the stale label (`stale_presented_as_current`, `copy_stale`)
and the final-output gate. It does not model, and makes no claim about:

- opening, inspecting, cancelling and reloading a disposable project
  without invoking a producer;
- cancelling a render (cancellation semantics stay with PG-3's provider);
- undo in the source project;
- playing the approved copy with the pinned descriptor retained and only
  the execution runtime unavailable, then restoring the adapter and
  re-rendering.

Those steps need the installed product and stay with TF-3 (and PG-3 for
cancellation). From journey check 1 it re-runs nothing: the PG-1 inventory
is consumed as the accepted pins in [capabilities.md](capabilities.md).

Claims left:

- No installed Python producer exists at the pinned shas; the adapter is
  proven on a test fixture only (Lead RULING). TF-3 replays the file and
  Remotion examples and the fixture.
- TF-3 installed playback and measurements: extracting real frames for
  the managed file and the Remotion composition on the frozen build, and
  for the `py_fixture` adapter test fixture, declaring each profile
  conversion before comparison, replaying this matrix, and measuring cold
  and warm cost (elapsed, CPU, peak RSS, scratch, retained bytes, cache
  hits, retries, setup and machine wait) on that host.
- TF-3 (with PG-3) owns the journey check 3 steps listed under "What the
  script does not model".

No installed claim is made by this file.
