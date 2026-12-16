# TS-25 report 2 — same result through the real Runtime (scratch)

Verdict: **24/24 rows match the 24 shot files on status and empty-slot (`make`) count,
through a real Runtime.** A scratch project was created in a scratch Runtime, the
pristine cut was imported with the CLI, the shared shots were split with Runtime
Timeline commits, all 24 plans were set with `timelines shots plan set` (CLI), all
18 prompt texts were stored as prompt text bindings and read back with
`timelines shots text list` (CLI), and the final `timelines shots plan list --assets`
(CLI) gives 24 rows matching every shot file. Three CLI commands refused and are
recorded verbatim below (`edit --split`, `plan convert`, `shots text set`); where
they refused, the product's own replacement paths were used (Timeline native
commits for splits and prompt bindings) and are stated as deviations, not hidden.
No product code was modified. No media was regenerated or substituted; the 54
missing media objects stay missing. Nothing was pushed or posted.

## Provenance (kept from unit ts25-n1)

- Shot files: `/home/user/astrid-marketing` at `05977c5`, files in
  `projects/into-the-minkhole/shots/` (24 `s*.json` shot files plus 2 voice files).
  Read-only; `git -C /home/user/astrid-marketing status --porcelain` → empty (exit 0)
  before and after.
- Cut: `v18-real-assets/minkhole-cut.astrid` does not exist at `05977c5`; the copy in
  `ts25-scratch/minkhole-cut.astrid` was taken by ts25-n1 from marketing `main`
  `0dcdff1` (provenance note kept). sha256
  `367f8a2d5c24bf5ae67ca9e829fc8cb153a96904fce6adf252b3b0ead2d01d0c`, re-checked
  unchanged at the end of this unit (exit 0).
- Inputs from ts25-n1 used as given: `ts25-scratch/plans/<slug>.json` (24 sidecars
  with converted new-shape `plan`, `prompt`, `to_make`), `prompts/<slug>.txt` (18),
  `mapping.json`, `comparison.json`. Bare plan objects for `plan set --json-file`
  were extracted to `ts25-scratch/logs2/plan-inputs/<slug>.plan.json` (script in
  session, exit 0).

## Runtime setup (deviations from the stated smoke prefix, with exits)

The stated prefix alone did not connect: with only
`HOME=/home/user/astrid-runtime.env/home`, `status --json` exited 1
(`runtime_unavailable`, catalog missing at `<cwd>/.astrid-data/runtime/catalog.json`)
because no Runtime was running and no data root was selected. A scratch Runtime was
therefore started from source checkouts under `ts25-scratch/runtime-home/`
(documented `ASTRID_RUNTIME_DATA_ROOT`), following `docs/development/journeys.md`
"Scratch Runtime for CLI work" plus the services declaration from
`docs/setup/run-from-source.md`. All later CLI runs used the stated HOME and venv
python, plus `ASTRID_RUNTIME_DATA_ROOT=/root/r17w/work/ts25/ts25-scratch/runtime-home`
and `PYTHONPATH=/root/r17w/work/ts25:/root/r17w/work/ts25/ts25-scratch/runtime-src`,
via the logging wrapper `ts25-scratch/logs2/cli.sh` (full log:
`ts25-scratch/logs2/commands.log`, 49 wrapper commands: 43× exit 0, 3× exit 1, 3× exit 2).

Setup commands and exits:

- `python -m astrid status --json` (HOME only, before any Runtime) → 1
  (`runtime_unavailable`); `--help` probes for `projects`, `timelines`,
  `timelines shots`, `... plan`, `... plan set/convert/list`, `... text`,
  `timelines import/edit/restructure`, `projects create`, `timelines create` → 0 each.
