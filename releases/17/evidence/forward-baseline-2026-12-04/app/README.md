# App forward push versus original R17 cut

R17 `release/17/main` fast-forwarded from App `3d3fbe07163083e1b5237842da9e3e387bc8cfe2` to `a35281c41a54a252273404752f326bc66d59ec46`. The new [Tests](https://github.com/banodoco/astrid-app/actions/runs/47331929955), [Lanes](https://github.com/banodoco/astrid-app/actions/runs/47331930075), and [E2E](https://github.com/banodoco/astrid-app/actions/runs/47331930070) push runs completed **failure**; compare original cut [Tests](https://github.com/banodoco/astrid-app/actions/runs/47132894216), [Lanes](https://github.com/banodoco/astrid-app/actions/runs/47132894163), and [E2E](https://github.com/banodoco/astrid-app/actions/runs/47132893920). This is not a served R16 reference or installed R17 proof.

## Tests

Vitest JSON artifacts contain the same two failing identities: `src/integrations/runtime/workflowPins.test.ts` / `App workflows pin the Agent and Runtime from the install manifest no workflow hard-codes a 40-character SHA`, and `src/tools/video-editor/compositions/amSprite.phase.test.tsx` / `vendored am-sprite source clock preserves fractional source phase and held poses across a chapter cut`. The forward artifact has 21,655 records (21,653 passed, 2 failed) versus cut 21,629 (21,627 passed, 2 failed). A file + fullName + status multiset comparison has one cut-only passing date-bearing name and 27 forward-only passing names: 26 additional records plus the date-bearing rename. Both artifacts contain 17 duplicate occurrences across 14 identities, so identity-level ambiguity remains. See [difference output](vitest-comparison.txt). Boundary and release-tooling-macos passed, and the same three named jobs were skipped, in each run.

## Lanes and E2E

Lanes' two explicit failure IDs match the cut: the runtime pack refresh integration and `three-products.spec.ts:3972` quick journey; the three installer jobs passed in both. The six E2E jobs' final explicit failure-summary ID sets match per job, with counts 6 cross-browser, 3 Chrome export, 9 accessibility, 1 visual, 36 timeline and 48 default; see [comparison](e2e-comparison.txt) and [forward failed IDs](e2e-failing-ids.txt). These comparisons do not compare passing, skipped, not-run or missing IDs and do not establish whole-run equivalence. Jobs and artifacts are accessible from the linked runs; no reruns were performed.

## Default pack source

Independent source readback of `public/install-manifest.json` at `a35281c4` finds both `astrid_motion` and `h3_nkd_steering` pinned to Poms `81dcf0b499217532140b3392b723b28575e6f7af`, with pack-tree digests. The original cut lacked the NKD pin. This resolves that source gap on the landed App head, but does not prove a served manifest, installed R17 default path, or generated output; Q4 remains unqualified.
