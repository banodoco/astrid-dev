# Release 17 handoff and lane readiness

14 December 2026 · [Lane](../../briefs/steerable-motion.md) · [Inspection pins](steerable-motion.md#inspection-pins) · [Installed qualification](../../qualification.md#steerable-motion)

Apply the [four-default amendment](steerable-motion-subpacks.md) to all earlier handoffs. Use the installed Release 17 candidate as the upgrade fixture. Move the H3 implementation once, retain its compiler and use its resolved reference map. Keep pack discovery and installation in Astrid. Let Retake call the public generator and let RAMP contribute to the generator's point. Neither needs a private API.

## Source reconciliation

Release 17 is still draft. The [landing rule](../../../17.md#rulings) and [H3 qualification rule](../../../../plans/124-release-17-qualification/checks.md#h3-qualification-join) count only work landed at the cut. Follow [Plan 124's run sheet](../../../17/evidence/qualification/qp4-run-sheet-2026-12-13.md). Record the actual installed Agent, Runtime, App, VibeComfy, pack and Dev commits, served manifest, group digests and rollback pair. Compare to the [served Release 16 baseline](../../../17/evidence/qualification/qp2-baseline-2026-12-12.md). A branch tip or an old install manifest alone cannot establish what shipped. Keep single-pass and NKD coverage. Retain all live and native qualification limits.

| Observed input | Reuse or hold |
| --- | --- |
| [Agent cc6087ef](https://github.com/banodoco/astrid-agent/tree/cc6087efb49bfa600beeaaff7907ee87570df1bf) | Inspect the landed implementation of 66, 68 and 70, existing reference bindings, Retake and installer. Preserve actual behavior even where project tracking is still open. Reconcile later fixes before EX-1. |
| [116](https://github.com/banodoco/astrid-agent/tree/d4d4ab1d6940d660c571fd76f112003699241330) and [67](https://github.com/banodoco/astrid-agent/tree/03cf5ea11f8a77275690855c58bc807bce404bd4) | Both have the provider library. They differ in VibeComfy local handoff and release manifest. Check 116 CS-16/17 and P1-S installation recovery against the accepted successor. Keep [P1-C1 through P1-C3](../../../../plans/116-h3-optional-steering-extras/tasks.md) with their owners for provider definitions, committed group identity and delivery to workers. SM-8 must show the exact selected provider reached its worker. Reuse 67 stacking and removal evidence where available. |
| [poms_packs 116](https://github.com/banodoco/poms_packs/tree/3737bdd5eb493c07e41964cfbaa57b41fe613826) and [67](https://github.com/banodoco/poms_packs/tree/d6bf19b4e14c3dc86c5a15d795a520d2456b7d29) | Main has NKD. Compare staged Dials, Experiments and NKD to the released versions. Rename NKD, retain Dials and extract only Omni Reference Blend. Preserve independent dependencies. EX-5 pins a complete stock group before Retake or RAMP defaults change. |
| [126 Agent](https://github.com/banodoco/astrid-agent/tree/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64), [App](https://github.com/banodoco/astrid-app/tree/a19f08f03d817af4ff6483c7160af98653c2401b) and [recast](https://github.com/banodoco/astrid-agent/tree/c2a0f365cb4a28d90e4b4436516ad7d3352c6bec) | Stage fixtures only. Neither inspected App release head has ShotPlanCard. Require the reconciled Agent, Runtime and App contract and inspector before integrating edits. Port the recipe path once with the 126 R18-TAGS owner. Distinguish the close-up guidance in 67 CS-17 from the separate recast work. |
| [47 fixtures](https://github.com/banodoco/astrid-agent/tree/74fb98e708008dcddb35d91df772612fe63ac4dd) and [107](https://github.com/banodoco/astrid-agent/tree/942cef2a0dd31aed680926fde219e3a4284698a9) | Coordinate point rename with the portable fixture owner. Default to single-pass. Exclude HP-8 until handed off. Check 125/128 against the [carry record](../../../17/cut-and-carry.md) before relying on any renderer additions. |

The H3 lane supplies the reconciled donor or a list of retained changes with the Lead's decision. Never replace the integrated release with one of these branches. The orchestrator verifies each plan’s updated inputs at R18-0 and records the exact forward merges and outstanding work. Missing inputs hold only their consumers.

## Generator

- **141 EX-1 and EX-5** preserve [compile_job](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/compile.py#L1643) and the [capability hook](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/extensions/vibecomfy.workflows/hooks.py#L146-L158). Move existing tests with the implementation. From Agent `tests/packs/h3_av/`, preserve `test_native_v2_contract.py`, `test_compile_generalized.py`, `test_provider_snapshot_integration.py` and `test_socket_assembly.py`. Check soft image, clip and audio guides separately from exact stills, native prefix, bridge and insert. Compare requested, sampled and delivered frames, PCM boundaries, prepared source and receipt. Preserve refusal of retired continuation switches and read historical records without rewriting them.
- **140 SM-2 and SM-5** join a stable placement and component to [compiled occurrence, tag and port](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/stages.py#L242-L261). A video and its soundtrack share an occurrence and differ by component. Keep `for` descriptive. Extend the existing snapshot, limits, conflict checks and node accounting. Keep neutral requests unchanged. Preserve unavailable statuses, including any missing ControlNet patch.
- **140 SM-8** compare the [effective job and contribution digests](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/stages.py#L292-L304) with the worker attempt and observed targets. Check two classes on one pinned node source and an insert with a nonzero offset. The [socket assembly label](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/compile.py#L1742) alone cannot establish a frame-map error. Treat these as regression cases. Require independent hardware evidence for actual influence at SM-11.

## Settings

Reuse the [extension registry](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/extensions/registry.py#L333-L354), installed pack index, `astrid packs new`, inspection and validation. Read points, contributions and problems without invoking entries. Keep disabled contributions, pack removal, default decline and a caller's optional use distinct. Use `generation.engine` and `vibecomfy.workflows` as real examples alongside the independent author exercise.

1. **142/PK-8** builds on [group installation](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/transaction.py#L1386-L1410), `select_default_addons`, `read_group`, refresh retry, rollback and [installer receipts](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/installer/default_packs.py#L252-L387). Keep release pin validation in Agent. The current boolean consent and removal history do not demonstrate a durable first-install decline. Test that case through repair, update, rollback and explicit re-add. A caller-installed dependency must remain intact.
2. **142/PK-9** uses the authenticated Runtime channel. The [asset inventory](https://github.com/banodoco/astrid-runtime/blob/889a4159bb84699a6be51a7e886291446d3bb938/runtime_protocol/service.py#L6401-L6414) exposes browser artifacts. Its [write operations](https://github.com/banodoco/astrid-runtime/blob/889a4159bb84699a6be51a7e886291446d3bb938/runtime_protocol/server.py#L885-L902) manage leases. Use the [managed helper pattern](https://github.com/banodoco/astrid-runtime/blob/889a4159bb84699a6be51a7e886291446d3bb938/astrid_runtime/update.py#L294-L302) for a dedicated versioned operation against the installed Agent. Leave the installer update endpoint alone. Refresh Runtime 17 `759fa41ed83e8004abd610966379a6e942902c29` and 18 `889a4159bb84699a6be51a7e886291446d3bb938` at handoff.
3. **142/PK-3 and PK-4** mount the view in [Settings](https://github.com/banodoco/astrid-app/blob/b4bd88b4d09b6dc8be533cc3abe499867e829f9c/src/shared/components/SettingsModal/SettingsModal.tsx#L69-L76). Reuse the [editor refresh journey](https://github.com/banodoco/astrid-app/blob/b4bd88b4d09b6dc8be533cc3abe499867e829f9c/src/tools/video-editor/runtime/runtimePackRefresh.integration.test.ts), initiating changes from Settings. Reconcile a lost acknowledgement with one committed result. Budget 3–5 additional engineering days for PK-9, conditional on reusing the channel and PK-8.

## Retake

Build on [the merged Retake work](../../../17.md#branches) and Plan 118. Keep exact checklist identity. Read the existing document before creating one. Do not equate reuse with completion of the owner's RC-9 scene. Preserve the authored inputs, approval and take IDs even when the workflow is removed.

**Reproduced at the validator boundary.** Run with two Agent source trees at `cc6087efb49bfa600beeaaff7907ee87570df1bf` and `0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64` respectively. The former accepts a stored approved voice take with no clip. The staged [126 converter](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/sdk/shot_plan.py#L770-L795) rejects it. A full installed upgrade may have another migration. Replay this fixture through the actual upgrade before diagnosing data loss.

```python
from pathlib import Path
from runpy import run_path
import sys

old, staged = [run_path(str(Path(root) / "astrid/sdk/shot_plan.py"))
               for root in sys.argv[1:]]
record = {"version": 1, "method": ["V"], "status": "approved",
          "takes": [{"media": "sha256:" + "1" * 64, "covers": ["V"]}]}
assert old["validate_plan"](record, stored=True) == record
try:
    staged["_converted_plan"](record)
except staged["ShotPlanError"] as error:
    assert str(error) == "plan.takes[0].clip must be a non-empty string"
else:
    raise AssertionError("Recheck whether the migration gap has closed")
```

- **141 EX-7 → 143 RT-3** preserve the original record and require the integrated shot owner to resolve a missing clip only from a unique verified association. For an ambiguous or unplaced take, retain history and offer explicit reconciliation. No generated replacement or automatic approval. RT-3 owns the upgrade test even if 126 supplies the fix.
- **143 RT-2 and RT-4** skip both job and approval for Keep. Voice-only needs approval without picture generation. On the integrated 126 contract, exercise two draft takes, one approval, a missing clip, an unchanged picture and restoration of workflow access. Require a separately approved stock job for the real scene.
- **140 SM-7 and SM-9** extend the existing conversion once. Preserve `use`, `step`, `clip`, links and approvals. Repeat migration and reorder the same media twice. Resolve a changing approved-take link before submit. Use [timeline commit outcomes](../../../../plans/121-timeline-commit-contract/plan.md) and the existing App decoder. Avoid a second save or undo mechanism.

## Checks and launch

Three read-only Muse Ember 1.1 searches located source references. The checks below use the pinned sources. On the 17 Agent archive, 238 Python files in the checked pack, installer, extension, shot SDK and test paths matched Git blob IDs. The following focused CPU selection passed 79 tests with one warning. This covers the existing code only. No installed migration, GPU result or publication is claimed.

```sh
python -m pytest -q \
  tests/packs/h3_av/test_native_v2_contract.py::test_reference_character_labels_follow_effective_audio_and_video_ports \
  tests/packs/h3_av/test_provider_conflicts.py \
  tests/packs/h3_av/test_socket_assembly.py::test_duplicate_branch_identity_is_refused \
  tests/core/pack/test_defaults.py tests/core/pack/test_agent_index_selected.py
```

| Plan | Cards including reviews | First candidates after its R18-0 |
| --- | ---: | --- |
| [141](../../../../plans/141-steerable-motion-extraction/evidence/card-check.md) | 14 | EX-2 legacy rehearsal and EX-9 workflow isolation. EX-1 once the integrated donor is agreed. |
| [142](../../../../plans/142-pack-relationships/evidence/card-check.md) | 12 | PK-1 registry, PK-8 transaction and PK-10 source fixtures. |
| [143](../../../../plans/143-retake-workflow/evidence/card-check.md) | 6 | RT-1 staged resources and RT-2 recorded caller. |
| [140](../../../../plans/140-h3-reference-controls/evidence/card-check.md) | 18 | SM-4 and SM-15 CPU checks. SM-3 once an isolated worker is available. |

An independent scope check of the four-default amendment identified two fixture dependencies. EX-3 now uses an isolated host, and SM-18 a flat pair. PK-4 and SM-10 own full source parity.

The [VibeComfy review](../../../../plans/141-steerable-motion-extraction/evidence/vibecomfy.md) adds EX-9, EX-10 and EX-11 before switching the default.

[EX-12](../../../../plans/141-steerable-motion-extraction/evidence/cleanup.md) takes the EX-1 baseline and joins EX-4 before the default switch. Remove LanPaint without a fallback and check installed absence at EX-5. Keep SM-2 and SM-5 fixture work independent of that join.

The 50 cards form an acyclic graph with all lane task references resolved. External pins, permissions and writer reservations still apply. The owner agreed to five review rounds. Each `plan ready --dry-run` stopped only at the prepared brief. After scope acceptance, release resume and lane launch, follow [the brief](../../briefs/steerable-motion.md#how-it-runs) for the official readiness records. Preserve the independent holds for hardware and publication.

## Otto records and dispatch comparison

Use this lane as a read-only adoption fixture for [Otto's records and dispatch plan](https://github.com/banodoco/otto/pull/389) and [worker profiles](https://github.com/banodoco/otto/pull/388). The incumbent remains [Astrid Dev's dispatcher](../../briefs/steerable-motion.md#how-it-runs). This comparison adds no dependency to the four product plans.

**Frozen observation, 14 December 2026.** With [Astrid b91dae6](https://github.com/banodoco/astrid-dev/tree/b91dae6903850b6ccd0d649f28b58fa8b36901b5) and [Otto 44aa131](https://github.com/banodoco/otto/tree/44aa13120015a9c497403059a7a74b230c326142), the four project previews returned 50 distinct rows, 37 N, 7 X and 6 S. The ordinary lane preview failed because the registered record batch returned no lanes. An isolated mapping of the existing brief and task tables into Otto's scope graph recovered four projects and ten cross-project references. Fifteen rows retained unresolved evidence requirements. This measured discovery and references only. No live provider, admission, proof or acceptance was exercised.

**Installed replay for the migration owner.** Pin the old and candidate packages in separate disposable copies. Use the existing release page, lane brief, plan packs and task tables as the only authored records. Do not repin this lane to a draft runtime.

1. DS-10 must expose the release, lane and project records with located `has-lane` and `includes-project` links. Verify the supported equivalent of `python3 -m otto.dispatch_preview --lane lane:steerable-motion --release release:18` without a private mapping. Compare projects to the original brief, preserving release membership and checking ambiguity.
2. DS-11 must preserve all four `R18-0` rows and all four `R` rows under distinct project identities. For example, `task:143/RT-3` retains RT-1, RT-2, 141 EX-5 and 142 PK-5. A missing installed host pin or provider contract must keep RT-3 waiting even if the source task was ticked. Leave independent fixture work eligible when otherwise authorized. Reconcile all 15 conditions with fresh evidence or explicit waits. The counts apply only to the frozen snapshot.
3. Rehearse TD-8a through TD-8d with the consumer release team. Compare decisions, capacity, review holds and evidence against the same snapshot. While this lane remains prepared, both previews must have zero starts. Verify an external pack without a proof venue remains supervised and independent reviews never enter the writer queue. Keep the live switch, release workflow migration and board handoff under their own authorizations.
