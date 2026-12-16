# TS-25 report — Minkhole shot files as stored plans (scratch)

Verdict: **BLOCKED for the Runtime CLI proof, completed offline on the scratch copy.**
Every product CLI command that needs the Runtime exits 1 in this environment
(`No module named 'runtime_protocol'`, see Command log). The split + plan
conversion was therefore done on the scratch bundle with the pure SDK functions
in `astrid/sdk/shot_plan.py` (`validate_plan`, `plan_rows(..., assets=True)`),
which is the code `timelines shots plan list --assets` uses to build its rows.
On that basis the result is 24 rows, 24/24 statuses and make-counts matching
the shot files. No Runtime commit, import, `plan set`, `plan convert`, or
`shots text set` succeeded, and none is claimed below. No product code was
modified. No media was regenerated, substituted or re-encoded.

## Provenance problem found first (file not at the stated commit)

- Stated data: `/home/user/astrid-marketing` at `05977c5`, shots in
  `projects/into-the-minkhole/shots/` (present, 24 `s*.json` shot files plus
  `voice-guide.json` and `voice-oldman.json`, which are not shot files).
- Stated cut `projects/into-the-minkhole/v18-real-assets/minkhole-cut.astrid`
  does **not** exist at `05977c5` (that tree has no `v18-real-assets/` at all)
  and no `*.astrid` file exists anywhere under that checkout.
- The same repository's `main` (`0dcdff1a500af9694ea43b7f8c6e9dd56f248cb5`,
  not a descendant of `05977c5`) does contain that exact path. It was copied
  read-only into scratch with:
  `git -C /home/user/astrid-marketing show main:projects/into-the-minkhole/v18-real-assets/minkhole-cut.astrid > ts25-scratch/minkhole-cut.astrid`
  (exit 0). Marketing repo working tree was never edited
  (`git -C /home/user/astrid-marketing status --porcelain` → empty, exit 0,
  checked before and after).
- Copied cut: 66,846,856 bytes, sha256
  `367f8a2d5c24bf5ae67ca9e829fc8cb153a96904fce6adf252b3b0ead2d01d0c`, zip with
  `manifest.json`, `timeline.json`, 57 `media/` entries.
  `timeline.json`: 17 placements, 17 shots (`cut-s01b, cut-s02..cut-s08,
  cut-s14..cut-s22` except the numbering in the file), project
  `ac3bbc2e3c1a45c1a9d912497788a8a4`, timeline_id `minkhole-cut`.
- Corroboration that this is the intended cut: its stored plans reference 61
  distinct media ids; only 7 are in the archive manifest; **54 are missing** —
  exactly the task's "54 media objects are missing". Those stay missing.
- Original stored plans in this cut mostly do **not** validate under the
  current `validate_plan`: `plan_rows` on the pristine bundle reports 16 of
  17 invalid (`unknown key(s) under plan: prompt`, `... under plan.steps[0]:
  prompt`, and for `cut-s01b` `plan.takes[0].clip must be a non-empty string`).
  Only `cut-s22` validates. With `--assets`, `plan_rows` therefore produced
  no checklist for 16 shots. The shot-file plans below replace them.

## Files produced (all under ts25-scratch/)

- `minkhole-cut.astrid` — pristine copy described above (unchanged throughout).
- `minkhole-cut-ts25.astrid` — transformed scratch archive, sha256
  `7796ff2ccdbaeb3e5d2a336e45bfe3f8dd02ab327f95bb5ee56e2885e4ca6239`.
  Identical zip entries/media bytes to the pristine copy; only
  `timeline.json` differs (placements, shots, plans).
- `transform_ts25.py` — the offline transform (scratch only, imports product
  SDK functions; no product code changed).
- `verify_ts25.py`, `logs/verify.log` — independent re-open of the result zip.
- `plans/<shot>.json` (24) — per-shot sidecar: converted plan, prompt text,
  file `to_make`, result shot id and occurrence id.
- `prompts/<shot>.txt` (18) — exact `prompt` text for the 18 files that have one.
- `plan-list-assets.json` / `plan-list-assets.txt` — final listing (below).
- `comparison.json`, `mapping.json`, `trim-log.json` — machine-readable proof data.
- `logs/cli-attempts.log` — verbatim CLI battery with exit codes.
- `logs/transform.log` — final successful transform run output.

