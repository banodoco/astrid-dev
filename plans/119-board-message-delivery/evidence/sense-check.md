# Independent scope sense check

Initial verdict: **HOLD** on local proposal `85f9f08dcc882d8412979e241b6113a6ae94015c`, against Astrid-dev `38c70c289e87e63ade648b8320ec64a984da135f` and Otto `3518cfada9c412b762cca59939adad81da3b2213`. On 1 December 2026, a fresh Astra reviewer checked the written pack against the [existing Cloud reader](https://github.com/banodoco/astrid-dev/blob/9f4de6a880083130732e1a885b7b5dbb5bd915f0/agent/shared/workstreams/codex-in-claude-cloud/board-read.sh), Otto parser, Plan 117 and the archived watcher.

| Finding | Disposition |
| --- | --- |
| 1. **Blocking.** The legacy Cloud reader uses role aliases and can wake the wrong session or advance a self cursor from an untrusted post. | Changed. Legacy alias output remains compatible; an enrolled Cloud path checks explicit run/session and trusted author before wake and self cursor. BD-3 covers the failure cases. |
| 2. **Blocking.** Host acceptance and cursor commit can be separated by a crash, causing a second signal. | Changed. Journal before signaling, reconcile native proof after restart, and pause unknown outcomes without retransmission. BD-1 and BD-2 cover the lost-response boundary. |
| 3. **Nonblocking.** Installing the Astrid shim before the Otto release would break the dependency order. | Changed. BD-3 is Otto transport and fixtures only; BD-4 installs the consumer with its Otto pin. |
| 4. **Nonblocking.** Initializing at first STATUS could skip messages that arrived after launch. | Changed. Capture a pre-launch watermark and confirm without resetting. BD-4 and completion cover that interval. |

Final verdict: **ACCEPT**. A fresh Astra reviewer checked only these four resolutions at `8ebdc529e5787ab6335de21f9f9848bbcf8b1080`, based on Astrid-dev `441520e30778d1fc1da570bdfa0126c2b097398f`, and confirmed all four findings were closed. This is a scope review; the implementation and live host qualification remain queued.
