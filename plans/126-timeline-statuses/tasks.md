# Tasks — Timeline statuses

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** TS.

**Critical path:** TS-1 → TS-6 → TS-7 → RS1 → TS-14 → TS-17 → TS-18 → TS-19 → R.

**Test inventory:**
- astrid-agent:
  - `tests/fixtures/timeline/shot-layering-v1.json` and the shot projection tests;
  - the composer and rendering-backend tests;
  - `tests/timeline/` selection and `tag` tests;
  - the shot-plan tests.
- astrid-app: the `timelineOutputProjection`, `timeline-patch` and `TrackLabel` tests.
- astrid-runtime: the timeline schema contract tests.

**Draft status:** each row's focused proof names the behaviour to show. The manager fixes the exact commands at dispatch, against the pinned revisions in [inputs.md](inputs.md#source-identities).

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| TS-1 Runtime schema: an open `status` string on tracks and clips (built-ins plus `x-` prefixed), replacing `role` (no alias). Regenerate the contract artifacts and digests | X | none | astrid-runtime timeline schema and contract artifacts | A document with each built-in and an `x-` status validates. A document with legacy `role` is refused. An unprefixed unknown status is refused. Contract digests are regenerated | [ ] holder: ts1-worker |
| TS-2 Status registry: built-in records `{id, label, colour, renders, description}`, plus project entries from timeline `meta` and pack-declared entries, with the `x-` rule | N | TS-1 | astrid-agent new `astrid/core/timeline/status_vocabulary.py`; element registry reuse | Unit tests: built-ins present; a project entry from `meta` loads; an unprefixed custom id is refused; a pack-declared entry loads | [ ] |
| TS-3 Effective status: clip, else track, else shot occurrence, else `output` | N | TS-2 | astrid-agent `astrid/core/timeline/` resolver; `astrid_ns.py` keys | Unit tests for each fallback level | [ ] |
| TS-4 Setting statuses: `tag(status=)` on clips, track and shot setters, and `--status` on the timeline CLI | N | TS-3 | astrid-agent `astrid/sdk/timeline/model.py` `tag`, shot and track commands, `astrid/packs/timeline/cli.py` | SDK and CLI set each level; an unknown status is refused with the allowed list | [ ] |
| TS-5 Selecting by status: `status=guide` in clip selectors | N | TS-3 | astrid-agent `astrid/sdk/timeline/selection.py` | A selector returns exactly the clips whose effective status matches, including inherited ones | [ ] |
| TS-6 One render predicate: replace the `role == "source"` test in `_exclude_source_tracks` with `renders(effective status)`, and apply it in the audio mix | N | TS-3 | astrid-agent `banodoco_composer.py:127-150`, `astrid/core/rendering/storage.py:508` | Export payload and audio mix omit `draft`, `guide`, `previs`, `reference` and a custom non-rendering status; they keep `output`; a legacy `role` document is refused before render | [ ] |
| TS-7 Shot placement keeps the status instead of rewriting `source` to `output`; update the pinned shared fixture and its digest with the App | X | TS-6 | astrid-agent `shot_composition_projection.py:342-352`, `tests/fixtures/timeline/shot-layering-v1.json`; astrid-app's copy of the fixture | A shot with a `guide` lane and an `output` lane exports only the output lane. The updated fixture digest matches in both repositories | [ ] |
| TS-8 Export length counts only rendering clips ([D2](inputs.md#owner-decisions)) | N | TS-6 | astrid-agent `astrid/core/timeline/duration.py:179-190` and its TypeScript mirror | A `draft` clip past the last `output` clip does not lengthen the export; the editor timeline length still includes it | [ ] |
| TS-9 Re-vendor the TS-1 schema, pin the Runtime commit, regenerate generated files | N | TS-1 | astrid-agent `runtime.lock.json`, vendored schema, `artifacts.json` | Vendor-lock and contract tests pass at the new pin | [ ] |
| TS-10 App types and validation widened from `output`/`source` to statuses | N | TS-1 | astrid-app `types/index.ts:58`, `data/timelineOutputProjection.ts:23-42`, `lib/timeline-domain.ts:2567`, `lib/timeline-patch.ts` (`:311`, `:386`, `:1481`, `:1569`) | App unit tests: every built-in, a custom `x-` status round-trip; legacy `source` and any `role` are refused; an unknown status is refused | [ ] |
| TS-11 App status registry: built-ins plus `meta` entries, with colours | N | TS-10 | astrid-app data layer | A project-defined status appears in the registry with its colour and renders flag | [ ] |
| TS-12 Chips and hatch: coloured chip with initial on clips, track headers and shot bands; hover shows label, description and "not in export"; faint hatch on non-rendering clips | N | TS-11 | astrid-app `components/TimelineEditor/TrackLabel.tsx:402-420`, `ClipAction.tsx` (beside the badges at `:721`) | Component tests for chip, hover text and hatch per status; a screenshot of a shot with every built-in status | [ ] |
| TS-13 Status picker: lists every status; "New status…" sets id, label, colour and renders | N | TS-11 | astrid-app `TrackLabel.tsx:172-192` role select, the clip context menu, the shot band menu; `useTimelineTrackManagement.ts` | Setting a status from each surface writes the field; a new status is saved to `meta` and appears in the picker | [ ] |
| TS-14 Preview toggle, Everything or Output only: Everything plays all lanes with the [D3](inputs.md#owner-decisions) overlap rule and per-lane solo; Output only uses the export projection exactly | S | TS-7, TS-12, RS1 | astrid-app `RemotionPreview.tsx:265-267`, `TimelineFramePreview.tsx:108`, `projectOutputTimelineConfig` (`timelineOutputProjection.ts:90-130`); `lib/renderRouter.ts` unchanged | In Output only, preview frames equal the exported render at sampled times. Everything shows a `draft` clip that export omits. Solo plays one lane | [ ] |
| TS-15 Transcript panel reads the effective status instead of the role | N | TS-10 | astrid-app `vendor/astrid-browser/.../transcript/TranscriptPanel.tsx:65`; astrid-agent `astrid/packs/rendering/ui/transcript/TranscriptPanel.tsx:65` | Transcript words from non-rendering clips are excluded exactly as before for `source` | [ ] |
| TS-16 Retake docs: previs, guide and takes lanes; takes arrive as `draft`; approval makes the take `output`; the finish pass changes statuses instead of swapping clips | N | TS-4 | astrid-agent `astrid/packs/h3_av/docs/retake/` previs, materials, takes, finish and shots SKILL.md files | A cold read against the new commands; every command shown in the docs runs on a fixture project | [ ] |
| TS-17 Shot plans: `takes[]` record the take's clip id; approving a shot promotes that clip to `output` and demotes the shot's other takes to `draft`, in one commit; approval is refused if the take clip is missing | X | TS-4, TS-7 | astrid-agent `astrid/sdk/shot_plan.py`, `timelines shots plan set` | Approve, re-approve with another take, and a missing take clip are each tested; the export shows only the approved take | [ ] |
| TS-18 Placement: `--add-take` also places the take on the shot's takes lane as `draft`; previs and guide material go on their lanes. Resolve or lift the rule that stills use the shot's own track (`commit_session.py:762-763`) | X | TS-17 | astrid-agent `astrid/sdk/timeline/commit_session.py`, the shot CLI | A shot gets a previs clip, an anchor still on a guide lane and two takes, each on its lane with its status, from the CLI alone. If the stills rule cannot be lifted, the escalation is recorded with the reason | [ ] |
| TS-19 Minkhole proof: move the Minkhole cut's shots to lanes and statuses | N | TS-16, TS-18, TS-14 | the owner's Minkhole project (data only) | In the editor, Everything plays every lane with chips; an Output only export matches the approved cut; the render report lists only `output` clips | [ ] |
| RS1 Review stop after the contract (TS-1, TS-6, TS-7); at most 1 round | S | TS-1, TS-6, TS-7 | read-only | The [review workstream](../../agent/roles/manager/review.md) on the integrated contract across the three repositories; findings become rows `RS1.n`; TS-14 onwards depend on this row | [ ] rounds used: 0 of 1 |
| R Final review (at most 1 round, pending the owner's confirmation) | S | all other tasks | read-only | Rounds per the [review workstream](../../agent/roles/manager/review.md); findings become rows `R1.n` | rounds used: 0 of 1 |
