# Plan 41 · card 41-5 — the agent-authored tool witness on the trusted-local Plan 78 host seam

**Status:** product branch pushed; hosted focused proof **green** (10 passed), local focused run green, neighbouring suites green.
**Product branch:** `banodoco/astrid-app` `task/41/41-5-witness`.
**Base:** `release/19/plan-41 @ 153d426226f1694e97305cd250b95211191247d1`.
**Head:** `a8e257e3df40baa1417e6a7b8ca0265d94a3983a`.
**Focused proof selector:** `src/tools/video-editor/runtime/agentToolAuthoring.witness.test.tsx`.
**Hosted run:** https://github.com/banodoco/astrid-app/actions/runs/51519396628 (`Focused proof`, push of `task/41/41-5-witness`) — **✓ succeeded in 2m04s; job log: `Test Files 1 passed (1)` / `Tests 10 passed (10)`**.

## What changed

| File | Change |
| --- | --- |
| `src/tools/video-editor/runtime/agentToolContainment.tsx` | **New.** The host containment seam: the last build of each agent-authored tool that actually rendered, plus an error boundary that contains a render crash and restores that build in one click (Plan 41 owner amendment 6). |
| `src/tools/video-editor/compositions/TimelineRenderer.tsx` | The two real admitted-element mount sites (effect preview and animation preview) mount their component through that boundary. |
| `src/tools/video-editor/runtime/agentToolAuthoring.witness.test.tsx` | **New.** The witness module (10 cases). |

No engine, manifest, pack-format or loader-contract change; the loader (`runtime/admittedElementLoader.ts`, `runtime/admitted-elements.ts`) and the `AstridElementHost` seam are consumed as they are.

## Witness module and cases

`src/tools/video-editor/runtime/agentToolAuthoring.witness.test.tsx` — one agent-authored React tool is created, admitted,
served by a Runtime-shaped responder, digest-verified by the real loader, mounted by the real `TimelineRenderer` host
seam, then live modified, contained and reverted. Only the browser's own `import()` of the verified blob is stood in for
(jsdom cannot evaluate blob modules); the fetch, URL validation, digest check, atomic publish and React mount are product
code.

| # | Case | Card clause |
| --- | --- | --- |
| 1 | creates and mounts a whole agent-authored tool through the one digest-verified loader | create + mount, no core rebuild |
| 2 | keeps the previous build live until a live modification is admitted, then swaps to it | atomic swap |
| 3 | never mounts a build whose bytes are not the ones the Runtime admitted | bad build retains the working one |
| 4 | never mounts a build that fails to evaluate, and keeps the last working one live | bad mount retains the working one |
| 5 | contains a throwing build in the host error boundary and restores the last working version in one click | **containment exit gate** |
| 6 | offers no revert when the very first build is the one that throws | truthful fallback |
| 7 | fences a hanging build at admission and keeps the last working tool live | hang containment |
| 8 | refuses a denied capability and keeps the working tool live | denied capability refuses |
| 9 | refuses an incompatible revision and an element listed by name only, mounting nothing | incompatible version refuses |
| 10 | names one resource identity across the render host view and the agent catalog view | alternative view of the same resource |

Focused run: `vitest run src/tools/video-editor/runtime/agentToolAuthoring.witness.test.tsx` → **10 passed / 0 failed**.

Neighbouring suites (regression cover for the `TimelineRenderer.tsx` wiring), run locally on this branch with the pinned
deps: `vitest run src/tools/video-editor/compositions/ src/tools/video-editor/runtime/` →
**143 test files passed (143), 3412 tests passed (3412), 0 failed** (309 s). That set includes every `TimelineRenderer.*`
suite, the loader/store suites (`admitted-elements.*`, `admittedElementLoader`, `admittedElement.realModule`) and
`ContributionErrorBoundary`.

## What this proves

- A whole React tool is **created, admitted and mounted** through the one content-addressed path: the Runtime's list and
  its `sha256`-named bundle are read, the bytes are verified against the admitted digest, and the default export is
  mounted by the real renderer. The mounted build is the object the verified bundle exported, not an App-bundle module,
  and mounting it did not restart the App (App-root mount count is asserted).
- **Atomic swap**: while a new revision's bytes are in flight the previous working build stays mounted and the pin has
  not moved; once the revision is admitted the pin moves and the new build mounts. A build whose bytes do not match the
  admitted digest, or whose module throws while evaluating, never becomes mountable — the working tool stays live and the
  refusal is readable (`admittedElementFailure`).
- **Containment exit gate**: a build that verifies, mounts and then throws while rendering is caught by the host
  boundary; the rest of the timeline and the editor's sibling state keep rendering; one click restores the last working
  build of that tool, with no App restart and no lost project state. With no earlier build the fallback says so instead
  of offering a revert.
- **Truthful refusal**: an element listed under a mismatched pack owner, bytes admitted by a pre-release build, and an
  element the Runtime lists by name only each mount nothing and carry their exact remedy.
- **One resource identity**: the render host view and the agent catalog view (`elements.list` / `elements.describe`)
  name the same `{packId, kind, id, revision}` for the same admitted build, and reading them publishes no new selection.

## What this does NOT prove (and where it is owned)

- **Not a real browser.** The blob `import()` is stood in for; there is no real esbuild compile, no real import map
  evaluation and no decoder/gesture witness here. Owned by `src/tools/video-editor/runtime/admittedElement.realModule.test.ts`
  (real Chromium + real esbuild) and by Release 19 Qualification / the Plan 78 witness.
- **A render-thread hang is not intercepted.** React error boundaries cannot interrupt a synchronous infinite loop. The
  hanging case proven here is a build whose *bytes never arrive*: the loader's admission deadline fences it and the last
  working tool stays live. A render-thread watchdog/reset is not implemented and is not claimed.
- **The revert is a render-local version revert.** The restored build is rendered in place of the crashed one and the
  boundary reports it (`onRestored`); re-pinning the project's tool version through a timeline write is not performed
  here, so the cross-plan "one `⌘Z` stack, a tool rollback is a 1-click version revert and never an undo entry" ruling is
  respected by construction (a component swap touches no timeline revision) but its timeline-side assertion is not
  re-proven by this module.
- **Plan 46 open/bind, hosted delivery (Plans 101/47) and Plan 15 execution-elevation** are deferred to Release 20 and
  gate no R19 acceptance.
- **No App bundle rebuild path was exercised end to end** beyond the loader's own module evaluation stand-in: this module
  proves zero App *restart*, it does not prove anything about Rust/native rebuild boundaries.
- **Not run:** `tsc`/lint on the changed files, and any installed/browser environment. The vitest runs above are the
  executable evidence; the hosted `Focused proof` workflow ran `npm ci --legacy-peer-deps` itself and its own Vitest.