## Command log (exit codes)

Help/introspection (exit 0): `python3 -m astrid --help`,
`python3 -m astrid timelines --help`, `... timelines shots --help`,
`... timelines shots plan --help`, `... plan list --help`,
`... plan set --help`, `... timelines restructure --help`,
`... timelines checkout --help`, `... timelines edit --help`,
`... timelines import --help`, `... timelines export --help`,
`... timelines list --help`. These print usage only; they do not contact a Runtime.

Runtime commands, all exit 1 with the same error
`unstructured - this is a bug. / No module named 'runtime_protocol'`
(verbatim in `logs/cli-attempts.log`):

- `python3 -m astrid status --json` → 1
- `python3 -m astrid projects list --json` → 1
- `python3 -m astrid timelines list --project ac3bbc2e3c1a45c1a9d912497788a8a4 --json` → 1
- `python3 -m astrid timelines import ts25-scratch/minkhole-cut.astrid --project ac3bbc2e3c1a45c1a9d912497788a8a4 --name "Minkhole cut TS25 scratch" --json` → 1
- `python3 -m astrid timelines shots plan list --project ac3bbc2e3c1a45c1a9d912497788a8a4 --timeline minkhole-cut --assets --json` → 1
- same with `--timeline minkhole-cut-working` → 1
- `python3 -m astrid timelines shots plan convert cut-s02 --project ... --timeline minkhole-cut --json` → 1
- `python3 -m astrid timelines restructure minkhole-cut --project ... --dry-run --json` → 1
- `python3 -m astrid timelines checkout minkhole-cut --project ... --json` → 1
- `python3 -m astrid timelines edit minkhole-cut --project ... --clip s01b-v0 --split 2.375 --json` → 1
- `python3 -m astrid timelines shots plan set cut-s02 --project ... --timeline minkhole-cut --set status=planned --json` → 1
- `python3 -m astrid timelines shots text set cut-s02 --project ... --kind prompt --text test --expected-head 0 --json` → 1

Root cause found: no Runtime checkout exists in this environment.
`tests/helpers/runtime.py` looks for `ASTRID_RUNTIME_CHECKOUT` or an
`astrid-runtime` sibling (`/root/r17w/work/astrid-runtime`,
`/home/user/astrid-runtime`); neither exists, the env var is unset, and
`import runtime_protocol` fails. `astrid/sdk/timeline/store.py:14`
(`from runtime_protocol import platform`) also blocks the detached
`Checkout` offline path, and `shot_plan._open` importing
`store._error_text` blocks even `list_plans()` with a stub client
(see transform run 2 below). Fix is **described, not applied**, per card:
provide a Runtime checkout (or set `ASTRID_RUNTIME_CHECKOUT`), and/or move
`_error_text` out of `store.py` so the pure plan-listing path does not import
`runtime_protocol`.

Other commands run (all exit 0 unless noted): `pwd`, `git status/log/worktree
list`, `ls`/`find` over the marketing tree (which established the cut is
absent at `05977c5` and present on `main`), reads of
`shots/README.md`, `astrid/sdk/shot_plan.py`, `astrid/core/cli/domain_shots.py`,
`astrid/packs/h3_av/docs/retake/SKILL.md` and `.../retake/shots/SKILL.md`,
`tests/sdk/test_shot_plan.py` (fixture section), several read-only python
inspections of the pristine zip (placements, validation, media counts),
and the media-count check quoted above (61 refs, 7 present, 54 missing).

Transform runs:

1. `python3 ts25-scratch/transform_ts25.py` → exit 1:
   `ModuleNotFoundError: No module named 'astrid'` (script dir on `sys.path`
   instead of the worktree root). Fixed in the scratch script only.
2. Same command → exit 1, after printing
   `converted 24 shot files; all validate_plan OK` and writing an archive:
   `list_plans()` → `shot_plan._open` → `from astrid.sdk.timeline.store
   import _error_text` → `ModuleNotFoundError: runtime_protocol`
   (`store.py:14`). The script was changed to call
   `plan_rows(bundle, assets=True)` directly (the function `list_plans`
   uses for rows/assets) and to compute the summary lists the same way.
