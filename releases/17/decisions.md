# Release 17 decision log

## Known issues accepted on 15 December 2026 at 23:56 UTC

The owner accepted the two hosted macOS render failures below in the appointed Lead thread. The [Lead decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7753927868) records the answer to the [specific request](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7753805309). Under the [release rule](../../agent/shared/workstreams/release.md#what-a-release-must-show), these two results no longer block admission for this Release 17 pair.

| Tested input | Revision |
|---|---|
| Agent | [4bb39aa88ff51e25ed661cd4f963d134e6874b79](https://github.com/banodoco/astrid-agent/commit/4bb39aa88ff51e25ed661cd4f963d134e6874b79) |
| Runtime | [759fa41ed83e8004abd610966379a6e942902c29](https://github.com/banodoco/astrid-runtime/commit/759fa41ed83e8004abd610966379a6e942902c29) |

Keep both failures visible in [CI 49666309112, Darwin job 152978211515](https://github.com/banodoco/astrid-agent/actions/runs/49666309112/job/152978211515). The [failure trace](https://github.com/banodoco/astrid-dev/issues/4857#issuecomment-7753642595) and [isolated results](https://github.com/banodoco/astrid-dev/issues/4857#issuecomment-7753796468) establish the following limits.

| Test | Failure and user impact | Isolated evidence |
|---|---|---|
| `tests/packs/test_audio_render.py::AudioRenderTest::test_rendered_mp4_contains_audio_stream` | Process reconciliation exceeded its budget at 1.914159 s. The render stopped before the test could verify the audio stream. The expired checkpoint was inside reconciliation. The operation that consumed the time is unknown. | Passed 3/3 on the frozen build and 3/3 on the candidate. |
| `tests/packs/test_text_card_render.py::TextCardRenderTest::test_text_card_render_smoke` | The 120 s test deadline expired during subprocess communication. The text-card render produced no success receipt. The stack alone cannot identify the slow operation. | Passed 2/3 on each build. Both isolated failures hit the same test timeout. |

Mac remains **unqualified pending hardware**. The [existing carry](evidence/cut/carry.md) and [#4532](https://github.com/banodoco/astrid-dev/issues/4532) remain in place. The decision covers only these hosted results on the named pair. A different failure, revision or platform requires its own assessment. Loss of work, broken installation or update, and incorrect output still block release.

All other test comparisons, reviews, installed qualification, spending restrictions and release approvals remain in force. This decision grants no publication or rollout authority.

## Hosted capability timeout accepted on 16 December 2026 at 04:15 UTC

The owner accepted [one combined deadline overrun](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7759004208) in the appointed Lead thread for Agent `4bb39aa88ff51e25ed661cd4f963d134e6874b79` with Runtime `759fa41ed83e8004abd610966379a6e942902c29`. This resolves the [specific admission question](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7754915402).

Keep `tests/stage1/test_capability_parity_gate_luna.py::test_every_ready_capability_has_a_passing_family_proof` visibly failed in [Lanes 49666318618](https://github.com/banodoco/astrid-agent/actions/runs/49666318618/job/152978243543). The combined run did not finish in 120 seconds. [The direct parent also timed out](https://github.com/banodoco/astrid-dev/issues/4881#issuecomment-7754908090). All five individual checks passed on cut, parent and candidate. [Timing instrumentation](https://github.com/banodoco/astrid-dev/issues/4881#issuecomment-7756164095) located the wait during direct Remotion after the external provider returned. That child had no exit verdict before timeout. Completion of the full group within budget remains unproved.

The exception applies only to this combined timeout on this pair. Any independent failure, incorrect output, loss of work or broken installation or update still blocks. Keep the existing deadlines, required reviews, installed checks and separate release approvals.

## Windows host recovery timeout accepted on 16 December 2026

The owner [accepted](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7782642051) the [specific five-second CIM timeout](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7782540451) for Release 17 only, on Agent `4bb39aa88ff51e25ed661cd4f963d134e6874b79` with Runtime `759fa41ed83e8004abd610966379a6e942902c29`.

Keep `tests/sdk/test_host_recovery.py::test_windows_cim_command_observation_returns_current_python_argv` failed in [Windows job 153703267778](https://github.com/banodoco/astrid-agent/actions/runs/49877312845/job/153703267778). PowerShell exceeded five seconds while reading the running Python process's command line via `Get-CimInstance`. [The host](https://github.com/banodoco/astrid-agent/blob/4bb39aa8/astrid/sdk/host_bootstrap.py#L629-L639) can stop recovery when it cannot verify the registered process. Preserve that refusal and the timeout.

[The six isolated checks](https://github.com/banodoco/astrid-dev/issues/5006#issuecomment-7782527780) produced one identical timeout and two passes on each of the served and candidate pairs. The test and host code matched byte for byte. The two downstream Windows checks skipped on the push remain skipped. [Earlier CI on the same Agent commit](https://github.com/banodoco/astrid-agent/actions/runs/49666309112/job/152978211021) recorded 42 and 21 passes in those steps.

Native Windows remains unqualified pending hardware. The exception covers only this timeout. Any different failure, broken installation or update, lost work or incorrect output still blocks.

## Additional hosted macOS render failures accepted on 16 December 2026 at 21:39 UTC

The [owner's decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7786664761) covers only the two failures below in [Agent CI 49877312845, Darwin job 153703267503](https://github.com/banodoco/astrid-agent/actions/runs/49877312845/job/153703267503) for Release 17 on Agent `4bb39aa88ff51e25ed661cd4f963d134e6874b79` with Runtime `759fa41ed83e8004abd610966379a6e942902c29`. [Qualification](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7785396732) found different errors in the same tests covered by the [15 December decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7753927868).

- `tests/packs/test_audio_render.py::AudioRenderTest::test_rendered_mp4_contains_audio_stream` reached the deadline while acquiring the custody lock, before the renderer could observe the process tree.
- `tests/packs/test_text_card_render.py::TextCardRenderTest::test_text_card_render_smoke` reported that reconciliation had taken 1.249202 seconds against a one-second budget. The trace does not identify which operation consumed that time.

Neither render produced verified output. Both tests passed on the served build and the cut. Keep both push failures visible and [#4532](https://github.com/banodoco/astrid-dev/issues/4532) open. Mac remains unqualified pending hardware. No expiry changes. Loss of work, broken installation or update, and incorrect output still block release. Installed checks and independent review remain required. This decision grants no publication or rollout authority.

## Native Mac and Windows 11 legs waived on 18 December 2026

The owner [ruled](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7854644710), copied to [#2757](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7854645213), that the native Apple Silicon Mac and Windows 11 legs are **waived for Release 17** and that the four frozen Linux lifecycle legs on the five-repository 16 Dec tuple (`astrid-agent` `4bb39aa88ff51e25ed661cd4f963d134e6874b79`, `astrid-runtime` `759fa41ed83e8004abd610966379a6e942902c29`, `astrid-app` `7ca231ebc348ee0a6ffa24c05fffb2e2876bd4d7`, `astrid-dev` `6432a167cc0e65cafb7beb65dcd454a92765385d`, `VibeComfy` `ebce92abb03a5f669ccbaf33cb96c39528bd800d`) are sufficient qualification. The same ruling approves Release 17 finalization and publication, which proceed without waiting for native Mac or Windows hardware.

The Linux qualification this rests on is the four serial [frozen lifecycle receipts](../17/evidence/qualification/2026-12-16-qp4-linux-lifecycle.md) (fresh 1 and 2, rollback 1 and 2) with their documented limits: two tasks in separate runtime epochs, a test stand-in for the next-number update, and the missing later observation of the owned transient updater. Native Apple Silicon Mac and native Windows 11 stay **unqualified pending hardware** and are not advertised as supported by this release; the [15 December](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7753927868), [16 December 04:15](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7759004208) and [16 December 21:39](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7786664761) pair-specific acceptances above remain the only hosted Mac and Windows dispositions. This decision covers only those native legs on this tuple: any different failure, revision or platform still needs its own assessment, and loss of work, broken installation or update, and incorrect output still block release.

The ruling closes the remaining Release 17 qualification and gate records under [Plan 124](../../plans/124-release-17-qualification/tasks.md). The installed rows it did not run (QJ-3, QJ-4, QJ-5, Q7-A, Q7-B) are recorded there as **not run for Release 17** and carry to Release 18; no unrun row is claimed as passing. Publication itself remains a separate owner-authorized action under the [release workstream](../../agent/shared/workstreams/release.md#promote-or-publish).
