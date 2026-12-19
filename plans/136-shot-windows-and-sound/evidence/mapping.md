# SWN-2a — Specify the reversible edit

[Plan](../plan.md) · [Tasks](../tasks.md) · [Inputs](../inputs.md) · Sound vectors (`audio.md`) · [Lane brief](../../../releases/18/briefs/timeline-fit.md)

This is a read-only trace of one edit: shortening the second use of a shared
shot without touching the shot. It names the mounted App save path, the request
it must send, the provider code that takes it, the inverse, how each reader
shows the result and where the linked sound goes on both projections. Every
line reference was read in the pinned clones with `git show <sha>:<path>`;
nothing was executed, no test was run and no projection was rendered for this
file. It changes no behaviour. Where the pinned sources cannot settle a point,
the point is listed as open and held for the owner in [section 8](#8-open-questions-and-held-expansions).

**Bases.** Agent `a70022ae4737bf099621141bc8e63423ddb9b47b` (the SWN-1 merge),
App `ddea17442796d0f377be159846bd006687107d31`, Runtime
`385d4b514cead624b710057d6acd88c32e97513c`. These are newer than the bases
SWN-2 read (Agent `f7efe996`, App `bf30631f`, Runtime `6887d5ff`):
the projection and validation lines it cites were re-read here at the newer
pins and the line numbers below are those of the newer pins. The sound vectors
and every SWN-1 assertion are kept as written.

**SWN-2b revision (13 Dec 2026).** This revision corrects the trace to the
pinned code and to the Lead's decisions after RS1 round 1 (HOLD; RS1 Finding 8
for the textual items): the mounted save chain no longer names
`commitSession.ts`, the mounted undo is the local-save handoff's, the App shot
publish and `timeline.restructure` are named as window writers, the child gain
spelling is `volume`, V7 and the bus spellings are carried to R19, and there is
no reader fence for App clients at or before the pin (decision (b), a claim
left; see [inputs](../inputs.md)). The revised mapping goes to review R, not to
a second RS1 (decision (e)). Every changed citation was re-read with
`git show` at the pins above.

## State at the plan heads (R1.3, refreshed 19 Dec 2026)

Sections 1 to 8 below trace the pinned bases, which predate this plan's
implementation cards. They are the pre-plan behaviour, not the shipped state.
Do not take them for what a current build does. The shipped state for this
plan is the heads of `release/18/plan-136`:

| Repository | Plan head |
| --- | --- |
| Agent | `541e7a04993b8cb533e6bed7f62280ef636a98f5` (SWN-5b) |
| App | `015cfa78a0bf82964d7f437ee309640db924cecc` (SWN-5b) |
| Runtime | `eb3da161bde950cc273906934e4eca7f77ca453f` |
| Dev | `3ae9ba471ce87e7a7782beffb805a838a78c809e` (SWN-10a) |

The Dev head is historical: it was the head at the time of this refresh;
it moves to this card's own commit when R1.3 is accepted. Review round R reviewed Agent `424ce871`
(SWN-9); SWN-10 (`e488ed20`, the ffmpeg real route and the render-length
rule) was accepted after it and was not reviewed in R. SWN-5b (`541e7a049`,
`015cfa78a`) landed on Agent and App on 19 Dec 2026, after R, and was not
reviewed in R.

At those heads the pinned statements below no longer hold:

- **The cut is admitted and kept.** Section 2.3's refusal is pin behaviour.
  SWN-3 (`0860179b5`) admits a pure window shrink under the RS1 Finding 5
  rule, and SWN-3a (`7f0e4a500`) keeps a window opened shorter than its last
  picture through Agent save, publish and `timeline.restructure`. Claims
  left: `AttachedCheckout` keeps the old behaviour, a fresh `Checkout` built
  from an edited candidate treats a grown picture as a cut, older Agent
  writers revert a cut last use, and a cut on a stored chapter film is not
  covered.
- **The gesture is bound.** Section 1's "no production gesture" is superseded
  by SWN-4 (`09551643a`) and SWN-4a (`19bdcce70`): one outer end-edge handle
  per occurrence group sends an `occurrence-window` basis on the mounted
  local-save chain, and the mounted handoff `undo()` of section 3 is the
  inverse. Section 1's chain, selection rule and refusal rows remain the
  pin trace.