3. Same command → exit 0: `rows=24 files=24 matches=24/24`
   (full output in `logs/transform.log`).
4. `python3 ts25-scratch/verify_ts25.py` → exit 0 (`logs/verify.log`):
   result zip re-opened fresh: 59 entries, 57 media, 24 placements,
   24 shots, `validate failures: []`, sidecar plans == archive plans,
   pristine copy sha256 unchanged (`367f8a2d...`).
5. `git status --porcelain` in the worktree → exit 0, output only
   `?? ts25-scratch/` (no product code modified, nothing committed).

Tests: none run. Per card, only focused tests for touched product code were
in scope; no product code was touched. `verify_ts25.py` is a scratch check,
not a pytest test.

## Step 1 — splitting (CLI refused; done offline in the bundle)

Exact CLI attempts and errors are in the Command log above (`edit --split`,
`restructure --dry-run`, `checkout`, `import`: all exit 1,
`No module named 'runtime_protocol'`). Carried on offline in
`transform_ts25.py`, which edits placements/shots/internal timelines in the
scratch bundle only (see `trim-log.json` for every kept/dropped/trimmed clip).

The task shorthand named only `cut-s01b` (five files) and `cut-s08`
(`s08, s08e`). The shot files themselves require more, and the transform
followed the files (deviations recorded here, not hidden):

- `cut-s01b` → 5 shots `s01b-a-hands-closed`, `s01b-b-pill-hand`,
  `s01b-c-old-man`, `s01b-d-lens-closeup`, `s01b-e-old-man`, boundaries from
  each file's `time`; the last piece runs to the original placement end
  (11.9167 s, not the file end 11.5833 s) so the film stays contiguous —
  the extra 0.334 s is the original palm-tail clip inside `cut-s01b`.
- `cut-s06` → 2 shots `s06a-guilt-up`, `s06b-guilt-down`
  (files say `cut-s06 (split)`; the card text does not mention this split).
- `cut-s08` → 4 shots `s08-reach-to-land`, `s08e-zoom-in`,
  `s12m-mink-closeup`, `s13-annoyed`
  (the last two also say `cut-s08 (split)` in their files; card text names
  only the first two).
- `cut-s20` + `cut-s21` → 1 shot `cut-s20` (duration 1000+1000 ms,
  `cut-s21` clips shifted +1.0 s). Reason: file `s20-orb.json` spans
  51.87–53.87 s, exactly `cut-s20`+`cut-s21` combined, and there is no shot
  file for `cut-s21`; keeping it would leave a 25th row with no file.
  Its `to_make` includes `grab`, the `cut-s21` beat.
- Files marked `timeline_shot: "new"` (`s16..s20`, `s22`) already exist in
  this cut as `cut-s16..cut-s20`, `cut-s22`; no new placements were added
  for them. Unsplit shots keep their original shot id, occurrence id and
  placement timing (so e.g. `cut-s02` starts at 11.9167 s although its file
  `time` starts at 11.5833 s — original placement timing was kept).
- Result: 17 placements → 24 placements, 24 shots, one per shot file.
  Split internal clips are trimmed generically (`at`/`from`/`hold`/`to`
  recomputed per piece; clips outside a piece are dropped from that piece).
  `source_mapping`/`base_*` digests from the original export are now stale
  for changed shots (entries were carried over/created with the new ids but
  digests were not and cannot be re-minted without a Runtime), so the
  transformed archive is a scratch working copy for plan listing, **not**
  a Runtime-import-verified archive.

## Step 2 — conversion rules (old shape → new shape)

Applied by `convert_file()` in `transform_ts25.py` to each file's `plan`
field; every converted plan then passes product `validate_plan`
(24/24, verified again in `verify_ts25.py`).

- `inputs.references[]` → `{"media": <id>, "note": <assets[key].what>}`
  (note falls back to SDK convert's `"Carried over from references."` when
  no asset matches the media id). Media ids kept exactly.
- `inputs.masks[]` → same plus `"use": "mask"`.
- `inputs.voice` → handled as in SDK `_converted_plan`
  (`use: "voice"`, optional `range`). **No shot file actually has a `voice`
  key** in its old inputs (checked all 24); voice appears only as `to_make`.
