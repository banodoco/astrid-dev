# Astrid-dev on Otto’s software template

[SW-9](https://github.com/banodoco/otto/issues/135) · [Astrid selection](https://github.com/banodoco/astrid-dev/pull/6563) · [Release 19 intake](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8173427367) · 29 December 2026

## What the selection changes

The [declaration](../otto.toml) selects the installed delivery pack and its software template. At the cut after [#6558](https://github.com/banodoco/astrid-dev/pull/6558), the Astrid pin `aa671b06` and Otto-dev candidate pin `fd264b5b` resolved to the same software v1 catalogue (`469c19fac81b172ef9f7a9d22869e71ccff1914ffc41903a41bdf5b45d4c343b`). Keep each workspace’s declared commit and digest together when upgrading. The later Otto-dev refresh to `9d1a9e32` includes [new board guidance](https://github.com/banodoco/otto/pull/1154) and changes that workspace’s digest to `d116a9f5…`. Astrid stays on its own verified release schedule.

The release → lane → project pipeline already matches the starter. Preserve its local file and all authored records. Otto supplies the pipeline traversal, guard and effect engine, and inherited procedures. [Astrid’s adapter](../scripts/otto_dev.py) still owns the thirteen registered entries below. Use the [existing commands](../docs/workflow-transitions.md).

| Commands | What must survive |
| --- | --- |
| `plan new`, `plan ready`, `plan claim`, `manager launch` | One number per plan in `plans/NN-slug`, dated readiness and an authorised start. Manager launch remains a claim alias. |
| `task claim`, `task release`, `task accept`, `task close` | One holder, an exact branch and proof, Plan 38 continuation markers and native receipts, and a single close post across retries. A projection repair cannot accept a product branch. |
| `review start`, `review verdict`, `submit` | Named reviewer, consumed rounds, exact reply and board formats, and support for historical submissions. |
| `plan complete`, `plan move` | Product merge evidence, explicit cut decisions, preserved source rows and proof of receipt in the receiving release. |

## Comparison and rollback

On Linux with Python 3.12 and the installed workspace pin, the **same 46 tests passed in all four copies**. The first pair used the earlier `74095942` pin at `4a53c967` and then restored the declaration from `8648e655`. The second pair used the landed `aa671b06` pin on main at `0c1a3898` and on the selected workspace at `cdd68d5a`. The later adjustment to the test for declaration reads changed no runtime files.

The ordinary close accepted proof on the merge and refused proof on the wrong revision. The carried cases exercised competing claimants, retained history, changed holders, duplicate evidence, repeated close and release views. The fixtures use disposable branches and board doubles. Repeat at each side of the change in a clean checkout with its own installed Otto.

```sh
PYTHONPATH=scripts python3 -B -m unittest \
  test_38_continuation_claim test_38_continuation_close \
  test_legacy_38_dependency test_release_carry \
  test_dev_transitions.DevWorkflowTransitionsTests.test_close_refuses_a_run_that_did_not_run_on_the_merge \
  test_dev_transitions.DevWorkflowTransitionsTests.test_close_short_form_with_an_actions_run_on_the_merge
```

The populated rehearsal resolved Plan 125 by number and folder, refused generic creation for adapter-owned IDs and previewed one locally numbered plan. A repeat produced no extra plan or parallel `projects/` directory. The old and next packages each passed 272 caller tests with #6558’s compatibility changes. At `fd264b5b`, 138 forecast and proof tests passed. Review regenerated indexes separately from authored records.

For rollback, revert any dependent guidance overlays with their callers first. Restore the last verified pin and matching selection, or revert the selection if returning to the earlier implicit declaration. Rebuild skills, run `otto check` and `python3 scripts/astrid_dev.py check`, then repeat the comparison above. Preserve live receipts, review rounds and existing assignments throughout.

## What stays in Astrid

| Source | Ownership | Reason |
| --- | --- | --- |
| [astrid_dev.py](../scripts/astrid_dev.py) | Extends Otto | Keeps command spellings and delegates to Otto’s transition runner. The same front door runs local release and agent-test operations. |
| [otto_dev.py](../scripts/otto_dev.py) | Local adapter | Supplies record readers, relationship rules, judgement, custody and branch effects. Keep legacy evidence readers while an active task depends on them. |
| [checks.py](../scripts/checks.py) and [check_docs.py](../scripts/check_docs.py) | Extend Otto | Use Otto’s check and Markdown machinery. Astrid owns the document exclusions, release records, vision paths and check selection. |
| [check_completion.py](../scripts/check_completion.py), [check_gap_boundaries.py](../scripts/check_gap_boundaries.py) and [check_project_planning.py](../scripts/check_project_planning.py) | Local policy | Require assessment of completed plans, rationale for changed gaps and recorded planning decisions. Human reviewers judge the evidence. |
| [release_status.py](../scripts/release_status.py) | Extends Otto | Reuses the task-table reader to reconcile local plan, lane, branch and status records. |
| [release_branches.py](../scripts/release_branches.py) and [release_owed.py](../scripts/release_owed.py) | Local operations | The Lead checks actual branch ancestry separately from offline prompts about work owed. |
| [release_carry.py](../scripts/release_carry.py) and [release_issues.py](../scripts/release_issues.py) | Local records | Preserve numbered move markers, generated carry views and the release’s frozen issue ledger. |
| [release_contributions.py](../scripts/release_contributions.py), [release_gate.py](../scripts/release_gate.py) and [release_record.py](../scripts/release_record.py) | Local product gates | Resolve contribution requests on the Lead board, verify signed Final approval and validate the release record and install manifest. Publication remains a separate decision. |

## Handoff to the release and dispatch leads

The [Release 19 ruling](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8173769144) accepts workspace selection and isolated rehearsal. The Lead [reviewed](https://github.com/banodoco/astrid-dev/pull/6563#issuecomment-8173876743) head `5fd932da` and merged [#6563](https://github.com/banodoco/astrid-dev/pull/6563) to main at [`bb3fb776`](https://github.com/banodoco/astrid-dev/commit/bb3fb7762a5a7bb3e03663d30d0a177e79d3aa71). No release row, product branch or active lane changes. Plan 38 remains under its [owner hold](https://github.com/banodoco/astrid-dev/issues/5177).

The [receiving Lead acknowledged](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8174100866) the rehearsal and HB-9 handoff. Use this comparison and the exact installed pin. Have the receiving Lead verify the live holders, board cursors and wake receipts at the cut. The Release 19 Lead selects the future shadow venue after recovery, with the initiative Lead and the designated lane owner. Preserve the current writer and schedules. Under the [family ruling](https://github.com/banodoco/otto/issues/168#issuecomment-7524466805), each dispatch family needs a full day of scheduled comparisons, a disposition for every difference and a tested revert before its authority can move. A template check proves none of those live operations. See [the environment adoption record](otto-adoption.md) for the remaining host and publication decisions.