- First scratch Runtime (runtime checkout `/home/user/astrid-runtime` @ `958814b`):
  `workspace create` → 0; `astrid.services declare` → 0; `run` started (setsid) → 0;
  `status --json` → 0 (`ready`); `projects list --json` → 1 twice, first
  `runtime_bootstrap_rejected` (source-identity changed: the data root inside the
  agent worktree is untracked and changed under the running Runtime), then after
  excluding `ts25-scratch/` in the local git exclude file (see below) and recreating:
  `projects list --json` → 1 health schema-digest mismatch
  (Runtime tip `958814b` reports `sha256:b5c178e4...`, this agent client expects
  `sha256:e11caa64...` per `runtime.lock.json` `source_commit`
  `ed4c1feab5d8a6b06dcc6fe57c2d9d2780e29e56`). That commit was not in the shallow
  local runtime repo: `git -C /home/user/astrid-runtime fetch origin ed4c1fea...` → 0
  (adds objects only), then `astrid_runtime down` (old Runtime) → 0 (`stopped`).
- Pinned Runtime extracted: `git archive ed4c1fea... | tar -x -C ts25-scratch/runtime-src`
  → 0, plus a local `git init`+commit there (`c5eddcc...`) so source-identity capture
  sees a git root; `__pycache__/` ignored there. Source manifest in
  `ts25-scratch/runtime-home/source-manifest.json` points
  `source_checkout=/root/r17w/work/ts25` (this worktree, HEAD `7170207`),
  `runtime_checkout=.../ts25-scratch/runtime-src`,
  `runtime_environment=/home/user/astrid-runtime.env/venv`, plus service declaration.