- Each `to_make` string `"key: rest"` → one empty slot
  `{"make": "key", "note": "rest"}` (note flattened to one line), with
  `"use": "mask"`/`"use": "voice"` added only when the key is exactly
  `mask`/`voice`. This is why listed make-counts equal `len(to_make)`:
  in every file the `to_make` keys are exactly the `assets` keys whose
  `media` is null (verified for all 24).
- All other plan fields (`version`, `on_screen`, `line`, `intent`,
  `method`, `check`, `status`) copied exactly. `intent` is the overall note,
  as in the files.
- `takes`: `s01b-a` and `s01b-d` each have one take with no `clip` in the
  file; current `validate_plan` requires a clip id per take, so a
  deterministic scratch clip id was allocated
  (`clip-ts25-s01b-a-hands-closed`, `clip-ts25-s01b-d-lens-closeup`),
  mirroring what CLI `--add-take` does (it allocates `clip-<uuid5>`).
  Media id, note and `covers` are unchanged. All other files have no takes;
  the three `approved`/`K` files need none.
- `prompt`: kept as the shot prompt text **outside** the plan — exact text
  in `prompts/<shot>.txt` (18 files) and in `plans/<shot>.json` (`prompt`
  field). It is not embedded in the converted plan because current
  `validate_plan` refuses a `prompt` key under `plan` (that refusal is
  exactly why 16 original cut plans are invalid). Storing it as a shot
  text binding (`timelines shots text set --kind prompt ...`) was attempted
  once (exit 1, `runtime_protocol` missing) and not done; a binding also
  needs a Runtime-verified text media object. Intended command once a
  Runtime exists, per file, e.g.:
  `python3 -m astrid timelines shots text set cut-s02 --project <P> --timeline <T> --kind prompt --text-file ts25-scratch/prompts/s02-mink-in-palm.txt --expected-head 0`
  (`--expected-head` must be re-read per shot at write time; not run here).
- Caveat on assets not in `plan.inputs`: several files list assets (e.g.
  `s07`'s `source`, `s02`'s `source`) that are **not** in their old
  `plan.inputs`. Per the card ("set the stored plan from its `plan`
  field") those were not added as inputs; richer source/range/use/for
  detail already stored in the original cut's plans is therefore replaced,
  not merged. Statuses consequently also change from the cut's stored
  values to the files' values (e.g. `cut-s02`: cut `approved` → file
  `planned`). This is intentional per the card proof definition.

## Step 3 — final listing and comparison

Exact CLI form attempted (exit 1, above):
`python3 -m astrid timelines shots plan list --project ac3bbc2e3c1a45c1a9d912497788a8a4 --timeline minkhole-cut --assets --json`

Final listing below is from `plan_rows(bundle, assets=True)` on the
transformed scratch bundle (`plan-list-assets.txt` verbatim; full JSON in
`plan-list-assets.json`). Summary lists computed as in `list_plans`:
`unplanned=[]`, `invalid=[]`, `not_approved=[s01b-a, s01b-d, cut-s02..cut-s05,
s06a, s06b, cut-s07, s08, s08e, s12m, s13, cut-s14..cut-s20, cut-s22]` (21).

