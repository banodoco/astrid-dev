# Plan 18 Phase A for Release 17: scope review

Advisor: a fresh Claude Opus session with Codex Luna helpers, read-only, requested by the Release 17 Lead on 2 Dec 2026. Read at Agent `7561b36422`, Runtime `1c90c743`, App `c53ebecb6` (all `origin/release/16/main`) and astrid-dev `2747085a`. Nothing was run.

## Summary

1. The promise: a pack can ship a named timeline command; any agent lists it and runs it from the CLI, MCP or Python, with a dry run; it lands as one ordinary commit, one undo reverses it, and a refusal comes back with a code.
2. Most of the old 18-day Phase A is moot, superseded or belongs to Phase B. The Python SDK already commits batches of ops and functions with logic, and an extension registry with project and user scopes is already built. Missing: the pack hook, a CLI/MCP verb and an ops listing.
3. Must work about 8–9 days, Agent only. Pack ops run on the client and commit ordinary built-in ops, so Runtime and App stay unchanged and nothing waits on CC-15/16 (Release 18). Server-run ops with their own data addresses and rules move to Release 18.
4. A contact sheet is about 80% covered without Phase A; the one missing piece is a public "these N exact frames → images" call (about 1.5–2 days).
5. Verdict: include with conditions; saving lane, start at lane open in parallel with Plan 121; only proof rows wait on Plan 121's RS1 and CC-13/14. If the lane slips, Phase A slips first.

## 1. What agents hit today

- `operations()` is a hard-coded dict ("the full extensible registry belongs to M2"), `astrid/sdk/timeline/commands.py:29-115`; `validate_command` rejects other op names (`:142`).
- No CLI verb takes an op batch and there is no listing: `edit` and `apply` only do moves, trims and cut-sheets (`astrid/core/cli/domain_timelines.py:1578-1581`). MCP mirrors the CLI (`astrid/mcp_server.py:1-16,112`).
- Python agents can already do it unnamed: `Timeline.open(...).commit([ops] | fn, dry_run=…)` (`commit_session.py:876`).
- With `--json`, errors still come out as one stderr line (`packs/timeline/cli_common.py:22-41`).
- #1407: clips inside shots are editable only through a private helper.

## 2. Already done