- **The App reader reads the authored window.** Section 4's "The authored
  `duration_ms` is not an input" is false after SWN-6a (`66249651f`): the
  effective window is the minimum of the authored `duration_ms`, the content
  extent and the next same-lane occurrence. App clients at or before
  `ddea1744` still ignore it (Lead decision (b), section 8.2: a claim left,
  not a fence). SWN-4b (`1cb5f839b`) also keeps the authored window on the
  App shot publish, where section 4's writer row wrote the content extent
  back. R1.1 (`ed69d1fc5e366ae108e29345807cb94a2247d78c`) fixes review R
  Finding 1: a popup clip edit on a cut use keeps the authored row in draft
  and publish. SWN-11 (`0c4d4703071260288cb4bb547104dcba7e043555`) moves a
  matching stale pause from the old content end to the cut before publish;
  popup saves that change overrun content length remain refused. Installed
  publish remains TF-1; shot settings save, rename and the A2 local-save path
  remain unproved. See the [R1.1 ruling](https://github.com/banodoco/astrid-dev/issues/4450#issuecomment-7677243317)
  and [SWN-11 ruling](https://github.com/banodoco/astrid-dev/issues/4450#issuecomment-7677817614)
  for further undo and edge-case claims.
- **Sound is per use, and the audio source offset applies.** Section 5's
  "merged under its raw track id, once" is false after SWN-5 (`71bfbb11d`)
  and SWN-6 (`ea44596e2`): each occurrence gets its own child-audio
  instance, on a lane whose lane (track) id is `<occurrence>~<id>` only when
  more than one occurrence declares the same child audio id; the clip
  instance key stays `<occurrence>:<clip id>` as section 7 says. Both readers
  take child `volume` and clip `muted`. Section 5's "Source offset on audio: Not applied" and section 7's
  agreement on ignoring it are false after the V5 ruling in SWN-5a
  (`eb3da161b`): for audio only, the occurrence `source_offset` enters the
  child window on both readers, and occurrence `speed` stays metadata-only.
  Authoring a non-zero audio `source_offset` is still refused on both
  clients in R18. R1.2 records V5 as a read-side rule for stored documents.
  No R18 projection writes a bus field; V7 stays carried
  to R19 (section 8.5).
- **Two more pin statements are superseded.** Section 6's Copy/Sound cell
  "merged into one audio lane on both pinned projections" and section 7's
  "disagree on where the window comes from" are accurate at the pins and
  superseded at the heads: a copy now gets `<occurrence>~<id>` lanes when
  more than one occurrence declares the id, and after SWN-6a the App reads
  the authored row, min(authored, extent, next).
- **Windows have registry writers.** Section 8.6's opening sentence is
  corrected there: `timeline.restructure` writes existing windows through
  the SDK film-length sync, and SWN-3a reconciles that sync with a cut.
- **Rendering.** At the Agent head the managed render mixes clips at their
  timeline positions and runs to the end of the last clip on any track, so
  the V4 score past the picture renders over black (SWN-7, SWN-9, SWN-10).

Anything the pins settle and the cards above did not change still holds as
written, including the request shape and guards in section 2, the inverse in
section 3 and the open questions in section 8 that the cards listed here did
not close.

## Outcome in one paragraph

The edit is one `doc.patch` `set` on the parent payload:
`["occurrences", "occurrence_id:<second use>", "duration_ms"]`, with the
current value as its `before` guard. One registry verb does write existing
windows: `timeline.restructure` runs the SDK film-length sync that sets the
last use's `duration_ms` from its last picture (section 8.6), so a cut last use
would be lengthened back on the next Agent save, publish or restructure until
SWN-3a. No new verb is needed to express the cut and none is proposed. On the pinned Agent the request is representable and guarded
but refused: the shared child clip ends after the shortened window, and the
final-candidate check judges a pure window change by the same rule as a child
edit (`invalid_document`). The Agent reader already shows such a window
correctly and clips the linked sound with it; the App reader at its pin does
not read the authored window at all, so the two readers would disagree once
the cut lands. The inverse is provider-derived and needs no second client
patch. Three schema questions were open at SWN-2a: how validation tells a
window cut from a child edit is now SWN-3's rule to implement; older App
readers are not fenced (Lead decision (b): a claim left, section 8.2); and the
durable spelling of an explicit bus is carried to R19 (decision (c),
section 8.5).

## 1. The mounted gesture, App trace

At `ddea1744` no production gesture ends in an occurrence window change. The
trace below is therefore the path that exists up to the refusal, and the point
where SWN-4 must bind. The mounted save chain today is
`hooks/useTimelineSave.ts:491` → `createTimelineLocalSaveHandoff`
(`hooks/timelineLocalSaveHandoff.ts:388`) → `localSaveSession`
(`commands/localSaveSession.ts`, `appendDocument` `:506-514`) →
`documentPatchIntent` (`commands/documentPatchIntent.ts`) → the commit outbox.
SWN-4 binds the gesture on that chain; `commitSession.ts` is not on it.

| Step | Path | What it does at the pin |
| --- | --- | --- |
| Handles | `src/tools/video-editor/components/TimelineEditor/ClipAction.tsx:43`, `ShotGroupOverlay.tsx:358-365` | Group members hide their clip-level handles; the overlay comment says edge handles were removed and clip handles route through `handleResizePointerDown`. |
| Resize end | `components/TimelineEditor/TimelineEditorCore.tsx:374,431,975` → `hooks/useClipResize.ts:233-398` | `onClipEdgeResizeEnd` calls `applyEdit` with a `gestureBasis` of `kind: 'trim'` (`hooks/timelineLocalSaveHandoff.ts:28-34`). |
| Ownership check | `hooks/timelineLocalSaveHandoff.ts:153-254`, `559-640`, `698-711` | Two paths. An edit that names no gesture (`gestureBasis === undefined`, `:578`) goes through `unnamedEditRefusal`: a pinned group clip is refused "…belongs to a pinned shot group yet" (`:208-209`) and a shot's own clip "Can't change a shot's own clips from here yet" (`:211-214`), recorded as `child-ownership-unavailable` (`:578-580`). The mounted trim names a gesture (`kind: 'trim'`, `:573`), so it skips that check and takes the clip-gesture branch (`:698`): a clip with no unique row in the authored source is refused `gesture-clip-ambiguous` (`:702-706`), and a clip of a pinned group "Can't trim or split a clip that belongs to a pinned shot group yet", `child-ownership-unavailable` (`:709-710`). |
| Command route | `hooks/useTimelineCommandsService.ts:697,759,833` | Move (`:697`), trim (`:759`) and split (`:833`) of a pinned group clip return `pinned_group_edit_blocked`. |
| Session port | `commands/commitSession.ts:1032-1087` | `clipTrimPort.capture` refuses any clip whose `app.canonical.occurrenceId` is set: "Trim requires one literal parent clip identity" (`:1041-1043`). This is the ordinary parent clip port, in the unmounted session; it refuses occurrences explicitly. |
| Occurrence ports (unmounted) | `commands/commitSession.ts:646-679`, `1148-1184`, exported `:1335-1349` | `occurrenceDuplicatePort` (copy, `select: occurrence:<id>`) and `shotSetPort` (`select: occurrence:<id>/shot`, name and settings). Each `capture` checks the displayed head against the raw basis, `finish` re-executes on the live bundle, `submit` requires the same generation and bundle. No non-test file imports `commitSession` at the pin and `createTimelineCommandSession` (`:177`) has test-only callers, so these ports are not reachable from production. |
| Gesture wrappers | `commands/occurrenceDuplicateGesture.ts:21-43`, `shotSetGesture.ts:21-68`, `clipTrimGesture.ts:22-40` | At `ddea1744` these wrappers have callers only in test files; `captureClipTrimEdit` requires `select === parent/clip:<id>`. |
| Duplicate entry | `components/AstridTimelineEditor.tsx:346-361`, `:619` | `onShotGroupDuplicate` in document-shot mode calls `duplicateIndependentShot` with new `-copy-<suffix>` shot, revision, internal and occurrence ids. |

The projected clip a gesture sees carries its owner in `app.canonical`:
`occurrenceId`, `rawClipId` and `clipRef` `occurrence:<id>/clip:<raw id>`
(`data/shotCompositionProjection.ts:461-472`); `resolveOwnedClipRef` in
`commitSession.ts:861-891` is the unmounted session's owner-scoped check.
Selection for SWN-4 is frozen by RS1 Finding 1: resolve
`app.canonical.occurrenceId` to the authored row
`parent_revision.payload.occurrences[occurrence_id]`, never by ordinal or clip
id, on the mounted local-save chain above. SWN-4a adds the outer end-edge
handle and SWN-4 binds the capture branch beside the ordinary trim branch.

## 2. The request

### 2.1 Shape

`doc.patch` has `select: null`, `version: "1"` and `args.changes`
([Runtime contract](https://github.com/banodoco/astrid-runtime/blob/385d4b514cead624b710057d6acd88c32e97513c/contract/commit-v2.md#L276-L285)
`contract/commit-v2.md:278-282`; Agent `astrid/sdk/timeline/_doc_patch_schema.py:8-11,37-41`).
A `set` carries `ref`, `path`, tagged `before` and `value`.

```json
{
  "schema_version": 1,
  "op": "doc.patch",
  "version": "1",
  "select": null,
  "args": {
    "changes": [
      {
        "op": "set",
        "ref": "parent",
        "path": ["occurrences", "occurrence_id:u2", "duration_ms"],
        "before": { "state": "present", "value": 3000 },
        "value": 2500
      }
    ]
  }
}
```

This is the SWN-1 `_cut` shape
([Agent](https://github.com/banodoco/astrid-agent/blob/a70022ae4737bf099621141bc8e63423ddb9b47b/tests/editing_conformance/test_doc_patch_occurrence_history.py#L106-L108)
`tests/editing_conformance/test_doc_patch_occurrence_history.py:106-108`;
command envelope `tests/editing_conformance/test_doc_patch_v2.py:30-42`) with
the numbers of vector V4: u2 runs [72,144) frames, which is
3000 ms at 24 fps; twelve frames off the end leaves [72,132), 2500 ms. The
`before` value is read from the current document, never typed in.

### 2.2 Why this shape and not another

- **Addressing.** `occurrences` is an identity-keyed array under `parent`
  (`astrid/sdk/timeline/_doc_patch.py:9-17`). An item is addressed by the token
  `occurrence_id:<id>`, never by position (`:39-63`). `duration_ms` is an
  ordinary field of the row: `validate_submitted_change` refuses a third path
  token only when it is `occurrence_id`, `shot_id`, `shot_revision_id` or
  `revision_id` (`:370-387`). The App's own diff encoder emits exactly this
  change for a changed occurrence leaf (`commands/documentPatchIntent.ts:161-165,196-212`)
  and refuses any change to the managed edge or identity of a row (`:140-148`).
- **App request.** `buildRequest`, in the unmounted `commitSession.ts`, posts to
  `/v1/projects/<id>/timelines/<id>/commit` with `api_version`,
  `base_revision_id`, `base_publication_id`, `commands`, `label`, `steps` (the
  patch under `patch`) and `source: {via: 'app'}`; it sets `merge: 'atomic'`
  when patches exist (`commands/commitSession.ts:218-237`). The mounted
  `localSaveSession` builds the same commit request on its own chain
  (`commands/localSaveSession.ts:330-356`). SWN-1 submits with
  `reads: []` (`test_doc_patch_occurrence_history.py:140`).
- **Guards.** Three checks protect the stale case. The item must still exist
  with that identity (`_doc_patch.py:94-101`). `before` is compared with the
  stored value and a mismatch raises `previous_value_mismatch` (`:410-412`),
  which SWN-1 pins with `before_ms=9999` (`test_doc_patch_occurrence_history.py:197-204`).
  A later publication that wrote the same field or its ancestor refuses the
  rebase (`astrid/sdk/timeline/_commit_patch.py:998-1017`;
  `contract/commit-v2.md:604-612`). Order changes of the array are also
  guarded (`_doc_patch.py:401-404`).

### 2.3 What the Agent does with it

| Stage | Path at `a70022ae4` | Result for this request |
| --- | --- | --- |
| Resolve | `astrid/sdk/timeline/_doc_patch.py:155-164,174-183,194-233` | `parent` payload rows are built from `bundle['placements']`; `['occurrences','occurrence_id:u2','duration_ms']` maps to the native site `('occurrence:u2', ['duration_ms'])`. |
| Apply | `_doc_patch.py:390-468` | The row value is replaced; item identity cannot change. |
| Install | `_doc_patch.py:235-278` | The occurrence row is rewritten through its native site. Only a whole-row replacement is adjusted (`:260-264`): it drops `shot_revision_id` and `revision_id` and takes `shot_id` from the native row. This request writes the leaf `duration_ms`, so its value is assigned as sent (`:266`). |
| Final validation | `astrid/sdk/timeline/validation.py:1005-1051` | Refused: `invalid_document`, "timeline interval must fit the occurrence's half-open bounds" (`:519-525`). |
| Reader check | `astrid/sdk/timeline/commit.py:1546-1556` | "What a commit accepts, every reader must be able to open": the candidate is compared with the baseline document. Not reached on refusal. |
| Document links | `commit.py:330-343` | A parent-only edit reuses the original immutable shot images; the shot and internal revisions are not rewritten. |

The refusal is the SWN-1 defect, not a guard to keep. The placement loop sets
`bound = duration_ms / 1000` for the addressed occurrence (`validation.py:1017`)
and validates u2's own authoring copy of the child clip list against it
(`:1018-1023`, `:1047-1051`). The baseline is the matching internal timeline
of the baseline document, kept only when `source_mapping` shows the same shot
and internal timeline (`:1024-1037`); it is also dropped unless the placement
`shot_id` and the candidate `project_id` and `timeline_id` still match the
baseline (`validation.py:1034-1037` sets `baseline_internal = {}`), with u2's
old bound read from the baseline row (`:1038-1046`). The child did not change
(`timing_changed` is false, `:514-515`) but the bound did (`:518`), so the
check runs (`:519`) and the retained child clip, which ends after the new bound,
fails (`:525`) unless `_retained_overrun_does_not_worsen` (`:442-484`)
allows it, and for this request it does not. Its inputs are all present: the
retained child has a prior row, and the baseline bound is u2's old
`duration_ms` / 1000, 3 s, because the shot and internal timeline are the
same (`:1034-1046`, passed as `baseline_bound` at `:1047-1051`). The clip
passes every sameness test, since it did not change: all fields but its start
(`:455-460`), its asset selection and registry entry (`:461-474`), and its own
duration against its own prior duration (`:480-481`). It fails the last test
(`:482-484`): the previous overrun is measured against the old bound and the
current one against the new, and with the clip unchanged a bound 500 ms
shorter makes the current overrun larger than the previous one whatever the
previous one was (from 0 when the clip ended inside the old window, as in the
SWN-1 fixture, where the child ends at 7 s inside a 10 s window), so
`current_overrun <= previous_overrun` is false. The allowance keeps an old
overrun alive across a start shift only; it never lets the window shrink past
a retained clip. The pinned pairs are 7000 ms accepted, 6999
and 6500 refused, with history unchanged on refusal
(`test_doc_patch_occurrence_history.py:134-146`).

## 3. The inverse

The inverse is derived by the provider from the recorded step. The client sends
no second patch.

- **Agent.** Each `doc.patch` step records its changes. An inverse of a step
  carries `_inverse_effects` computed by `inverse_changes`
  (`astrid/sdk/timeline/_step_undo.py:389-394`), and a record whose effects do
  not equal that derivation is rejected (`astrid/sdk/timeline/inverse.py:991-1011`).
  For this request the derived effect is the same `set` with `before` present
  at 2500 and value 3000 (`astrid/sdk/timeline/_doc_patch.py:548-577`).
- **App.** The mounted undo is the local-save handoff's: an accepted commit's
  publication is an undo target, and `undo()`
  (`hooks/timelineLocalSaveHandoff.ts:1153-1156`, reached through
  `hooks/useTimelineState.ts:685`) enqueues
  `{op: 'timeline.inverse', select: null, args: {publications: [<publication id>]}}`
  through `appendInverse` (`hooks/timelineLocalSaveHandoff.ts:408-426`). Two
  other App inverse builders exist and neither is mounted at the pin: the
  `commitSession.ts` session undo (`:1403-1407`; its shape is pinned for the
  duplicate port by `commands/commitSession.occurrenceDuplicate.test.ts:132-135`)
  and `DataProvider.undoTimeline`
  (`integrations/runtime/dataProvider.ts:800-829`), the unmounted second
  inverse builder, which has no UI caller. SWN-4 keeps the handoff undo and
  leaves both unmounted builders untouched.
- **Guards.** Two are required and neither cascades
  ([contract](https://github.com/banodoco/astrid-runtime/blob/385d4b514cead624b710057d6acd88c32e97513c/contract/commit-v2.md#L1630-L1648)
  `contract/commit-v2.md:1630-1642`): the current value must still be the
  recorded after state, and any later accepted publication that wrote the
  field, its ancestor or a dependent read refuses the undo even if the bytes
  are equal again. Unknown history is `history_unavailable`, never permission.
  Runtime maps that reason to a diagnostic tag (`runtime_protocol/timeline_commit_execution.py:483-500`).

So "undo restores the original window" (SWN-3) means: undo of this publication
sets `duration_ms` back to 3000 on u2 only, unless a later publication touched
u2's row, in which case the undo is refused and nothing changes.

## 4. Reader behaviour on the two traces

| Reader | Where the window is read | Result for u2 with `duration_ms` 2500 |
| --- | --- | --- |
| Agent projection | `astrid/core/timeline/shot_composition_projection.py:410-426` | Start and duration come from the occurrence's own `duration_ms`. |
| Agent clipping | `shot_composition_projection.py:450-462` | A child clip is dropped if it starts at or after the occurrence end; otherwise its visible duration is cut to the occurrence end and `hold` or `to` is rewritten. |
| App projection | `data/shotCompositionAdapter.ts:226` reads `duration_ms`; `data/shotCompositionProjection.ts:706-715` replaces it | The effective duration is `timelineOccurrenceEffectiveDurationMs`: content extent, capped by the next occurrence on the same lane (`data/shotCompositionTiming.ts:78-88,118-143`). The authored `duration_ms` is not an input. |
| App clipping | `shotCompositionProjection.ts:579-591` | Clips are clamped to the effective duration, not the authored one. |
| App stored value | `shotCompositionProjection.ts:560-575` | The authored duration survives only as view metadata: `canonicalTiming.occurrenceDurationMs` and `storedOccurrenceDurationMs`. |
| App local editor rule | `data/shotCompositionEditor.ts:598-630` | `trimCanonicalOccurrence` refuses any duration other than the content extent. No non-test callers at the pin. |
| App shot publish writer | `data/shotCompositionEditor.ts:276-290` (`updateCanonicalShotRevision`) | Sets the occurrence `duration_ms` to `timelineContentExtentMs(...)` whenever the patch passes no `occurrenceDurationMs` (`:277-289`), and forks a shared shot (`:262-268`). A settings, name or timeline publish of a cut use would write the content extent back until SWN-4b. Production callers are `travel-between-images/pages/ShotEditorView.tsx:161,304` and `travel-between-images/components/shotTimelineDataProvider.ts:1750`, publishing through `publishParentComposition` (`integrations/runtime/dataProvider.ts:275-313`). |

Reading the source, and without running it: with content extent 3000 ms on both
uses, the App would project u2's picture over [72,144) and not show the black
gap in [132,144), while the Agent projects [72,132). The rule that the
authored `duration_ms` is not an input is read from the code
(`data/shotCompositionTiming.ts:135-143`, `data/shotCompositionProjection.ts:706-715`),
not from a test. The nearest App test pins only the cap: a still whose
content-derived hold is 3 s is clamped to 1.5 s by the next same-lane
occurrence (`data/shotCompositionProjection.test.ts:84-96`). This
is a cross-client invariant that no pinned source settles: see open question 2.

Runtime stores `duration_ms` as a column of the occurrence row
(`runtime_protocol/store.py:514`, the column list of
`composition_revision_occurrences`) with a positivity check
(`runtime_protocol/canonical_schema.py:423`, `CHECK (duration_ms > 0)`) and copies it into
commit baselines (`runtime_protocol/timeline_commit_baseline.py:165`). Whether
every Runtime reader accepts a window shorter than the content extent was not
traced.

## 5. Sound destinations on both traces, for this request

The request writes one occurrence field. It addresses no track, clip, bus or
the score. What changes is where each reader ends u2's own clips.

| Sound object | Agent, `astrid/core/timeline/shot_composition_projection.py` | App, `src/tools/video-editor/data/shotCompositionProjection.ts` |
| --- | --- | --- |
| Linked audio of u2 | The child audio track is merged under its raw track id, once (`:371-384`). The instance is `<occurrence>:<clip id>` (`:477`), starts at occurrence start plus child `at` (`:450`) and ends at the occurrence end (`:454-457`). | Same merge rule: the audio id is kept when nothing collides, else `<occurrence>~<id>` (`:313-345`, `:511-513`). Instance `<occurrence>:<clip id>` (`:461`), `at` (`:533`), clamp (`:579-591`). |
| Source offset on audio | Not applied to audio (`:464`). | Not applied to audio (`:485-488`, `:538-541`). |
| Gain and mute | Child clip `volume` times occurrence `gain`; occurrence mute zeroes it (`:505-511`). The Agent reads no child `gain` and no child `muted`. | `gain = childGain * occurrenceGain`, `muted`, written as `volume` (`:503-506`, `:548`), where child gain is `rawClip.gain ?? rawClip.volume` and child mute is `muted` or `mute`. |
| First use, u1 | Untouched: the request does not address its row. | Untouched. |
| Free score | Untouched: only the addressed path is written (`astrid/sdk/timeline/_doc_patch.py:87-106`). | Untouched. |
| Explicit bus | No field or verb names one. | No field or verb names one. |

On the pinned Agent, V4's readback follows from the table: u2's Tone A instance
plays on [72,132) and is silent after, u1 and the score are unchanged. On the
pinned App it does not, because of the window rule in section 4: the instance
would run to the content extent. SWN-6a changes that projection; this file only
locates it. The shared child gain spelling is `volume` on both readers
(RS1.6, owned by SWN-5 and SWN-6): a fixture spelled with a child `gain` would
read 0.2 on the App and 1.0 on the Agent.

V7 (explicit bus) is the only vector that may name a shared destination
(audio.md, Reading the vectors downstream). No pinned source has a
spelling for it, so it is carried to R19 under Lead decision (c) with open
spellings 2 and 5; no R18 projection writes a bus field (open question 5).

## 6. Placement window, child edit and copy

| | Placement window (V4) | Child edit | Copy |
| --- | --- | --- | --- |
| What changes | The occurrence row: `duration_ms` of one use | A clip of the shot's internal timeline. Opening the document gives each use of a shared shot its own authoring `shot_id` and its own in-memory copy of the child (`astrid/core/timeline/authoring_bundle.py:8-12,264-274,473-516`). A `doc.patch` on `internal-revision:<id>` writes the copy of every occurrence that references that revision (`astrid/sdk/timeline/_doc_patch.py:133-140,224-233`). A registry verb addressed to one occurrence, such as `placement.move` (`astrid/sdk/timeline/native_placement_commands.py:27-50`), edits only that occurrence's copy (`_command_state.py:177-191`) | A new shot, revision, internal timeline and occurrence (`occurrenceDuplicateCapture.ts:128-246`; `AstridTimelineEditor.tsx:346-361`) |
| Shared source | Unchanged; every other row equal | Through `doc.patch` on the revision: every use's copy changes. Through `placement.move` on u2's clip: only u2's copy changes, and u1 keeps the original image | Original unchanged; a second definition exists |
| Request | `doc.patch` on `parent`, section 2 | `doc.patch` on `internal-revision:<id>`, or a registry verb | App: `duplicateIndependentShot` via `publishParentComposition`; Agent: `occurrence.duplicate` |
| Agent at the pin | Refused `invalid_document` when a child outlasts the window | An overlong child is refused (`validation.py:519-525`; `tests/editing_conformance/test_commit_v2_validation.py`, `test_newly_overlong_child_is_refused_even_at_the_exact_boundary`). `placement.move` on u2's clip of a shared shot is not refused for sharing: its `unsupported_ownership` check (`native_placement_commands.py:30-33`) compares `placement.owners`, the occurrences whose bundle row has the same `shot_id` (`_recording.py:35-39`), with `[owner]`; the occurrence entity is the bundle row (`_command_state.py:239-240`) and each use has its own authoring `shot_id`, so the list is `[owner]`. That ownership check passes here, so `placement.move` is refused only past u2's own duration (`native_placement_commands.py:45-50`) — on top of `move()`'s own refusals for an unscoped or wrong-owner select, a vanished target or track, unsupported clip maps and relations, differing parent and child fps and a negative start (`astrid/sdk/timeline/capture.py:114-173`). On compile, each changed copy is materialized separately as a new shot and internal revision under its own authoring `shot_id` (`authoring_bundle.py:1198-1203` requires materialization when the authoring id differs from the source or the payload changed), and only a copy whose shot and internal payloads still equal their base payloads is pointed back at the original images (`commit.py:338-343`), so u2 would publish as a fork of the shot. Final validation and acceptance of that commit were not traced | Two copies exist and both keep the original. The mounted App copy is `duplicateIndependentShot` (`AstridTimelineEditor.tsx:346-361`, new `-copy-<suffix>` shot, revision, internal and occurrence ids) published through the whole-graph `publishParentComposition` (`dataProvider.ts:275-313`); the Agent verb `occurrence.duplicate` builds the copy by handler and refuses a non-occurrence select (`unsupported_ownership`), legacy groups (`migration_needed`), a vanished source or reused identities (`astrid/sdk/timeline/native_occurrence_duplicate.py:60-95`). Acceptance through a commit is read from one Agent test, not run here: it commits an `occurrence.duplicate` together with a `doc.patch` on the copy to a scratch Runtime and reads the copy back (`tests/sdk/test_timeline_shots_sdk_runtime.py:8-31`). The reader check is not special-cased for it: the copy branch at `commit.py:1549-1555` applies only to a commit whose single record is `timeline.duplicate`, so an `occurrence.duplicate` is checked against the ordinary baseline (`:1546-1548,1556`). Whether a copy of this request's shared shot is accepted was not traced further |
| Inverse | Same field set back | Provider-derived from the child change | Provider-derived; removes the bound created roots (`contract/commit-v2.md:1624-1626`) |
| Sound | u2's instance is clipped; u1 unchanged | Through `doc.patch` on the revision: every use's audio changes. Through `placement.move` on u2: only u2's | A new instance on the new occurrence. A child audio track with the same id and kind is merged into one audio lane on both pinned projections (App `shotCompositionProjection.ts:329-332`, Agent `shot_composition_projection.py:371-384`); the instances stay separate, keyed by occurrence |

The child-edit refusal is correct and stays. The copy does not shorten anything
and breaks "the first use still reads source [24,96)" only by adding a second
definition, which the plan forbids as a way to simulate success. A child move
on u2 alone reaches the same end by another road: read from the sources above,
u2 would stop placing the shared shot and place a fork of it. A `doc.patch` on
`internal-revision:<id>` goes further: both uses have authoring ids distinct
from the source (`authoring_bundle.py:264-274`), so both changed copies are
materialized separately (`:1198-1203`) and neither is relinked to the original
images (`commit.py:338-343`); after it, each use places its own fork. The window cut
is the only one of the three that changes one use while both uses keep placing
the same shot.

## 7. Comparison with captured serializer output

"Captured serializer output" is read here as the App serializer and the corpus
documents its tests hold (`lib/serialize.ts`;
`hooks/timelineLocalSaveHandoff.corpus.test.ts:261`;
`commands/p1EncoderCorpus.test.ts:76-106`). No other capture was supplied.

- `serializeClipForDisk` writes the sanitized raw authored clip, not the
  projection (`lib/serialize.ts:25-31`).
- `restoreStoredCap` drops `storedOccurrenceDurationMs` and puts back the
  authored `canonical` and `canonicalTiming` values (`:33-49`);
  `hasDerivedStoredCap` detects the derived form (`:51-57`).
- So the V4 request changes no serialized clip. Café's picture and `audio`
  child clips serialize identically before and after. The only serialized
  difference is `duration_ms` in u2's row of
  `parent_revision.payload.occurrences`, and the App's local diff emits exactly
  that change (`commands/documentPatchIntent.ts:141-148,196-212`), which
  production callers feed through `commands/localSaveSession.ts:510` and
  `hooks/timelineLocalSaveHandoff.ts:924`.
- The projected timing, including the clamp, is view metadata and never
  reaches disk. A reader that ignores the authored window therefore sees no
  evidence of the cut anywhere in the serialized document except the row
  field. This is the same mismatch as section 4.
- The two projections agree on the instance key (`<occurrence>:<child id>`,
  Agent `:477`, App `:461`) and on ignoring the audio source offset. They
  disagree on where the window comes from.

## 8. Open questions and held expansions

None of these is settled by the pinned sources. Each names the repository that
would own a change; none is proposed as decided.

1. **Telling a window cut from a child edit (Agent, SWN-3).** At the pin the
   final check has two signals: the child did not change (`timing_changed`)
   and the bound did. Whether those two together are enough to admit the cut,
   and whether a cut that begins after a child clip starts (the clip is then
   dropped entirely, Agent `shot_composition_projection.py:452-453`, App
   `shotCompositionProjection.ts:581`) is legal, is for SWN-3, which
   implements RS1 Finding 5.
2. **Reader disagreement (App; Runtime if a durable marker is chosen).** The
   App reader ignores the authored window (section 4). Once SWN-3 admits the
   cut, an App client at or before `ddea1744` shows a different picture from the
   Agent. Lead decision (b), recorded in [inputs](../inputs.md): no reader
   fence for such clients in R18. It is a claim left with release-notes wording,
   and the fence question returns to the Lead only if a Plan 137 transfer test
   imports an archive containing a cut on such an install. SWN-6a is the card
   that makes current App clients read the authored window.
3. **Runtime readers.** Not traced: whether Runtime's own reopen and
   materialization paths accept a window shorter than the content extent.
4. **Source offset shape.** The App adapter reads `source_offset` as a number
   (`shotCompositionAdapter.ts:232-233`); the Agent's SWN-1 fixture carries it
   as a `{start, end}` object. V5 depends on this and the pinned sources do
   not say which is canonical.
5. **Open spellings 1 to 5 of audio.md.** Linked marker, bus
   destination, instance key, per-use audio override and bus gain rule remain
   as SWN-2 left them. The instance key is located (section 7) and the child
   gain spelling is settled in section 5 (`volume` on both readers; RS1.6,
   owned by SWN-5 and SWN-6). Open spellings 2 (bus destination) and 5 (bus
   gain rule) — with V7 and the picture-mute proposal — are carried to R19
   under Lead decision (c): no R18 projection card writes a bus field. Any
   spelling is written first in Runtime, then in the Agent (below). The
   remaining spellings have no spelling on either client at the pin.
6. **Prior art that writes a window (Agent SDK and one registry verb).** One
   registry verb writes an existing occurrence's `duration_ms`:
   `timeline.restructure` (registered at `commands.py:79`; the registry is
   `commands.py:75-115`) calls `_sync_film_length` (`native_restructure.py:34`),
   and the SDK checkout code does the same on the bundle row:
   `_sync_film_length` sets the last shot's `duration_ms` to the end of its
   last picture (`reflow.py:526-547`, write at `:545`). The ripple in
   `_shift_now` (`reflow.py:1033`, reached
   through `_shift_after` at `reflow.py:1027` from the SDK entry points
   `insert_time` and `ripple_delete` in `edits.py:519-531` and
   `edits.py:473`) lengthens an occurrence that inserted time opens
   (`reflow.py:1079`) and shortens one that a ripple delete cuts into
   (`reflow.py:1096`). Before changing any row, that ripple refuses to trim an
   occurrence whose source shot another occurrence also places, counted
   through `source_mapping` (`reflow.py:1050-1068`). That refusal is a
   deliberate difference and it stays: ripple is out of scope for this plan,
   and its shared-shot refusal is the opposite policy to SWN-3's window cut,
   which shortens one use of a shared shot without touching the others.
   SWN-3a has reconciled `_sync_film_length` with a cut at the plan head (see
   the plan-heads section above), and SWN-3 has reconciled validation;
   neither adds a second window rule.
7. **Moving a use (V6, step 2).** No registry verb moves an occurrence:
   `placement.move` moves a child clip and refuses a move past the occurrence
   duration (`native_placement_commands.py:46-50`). An occurrence `start_ms`
   is writable only by `doc.patch` and must be non-negative
   (`validation.py:1014-1016`). Not requested by this plan; named for
   completeness.
8. **Occurrence gain and mute.** Both projections read `gain` and `muted`
   from the occurrence row (section 5), and no validation rule at the pin names
   them. Whether they are authorable on a row is unstated; no vector needs it.
9. **The mounted gesture (App, SWN-4 and SWN-4a).** No production gesture reaches
   an occurrence window at `ddea1744` (section 1). The mounted undo is the
   handoff's (section 3); `DataProvider.undoTimeline` is the unmounted
   second inverse builder, and the `commitSession.ts` undo is likewise
   unmounted at the pin.

**Shared schema writers.** The request in section 2 needs none of them: it uses
`doc.patch` version 1 as it stands.

| Repository | Writers | Would own |
| --- | --- | --- |
| Runtime | `contract/schemas/edit-command.json:1916` (`doc.patch`), `runtime_protocol/schemas/timeline-commit-bundle.json:3477,3525`, `contract/commit-v2.md` | A new registry verb, a durable bus field, a reader fence |
| Agent | `astrid/core/timeline/schema/edit-command.schema.json:1328-1408` (placement verbs), `astrid/sdk/timeline/_doc_patch_schema.py:44-53`, `astrid/sdk/timeline/commands.py:85-87` | The provider side of any verb or field Runtime adds |
| App | No schema of its own; `commands/documentPatchIntent.ts:1` imports Runtime's types | Selection, gesture binding and projection |

**Reasons.** `previous_value_mismatch` and `invalid_document` do not occur in
Runtime's `runtime_protocol/` source at `385d4b5`; the contract lists both as
stable reasons (`contract/commit-v2.md:1411-1412`) and the Agent defines them
(`astrid/sdk/timeline/_commit_errors.py:9-24,33-48`). Reading the code, they
are Agent facts that Runtime passes through; that was not exercised.

## Proof

- Not executed: no test, commit, projection or serializer was run for this
  file. Every statement about behaviour is a reading of the pinned source and is
  marked as such where it depends on running code.
- `python3 scripts/astrid_dev.py check` is the only check for this file. Hosted
  documentation-tests shards on the records PR for `task/136/SWN-2b` are the
  proof venue; a local pass is not the proof.
- SWN-2b (this revision) is textual only: it applies RS1 Finding 8 and the
  Lead's decisions recorded in [inputs](../inputs.md), and the revised mapping
  goes to review R (decision (e)), not to a second RS1. Every changed citation
  was re-read with `git show` at the pins above.
- The SWN-1 selectors are the existing assertions this mapping must keep
  (Agent, at `a70022ae4`):
  `python -m pytest -q tests/editing_conformance/test_doc_patch_occurrence_history.py tests/editing_conformance/test_commit_v2_validation.py`,
  with `tests/editing_conformance/test_doc_patch_v2.py` holding the command
  envelope shape. They pin the current refusal, which SWN-3 changes on purpose.
- The App files pin the mounted handoff, the unmounted `commitSession.ts`
  ports and the gesture wrappers named in section 1 (App, at `ddea1744`):
  `src/tools/video-editor/hooks/timelineLocalSaveHandoff.test.ts`,
  `src/tools/video-editor/hooks/timelineLocalSaveHandoff.unnamed.test.ts`,
  `src/tools/video-editor/hooks/timelineLocalSaveHandoff.corpus.test.ts`,
  `src/tools/video-editor/commands/commitSession.occurrenceDuplicate.test.ts`,
  `src/tools/video-editor/commands/p1EncoderCorpus.test.ts`,
  `src/tools/video-editor/data/shotCompositionProjection.test.ts` and
  `src/tools/video-editor/data/shotCompositionEditor.test.ts`.