```
0.0000-2.3750 s01b-a-hands-closed name='Guide, hands closed' status=take_ready method=['R'] inputs=2 make=0 warnings=['method R: missing source input', 'method R: missing look input']
2.3750-4.1670 s01b-b-pill-hand name='Blue-pill hand' status=approved method=['K'] inputs=0 make=0 warnings=[]
4.1667-7.1667 s01b-c-old-man name='Old man listening' status=approved method=['K'] inputs=0 make=0 warnings=[]
7.1667-9.6667 s01b-d-lens-closeup name='Lens close-up' status=take_ready method=['R'] inputs=3 make=0 warnings=['method R: missing source input', 'method R: missing look input']
9.6667-11.9167 s01b-e-old-man name='Old man listening, second angle' status=approved method=['K'] inputs=0 make=0 warnings=[]
11.9167-14.4997 cut-s02 name='Mink in the palm' status=planned method=['R'] inputs=4 make=1 warnings=['method R: missing source input', 'method R: missing look input']
14.4997-17.2917 cut-s03 name='Mink in the glasses' status=planned method=['M'] inputs=4 make=1 warnings=['method M: missing start input']
17.2917-19.7917 cut-s04 name='Unimpressed' status=planned method=['M'] inputs=3 make=1 warnings=['method M: missing start input']
19.7917-23.7917 cut-s05 name='"Oh, by the way": the hand comes in' status=planned method=['R', 'V'] inputs=3 make=1 warnings=['method R: missing source input', 'method R: missing mask input', 'method R: missing look input', 'method V: missing voice input']
23.7917-25.3917 s06a-guilt-up name='Guilt face: looks up' status=planned method=['M'] inputs=4 make=2 warnings=['method M: missing start input']
25.3917-26.9997 s06b-guilt-down name='Guilt face: looks down' status=planned method=['M'] inputs=4 make=2 warnings=['method M: missing start input']
26.9997-28.9167 cut-s07 name='"Oh, what the hell"' status=planned method=['LM'] inputs=2 make=2 warnings=['method LM: missing source input', 'method LM: missing mask input']
28.9167-33.5997 s08-reach-to-land name='Reach, touch, shrink, land' status=planned method=['M'] inputs=9 make=3 warnings=['method M: missing start input']
33.6000-35.1000 s08e-zoom-in name='Zoom-in, paw up' status=planned method=['M', 'V'] inputs=5 make=2 warnings=['method M: missing start input']
35.1000-36.1000 s12m-mink-closeup name='Mink close-up' status=planned method=['M'] inputs=3 make=1 warnings=['method M: missing start input']
36.1000-37.1250 s13-annoyed name='Him annoyed' status=planned method=['M'] inputs=2 make=1 warnings=['method M: missing start input']
37.1247-40.3747 cut-s14 name='"Get out of here!"' status=planned method=['LM', 'R'] inputs=4 make=2 warnings=['method LM: missing source input', 'method R: missing source input', 'method R: missing look input']
40.3747-42.3747 cut-s15 name='Jump into the hole' status=planned method=['M'] inputs=6 make=2 warnings=['method M: missing start input']
42.3747-44.8747 cut-s16 name='Watercolour fall' status=planned method=['M'] inputs=4 make=2 warnings=['method M: missing start input']
44.8747-47.3747 cut-s17 name='Yarn landing' status=planned method=['M'] inputs=4 make=2 warnings=['method M: missing start input']
47.3747-49.8747 cut-s18 name='Into the paint' status=planned method=['M'] inputs=4 make=2 warnings=['method M: missing start input']
49.8747-51.8747 cut-s19 name='Pixel world' status=planned method=['M'] inputs=4 make=2 warnings=['method M: missing start input']
51.8747-53.8747 cut-s20 name='Mink runs for the orb and grabs it' status=planned method=['M'] inputs=6 make=4 warnings=['method M: missing start input']
53.8747-56.8747 cut-s22 name='Orb becomes the dot of "Astrid"' status=planned method=None inputs=1 make=0 warnings=[]
```

Warnings above are the checklist's advisory `method_warnings` (e.g. a
converted `M` plan whose only inputs are references has no `start` input).
They do not fail validation and were not "fixed" by inventing inputs.

Comparison to the shot files (`comparison.json`, re-checked by
`verify_ts25.py`): **24/24 match** on status and make-count.

