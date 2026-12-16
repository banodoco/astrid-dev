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
