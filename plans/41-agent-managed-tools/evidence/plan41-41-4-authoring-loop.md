# Plan 41 · card 41-4 — the agent tool-authoring loop, demonstrated

**Status:** demonstrated. **Branch:** `task/41/41-4-loop-demo`. **Base:** `release/19/plan-41` @ `46bc1fbbd20ad5d6bf8e0adddd67145565c609a9`.
**Proof:** `tests/core/test_element_authoring_loop.py` — 7 passed (focused run below).

One v3 project pack is scaffolded, dependency-checked, compiled, admitted,
resolved, broken and rolled back entirely through the product entry points
(`astrid elements ...`, `astrid ... project-pack ...`). Nothing under test is a
hand-rolled stand-in. Because this host has no renderer Node v20.19.4 /
`remotion/node_modules`, only the third-party module compiler is stubbed
(`project_packs._renderer_compiler` + `astrid.pack_build.compile_element_module`),
matching the repo's own pattern in `tests/core/test_elements_cli.py` (`41-2`,
`21754474e`). Every other step is real code.

## Steps and what the proof asserts

1. **Create** — `elements new effect spark` (`astrid/core/element/cli.py:288`). Asserts the
   element source exists and the `pack.yaml` `rendering["effects/spark"]` declaration names
   `component.tsx` as an `implementation` resource, and that the shared registry subsequently
   `list`s it. This is the RS1.1 seam (`a81e3e121`) — without the resource, admission refuses.
2. **Track deps** — `elements deps` (`cli.py:427`, `astrid/core/element/dependencies.py:159`).
   Declares `react` + `packaging`; asserts both report `satisfied`, the js reason names the
   renderer import contract, and `packaging.installed` equals `importlib.metadata.version`.
3. **Compile** — `elements compile` (`cli.py:364`, `project_packs.py:455`). Asserts the emitted
   `compiled/<component>.mjs` path and its sha256/size, with `_open_client` patched to raise so
   the command is proven client-free.
4. **Use / admit** — `project-pack admit` then `project-pack resolve` (`project_packs.py:513`,
   `:876`). Asserts the admitted `{packId,id,kind,revision}` is content-addressed, and resolving
   that exact reference returns the same revision, schema, compiled sha256 and binding digest.
5. **Breaking update + rollback** — a real later edit (`import ... from 'lodash'`) makes `admit`
   exit 2 with `Unsupported dependency 'lodash'` (`project_packs.py:338`), the derived selection
   and Runtime document version do **not** advance (no silent pass), and the previously admitted
   revision still `resolve`s (revision pin / rollback-by-pin).
6. **Refusal** — (a) an unavailable python requirement makes `elements deps` exit 1 with
   `UNSATISFIED` and a `pip install` repair (`dependencies.py:110`); (b) a declaration stripped of
   its implementation resource makes `project-pack admit` exit 2 with
   `Element implementation must be declared in pack resources` (`project_packs.py:527`) and leaves
   the document version unchanged.

## Focused run

```
$ PYTHONPATH=$PWD $VENV/bin/python -m pytest tests/core/test_element_authoring_loop.py -q
7 passed

$ ... pytest tests/core/test_element_authoring_loop.py tests/core/test_elements_cli.py \
        tests/core/test_element_dependencies.py -q
34 passed
```

All green at the branch tip; no base comparison is needed (nothing is red).

## Claims left

- The `_renderer_compiler`/esbuild module compiler itself is stubbed on this host (no pinned
  Node v20.19.4 / `remotion/node_modules`); the esbuild bitmap path is covered on CI by
  `tests/core/test_project_packs.py`.
- The astrid-app tool-host surface (`admittedElementLoader`, host seam) and a live Runtime are
  out of this card's focused proof; 41-5 owns the trusted-local witness.
- `elements deps` reports the importable environment; it does not install or repair.
