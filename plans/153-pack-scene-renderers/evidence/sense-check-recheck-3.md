# Plan 153 — Independent sense-check re-check 3

**Verdict: HOLD**

The revision clears findings **1, 6, 9 and 18**, and corrects the constant in **3**. Six blocking findings remain: **4, 7, 10, 12, 13 and 14**. The principal gaps are authorization, executable proof assignments and consistency between the qualification promises and their cards.

## Review basis

- [Revised proposal `f9c8963f4e`](https://github.com/banodoco/astrid-dev/commit/f9c8963f4eb235fc06f8ac534414833fdf27c1b0): `plan.md`, `inputs.md`, `tasks.md`, `evidence/card-check.md`.
- [Previous re-check](sense-check-recheck-2.md), including its stated clearance criteria and source evidence.

Fresh, independent, read-only review of the specified findings. No implementation, tests, hardware execution or release authorization. Settled decisions and previously cleared findings were not reopened.

## Clearance table

Each open finding is **blocking**. The final column identifies the evidence or smallest correction needed to clear it.

| # | Status | Verification and required correction |
|---|---|---|
| 1 | **Cleared** | `plan.md:25–26`, `tasks.md:17,24` specify the browser entry, time and input delivery, frame-ready acknowledgement, pixel readback and failure handling. PS-1 checks foreign ownership before returning an existing claim; PS-8 requires a decoded non-Three.js draw. |
| 3 | **Cleared — non-blocking correction** | `plan.md:28`, `tasks.md:17` and `inputs.md:115` identify the existing `ELEMENT_PASS_VERSION` constant. The obsolete name appears only in the historical correction record. |
| 4 | **Open** | `tasks.md:28` now requires a real browser canvas and live Runtime settlement, including failure, retry and cold delivery. But “naming the Runtime settlement/store tests it exercises” still delegates selection rather than naming any Runtime selector. Specify the executable request and settlement selectors and require the process copy and delivery samples to match the same source-time oracle, not merely complete successfully. |
| 6 | **Cleared** | `plan.md:30`, `tasks.md:19` require full effective fingerprint lookup and publication, atomic byte-and-witness publication, rejection of missing or inconsistent provenance, same-class device or driver misses, and replay of the original drawing witness on a hit. |
| 7 | **Open** | `plan.md:31`, `inputs.md:103` and `tasks.md:20` identify the delivery constructor and `RenderRequest` transport, but not the trusted input that authorizes `local_software_opt_in` or the host configuration source from which a managed copy inherits policy. The unchanged closed selector cannot itself supply that authority. Name the policy source, its reader and permitted writers for both routes; require an unauthorized opt-in to fail alongside the three existing proofs. |
| 9 | **Cleared** | `plan.md:5,29`, `tasks.md:17–18` establish one classification rule for legacy process, Remotion, browser and opted-in process scenes, preserve overlap behavior, and qualify the headline guarantee to independent pixel inputs. |
| 10 | **Open** | `tasks.md:21` fixes aggregate accounting, oversize refusal, device identity and the crash, corruption and competing-writer proofs. Its explicit chunk key still omits renderer implementation identity: `(shot_identity, chunk_range, source_digest, quality, device_fingerprint)`. A renderer update with unchanged scene inputs could reuse old chunks. Bind the existing renderer digest or complete window identity into the chunk key and require a renderer-only change to miss. |
| 12 | **Open** | `tasks.md:27,29` correctly separates CPU fixture proof from installed Blender qualification. But PS-11 checks the isolated post-RS1 delta without drawing, while PS-13 draws only on the joined host containing later host changes. Neither proves a real draw against the isolated frozen host promised by `plan.md:33,89`; line 89 also still assigns deterministic draw to PS-11. Require PS-13 to replay the isolated PS-11 candidate with its pack-only diff and decoded frames, then qualify removal/restoration on the joined candidate. Align the completion wording. |
| 13 | **Open** | The PS-4-before-RS1 order, sequential writer handoffs and PS-0b external gates are corrected. However, `plan.md:13` and `inputs.md:97` prohibit any card starting before rulings, while `plan.md:54`, `tasks.md:68` and `evidence/card-check.md:5` make PS-0a independently runnable. PS-13's authorized-hardware wait is also absent from its dependency/progress cells (`tasks.md:29`). Distinguish run authorization from card prerequisites explicitly and record the custody and hardware waits consistently in the rows and card check. |
| 14 | **Open** | `tasks.md:29` now assigns all three GPU platforms, Blender and installed-candidate qualification. But the matrix contains **six** rows, while PS-13 claims to execute every row as **five** sub-gates; the frozen-tuple replay remains assigned externally (`plan.md:108`, `inputs.md:89`). Also, `inputs.md:160` says PS-9 produces the receiving App revision, yet `tasks.md:25` authorizes only Agent changes. Separate the downstream replay from PS-13's five owned gates and identify the actual receiving App/Runtime pin producer or explicit unchanged receiving revisions. |
| 18 | **Cleared** | `tasks.md:11,28` explicitly permits PS-12 to author the joined harness and requires a real joined App checkout, npm/browser dependencies and a live Runtime host. The remaining selector deficiency belongs to finding 4. |

## Next step

Correct the six open findings and synchronize the affected cards, reservations, qualification matrix and card-check entries. Re-check **4, 7, 10, 12, 13 and 14** only. No further review of settled decisions is required.
