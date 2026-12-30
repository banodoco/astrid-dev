# Plan 153 — Independent sense-check re-check

**Verdict: HOLD**

The revision corrects several architectural decisions, but the cards still cannot deliver the stated outcome under their assigned scopes. Findings **8 and 11** are cleared. The other twelve blocking findings require further changes, principally to the executable contracts, dependency graph and qualification assignments.

## Review basis

- [Revised proposal `0112139a8c`](https://github.com/banodoco/astrid-dev/commit/0112139a8c32f8c62eda8b59a024abb805d2ece3): `plan.md`, `inputs.md`, `tasks.md`, `evidence/card-check.md`.
- [Previous sense check](sense-check.md), findings 1–14.
- [Planning baseline `c623caf007`](https://github.com/banodoco/astrid-dev/commit/c623caf007255db9e7a603ce1cb5f2a402aa1a98), [Agent `68c6b30c`](https://github.com/banodoco/astrid-agent/tree/68c6b30cdff3ef265b5c56e9b6b4f4b9f8422b3c), [App `31de5447`](https://github.com/banodoco/astrid-app/tree/31de5447c8d98b5436448a5aa65b57da01372f6e), [Runtime `e59ee620`](https://github.com/banodoco/astrid-runtime/tree/e59ee620e6d305e99afa2109f0949c322db69eb4), and the actual TH-3 candidate `38df4ada`.

Fresh, independent, read-only review. No implementation, tests, hardware execution or release authorization. The settled placement, review budget, live-world model and clip-descriptor choice were not reopened.

## Clearance table

Each open row remains **blocking**. The final column specifies the minimum evidence needed to clear it.

| # | Status | Verification and required correction |
|---|---|---|
| 1 | **Open** | PS-1 correctly chooses the clip descriptor but rejects every non-`.py` entry without defining the browser entry, admitted resource or capture contract. `ClipRendererSpec` and `read_clip_renderer` actually live in `core/pack/validate.py:88–138`; `pack.json:600–629` validates the contribution, not its referenced descriptor. Define the browser resource and binding explicitly, including how a Python launcher would select verified browser code if that is intended. |
| 2 | **Open** | The stale integration stack is rejected correctly. But PS-0 still compares against that stack, and only PS-8 explicitly waits for TH-3 despite PS-1/2 writing its reserved files and PS-3 writing `composed_frame.py`. Require the actual accepted landing, receiving revision, selected-owner receipt, omitted-pack build, ordinary export and restored mixed export before the respective integrations. |
| 3 | **Open** | The numerical oracle and child constructor are now correct. PS-1 omits `core/rendering/service.py:1203–1287`, where ranged process clips lose their original origin: only media/live scenes advance `from`. A range beginning at visible frame three can therefore restart at 3.0 instead of 3.6. Include host projection and its tests; specify legacy frame-count/index semantics and the cache-version change rather than merely promising compatibility. |
| 4 | **Open** | The architectural distinction is correct; PS-12 still compares both scenes with their “editor copies” while requiring no world copy. Replace that with live `sourceTime` and sampled output for worlds, and a fenced lower-quality process copy with failed-replacement retention, retry and cold full-resolution delivery. Name the App/Runtime replay selectors. |
| 5 | **Open** | PS-8 now covers most host decisions and preserves the public alias. Neither PS-8 nor PS-9 assigns the selected world pack’s contribution and browser descriptor. The TH-3 candidate’s `threejs_worlds/pack.yaml` declares the editor, not a clip renderer. Assign the actual post-extraction owner, declaration and capture resources; prove discovery without a host-specific registration. |
| 6 | **Open** | PS-3 does not own `_python_adapter_child.py`, `clip_runner.py` or the browser execution boundary. The child currently emits raw frames after a separate version check (`_python_adapter_child.py:123–165`); `elements.py:554–569` chooses the cache key before rendering. Specify the actual execution witness, mismatch/discard rule, durable cached provenance and sidecar-to-output-digest binding, with the necessary writers assigned. |
| 7 | **Open** | PS-4 says “trusted request” but identifies no producer or authorized local-software input. Runtime `store.py:2534–2547` accepts only project, revision, clip and optional quality. The existing per-window loop can draw window one before admitting window two, and PS-4 cannot edit that loop. Assign the trusted policy source and all-window admission boundary; prove zero draws and no inappropriate warm-cache acceptance. |
| 8 | **Cleared** | PS-9 includes the actual delivery command, retained-browser launch and closed host-session boundary. It requires per-invocation options, incompatible-session invalidation and unchanged ordinary capture. Hardware evidence remains independently outstanding under finding 14. |
| 9 | **Open** | Touching versus overlapping behavior and Remotion preservation are corrected. PS-2 still does not define which resolved claims are scenes. `ClipRendererClaim` currently has only `id`, `runner`, `root` (`registry.py:443–453`). Define the generic classification before PS-2 and limit the headline no-neighbour-redraw promise to unchanged independent pixel inputs. |
| 10 | **Open** | PS-5 repeats “a concrete byte bound” without giving a number, formula, accounting scope or chooser. Specify the bound, seekability guarantee, exact reusable identity, atomic commit/fence rule and non-seekable behavior. PS-6 correctly detects late transparency but scopes every whole-film `renderer.yaml` instead of eligible clip descriptors. Remove that scope. |
| 11 | **Cleared** | PS-7 assigns the retained custody owner, names the existing cancellation test, covers backpressure, late children, lost witnesses and retry, and requires replay against the accepted Plan 38 pin. The lost-witness result is explicitly fenced rather than certified clean. |
| 12 | **Open** | The single pack, declared element and frozen-host diff are improvements. PS-11 still supplies neither an actual Blender venue/version nor a Blender-specific discovery-and-draw selector. `test_renderer_example.py:18–69` exercises hello and requires App/npm/Runtime for its closing test; the installed-contract tests check redirects. Pin the pre-addition host, isolate the pack-only diff and prescribe real Blender installation, removal, restoration and decoded-frame evidence. |
| 13 | **Open** | `tasks.md:19` makes PS-4 depend only on PS-3 despite RS1 explicitly requiring PS-4 to wait. External waits remain prose rather than row gates. PS-6 claims every renderer YAML despite the exclusive PS-8/9 reservations. PS-0 also bundles independent preparation with integration pins. Correct the graph and card check together; rehearse withholding TH-3, EA-2f, custody and hardware independently. |
| 14 | **Open** | The three historical repository pins are now identifiable, but PS-12 and Completion describe the unchanged R19 Agent SHA as the implemented candidate. No actual qualification holder, authorized venue or failure gate is assigned to any of the four deferred claims. `releases/20.md:168–176` does not accept them. Require the joined receiving SHAs/build identities and an explicit assignment or plan-owned qualification card for each claim. |

## Additional inconsistencies introduced by the revision

**17. [blocking] Optional Phase C is still mandatory in the graph and completion criteria.**  
`tasks.md:27–29` makes PS-12 independent of Phase C but makes R depend on all other tasks. `plan.md` unconditionally requires multi-chunk cancellation while separately making chunking optional. PS-3 also requires a between-chunks proof before chunking exists. Encode both D5 outcomes explicitly, move actual chunk-specific proof to Phase C, and make the final review and completion criteria match the selected scope.

**18. [blocking] Preparation proof does not exercise the new fixture.**  
PS-0 creates `tests/fixtures/scene_renderers/` but assigns existing hello-renderer and element tests without a selector loading that fixture. PS-12 is evidence-only and supplies no executable joined replay selector. Assign the fixture loader and replay harness to a product-writing card, including the required cross-repository venue. Show which selector fails if the new fixture is missing.

**19. [non-blocking] The decision inventory is inconsistent.**  
`plan.md` and the opening of `inputs.md` enumerate D1–D4; the decision section, card check and closing instructions include D5. Use one inventory and distinguish the Phase C decision from authority to begin the other work.

## Next step

Revise the affected cards and reservations, not just their finding dispositions. Supply the executable qualification matrix and re-run a fresh check limited to **1–7, 9–10, 12–14 and 17–18**. No additional review of the settled architecture or placement is needed.
