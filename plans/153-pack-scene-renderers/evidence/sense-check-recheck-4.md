# Plan 153 — Independent sense-check re-check 4

**Verdict: HOLD**

Five findings clear. **Finding 4 remains blocking:** the named Runtime tests exist, but none exercises the managed clip-copy request through settlement.

Reviewed [revision `4f38fce1bd`](https://github.com/banodoco/astrid-dev/commit/4f38fce1bd88faf8d034785ae5ad1e71799c3223) against [re-check 3](sense-check-recheck-3.md), limited to its six remaining findings. Read-only inspection included the cited Runtime selectors at `e59ee620`. No tests or qualification were executed.

| # | Status | Verification and required correction |
|---|---|---|
| 4 | **Open — blocking** | `tasks.md:11,28` now requires the common source-time oracle, but the six named selectors cover ordinary/canonical renders, replay, historical revision validation, generic identity settlement and filmstrip publication. None exercises [`freeze_clip_render_request`](https://github.com/banodoco/astrid-runtime/blob/e59ee620e6d305e99afa2109f0949c322db69eb4/runtime_protocol/store.py#L2534-L2559) and the resulting copy's fenced settlement. Replace the unrelated selectors with actual clip-copy coverage, or name a new PS-12 harness selector that submits `{project, revision, clip, quality}` and verifies the same task's settled copy, failed replacement and retry. Correct the stale `store.py:2385–2400` reference. |
| 7 | **Cleared — non-blocking** | `plan.md:31`, `inputs.md:104`, `tasks.md:20` identify the host policy reader, explicit opt-in flag, permitted writers and both consumers. Unauthorized, remote, paid and metadata-injected opt-ins must fail before frame 0. |
| 10 | **Cleared — non-blocking** | `tasks.md:21` includes `renderer_digest` and `ELEMENT_PASS_VERSION` in the chunk key and requires a renderer-only change to miss with unchanged scene inputs. |
| 12 | **Cleared — non-blocking** | `plan.md:33,89`, `tasks.md:27,29` separate PS-11's fixture-only proof from PS-13's isolated frozen-host Blender draw, pack-only diff and decoded frames, followed by joined-candidate removal/restoration. |
| 13 | **Cleared — non-blocking** | `plan.md:13,54`, `tasks.md:15–16,23,29,68` and `evidence/card-check.md` distinguish run authority from producer dependencies and record the custody and authorized-venue waits in the affected rows. |
| 14 | **Cleared — non-blocking** | Both qualification matrices separate five PS-13 gates from the externally owned cutover replay. `plan.md` Completion and `inputs.md` Source identities explicitly assign Agent changes to Plan 153 and unchanged receiving App/Runtime pins to PS-0b. |

**Next step:** Correct finding 4's executable proof assignment and synchronize its card-check and disposition entries. Re-check finding 4 only.