| Shot file | Result shot | File status | Listed status | File to_make | Listed make | Match |
|---|---|---|---|---|---|---|
| s01b-a-hands-closed.json | s01b-a-hands-closed | take_ready | take_ready | 0 | 0 | yes |
| s01b-b-pill-hand.json | s01b-b-pill-hand | approved | approved | 0 | 0 | yes |
| s01b-c-old-man.json | s01b-c-old-man | approved | approved | 0 | 0 | yes |
| s01b-d-lens-closeup.json | s01b-d-lens-closeup | take_ready | take_ready | 0 | 0 | yes |
| s01b-e-old-man.json | s01b-e-old-man | approved | approved | 0 | 0 | yes |
| s02-mink-in-palm.json | cut-s02 | planned | planned | 1 | 1 | yes |
| s03-mink-in-glasses.json | cut-s03 | planned | planned | 1 | 1 | yes |
| s04-unimpressed.json | cut-s04 | planned | planned | 1 | 1 | yes |
| s05-by-the-way.json | cut-s05 | planned | planned | 1 | 1 | yes |
| s06a-guilt-up.json | s06a-guilt-up | planned | planned | 2 | 2 | yes |
| s06b-guilt-down.json | s06b-guilt-down | planned | planned | 2 | 2 | yes |
| s07-what-the-hell.json | cut-s07 | planned | planned | 2 | 2 | yes |
| s08-reach-to-land.json | s08-reach-to-land | planned | planned | 3 | 3 | yes |
| s08e-zoom-in.json | s08e-zoom-in | planned | planned | 2 | 2 | yes |
| s12m-mink-closeup.json | s12m-mink-closeup | planned | planned | 1 | 1 | yes |
| s13-annoyed.json | s13-annoyed | planned | planned | 1 | 1 | yes |
| s14-get-out.json | cut-s14 | planned | planned | 2 | 2 | yes |
| s15-jump.json | cut-s15 | planned | planned | 2 | 2 | yes |
| s16-watercolour.json | cut-s16 | planned | planned | 2 | 2 | yes |
| s17-yarn.json | cut-s17 | planned | planned | 2 | 2 | yes |
| s18-paint.json | cut-s18 | planned | planned | 2 | 2 | yes |
| s19-pixel.json | cut-s19 | planned | planned | 2 | 2 | yes |
| s20-orb.json | cut-s20 | planned | planned | 4 | 4 | yes |
| s22-wordmark.json | cut-s22 | planned | planned | 0 | 0 | yes |

Caveat on "have" in the checklist: `asset_checklist` counts a `media`
input as `have` by id presence, not by object existence. The converted
plans reference 31 distinct media ids from the shot files and **none** of
them is in the archive manifest (all missing, per instruction left
missing). So listed `have` ≠ bytes present; only the `make` slots are
counted as empty, which is what the comparison above checks.

## Blocked / ambiguous (nothing skipped silently)

1. **Runtime absent (blocking).** All Runtime CLI verbs exit 1
   (`runtime_protocol` missing, no checkout found). Therefore the card's
   literal proof — `plan list --assets` via CLI on an imported/committed
   timeline — was **not** run successfully. Offline equivalent:
   `plan_rows(..., assets=True)` on the transformed scratch bundle (above).
   `list_plans()` itself also fails offline at the `store` import.
2. **Cut file at wrong commit.** Present only on marketing `main`
   (`0dcdff1`), absent at stated `05977c5`. Copied from `main` by
   `git show` (read-only). If the card owner expected the `05977c5` tree
   only, this provenance must be confirmed.
3. **Split scope in card text vs files.** Card names `cut-s01b` and
   `cut-s08 (s08, s08e)`; files also require `cut-s06` split,
   `cut-s08` → 4 shots (incl. `s12m`, `s13`), and `cut-s20`/`cut-s21`
   merged for `s20`. Followed the files; see Step 1.
4. **Prompt storage.** Not stored as a text binding (Runtime needed);
   preserved exactly in `prompts/` + `plans/*.json`. Original cut stored
   prompt inside `plan`/`steps`, which current validation refuses.
5. **Take clip ids.** Two takes needed allocated clip ids (above);
   deterministic scratch ids, not Runtime allocations.
6. **Archive digests stale.** `source_mapping` content digests and
   revision ids in the transformed archive were not re-minted; import
   into a Runtime is unverified and must be re-checked there.
7. **Assets outside `plan.inputs`** (e.g. `s02`/`s07` `source`) were not
   promoted into inputs, per "from its `plan` field" (see Step 2 caveat).
8. **Voice files** `voice-guide.json` / `voice-oldman.json` are not shot
   files and have no timeline shot; their `to_make` entries surface only
   as `voice` make slots in `cut-s07`, `s08e-zoom-in`, `cut-s14`
   (`voice-oldman` also lists one `to_make`, supplied by the owner).

Suggested fix description (not applied): restore a Runtime checkout next to
astrid-agent (or set `ASTRID_RUNTIME_CHECKOUT`), re-run the CLI battery in
`logs/cli-attempts.log` against a scratch project imported from
`minkhole-cut.astrid`, then apply splits/plans/text through the CLI and
re-run `timelines shots plan list --assets`. Separately, decouple
`shot_plan._open`'s `_error_text` import from `timeline/store.py` so pure
plan listing works without `runtime_protocol`.