- The extension registry is in production for generation engines and machines (`8641799766`, `66e47777e6`): `astrid/core/extensions/`, scopes built-in, installed, user and project; it reserves a "timeline" owner (`registry.py:33-36`); its tests describe a `timeline.operation` contribution `stagger` (`tests/core/extensions/test_model.py:56-87`). Only the point itself is undeclared.
- The Runtime already accepts any dotted `op` name and treats `args` as opaque (Agent `astrid/core/timeline/schema/edit-command.schema.json`, `EditCommand`).
- Old rows: TL-1 mostly moot (keep a half-day design note); RS1 keep (half a day); TL-2 superseded for the Runtime, its App digest cleanup to Phase B; TL-3r native registry and TL-3e close the set to Release 18; TL-3a–d, TL-4, TL-15a/b to Phase B; TL-13a later (collides with Plan 121's CC-3 and DS-4); TL-13b must, cut down; EX-P must, cut down; R one round; D8 (one unit convention for every op) cut.

## 3. What is left (8–9 days must)

- A0 (must, 1 day): declare a `timeline.operation` point in the existing registry. A contribution gives `apply(t, args, selection)`, its args as JSON Schema, a summary and an example; a sidecar file, no `pack.yaml` schema change.
- A1 (must, 1 day): `timelines ops [--json]`, listing built-ins (with args schemas and units) plus contributions with their source pack.
- A2 (must, 1.5 days): `timelines send TL --commands JSON [--dry-run] [--expected-head] [--key] [--json]` for built-in batches through `commit(list)`; proved on #1407's case (`clip.set-params` on `occurrence:X/clip:Y`).
- A3 (must, 2 days): `timelines op TL NAME [--select] [--args]`, running the contribution inside `tl.commit(fn)` so a clash re-runs it; `--json` errors reuse Plan 121 DS-4's decoder.
- A4 (must, 2–2.5 days): EX-P, the proof (section 7).
- A5 (should, 1 day): skill section and pack-builder recipe; a blind trial with a fresh agent, as in #1877.
- Should: the new verbs' rows in Plan 63's CC-13 sweep.
- Cut: the native registry migration; `clip.ripple-delete`; pack data collections and rules; the editor SDK vocabulary; unit renames.

## 4. Primitives, and the contact-sheet test

Phase A adds named, discoverable, undoable edit commands from packs, usable by any agent. Existing read-and-render primitives: pack actions (`pack.yaml` inputs and outputs, `discover()`/`invoke()`, MCP `invoke`; `rendering.timeline_storyboard` already writes a contact-sheet PNG, `astrid/packs/rendering/pack.yaml:777`); timeline reads (`tl.clips`, `tl.cuts`, `sdk/timeline/lookup.py:87,123`; clip `start_frame`/`end_frame`, `model.py:269,273`; `timelines show --json`); frames (`timelines visualize --frame N`, `domain_timelines.py:1176`; `--view filmstrip --sample clips|cuts`; `--view contact`, one tile per cut, capped at 120); visualize layers (packs can register layers, but discovery globs only the Agent's own `astrid/packs`, `layers/base.py:236`); the App editor SDK reads clip spans (`src/sdk/video/timeline/reader.ts:265`) but cannot get pixels.

A contact sheet of first and last frames is easy today but slow (2N `--frame` calls). Phase A adds nothing to it. The smallest missing piece is a public batch-frames call (repeatable `--frame`, SDK `frames=[…]`) wrapping the internal `capture_remotion_frames(frame_numbers=…)` (`renderers/remotion/run.py:1482`), about 1.5–2 days. Sketch of the extension, as a pack action:

```python
from PIL import Image
from astrid.sdk.timeline.api import Timeline
from astrid.sdk.timeline.frames import frames        # MISSING: exact frames -> PNG paths
def main(project, timeline, out, cols=8, w=240, h=135):
    tl = Timeline.open(project, timeline)
    want = [f for c in tl.clips() for f in (c.start_frame, c.end_frame - 1)]
    pngs = frames(project, timeline, want, revision=tl.base_revision)
    sheet = Image.new("RGB", (cols * w, -(-len(want) // cols) * h))
    for i, f in enumerate(want):
        sheet.paste(Image.open(pngs[f]).resize((w, h)), ((i % cols) * w, (i // cols) * h))
    sheet.save(out)
```

## 5. First cards and collisions

1. A0 + RS1: new `astrid/sdk/timeline/extensions/points/operation.yaml` and its schema.
2. A1 + A2: `astrid/core/cli/domain_timelines.py`, `astrid/packs/timeline/cli*.py`, regenerated `cli-surface.json`.
3. A3: new `astrid/sdk/timeline/pack_ops.py` and the CLI files.

Collisions: `cli-surface.json` is shared (Plan 80, DS-6): one writer at a time. Plan 121 owns `sync.py`, `commit.py`, `_commit_*.py` and `native_media_admission.py`: Phase A does not touch them and only calls DS-4's decoder. Plan 63's CC-12 edits `packs/timeline/docs/SKILL.md`: take turns. Plan 80: none. Plan 11: may define clip contributions; it should use the existing extension registry (sidecar files) so there are not two contribution styles. Plan 91 owns Agent CI.

## 6. Dependencies and order

The recorded gates are stale: old CC-3 (rule registry) is now Release 18, and Plan 121's CC-3 is media evidence, irrelevant here; CC-15/16 are Release 18 and needed only for server-run ops; CC-13 is split between Plan 121 (inverse images) and Plan 63 (edit-kind sweep). Real gates: A3's `--json` outcomes follow DS-4 and CC-4 (build first, then wire); the proof's outcome rows follow Plan 121's RS1; its undo row follows CC-13/14 (#2608). Order: A0 → RS1 → A1/A2 in parallel → A3 → A4 → R; roughly days 0–3, then about day 6 after Plan 121's RS1 and day 10 after CC-13/14. Lane: saving, in parallel with Plan 121, its own manager (`r17-p18-manager`), at most 2 Agent writers under the lane's cap of 4. Fallback: the host lane.

## 7. The proof

A new `tests/editing_conformance/test_commit_runtime_pack_op.py` on the existing `real_runtime` fixture (`tests/conftest.py:167`), Linux CPU, no owner machines, with an example pack contributing `stagger`: listed with its args by `ops --json`; `--dry-run` writes nothing; a real run is one commit and `undo --commit` restores the document exactly; bad args are refused before sending, with a code; a stale `--expected-head` is `moved`; a disjoint concurrent edit merges after re-evaluation; `send` handles #1407's shot child; the MCP tool list includes the new verbs; the Runtime and App pins are unchanged. Also the fresh-agent trial (should) and one review round.

## 8. Size and decisions

About 8–9 days must, about 2 should; two weeks elapsed given the gates. Moves to Phase B / Release 18: TL-2 to TL-15b except the cut-down TL-13b; TL-3a–d; native `register_operation` and closing the effect set; pack data addresses and rules; TL-13a; D8.

Owner decisions (2 Dec 2026): (1) client-side pack ops now, server-run ops in Release 18 — recommended; (2) cut D8 — decided yes; (3) saving lane, parallel start, Phase A slips first — decided yes; (4) the batch-frames call — the advisor recommended Release 18; **the owner decided it is in Release 17, as elegant as possible, letting people use the existing machinery, with simple templates**; (5) pack ops load from all registry scopes, including project packs, code loaded only when an op runs — decided yes.