- Because the Runtime source-identity hash includes untracked non-ignored files,
  `ts25-scratch/` was added to the local-only git exclude file
  (`/home/user/astrid-agent/.git/info/exclude`, the worktree's common git dir).
  No tracked file changed; `git status --porcelain` and `git diff --stat` at the end
  are empty (exit 0).
- Second scratch Runtime (pinned extract): `workspace create` → 0, `run` (setsid) → 0,
  `status --json` → 0 (`ok:true`, runtime/workspace `ready`), `projects list --json` → 0.
  Stopped at the end with `astrid_runtime down ... --json` → 0 (`stopped`).

## Project, import, splits

Project `ts25-minkhole` (id `c3dc80b7104042509bdb79c8010cdab8`), timeline
`d82a9182d02f4248ac36b55a37bf9935` ("Minkhole cut TS25 scratch"), imported from the
pristine `ts25-scratch/minkhole-cut.astrid` (57 media objects uploaded; the 54 missing
objects were not regenerated). Initial CLI plan list: 17 rows, 16 invalid
(`unknown key(s) under plan: prompt`, `... under plan.steps[0]: prompt`,
`plan.takes[0].clip must be a non-empty string` for cut-s01b), only cut-s22 valid —
same as ts25-n1 found offline.

CLI split attempts that refused (recorded, then worked around with Runtime commits):

- `timelines restructure <TL> --project ts25-minkhole --dry-run` → 0 but
  "not a chapter film: it needs at least two chapter labels (nothing to restructure)".
  The imported film is not a chapter film (placements are on track `V1`, clips carry
  no intent cut ids), so restructure cannot split it.
- `timelines edit <TL> --project ts25-minkhole --split 1 --on 2.375` → **2**,
  `cut 1 has no named picture to split (import its intent first)`. The pristine
  archive carries no intent cut ids (verified in its `timeline.json`), and no CLI
  authors them.
- `timelines duplicate <TL> --project ts25-minkhole --slug ts25-trial --name "TS25 split trial" --json`
  → 2 (`unrecognized arguments: --json`); without `--json` → **1**,
  `candidate.parent.clips['x00-s02'].asset: unknown asset 'media-2596...'`.
  (Duplicate was only wanted as a trial copy; splits were done on the real timeline
  after dry-run previews.)

Splits that landed (Runtime Timeline commits via the product SDK
`astrid.sdk.timeline.api.Timeline`, scripts in `ts25-scratch/logs2/`; each step a
separate landed commit and logged): `occurrence.place-shared` for each extra piece,
`occurrence.fork` to give it its own shot, free-edit trims of internal clips to the
piece window (millisecond-rounded `at/from/to/hold`, then occurrence `duration_ms`
resize in a separate flush), and `shot.set` renames to the shot-file slugs.
Boundaries are the shot files' `time` values snapped to the nearest 24 fps frame.
Resulting pieces (original shot keeps its id/occurrence, renamed to the first piece):

- `cut-s01b` → 5: frames [0,57,100,172,232,286) =
  `s01b-a-hands-closed` (keeps `<TL>-s01b`), `s01b-b-pill-hand`, `s01b-c-old-man`,
  `s01b-d-lens-closeup`, `s01b-e-old-man` (new shots `<TL>-s01b-b-pill-hand` etc.,
  occurrences `occ-ts25-s01b-...`).
- `cut-s06` → 2 (files say `cut-s06 (split)`; card text names only s01b/s08):
  frames [571,609,648) = `s06a-guilt-up` (keeps `<TL>-s06`), `s06b-guilt-down` (new).
- `cut-s08` → 4: frames [694,806,842,866,891) = `s08-reach-to-land` (keeps `<TL>-s08`),
  `s08e-zoom-in`, `s12m-mink-closeup`, `s13-annoyed` (new).
- `cut-s20`+`cut-s21` → 1 (`<TL>-s20`, duration 1000→2000 ms): s21's two internal
  clips were moved into the s20 shot shifted +1.0 s (with their registry assets),
  then the s21 occurrence was deleted (`occurrence.delete`, landed). Reason as in
  ts25-n1: `s20-orb.json` spans both cuts and there is no s21 shot file.

Failed trial runs on the way (all dry/preview, nothing landed from them except where
noted): combined place+fork+trim in one commit → `DocumentPatchError: closure
membership or provenance changed`; stage-bisected dry runs → `CommitRefused
invalid_document` (shrink alone / clips outside occurrence) and `CommitConflict
identity_conflict` (fork captured in the same commit as its place-shared, empty clip
collection read); microsecond-rounded clip values with the resize → `CommitRefused
invalid_document`, fixed by millisecond rounding. s01b place phase run 1 → exit 1
(`KeyError: '_runtime_document'` capturing the second place-shared from a fresh
session; fixed by capturing against the session execution bundle), run 2 → exit 1
(script assertion: original shot id remapped after first place; fixed by resolving
the original by occurrence id), run 3 → 0. Merge dry runs: exit 1
`DocumentPatchError` (timing+append in one flush), exit 1 `AuthoringBundleError ...
missing registry asset 'initial-c774...'` (assets not copied), then preview 0 and
landed 0. s06 place/fork/trim/rename landed steps each exit 0 (previews exit 0).
Full per-script logs: `ts25-scratch/logs2/split_trial*.log`, `stage*.log`,
`step_*.log`, `split_s01b_*.log`, `split_s08_all.log`, `merge_s20_*.log`,
`delete_s21_*.log`.

17 placements → 24 placements (verified by CLI plan list after splits: 24 rows,
timings in the final listing below).

## Plans and prompts

- `timelines shots plan convert <TL>-s03 ...` → **1**,
  `shot ...-s03: unknown key(s) under plan: prompt; allowed: version, on_screen,
  line, intent, method, check, inputs, steps, status, takes`. Convert only handles
  the old inputs shape and validates first, so it cannot convert these stored plans.
  Continued with `plan set --replace` from the converted file plans instead, per card.
- `timelines shots plan set <shot> --project ts25-minkhole --timeline <TL>
  --json-file ts25-scratch/logs2/plan-inputs/<slug>.plan.json --replace --json`
  for all 24 shots → exit 0 each (24 landed revisions). This includes the two
  `take_ready` s01b pieces whose takes carry the deterministic clip ids allocated
  by ts25-n1 (`clip-ts25-s01b-a-hands-closed`, `clip-ts25-s01b-d-lens-closeup`);
  the Runtime accepted them as stored.
- `timelines shots text set <TL>-s02 --kind prompt --text-file .../s02-mink-in-palm.txt
  --expected-head 0 --json` → **1**, `direct text binding is limited to unplaced
  project shots` (code `conflict`, `reason: shot_in_film_history`,
  `replacement: timeline.commit`). Prompts were therefore stored through the named
  replacement: exact prompt bytes ingested as project media
  (`media.import_bytes`, digest-verified), then `text-binding.set` Timeline commits
  (`kind: prompt`, occurrence-owned), following the product's own narration-binding
  flow (`astrid/sdk/timeline/publish.py`). s02 first attempt without ingest →
  `CommitOutcomeUnknown` (`selected text is not a managed project object`, flight
  retained, exit 1); retried by ingesting then flushing the same flight → landed
  (exit 0). Remaining 17 → exit 0 each (`bind_rest.sh`, `FAILS=0`).
  Verified afterwards with CLI `timelines shots text list --kind prompt`:
  18 bindings, head 1 each, content hash and text exactly matching
  `ts25-scratch/prompts/<slug>.txt` for all 18 (script exit 0).


## Final listing (CLI) and comparison

Commands (wrapper #44/#45 in `logs2/commands.log`):

- `timelines shots plan list --project ts25-minkhole --timeline d82a9182d02f4248ac36b55a37bf9935 --assets --json` → 0
- same without `--json` → 0 (this CLI prints the same JSON envelope by default;
  the raw default-mode output is saved as `logs2/plan-list-assets.cli-default.txt`)

Exports in `ts25-scratch/final/`: `plan-list-assets.json` (CLI `--json` output,
exit 0) and `plan-list-assets.txt` (one line per row rendered from that JSON;
header carries revision `authoring-parent-revision-1f84832474fd2ace1382a23d0045e8cd78709c8e36fd1c63f132a0befd9ebb3b`,
`rows=24 invalid=[] unplanned=[]`, `not_approved` = all except the three `approved`
K shots). Comparison script `logs2/compare_final.py` (exit 0) against the 24 files
in `/home/user/astrid-marketing/projects/into-the-minkhole/shots/` at `05977c5`
(read-only): **24/24 match** on status and make-count, no extra rows.

| Shot file | Runtime shot_id (suffix) | File status | Listed status | File to_make | Listed make | Match |
|---|---|---|---|---|---|---|
| s01b-a-hands-closed.json | -s01b | take_ready | take_ready | 0 | 0 | yes |
| s01b-b-pill-hand.json | -s01b-b-pill-hand | approved | approved | 0 | 0 | yes |
| s01b-c-old-man.json | -s01b-c-old-man | approved | approved | 0 | 0 | yes |
| s01b-d-lens-closeup.json | -s01b-d-lens-closeup | take_ready | take_ready | 0 | 0 | yes |
| s01b-e-old-man.json | -s01b-e-old-man | approved | approved | 0 | 0 | yes |
| s02-mink-in-palm.json | -s02 | planned | planned | 1 | 1 | yes |
| s03-mink-in-glasses.json | -s03 | planned | planned | 1 | 1 | yes |
| s04-unimpressed.json | -s04 | planned | planned | 1 | 1 | yes |
| s05-by-the-way.json | -s05 | planned | planned | 1 | 1 | yes |
| s06a-guilt-up.json | -s06 | planned | planned | 2 | 2 | yes |
| s06b-guilt-down.json | -s06b-guilt-down | planned | planned | 2 | 2 | yes |
| s07-what-the-hell.json | -s07 | planned | planned | 2 | 2 | yes |
| s08-reach-to-land.json | -s08 | planned | planned | 3 | 3 | yes |
| s08e-zoom-in.json | -s08e-zoom-in | planned | planned | 2 | 2 | yes |
| s12m-mink-closeup.json | -s12m-mink-closeup | planned | planned | 1 | 1 | yes |
| s13-annoyed.json | -s13-annoyed | planned | planned | 1 | 1 | yes |
| s14-get-out.json | -s14 | planned | planned | 2 | 2 | yes |
| s15-jump.json | -s15 | planned | planned | 2 | 2 | yes |
| s16-watercolour.json | -s16 | planned | planned | 2 | 2 | yes |
| s17-yarn.json | -s17 | planned | planned | 2 | 2 | yes |
| s18-paint.json | -s18 | planned | planned | 2 | 2 | yes |
| s19-pixel.json | -s19 | planned | planned | 2 | 2 | yes |
| s20-orb.json | -s20 | planned | planned | 4 | 4 | yes |
| s22-wordmark.json | -s22 | planned | planned | 0 | 0 | yes |

Machine-readable comparison: `ts25-scratch/logs2/comparison2.json`.
Caveat (unchanged from ts25-n1): the checklist counts a `media` input as `have` by
id presence, not by object existence; the converted plans reference media ids whose
objects are among the 54 missing and were not regenerated. Only `make` slots are
counted as empty above, which is the card's comparison.

## Every CLI command run through the wrapper (49), with exit codes

Full verbatim log (commands, outputs, exits): `ts25-scratch/logs2/commands.log`.
All were run as `HOME=/home/user/astrid-runtime.env/home
ASTRID_RUNTIME_DATA_ROOT=/root/r17w/work/ts25/ts25-scratch/runtime-home
PYTHONPATH=/root/r17w/work/ts25:/root/r17w/work/ts25/ts25-scratch/runtime-src
/home/user/astrid-runtime.env/venv/bin/python -m astrid ...` via `logs2/cli.sh`.
Tail(project=`ts25-minkhole`, timeline=`d82a9182d02f4248ac36b55a37bf9935` omitted):

1. `projects list --json` → 0
2. `projects create ts25-minkhole --name "Minkhole TS25 scratch" --select --json` → 0
3. `timelines import ts25-scratch/minkhole-cut.astrid --project ts25-minkhole --name "Minkhole cut TS25 scratch" --json` → 0
4. `timelines list --project ts25-minkhole --json` → 0
5. `timelines show <TL> --project ts25-minkhole --json` → 0
6. `timelines shots plan list --project ts25-minkhole --timeline <TL> --json` → 0 (initial, 17 rows/16 invalid)
7. `timelines checkout <TL> --project ts25-minkhole --json` → 0
8. `timelines show <TL> --project ts25-minkhole --as sheet` → 0 ("no named cuts yet")
9. `timelines restructure <TL> --project ts25-minkhole --dry-run` → 0 ("not a chapter film")
10. `timelines edit <TL> --project ts25-minkhole --split 1 --on 2.375` → 2 (no named picture; see above)
11. `timelines duplicate <TL> --project ts25-minkhole --slug ts25-trial --name "TS25 split trial" --json` → 2 (unrecognized `--json`)
12. `timelines duplicate <TL> --project ts25-minkhole --slug ts25-trial --name "TS25 split trial"` → 1 (unknown parent asset)
13. `timelines shots plan list ... --json` → 0 (after s06 place-shared: 18 rows)
14. `timelines shots plan list ... --json` → 0 (after s01b split: 22 rows)
15. `timelines shots plan list ... --json` → 0 (after all splits: 24 rows)
16. `timelines shots plan convert <TL>-s03 --project ts25-minkhole --timeline <TL> --json` → 1 (`unknown key(s) under plan: prompt`)
17. `timelines shots plan set <TL>-s02 ... --json-file .../s02-mink-in-palm.plan.json --replace --json` → 0
18. `timelines shots plan set <TL>-s01b ... --json-file .../s01b-a-hands-closed.plan.json --replace --json` → 0
19. `timelines shots text set <TL>-s02 --project ts25-minkhole --kind prompt --text-file ts25-scratch/prompts/s02-mink-in-palm.txt --expected-head 0 --json` → 1 (placed-shot refusal)
20-41. `timelines shots plan set <shot> ... --json-file ts25-scratch/logs2/plan-inputs/<slug>.plan.json --replace --json` → 0 each, for
    s01b-b-pill-hand, s01b-c-old-man, s01b-d-lens-closeup, s01b-e-old-man, s03-mink-in-glasses (`<TL>-s03`), s04-unimpressed (`<TL>-s04`),
    s05-by-the-way (`<TL>-s05`), s06a-guilt-up (`<TL>-s06`), s06b-guilt-down, s07-what-the-hell (`<TL>-s07`), s08-reach-to-land (`<TL>-s08`),
    s08e-zoom-in, s12m-mink-closeup, s13-annoyed, s14-get-out (`<TL>-s14`), s15-jump (`<TL>-s15`), s16-watercolour (`<TL>-s16`),
    s17-yarn (`<TL>-s17`), s18-paint (`<TL>-s18`), s19-pixel (`<TL>-s19`), s20-orb (`<TL>-s20`), s22-wordmark (`<TL>-s22`)
42. `timelines pending list --project ts25-minkhole --timeline <TL> --json` → 2 (unrecognized `--timeline`)
43. `timelines pending list --project ts25-minkhole <TL> --json` → 0 (`pending_changes: []`)
44. `timelines shots plan list --project ts25-minkhole --timeline <TL> --assets --json` → 0 (final JSON export)
45. `timelines shots plan list --project ts25-minkhole --timeline <TL> --assets` → 0 (final default-mode export)
46. `timelines shots text list --project ts25-minkhole --kind prompt --shot <TL>-s02 --json` → 0
47. `timelines shots text list --project ts25-minkhole --kind prompt --shot <TL>-s06b-guilt-down --json` → 0
48. `timelines shots text list --project ts25-minkhole --kind prompt --shot <TL>-s20 --json` → 0
49. `timelines shots text list --project ts25-minkhole --kind prompt --json` → 0 (18 bindings verified)

Other commands run (exit 0 unless stated): the Runtime setup/start/stop and
`git fetch`/`git archive` commands listed in "Runtime setup"; SDK split/bind
scripts in `ts25-scratch/logs2/` (`split_trial_s06*.py`, `split_trial_steps.py`,
`split_trial_stages.py`, `step_place_s06b.py`, `step_fork_s06b*.py`,
`step_trim_s06*.py`, `step_rename_s06.py`, `split_group.py`, `merge_s20.py`,
`bind_prompts.py`, `bind_flush_s02.py`, `bind_rest.sh`, `set_plans.sh`;
per-run logs beside them, exits as recorded in the splits/plans sections);
read-only inspections (SDK `Checkout.draft` cut listing, draft bundle reads,
archive `timeline.json` reads — inspection only, no hand edits of product or
Runtime data); `sha256sum`/`cmp` checks (0, pristine sha unchanged);
`git status`/`git diff` in both repos (0, clean); `astrid_runtime down` (0, stopped).

## Remaining gaps / deviations (nothing skipped silently)

1. **CLI split cannot split this film.** `timelines edit --split` needs intent cut
   ids the pristine archive does not carry, and `restructure` needs a chapter film
   this import is not (track `V1` placements, no cut ids). Splits were therefore
   done with Runtime Timeline native commits (place-shared/fork/trim/shot.set)
   through the product SDK — real Runtime commits, but not the `timelines edit`
   CLI verb the card names. Same for prompt storage: `shots text set` refuses
   placed shots, so bindings were written by timeline commits (the error's own
   named replacement) and verified by CLI reads.
2. **Split scope beyond the card text** (as ts25-n1 found from the files):
   `cut-s06` split in two, `cut-s08` split in four (incl. s12m, s13), and
   `cut-s20`+`cut-s21` merged into the s20 shot. Without these, rows per file
   cannot be 24.
3. **Boundaries are frame-snapped.** Shot-file times are millisecond-rounded;
   piece walls were snapped to the nearest 24 fps frame (s01b walls are exact
   frames; s06 wall at file 25.3917s → frame 609 = 25.375s; s08 walls at file
   33.6/35.1/36.1s → frames 806/842/866). Piece timings in the final listing differ
   from offline ts25-n1 timings by ≤1 frame at those walls.
4. **Runtime pairing had to be repaired in scratch only:** the venv's runtime
   checkout tip (`958814b`) does not match this agent's locked runtime
   (`ed4c1fe...`); the pinned commit was fetched and extracted under scratch.
   The stated HOME-only smoke prefix does not select a data root, so
   `ASTRID_RUNTIME_DATA_ROOT` (documented) was also required. Fixing the pairing
   in the installed environment is out of scope here (no product/install changes).
5. **Missing media stay missing.** 57 archive objects imported; plan media ids
   referencing the 54 missing objects were stored as-is (ids only), never
   regenerated or substituted. Prompt texts added 18 new managed text objects.
6. **Take clip ids** for s01b-a/s01b-d are ts25-n1's deterministic scratch ids
   (`clip-ts25-...`), accepted by `plan set` as stored; they do not claim to be
   Runtime-allocated clip identities from a generation run.
7. Assets in shot files but outside their `plan.inputs` (e.g. s02/s07 `source`)
   were not promoted into inputs, per "set the stored plan from its `plan` field"
   (same reading as ts25-n1).

DONE — 24/24 final CLI rows match the 24 shot files on status and make-count; plans set via CLI and prompts stored and verified; splits landed via Runtime commits after the CLI split verb refused (no intent in the pristine cut).
