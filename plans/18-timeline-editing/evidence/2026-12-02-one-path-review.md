**Summary**

- One named-command path would fix real sources of divergent behavior, but it is not present today.
- At the requested Release 16 refs, `occurrence.trim` is **not** in the Agent registry or App source; Plan 18 describes a template, not this baseline.
- Today there are roughly **four edit-producing routes**, plus separate local and committed undo routes.
- Keep Release 17 focused on dependable saving and client-side pack operations; make the queue capable of carrying commands.
- Convert editor gestures in Release 18, using the Release 17 sweep to size and prioritize the work.

**1. Today’s paths**

The count depends on the boundary. I count **four ways to produce edits**: captured named operations, document patches, SDK function/free edits, and detached working-copy edits. CLI and MCP are entrances to these routes, not each a separate implementation. They converge on parts of the commit machinery, but do not all express the same operation or use the same undo history.

- **Editor, captured operations:** Move, clip trim, scalar and element edits have TypeScript capture ports that construct Agent commands and their claims; examples include `clip.move`, `clip.trim`, `clip.set` and `clip.set-params`. Their rules are duplicated between App capture and Agent handlers. See App `src/tools/video-editor/commands/clipMoveCapture.ts:248`, `clipTrimCapture.ts:254`, `elementCapture.ts:270`, and Agent `astrid/sdk/timeline/commands.py:84,103–110`. The claimed `occurrence.trim` example is absent at these refs; the plan’s template is not evidence it shipped.
- **Editor, patch:** Other gestures and fallback cases compare the displayed edit to an expected result, construct document changes, and send `doc.patch`; the App can refuse before the Agent sees it. Trim/split and track-label checks illustrate this split: App `src/tools/video-editor/hooks/timelineLocalSaveHandoff.ts:559–580,663–696,728–734`; patch dispatch is in `commands/localSaveSession.ts:330–338`. The Agent separately validates and applies `doc.patch` (`astrid/sdk/timeline/commands.py:75,132–149`).
- **Undo/redo:** On the Runtime-backed editor route, both send `timeline.inverse` against selected history publications; redo inverses an undo. The App chooses history targets (`timelineLocalSaveHandoff.ts:408–421,1224–1268`), while the Agent derives and checks inverse records. There are also local working-copy undo/redo stacks: CLI `astrid/packs/timeline/cli.py:3380–3385`. Thus “undo” depends on which route produced the edit.
- **CLI edit/apply:** Connected simple moves and parent trims use captured Agent operations; other cases can fall back to detached editing. Connected sheet apply takes a commit route; detached apply edits and saves the working copy (`cli_native.py:446–465,497–517`; `cli.py:3358–3374`). Committed undo uses an inverse; detached undo uses the working-copy stack.
- **SDK and scripts:** `Timeline.commit` accepts a fixed command list, staged edits, or a function; the function can be re-evaluated on conflict, while a list is submitted as captured (`astrid/sdk/timeline/commit_session.py:876–886,908–909`). Free/document edits can become document commands (`commit_session.py:184`, `authoring_commit.py:138`). Bash scripts calling the CLI or Python SDK inherit whichever route they choose; directly rewriting files bypasses command semantics and cannot be promised the same undo.
- **MCP:** Most tools invoke the same CLI with JSON; it also exposes separate timeline-document tools (`astrid/mcp_server.py:1–16`). It inherits the chosen CLI/document route, rather than supplying a universal command path. The proposed Release 17 pack operation would run client-side and commit built-in operations; it is not present at this baseline.

Product references above are to Agent **`7561b36422`**, Runtime **`1c90c743`**, and App **`c53ebecb6`**, all read at `origin/release/16/main`.

**2. Value**

This is more than tidiness. [#839](https://github.com/banodoco/astrid-dev/issues/839) records ordinary edits refused by the editor’s equality bridge; [#852](https://github.com/banodoco/astrid-dev/issues/852) asks for intent and adoption of the accepted head. The plan records duplicated gesture rules and shot-related refusals ([Plan 18 inputs](/home/user/astrid-dev/plans/18-timeline-editing/inputs.md:11)). [#1407](https://github.com/banodoco/astrid-dev/issues/1407) illustrates an agent-facing gap: editing shot children requires a private helper.

Not every saving failure is caused by this divergence. For example, dropped or slow undo presses [#2567](https://github.com/banodoco/astrid-dev/issues/2567) and save outcome problems [#2576](https://github.com/banodoco/astrid-dev/issues/2576) also need the queue and contract repairs in Plans 63 and 121. A command conversion alone would not fix them ([scope review](/home/user/astrid-dev/plans/63-dependable-saving/evidence/2026-12-02-scope-review.md:18)).

**3. Smallest route**

Convert every **user-visible semantic timeline edit**: move, cross-track move, trim and split including shot children, delete, duplicate, inspector and element changes, track operations, and media placement. Keep `timeline.inverse` as the named undo/redo command. Add missing Agent capabilities only where the sweep proves they are needed: notably cross-track move, edge/child trim and split, track removal/reorder and duplicate ([Plan 18 tasks](/home/user/astrid-dev/plans/18-timeline-editing/tasks.md:26)).

Allow explicit exceptions for bootstrap/import, low-level document repair, and temporary legacy or extension-SDK routes; label them as such, and do not claim identical semantic refusals. Direct file edits are outside the supported command guarantee. Once each replacement is proven, delete its App capture port and expected-diff guard; delete the generic App patch path only after its remaining consumers and recovery drafts are accounted for. Keep `doc.patch` for legitimate document routes.

I would budget **25–40 engineering days**, plus contingency, for editor conversion and real-route proof after Release 17; this is a judgment, not a measured estimate. **44 days is plausible** for the full cross-repository scope, but not established as the minimum. Defer the native registry rewrite, closed-effect-set cleanup, server-run pack rules, exhaustive generated matrix and mandatory removal of every patch as prerequisites. Reuse Plan 63’s sweep and add targeted parity cases; expand only where failures justify it.

**4. Sequencing**

Plan 63 can make its queue and outcome decoder **payload-neutral** and preserve command identity, so later intents fit without another save queue. It should retain and test the named-command routes already present. But DS-1–DS-3 are a recovery port, model test and decoder—not a wholesale handoff rewrite ([locked scope review](/home/user/astrid-dev/plans/63-dependable-saving/evidence/2026-12-02-scope-review.md:57)). Converting every gesture there would add missing operations, preview/adoption, recovery, concurrency and undo work to the same seam while its reliability repairs are underway. That is substantial scope and risk, not a little extra cost.

Release 17 should prove each existing route saves, reads back and undoes, and fix the capped red rows. Full gesture conversion, removing capture code, extension-SDK migration and deleting old draft/fallback paths should follow that stable base in Release 18. Server-run pack operations and pack-owned rules also wait; the approved client-side pack design does not require them.

**Recommendation**

- **Release 17:** ship Plans 63/121’s saving and undo guarantees and the agreed client-side pack operations.
- Keep the save queue able to carry named commands; do not convert the editor wholesale inside DS work.
- Use the real-route sweep to inventory each gesture, its command or patch, and its failure.
- **Release 18:** convert gestures in small groups, starting with frequent edits and observed divergence.
- Keep documented repair/import exceptions; retire each duplicated capture and guard only after proof.
- Drop the registry rewrite and closed-effect architecture as prerequisites for this outcome.

GitHub REST issue bodies could not be fetched because network access was blocked; issue descriptions above come from the checked-in planning evidence.