# QP-2 reference baseline — 12 Dec 2026

Records only. No candidate verdict. Served readbacks were taken 12 Dec 2026 from https://astrid.haus/install-manifest.json (raw copy hashed at the end). Sections 1 to 3 were drafted by N units (Muse Ember) from the cited files only; claims marked "checked" were re-verified by the Qualifier against the files.

## Findings (summary)

1. **Served App identity is a finding, not a pass.** The live manifest `app.sha` is `a35281c41a54a252273404752f326bc66d59ec46`; no R16 record carries that full SHA. R16 records name App `3d3fbe07163083e1b5237842da9e3e387bc8cfe2` (shipping tuple), `ae34bed22a2d12cfc9b27b79cdc91d71623aaba7` (NKD successor), `3fa332ac` (publication) and `49c6cf26` (candidate manifest commit). Short `a35281c4` appears only as an inherited-from parent in `releases/16/retrospective.md:58`. Both served and recorded values are kept.
2. Served Agent `d6e0ef63…` and Runtime `d4274c6b…`, manifest release 16 / version 0.1.0 / required release 15, and both pack commits and digests match the latest R16 records (checked). The cut receipt's Agent `6d621e40` is the landed head that is tree-equal to the pin `d6e0ef63` (`VERDICT.md:3`), so that candidate disagreement is closed.
3. The `release/17/main` App manifest (`public/install-manifest.json`, astrid-app head `bf30631f044350cb0d787000d384cd15fe1775af`) still has `app.sha` `a35281c4…` and differs from the served manifest in two pins only (checked): Agent `a2551e02d559eecd88e80ab78c466f5617828111` (served `d6e0ef6334ec20598eb9a6d9c290989dde7bd727`) and VibeComfy `9d176376d809e08d4208d1521c205dc69696c92f` (served `c6c897c24556cadf6b36b0ec2e8235bcfad3600c`). Runtime, schema digest, packs, lifecycle and tool pins are identical. `runtime.lock.json` at the same two App commits is identical entry for entry: 14 files each, 0 added, 0 removed, 0 changed (computed by the Qualifier).
4. A complete retained served by-ID reference exists for none of the five repos. Agent has the 43-ID `served-only-absences.txt` plus job and hash inventory for run `47052288252`; Runtime, App, VibeComfy and poms_packs have no served run recorded. Log expiry is not stated anywhere; no inference is made.

## 1. Served R16 tuple (N unit s31-b)

Served values are from `install-manifest.json`. Recorded values are from `r16/` and `p115/`.
The recorded column gives the latest recorded Release 16 tuple for each field: the shipping tuple in `r16/evidence/qualification-95948b45/VERDICT.md:3`, updated by its NKD-successor addendum at `VERDICT.md:32`, and the publication App in `r16/retrospective.md:19`.
Earlier recorded tuples that differ are quoted in DISAGREEMENTS.

| Field | served manifest | recorded in r16/p115 |
| --- | --- | --- |
| Agent SHA | `d6e0ef6334ec20598eb9a6d9c290989dde7bd727` (`install-manifest.json:5`) | `d6e0ef6334ec20598eb9a6d9c290989dde7bd727` (`r16/evidence/dry-run-2026-12-02/candidate-final.json:2`; `r16/evidence/qualification-95948b45/3-journey-nkd-successor/candidate.json:2`); short `d6e0ef63` / `d6e0ef63…` at `VERDICT.md:3`, `VERDICT.md:33`, `p115/checks.md:60` |
| Runtime SHA | `d4274c6be12eda6662d64c164490edc742fdda34` (`install-manifest.json:8`) | `d4274c6be12eda6662d64c164490edc742fdda34` (`candidate-final.json:4`; `3-journey-nkd-successor/candidate.json:4`); short `d4274c6b` / `d4274c6b…` at `VERDICT.md:3`, `VERDICT.md:33`, `p115/checks.md:53`, `p115/checks.md:60` |
| App SHA | `a35281c41a54a252273404752f326bc66d59ec46` (`install-manifest.json:162`) | NOT FOUND as a full recorded tuple/manifest App SHA in `r16/`/`p115/`. Recorded publication App `main` is `3fa332ac` (`r16/retrospective.md:19`, `r16/retrospective.md:76`). Recorded NKD-successor App is `ae34bed22a2d12cfc9b27b79cdc91d71623aaba7` (`VERDICT.md:32`; `3-journey-nkd-successor/candidate.json:3`). Recorded shipping-tuple App is `3d3fbe07163083e1b5237842da9e3e387bc8cfe2` (`VERDICT.md:3`). Recorded candidate `app` in the shipping pair is `49c6cf267c0b2b40e2da951ce05bb00403b2fc89` (`candidate-final.json:3`; `r16/evidence/qualification-95948b45/3-journey-shipping-pair/candidate.json:3`). Recorded embedded candidate-manifest `app.sha` is `f5ac9a2f3625b78b3de78bdcb5a3b0dd622556d2` (`3-journey-shipping-pair/complete-receipt.json:10`; `3-journey-nkd-successor/complete-receipt.json:10`). Short `a35281c4` is found only as the inherited-from parent at `r16/retrospective.md:58`: "The two vitest failures on App `3fa332ac` were inherited from `a35281c4`" |
| Manifest release | `16` (`install-manifest.json:3`) | `release 16` (`p115/checks.md:26`); `"release": 16` in the embedded recorded candidate manifest (`3-journey-nkd-successor/complete-receipt.json:10`) |
| Manifest version | `0.1.0` (`install-manifest.json:142`; also `versions` `"16": "0.1.0"` at `install-manifest.json:159`) | `version 0.1.0` (`p115/checks.md:26`); `"version": "0.1.0"` in the embedded recorded candidate manifest (`3-journey-nkd-successor/complete-receipt.json:10`) |
| Manifest required release | `15` (`install-manifest.json:139`) | `required floor 15` (`p115/checks.md:26`); `"release": 15` under `required` in the embedded recorded candidate manifest (`3-journey-nkd-successor/complete-receipt.json:10`) |
| Pack `astrid_motion` commit | `81dcf0b499217532140b3392b723b28575e6f7af` (`install-manifest.json:14`) | `81dcf0b499217532140b3392b723b28575e6f7af` (`r16/evidence/qualification-95948b45/RESULTS.md:57`; `3-journey-nkd-successor/complete-receipt.json:10`); short `81dcf0b4` at `VERDICT.md:37` |
| Pack `astrid_motion` digest | `be6abd1feb9759eca56364c6a2ccded470977aaf965a8e208cdd4f1bedcf77cf` (`install-manifest.json:16`) | `be6abd1feb9759eca56364c6a2ccded470977aaf965a8e208cdd4f1bedcf77cf` (`3-journey-nkd-successor/complete-receipt.json:10`); abbreviated `be6abd1f...cf77cf` at `RESULTS.md:57` |
| Pack `h3_nkd_steering` commit | `81dcf0b499217532140b3392b723b28575e6f7af` (`install-manifest.json:20`) | `81dcf0b499217532140b3392b723b28575e6f7af` (`RESULTS.md:57`; `3-journey-nkd-successor/complete-receipt.json:10`); pack named with `astrid_motion` at `VERDICT.md:33` |
| Pack `h3_nkd_steering` digest | `faeb64cae20990eb1c8859f299dac7e5c623df22ddaec33d218cbee90df22c52` (`install-manifest.json:22`) | `faeb64cae20990eb1c8859f299dac7e5c623df22ddaec33d218cbee90df22c52` (`RESULTS.md:57`; `3-journey-nkd-successor/complete-receipt.json:10`) |

## DISAGREEMENTS

- **App SHA.** Served: `a35281c41a54a252273404752f326bc66d59ec46` (`install-manifest.json:162`). Recorded, publication: `3fa332ac` — "App `main` → `3fa332ac` (publication)" (`r16/retrospective.md:19`). Recorded, NKD successor: `ae34bed22a2d12cfc9b27b79cdc91d71623aaba7` (`VERDICT.md:32`; `3-journey-nkd-successor/candidate.json:3`). Recorded, shipping tuple: `3d3fbe07163083e1b5237842da9e3e387bc8cfe2` (`VERDICT.md:3`). Recorded, shipping-pair candidate `app`: `49c6cf267c0b2b40e2da951ce05bb00403b2fc89` (`candidate-final.json:3`). Recorded, embedded candidate-manifest `app.sha`: `f5ac9a2f3625b78b3de78bdcb5a3b0dd622556d2` (`3-journey-nkd-successor/complete-receipt.json:10`). The full served App SHA is NOT FOUND in `r16/`/`p115/`; only short `a35281c4` appears, as inherited-from parent, at `r16/retrospective.md:58`.
- **Pack `astrid_motion` commit, shipping-pair candidate manifest only.** Served: `81dcf0b499217532140b3392b723b28575e6f7af` (`install-manifest.json:14`). Recorded shipping-pair embedded manifest: `349a40bf4ab78c10afad0b2075fe79c8d393d8a6`, with digest `be6abd1feb9759eca56364c6a2ccded470977aaf965a8e208cdd4f1bedcf77cf` (same digest as served) (`r16/evidence/qualification-95948b45/3-journey-shipping-pair/complete-receipt.json:10`). This earlier shipping-pair manifest is superseded for packs by the NKD-successor record, which matches served (see table; `RESULTS.md:57`).
- **Pack `h3_nkd_steering`, shipping-pair candidate manifest only.** Served: present, commit `81dcf0b499217532140b3392b723b28575e6f7af`, digest `faeb64cae20990eb1c8859f299dac7e5c623df22ddaec33d218cbee90df22c52` (`install-manifest.json:18` to `install-manifest.json:23`). Recorded shipping-pair embedded manifest at `3-journey-shipping-pair/complete-receipt.json:10` lists only `astrid_motion` in its packs section; `h3_nkd_steering` is NOT FOUND there. The later NKD-successor record lists `h3_nkd_steering` with the served commit and digest (`RESULTS.md:57`; `3-journey-nkd-successor/complete-receipt.json:10`).
- **Earlier Phase 1 freeze tuple (superseded in the same record by the late-qualification final Agent/Runtime).** Served Agent `d6e0ef6334ec20598eb9a6d9c290989dde7bd727` vs freeze Agent `95948b453bb1572f7efc7aadc82fb19839016daa`; served Runtime `d4274c6be12eda6662d64c164490edc742fdda34` vs freeze Runtime `6312cb56f92127f799df59095edc6c462f205239`; served App `a35281c41a54a252273404752f326bc66d59ec46` vs freeze App `5aeb9dfb878a3b65955192d4dadf6ffc737c4f34` — all at `r16/evidence/qualification-95948b45/RESULTS.md:34`: "Phase 1 tuple Agent 95948b453bb1572f7efc7aadc82fb19839016daa, Runtime 6312cb56f92127f799df59095edc6c462f205239, App 5aeb9dfb878a3b65955192d4dadf6ffc737c4f34". The same line then records "Late qualification: Agent A-final d6e0ef6334ec20598eb9a6d9c290989dde7bd727 + Runtime final d4274c6be12eda6662d64c164490edc742fdda34".

No disagreement between served and the latest recorded tuple above for Agent SHA, Runtime SHA, manifest release, manifest version, manifest required release, or the NKD-successor `astrid_motion` / `h3_nkd_steering` commit and digest.


## 2. R17 App rebind against served R16 App (N unit s32)

Provenance given in the task (not read from the files): R17 is astrid-app
`release/17/main` head `bf30631f044350cb0d787000d384cd15fe1775af`; served R16
is astrid-app `a35281c41a54a252273404752f326bc66d59ec46`.

Files compared:

- R17: `app-r17-runtime.lock.json`, `app-r17-install-manifest.json`
  (both from release/17/main)
- Served R16: `app-served-runtime.lock.json` (from served App commit
  `a35281c41a54a252273404752f326bc66d59ec46`),
  `served-install-manifest.json` (live astrid.haus manifest)

Note on the R17 head: the value `bf30631f044350cb0d787000d384cd15fe1775af`
is **NOT FOUND** in any of the four files. The served App sha
`a35281c41a54a252273404752f326bc66d59ec46` **is** present in both install
manifests at `$.app.sha` (see table).

## 1. Pin fields

In each value cell: value — file — JSON path.

| Field | R17 release/17/main | Served R16 | Same/different |
|---|---|---|---|
| Agent sha | `a2551e02d559eecd88e80ab78c466f5617828111` — `app-r17-install-manifest.json` — `$.agent.sha` | `d6e0ef6334ec20598eb9a6d9c290989dde7bd727` — `served-install-manifest.json` — `$.agent.sha` | different |
| Runtime sha (install manifest) | `d4274c6be12eda6662d64c164490edc742fdda34` — `app-r17-install-manifest.json` — `$.runtime.sha` | `d4274c6be12eda6662d64c164490edc742fdda34` — `served-install-manifest.json` — `$.runtime.sha` | same |
| Runtime source_commit (runtime.lock) | `d4274c6be12eda6662d64c164490edc742fdda34` — `app-r17-runtime.lock.json` — `$.source_commit` | `d4274c6be12eda6662d64c164490edc742fdda34` — `app-served-runtime.lock.json` — `$.source_commit` | same |
| Runtime schema digest | `sha256:b5c178e460975878651bbacd35813e0338dab26599d8c2c964b2a27ca30c3e61` — `app-r17-install-manifest.json` — `$.runtime.schema_digest` | `sha256:b5c178e460975878651bbacd35813e0338dab26599d8c2c964b2a27ca30c3e61` — `served-install-manifest.json` — `$.runtime.schema_digest` | same |
| Packs `astrid_motion` commit | `81dcf0b499217532140b3392b723b28575e6f7af` — `app-r17-install-manifest.json` — `$.packs.astrid_motion.commit` | `81dcf0b499217532140b3392b723b28575e6f7af` — `served-install-manifest.json` — `$.packs.astrid_motion.commit` | same |
| Packs `astrid_motion` digest | `be6abd1feb9759eca56364c6a2ccded470977aaf965a8e208cdd4f1bedcf77cf` — `app-r17-install-manifest.json` — `$.packs.astrid_motion.digest` | `be6abd1feb9759eca56364c6a2ccded470977aaf965a8e208cdd4f1bedcf77cf` — `served-install-manifest.json` — `$.packs.astrid_motion.digest` | same |
| Packs `h3_nkd_steering` commit | `81dcf0b499217532140b3392b723b28575e6f7af` — `app-r17-install-manifest.json` — `$.packs.h3_nkd_steering.commit` | `81dcf0b499217532140b3392b723b28575e6f7af` — `served-install-manifest.json` — `$.packs.h3_nkd_steering.commit` | same |
| Packs `h3_nkd_steering` digest | `faeb64cae20990eb1c8859f299dac7e5c623df22ddaec33d218cbee90df22c52` — `app-r17-install-manifest.json` — `$.packs.h3_nkd_steering.digest` | `faeb64cae20990eb1c8859f299dac7e5c623df22ddaec33d218cbee90df22c52` — `served-install-manifest.json` — `$.packs.h3_nkd_steering.digest` | same |
| Manifest release | `16` — `app-r17-install-manifest.json` — `$.release` | `16` — `served-install-manifest.json` — `$.release` | same |
| Manifest version | `0.1.0` — `app-r17-install-manifest.json` — `$.version` | `0.1.0` — `served-install-manifest.json` — `$.version` | same |
| Manifest required.release | `15` — `app-r17-install-manifest.json` — `$.required.release` | `15` — `served-install-manifest.json` — `$.required.release` | same |
| Manifest required.reason | `This update fixes renders that could fail on a fresh install, keeps large projects saving reliably, and makes updates and rollbacks safer.` — `app-r17-install-manifest.json` — `$.required.reason` | `This update fixes renders that could fail on a fresh install, keeps large projects saving reliably, and makes updates and rollbacks safer.` — `served-install-manifest.json` — `$.required.reason` | same |
| Manifest versions["16"] | `0.1.0` — `app-r17-install-manifest.json` — `$.versions["16"]` | `0.1.0` — `served-install-manifest.json` — `$.versions["16"]` | same |
| Manifest versions["17"] | NOT FOUND — `app-r17-install-manifest.json` — `$.versions["17"]` | NOT FOUND — `served-install-manifest.json` — `$.versions["17"]` | same (absent in both) |
| App sha | `a35281c41a54a252273404752f326bc66d59ec46` — `app-r17-install-manifest.json` — `$.app.sha` | `a35281c41a54a252273404752f326bc66d59ec46` — `served-install-manifest.json` — `$.app.sha` | same |
| Schema version | `1` — `app-r17-install-manifest.json` — `$.schema_version` | `1` — `served-install-manifest.json` — `$.schema_version` | same |
| Runtime-lock producer_version | `sha256:ce3ef5665f5c49b8e4d31169397c11090b2b161205a18d5446ce738e8dcc78bf` — `app-r17-runtime.lock.json` — `$.producer_version` | `sha256:ce3ef5665f5c49b8e4d31169397c11090b2b161205a18d5446ce738e8dcc78bf` — `app-served-runtime.lock.json` — `$.producer_version` | same |
| Vibecomfy sha | `9d176376d809e08d4208d1521c205dc69696c92f` — `app-r17-install-manifest.json` — `$.vibecomfy.sha` | `c6c897c24556cadf6b36b0ec2e8235bcfad3600c` — `served-install-manifest.json` — `$.vibecomfy.sha` | different |
| Lifecycle sha | `9f88ef7640bc664f697112d966ecefa123d44340` — `app-r17-install-manifest.json` — `$.lifecycle.sha` | `9f88ef7640bc664f697112d966ecefa123d44340` — `served-install-manifest.json` — `$.lifecycle.sha` | same |
| Lifecycle version | `0.3.1.dev0` — `app-r17-install-manifest.json` — `$.lifecycle.version` | `0.3.1.dev0` — `served-install-manifest.json` — `$.lifecycle.version` | same |
| Source (astrid-dev) sha | `0b92279147d42f8d3b9300cbf0fef6534d54db63` — `app-r17-install-manifest.json` — `$.source.sha` | `0b92279147d42f8d3b9300cbf0fef6534d54db63` — `served-install-manifest.json` — `$.source.sha` | same |

Other pin fields present, all same in both install manifests (values in
`app-r17-install-manifest.json` and identically in
`served-install-manifest.json` at the paths shown):

- Packs repo / digest_rule: repo `https://github.com/banodoco/poms_packs`,
  digest_rule `pack-tree-v1` — `$.packs.astrid_motion.repo`,
  `$.packs.astrid_motion.digest_rule`, `$.packs.h3_nkd_steering.repo`,
  `$.packs.h3_nkd_steering.digest_rule`.
- Tools: `uv` version `0.11.32` (`$.tools.uv.version`); `python` version
  `3.11.13` (`$.tools.python.version`); `bun` version `1.3.14`
  (`$.tools.bun.version`); `omp` source repo
  `https://github.com/banodoco/oh-my-pi` and sha
  `78f0e0960f471c2c62b943272a48c33366f239fe` (`$.tools.omp.source.repo`,
  `$.tools.omp.source.sha`); `node` version `20.19.4`
  (`$.tools.node.version`); `ffmpeg` version `7.0.2`
  (`$.tools.ffmpeg.version`). All per-platform tool asset `url`/`urls` and
  `sha256` values under `$.tools.bun.assets`, `$.tools.node.assets` and
  `$.tools.ffmpeg.assets` are identical in the two manifests.
- Lifecycle repo `https://github.com/banodoco/runpod-lifecycle.git`
  (`$.lifecycle.repo`); source repo `https://github.com/banodoco/astrid-dev`
  (`$.source.repo`); `versions` map has keys `"1"` through `"16"` in both
  manifests (`$.versions`).
- Runtime-lock fields: producer `astrid-runtime` (`$.producer`) and manifest
  `contract/artifacts.json` (`$.manifest`) in both
  `app-r17-runtime.lock.json` and `app-served-runtime.lock.json`. The
  runtime.lock files contain no `agent`, `runtime`, `schema_digest`, `packs`,
  `release`, `version`, `required` or `app` field: NOT FOUND in both
  `app-r17-runtime.lock.json` and `app-served-runtime.lock.json` — `$.agent`,
  `$.runtime`, `$.schema_digest`, `$.packs`, `$.release`, `$.version`,
  `$.required`, `$.app`.

## 2. What differs

- `$.agent.sha` (install manifests): R17
  `a2551e02d559eecd88e80ab78c466f5617828111` vs served
  `d6e0ef6334ec20598eb9a6d9c290989dde7bd727`. This is the only difference
  among the enumerated pins (agent sha, runtime sha/source_commit, schema
  digest, packs commit+digest, manifest release/version/required, app sha).
- `$.vibecomfy.sha` (install manifests, an additional pin present in the
  files): R17 `9d176376d809e08d4208d1521c205dc69696c92f` vs served
  `c6c897c24556cadf6b36b0ec2e8235bcfad3600c`.
- Nothing else differs: the two runtime.lock files are identical, and the
  two install manifests differ only at the two leaves above (80 of 82 leaf
  values identical).
- In the supplied R17 files these values are unchanged from served R16:
  `$.release` is still `16`, `$.version` is still `0.1.0`,
  `$.required.release` is still `15`, `$.versions["17"]` is NOT FOUND, and
  `$.app.sha` is still the served App commit
  `a35281c41a54a252273404752f326bc66d59ec46` (the task-stated R17 head
  `bf30631f044350cb0d787000d384cd15fe1775af` is NOT FOUND in the files).

## 3. Diff summary — runtime.lock.json, served vs R17

Files: `app-served-runtime.lock.json` (served) vs
`app-r17-runtime.lock.json` (R17). The two files are byte-identical
(each 3493 bytes).

`$.files` entries, by key:

- Served `$.files` count: 14. R17 `$.files` count: 14.
- Added in R17 (present in R17, absent in served): 0 — none.
- Removed in R17 (present in served, absent in R17): 0 — none.
- Changed (present in both, different `from`/`sha256` value): 0 — none.
- Unchanged: 14 keys:
  `src/integrations/runtime/fixtures/responses/commit_conflict_409.json`,
  `src/integrations/runtime/fixtures/responses/events_page_1_200.json`,
  `src/integrations/runtime/fixtures/responses/events_page_2_200.json`,
  `src/integrations/runtime/fixtures/responses/invalid_cursor_400.json`,
  `src/integrations/runtime/fixtures/responses/managed_outputs_200.json`,
  `src/integrations/runtime/fixtures/responses/not_found_404.json`,
  `src/integrations/runtime/fixtures/responses/retired_route_410.json`,
  `src/integrations/runtime/fixtures/responses/task_admission_201.json`,
  `src/integrations/runtime/fixtures/responses/task_read_200.json`,
  `src/integrations/runtime/fixtures/responses/validation_error_422.json`,
  `src/integrations/runtime/generated-contract-metadata.ts`,
  `src/integrations/runtime/generated.ts`,
  `src/integrations/runtime/timeline-commit-types.ts`,
  `vendor/timeline-schema/python/banodoco_timeline_schema/timeline.schema.json`.

Top-level runtime.lock fields outside `$.files` are also unchanged:
`$.manifest` = `contract/artifacts.json`, `$.producer` = `astrid-runtime`,
`$.producer_version` =
`sha256:ce3ef5665f5c49b8e4d31169397c11090b2b161205a18d5446ce738e8dcc78bf`,
`$.source_commit` = `d4274c6be12eda6662d64c164490edc742fdda34` in both files.


## 3. By-ID reference inventory (N unit s33)

Scope of this inventory: only files present in `ev16/`, `ev17/`, `inputs.md` and `checks.md` in this workspace. Nothing was fetched and no SHA or run id was guessed. `NOT FOUND` means the item is absent from those files, or the files state it is not yet observed.

Labels used below, because the files use several different baselines that must not be conflated:

- **Served R16** — a run/head the file itself calls the served, observed Release 16 reference.
- **R16 qualification candidate** — the Dec 2026 Release 16 qualification tuple/runs. Candidate evidence, not a served readback.
- **R17 cut / forward** — interim Release 17 cut comparisons. The files state these are not the served reference.
- **R15 reference** — the retained Release 15 by-ID sets used as the previous-release comparator inside Release 16 qualification.

## Global position stated in `inputs.md` and `checks.md`

Both top-level files say a served R16 reference is still pending, even though the later Agent files below name one Agent run as served. Quote:

- `inputs.md:45`: "these are interim cut identities, not an observed served reference" (about Agent `6d621e407b2753069035ccb264871198fa24d32d`, Runtime `d4274c6be12eda6662d64c164490edc742fdda34`, App `3d3fbe07163083e1b5237842da9e3e387bc8cfe2`); "no installed R16 tuple has been independently confirmed"; "The approved R16 source manifest is not a substitute for served and installed readbacks"; "Record the served manifest, independent App deployment identity, all exact published pins and previous-release by-ID sets after publication."
- `checks.md:19`: "At Release 16 publication record its served manifest, checks and exact heads; no frozen reference is claimed yet. Use full job logs and retained by-ID sets, with approved comparator limitations explicitly recorded."
- `checks.md:23`: astrid-agent previous-release head = "pending Release 16 Final"; reference set = "full CI and Lanes by ID; Plan 115".
- `checks.md:24`: astrid-runtime previous-release head = "pending"; reference set = "full CI by ID".
- `checks.md:25`: astrid-app previous-release head = "pending"; reference set = "tests/Lanes/E2E, Vitest ids where available".
- `checks.md:26`: VibeComfy previous-release head = "pending"; reference set = "matching fast suite by ID and required hosted checks".
- `checks.md:27`: "astrid-pinokio and any shipped pack / tool pin" previous-release head = "pending"; reference set = "exact published identity, required journey/pack checks".
- `checks.md:9` (Tier 1 bar): "no new failures by ID vs the served Release 16 reference" and "no changed assertion, safety check or missing id is hidden."
- `checks.md:33` (Q1): "served reference and frozen tuple pending"; "open: cut comparisons recorded with limits; frozen run not done".
- `checks.md:49`: "missing/unrun is not PASS"; "A named limit removes an advertised promise only by explicit owner decision."

No file in the searched markdown states that GitHub Actions logs for a served run have expired. Log expiry for a served reference set: **NOT FOUND**. Several files instead state the opposite retention problem: the underlying logs or ID lists were "not kept in the repository" (see astrid-agent below).

---

## 1. astrid-agent

### (a) R16 head SHA(s) and CI run id(s) recorded as the reference

**Served R16 — recorded in the Dec 11–12 Agent files only:**

- Head `d6e0ef6334ec20598eb9a6d9c290989dde7bd727`, run `47052288252`, called "the [served R16 baseline]" / "served reference" / "served 47052288252": `ev17/2026-12-11-agent-122/README.md:68`; also `ev17/2026-12-12-agent-779/README.md:5`; `ev17/2026-12-12-agent-779/README.md:17`: "The [served reference](https://github.com/banodoco/astrid-agent/actions/runs/47052288252) is `d6e0ef63`."; `ev17/2026-12-12-agent-70.md:3`.
- Jobs retained for that served run in the comparison receipts are the 8 Ubuntu unit shards plus Darwin: "35,740 served unit IDs" (`ev17/2026-12-11-agent-122/README.md:68`), "36,708 release and 35,740 served results" (`ev17/2026-12-12-agent-779/README.md:7`), Darwin served job `144066952335` with 62 IDs (`ev17/2026-12-12-agent-779-darwin/README.md:3`; `ev17/2026-12-12-agent-779-darwin/summary.md` shows sides release/served/candidate = 62 each). Job ids and log SHA-256 hashes for all three compared runs (27 logs) are in `ev17/2026-12-12-agent-779/full-jobs.tsv` (served rows list run `47052288252`, head `d6e0ef6334ec20598eb9a6d9c290989dde7bd727`, shards 1–8 and Darwin).
- No served Agent **Lanes** run id: **NOT FOUND**. No served-run entry in `full-jobs.tsv` covers Lanes, fast checks, boundary, wheels or Windows jobs as by-ID sets; only unit + Darwin logs are receipted there.

**Not served — R16 qualification candidate (do not use as the served label):**

- Frozen tuple Agent `95948b453bb1572f7efc7aadc82fb19839016daa`: `ev16/qualification-95948b45/README.md:3`; `ev16/qualification-95948b45/RESULTS.md:34`.
- Shipping pin `d6e0ef63…` (landed head `6d621e40`, tree-equal): `ev16/qualification-95948b45/VERDICT.md:3`; full `d6e0ef6334ec20598eb9a6d9c290989dde7bd727` at `ev16/qualification-95948b45/RESULTS.md:34`.
- Qualification CI run `47060150320` and Lanes run `47094390623` on frozen `95948b45`; same-head push controls `47055544095` (CI) and `47055544089` (Lanes): `ev16/qualification-95948b45/VERDICT.md:8`; `ev16/qualification-95948b45/RESULTS.md:38`; `ev16/qualification-95948b45/RESULTS.md:42`.

**Not served — R17 cut (explicitly "not an observed served Release 16 reference"):**

- Cut head Agent `6d621e407b2753069035ccb264871198fa24d32d`: `ev17/cut-baseline-2026-12-03/README.md:3`.
- Cut Lanes run `47132605010`, cut CI run `47132604657`: `ev17/cut-baseline-2026-12-03/README.md:34`.
- Same-head R16 push controls used as the cut comparator base: Lanes `47111121695`, CI `47111122182`: `ev17/cut-baseline-2026-12-03/README.md:34`.
- R16 qualification runs reused as second comparator base: Lanes `47094390623`, CI `47060150320`: `ev17/cut-baseline-2026-12-03/README.md:34`.

**R15 reference used inside R16 qualification:**

- CI run `45658943056`, push to `release/15/main`, head `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5`: `ev16/dry-run-2026-12-02/1a-ci/README.md:13`.
- Lanes run `45658943220`, same head `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5`: `ev16/dry-run-2026-12-02/1a-lanes/README.md:13`.

### (b) By-ID reference set files that already exist

Served R16 (unit + Darwin only):

- `ev17/2026-12-11-agent-122/served-only-absences.txt` — 43 IDs present on served but absent from the later R17 base/candidate; called "43 missing served IDs" (`ev17/2026-12-11-agent-122/README.md:68`) and "43 absent served passes" (`ev17/2026-12-12-agent-779/README.md:36`). Pass/fail in the file itself: the file is a bare ID list (one ID per line, 43 lines); pass status is stated in the READMEs quoted here, not in the file.
- `ev17/2026-12-12-agent-779/full-jobs.tsv` — job inventory and log hashes only (run, head, job id, shard, SHA-256). It is not an ID list and carries no pass/fail per ID.
- A complete served pass/fail ID list (35,740 unit IDs + 62 Darwin IDs with per-ID outcomes as a retained file): **NOT FOUND** in this workspace. The counts and the comparisons that used the served logs are stated in the READMEs above (e.g. `ev17/2026-12-12-agent-779/README.md:36`: "Against the served Ubuntu run alone, 1,071 failures recur, 18 are fixed, and two failed focused-proof selectors have no served result"), but no served outcome file is retained alongside them.

Cut-baseline comparator files (R16 same-head control / qualification as base; retained in workspace):

- `ev17/cut-baseline-2026-12-03/agent-ci-control/{regression,no-baseline,preexisting,fixed,missing}.txt` + `summary.md` — CI comparison, 35,823 parsed IDs per side, 3 regression / 0 no-baseline / 1,104 preexisting / 2 fixed / 0 missing (`ev17/cut-baseline-2026-12-03/agent-ci-control/summary.md:3`, `:10` for preexisting). Files list failing IDs by bucket; passing IDs are only counted via the summary, not listed.
- `ev17/cut-baseline-2026-12-03/agent-ci-qualifier/{...}.txt` + `summary.md` — same comparison against the qualification run (3 regressions there too, 0 fixed per `ev17/cut-baseline-2026-12-03/README.md:34`).
- `ev17/cut-baseline-2026-12-03/agent-lanes-control/{...}.txt` + `summary.md` — Lanes comparison, 2,255 parsed IDs per side, 1 regression / 0 / 854 preexisting / 1 fixed / 0 missing (`ev17/cut-baseline-2026-12-03/agent-lanes-control/summary.md:3`, `:10`).
- `ev17/cut-baseline-2026-12-03/agent-lanes-qualifier/{...}.txt` + `summary.md` — Lanes vs qualification run.

R16 qualification candidate files (retained summaries/buckets only):

- `ev16/qualification-95948b45/1a-agent-ci/{summary-vs-r15,summary-vs-control}.md`, `regression.txt` (3 vs R15), `regression-vs-control.txt` (1), `no-baseline.txt` (1) — CI vs R15: 33,456 R15 / 35,823 candidate parsed IDs (`ev16/qualification-95948b45/1a-agent-ci/summary-vs-r15.md:3`); vs control: 35,823 / 35,823. No preexisting/fixed/missing ID files are retained in this directory.
- `ev16/qualification-95948b45/1a-agent-lanes/{summary-vs-r15,summary-vs-control}.md`, `regression-vs-r15.txt` (27) — Lanes vs R15: 2,252 R15 / 2,255 candidate (`ev16/qualification-95948b45/1a-agent-lanes/summary-vs-r15.md:3`); vs control 2,255 / 2,255. No full ID-list files retained here.
- R15 Agent by-ID lists from the dry run: explicitly **not kept** — "Shard lists … are available for candidate (`by-id/cand`, not kept in the repository), control (`by-id/control`, not kept in the repository), and R15 (`by-id/r15`, not kept in the repository)" (`ev16/dry-run-2026-12-02/1a-ci/README.md:65`); inventories likewise "not kept in the repository" (`ev16/dry-run-2026-12-02/1a-ci/README.md:34`). Counts survive only in the READMEs (e.g. R15 all-test-jobs deduplicated failing IDs 1,090 in `ev16/dry-run-2026-12-02/1a-ci/README.md` primary-failure table).

Agent-122 / Agent-779 working files (compare a repair against the R17 release base, with served as an added comparator):

- `ev17/2026-12-11-agent-122/{full-unit-inherited,full-unit-fixed,full-darwin-inherited,preexisting,regression,no-baseline,missing}.txt` — R17-base comparisons (Ubuntu 36,659 base IDs, 1,073 inherited; Darwin 62 IDs, 13 inherited: `ev17/2026-12-11-agent-122/README.md:61` table). These are R17-base sets, not served sets.
- `ev17/2026-12-12-agent-779-darwin/{preexisting,regression,summary}.txt/md` — Darwin 62 IDs per side (release/served/candidate), 13 preexisting, 1 regression (candidate-only audio ID): `ev17/2026-12-12-agent-779-darwin/summary.md`; `ev17/2026-12-12-agent-779-darwin/README.md:3`.

### (c) Comparator limits explicitly stated (quoted)

- `ev17/cut-baseline-2026-12-03/README.md:34`: "The comparator coalesces identical IDs across jobs." / "skipped/deselected and unparsed passing IDs are outside the no-missing claim." / "Results are one run per side, not a determinism or root-cause claim." / "This parses test-job logs, not the entire workflow: including the non-pytest boundary job causes the comparator to exit 2."
- `ev17/cut-baseline-2026-12-03/README.md:7`: "The comparator's `regression` bucket denotes a failing test that passed the selected baseline; it does not by itself establish a code regression." Lead rule quoted there: "classify an ID as new only at 2/3 cut failures against 0/3 on the same-head base. The exact-head R16 base currently provides only one passing observation per selector; two base observations are missing".
- `ev17/cut-baseline-2026-12-03/engine-coverage.md:37`: "This is a cut-baseline disposition, not proof of a product fix or a waiver of future candidate failures." (Lead classification of the three repeated observations; CI attempt 4 "is not counted as a complete observation".)
- `ev16/qualification-95948b45/RESULTS.md:38`: "(aggregate `unit` job excluded: no pytest result)"; Darwin regression is "single trial, unconfirmed" and "does not block per the #2030 flake rule".
- `ev16/qualification-95948b45/VERDICT.md:26`: "Literal bar not met: 'no new failures vs Release 15 by id' fails for Agent CI/Lanes and App E2E/Tests, because ids that fail on release main today did not fail in R15. They equal the same-head controls; whether that is acceptable is the Lead's and owner's call."; `VERDICT.md:28`: "Darwin-only id is one trial."
- `ev17/2026-12-12-agent-779/README.md:7`: "Strict exit 1 measures partial selection." (partial-shard comparisons must not be read as whole-run results).
- `ev17/2026-12-12-agent-779/README.md:83`: "Both rows still block the candidate. Keep the 1,086 shared results and prior served-only gaps in scope for the release."

### (d) Missing for a complete served-R16 by-ID reference set — astrid-agent

- Complete retained served pass/fail ID file for run `47052288252`: **NOT FOUND** (only the 43-ID served-only absences list, Darwin/unit counts, and log hashes are retained; see (b)).
- Served Lanes by-ID set and served run id: **NOT FOUND**.
- Served non-unit jobs (fast checks, boundary, wheels, Windows) as by-ID sets: **NOT FOUND** — receipts cover job conclusions/logs for the compared runs, not per-ID outcomes (`ev17/2026-12-12-agent-779/README.md:17` covers "all 27 input logs" = 3 runs × (8 unit + Darwin)).
- Reconciliation of the served label with `inputs.md:45` / `checks.md:23` ("pending", "no installed R16 tuple … independently confirmed", "Record the served manifest … after publication"): no file in this workspace records the served manifest/App deployment identity that those lines require. The served Agent run-id claims above are the only served-R16 labelling found; treat the manifest-level gap as still open per `inputs.md:45`.
- The 43 served-only passes have no disposition file beyond "Treat them as a pre-existing release coverage gap … Keep them visible for release reconciliation" (`ev17/2026-12-11-agent-122/README.md:68`); `ev17/2026-12-12-agent-779/README.md:36` repeats "Preserve their existing obligations" — no closing file: **NOT FOUND**.
- Log expiry: **NOT FOUND** (nothing states the served logs have expired; the stated problem is non-retention of derived ID lists, `ev16/dry-run-2026-12-02/1a-ci/README.md:65`).

---

## 2. astrid-runtime

### (a) R16 head SHA(s) and CI run id(s) recorded as the reference

**Served R16: NOT FOUND.** No file labels any Runtime run as the served/observed R16 reference. The files state the opposite for the closest candidates:

- `ev17/cut-baseline-2026-12-03/README.md:3`: cut identities "are cut push runs, not an observed served Release 16 reference."
- `ev17/forward-baseline-2026-12-04/runtime/README.md:3`: "Neither is the served R16 reference." (about forward `33be02069eb3f9c3089ae66528630b7d243a81a1` / run `47331934327` and cut `d4274c6be12eda6662d64c164490edc742fdda34` / run `47132440520`).
- `checks.md:24`: previous-release head = "pending".

**Not served — R16 qualification / shipping candidate:**

- Shipping Runtime `d4274c6be12eda6662d64c164490edc742fdda34`: `ev16/qualification-95948b45/VERDICT.md:3`; `ev16/dry-run-2026-12-02/candidate-final.json:4`.
- Qualification CI run `47052197643` on `d4274c6b`: `ev16/qualification-95948b45/RESULTS.md:50`; `ev16/qualification-95948b45/VERDICT.md:10`.
- Frozen-tuple Runtime `6312cb56f92127f799df59095edc6c462f205239` with same-head push control `46920115849`, and pair run `47042322942`: `ev16/qualification-95948b45/README.md:3`; `ev16/qualification-95948b45/RESULTS.md:50`.
- Cut run `47132440520` (same Runtime `d4274c6b` as qualification run `47052197643`): `ev17/cut-baseline-2026-12-03/README.md:11`.
- Forward run `47331934327` on `33be02069eb3f9c3089ae66528630b7d243a81a1`, same tree `ee246b0737e914c8110dae63e4d9fcabdc8d9e97` as the cut but a distinct commit/run: `ev17/forward-baseline-2026-12-04/runtime/README.md:3`.

**Not served — earlier LM-1 comparisons (Nov 29, branch candidates):**

- Candidate runs `46292327070` at `7fce4a407b94a0bf38f61cae29e1a8c7cf5bbce7` and `46305163874` at `53bdf3022e35dd917e809f4db3a5ae3e5988c825`, each against R15 and main references: `ev16/by-id/runtime-lm1-7fce4a40/README.md:4`; `ev16/by-id/runtime-lm1-53bdf302/README.md:4`.

**R15 reference:**

- Run `45534428426`, CI/push to `release/15/main`, head `686ca695469bda48cd40a70824c4ccef2a137284`, failure: `ev16/reference-r15/README.md:10`.

### (b) By-ID reference set files that already exist

Served R16 by-ID set file: **NOT FOUND**.

R15 reference (retained; this is the set the R16 files compare against):

- `ev16/reference-r15/runtime-r15-failing-ids.txt` — 507 distinct failing/error IDs, union across complete jobs: `ev16/reference-r15/README.md:33`. Failing IDs only; no passing-ID list in this file.
- `ev16/reference-r15/per-job-counts.tsv` — per-job pass/fail/error/skip/xfail/deselected counts for run `45534428426` (and VibeComfy run `45696815800`); `NO-RESULT` rows carry no IDs: `ev16/reference-r15/README.md:35`.

R16 qualification candidate (summaries only, no ID lists retained in place):

- `ev16/qualification-95948b45/1c-runtime/summary-vs-r15.md` — candidate 10,225 / R15 9,958 parsed IDs; 1 regression, 499 preexisting, 8 fixed, 0 missing. `summary-vs-control.md` — candidate 10,225 / control 10,197; 0 regression, 500 preexisting, 0 fixed, 0 missing. These are the recorded counts from `ev16/qualification-95948b45/RESULTS.md:50` ("0 regression, 0 no-baseline, 500 preexisting, 0 fixed, 0 missing" vs control). The underlying 500-ID list is not in this directory (directory contains only the two summaries): full candidate ID file **NOT FOUND** here.

Cut / forward comparator files (retained):

- `ev17/cut-baseline-2026-12-03/runtime-parsed-failures.txt` — combined parsed preexisting failures across jobs/OSes (500 lines on disk); `ev17/cut-baseline-2026-12-03/runtime-macos-fixed.txt` — 1 ID. Per-job parsed counts (cut vs R16 qualification, same head): unit Ubuntu 10,194 parsed / 477 preexisting, unit macOS 10,016 / 476, portability Ubuntu 622 / 7, portability macOS 608 / 8, sandbox 10,066 / 488, Darwin 1 / 1: `ev17/cut-baseline-2026-12-03/README.md:11` introduces the table; counts at `ev17/cut-baseline-2026-12-03/README.md:15`. Failing IDs only; passing IDs are counted, not listed (Darwin passing IDs unnamed, see (c)).
- `ev17/forward-baseline-2026-12-04/runtime/{unit-linux,unit-mac,port-linux,port-mac,sandbox,darwin}/{regression,no-baseline,preexisting,fixed,missing}.txt` + `summary.md` — per-job cut-vs-forward buckets; every bucket except preexisting is empty (e.g. unit-linux summary: 10,194 / 10,194, 477 preexisting, all other buckets 0). Success jobs (boundary, windows-realm-publication, typescript-client) were compared by job status only: `ev17/forward-baseline-2026-12-04/runtime/README.md:5`.
- `ev16/by-id/runtime-lm1-7fce4a40/{new,fixed,inherited}-vs-{r15,main}.txt`, `ids-missing-from-candidate.txt`, `per-job.md` and the `53bdf302` equivalents — whole-run union comparisons for two Nov-29 branch candidates (not R16-head sets). Example counts: candidate `7fce4a40` 10,034 known / 508 failing vs R15 9,958 / 507 (`ev16/by-id/runtime-lm1-7fce4a40/README.md:8` table; counts at line 10). Files list failing IDs by bucket; `ids-missing-from-candidate.txt` is a headered lower-bound report (all-zero known-absent lines plus the "Lower bound only" note), not a pass list.

### (c) Comparator limits explicitly stated (quoted)

- `ev16/reference-r15/README.md:70`: "A GitHub job log without a pytest summary is reported as `NO-RESULT`; it contributes no unit-test pass or failure IDs."
- `ev16/reference-r15/README.md:71`: "The two Runtime unit jobs and `sandbox-process-control` have overlapping test populations; their counts should not be summed as a count of unique tests. The 507-ID Runtime file deduplicates IDs across jobs."
- `ev16/reference-r15/README.md:72`: "`xfail` is separately reported and is not included in the explicit `pass` count. Deselects are not outcomes."
- `ev16/by-id/runtime-lm1-53bdf302/README.md:6`: "Outcomes are unioned across the entire run, with failures winning. XFAIL is treated as passed; fixed means reference failure with candidate pass or XFAIL. Failed subtest IDs are included."
- `ev16/by-id/runtime-lm1-53bdf302/README.md:19`: "[Missing IDs](ids-missing-from-candidate.txt) is a **lower bound only**: zero known missing does not prove zero omissions."
- `ev16/by-id/runtime-lm1-53bdf302/README.md:41`: "Full collected inventories are unavailable: quiet logs do not enumerate all passing IDs, skips are summarized by location, and deselections by count. Missing-ID counts are lower bounds and cannot establish that no tests were dropped or deselected."
- `ev16/by-id/runtime-lm1-7fce4a40/README.md:6`: "These are ID unions, not execution counts."; `:50`: "`typescript-client` has no pytest summary and is NO-RESULT even though its job conclusion is success."
- `ev17/cut-baseline-2026-12-03/README.md:22`: "Darwin native reports one failure and 20 passes but names only the failure to this parser, so the 20 passing IDs and missing-ID equivalence are not established." / "The [combined preexisting IDs](runtime-parsed-failures.txt) coalesce duplicate names across jobs and OSes; they do not prove each platform." / "Do not call this whole-run equality."
- `ev17/cut-baseline-2026-12-03/README.md:11`: "Counts below describe the comparator's parsed IDs, not every execution; skipped tests and passing subtests are excluded."
- `ev17/forward-baseline-2026-12-04/runtime/README.md:16`: "Comparisons exclude skips and passing subtests. Do not add failure counts across jobs as unique failures or infer whole-run equivalence, installed qualification, or publication from this result."

### (d) Missing for a complete served-R16 by-ID reference set — astrid-runtime

- Served R16 head SHA: **NOT FOUND** (explicitly "pending", `checks.md:24`; candidate heads `6312cb56…` / `d4274c6b…` are not labelled served).
- Served R16 CI run id: **NOT FOUND**.
- Retained served by-ID file with per-ID pass/fail (full CI): **NOT FOUND**. Closest retained sets are the R15 failing-only list (507 IDs, no passes) and per-job comparator buckets whose passing IDs are unnamed in Darwin and only counted elsewhere.
- Full collected inventory / passing-ID enumeration: stated unavailable for the retained logs (`ev16/by-id/runtime-lm1-53bdf302/README.md:41`) — a complete set needs logs that enumerate passes, or an explicitly approved limitation per `checks.md:19`; no such approval for a served set was found: **NOT FOUND**.
- Log expiry: **NOT FOUND** (no file states served/candidate logs expired; `ev16/by-id/runtime-lm1-53bdf302/README.md:1` notes raw logs "stay in the cited Actions runs").

---

## 3. astrid-app

### (a) R16 head SHA(s) and CI run id(s) recorded as the reference

**Served R16: NOT FOUND.** No App run is labelled served/observed R16 in the files; `checks.md:25` says head "pending", and `inputs.md:45` says the independently observed public build on 4 Dec still reported Release 15 and "no installed R16 tuple has been independently confirmed."

**Not served — R16 qualification / landed candidate:**

- Landed App head `3d3fbe07163083e1b5237842da9e3e387bc8cfe2`: `ev16/qualification-95948b45/VERDICT.md:3`; `inputs.md:45`.
- Qualification runs on tree-equal `d977a46e5ed382b98e841d07aef67dc1bca19048`: Tests `47111534316`, Lanes `47112057421`, E2E `47112127778`: `ev17/cut-baseline-2026-12-03/README.md:26`.
- Same-head R16 push controls on `3d3fbe07`: Tests `47121194460`, Lanes `47121194604`, E2E `47121194878`: `ev17/cut-baseline-2026-12-03/README.md:26`.
- Frozen-tuple base `5aeb9dfb878a3b65955192d4dadf6ffc737c4f34` with controls Tests `46999107953`, Lanes `46999107884`, E2E `46999107925`: `ev16/qualification-95948b45/README.md:3`; `ev16/qualification-95948b45/RESULTS.md:44`.
- NKD-successor candidate App `ae34bed22a2d12cfc9b27b79cdc91d71623aaba7`: Tests `47173760976`, Lanes `47173760946`, E2E `47173760971`: `ev16/qualification-95948b45/VERDICT.md:35`; `ev16/qualification-95948b45/RESULTS.md:54`. Labelled successor/candidate, not served.

**Not served — R17 cut / forward:**

- Cut runs on `3d3fbe07`: Tests `47132894216`, Lanes `47132894163`, E2E `47132893920`: `ev17/cut-baseline-2026-12-03/README.md:26`.
- Forward head `a35281c41a54a252273404752f326bc66d59ec46`, runs Tests `47331929955`, Lanes `47331930075`, E2E `47331930070`; file states "This is not a served R16 reference": `ev17/forward-baseline-2026-12-04/app/README.md:3`.

**R15 reference:**

- Head `cc1d48f016fde55ad6b0609c619d8a4bcec56823`; Tests run `45668919908`, Lanes `45668919952`, E2E `45668919978`: `ev16/reference-r15/README.md:80`.

### (b) By-ID reference set files that already exist

Served R16 by-ID set file: **NOT FOUND** for Tests, Lanes and E2E.

R15 reference (retained):

- `ev16/reference-r15/app-release-15-cc1d48f0-vitest-counts.tsv` — per-file counts: 1,460 FILE rows summing to 21,548 tests, 1 failed file / 1 failed test (`ev16/reference-r15/README.md:90`). Retains FAIL rows naming the one failure; passing tests are counts per file, not passing IDs (see LIMIT in (c)). The TSV on disk has 1,460 `FILE` rows and 1 `FAIL` row plus header/TOTAL rows.
- `ev16/reference-r15/app-vitest-diff.txt` — strict self-diff (zero changes) and R14→R15 diff output: `ev16/reference-r15/README.md:94`.
- `ev16/reference-r15/app-lanes-by-test-id.txt` — per-job counts for run `45668919952` (e.g. checkout-lanes 89 passed / 1 failed; installer jobs 35/35, 35/35, 63/63) plus the 2 failing IDs by name. Passing IDs are counts only, not listed.
- `ev16/reference-r15/app-e2e-by-test-id.txt` — per-job table (85 failed results, 564 passed, 4 did-not-run, 80 distinct failure IDs) plus the distinct failing IDs per job: `ev16/reference-r15/README.md:96`. Passing E2E IDs are counted (564), not listed.

Cut-baseline App files (retained; failure sets + Vitest artifact comparison):

- `ev17/cut-baseline-2026-12-03/app-e2e-failure-summaries.json` — E2E failure-summary ID sets by job and run for cut `47132893920` vs qualification/controls; counts 31 timeline, 9 accessibility, 1 visual, 48 default, 6 cross-browser, 3 chrome-export: `ev17/cut-baseline-2026-12-03/README.md:28`. Failing IDs only.
- `ev17/cut-baseline-2026-12-03/vitest-comparison.txt` + `compare-vitest.py` — multiset comparison of `(relative file, fullName, status)` over the retained `vitest-json-reports` artifacts: 21,629 assertion records each (21,627 passed, 2 failed), 21,612 unique identities, 17 duplicate occurrences (`ev17/cut-baseline-2026-12-03/vitest-comparison.txt:1`); result is one reference-only and one cut-only passing record differing only by an embedded run-time date (`ev17/cut-baseline-2026-12-03/README.md:30`). The JSON artifacts themselves are not retained in this workspace: **NOT FOUND** as files here (the comparison output is retained).

Forward-baseline App files (retained):

- `ev17/forward-baseline-2026-12-04/app/e2e-failing-ids.txt` (forward failing IDs), `e2e-comparison.txt`, `vitest-comparison.txt` — Vitest: forward 21,655 records (21,653 passed, 2 failed) vs cut 21,629 (21,627 passed, 2 failed), same two failing identities: `ev17/forward-baseline-2026-12-04/app/README.md:7`. E2E counts by job (6/3/9/1/36/48): `ev17/forward-baseline-2026-12-04/app/README.md:11`.

### (c) Comparator limits explicitly stated (quoted)

- `ev16/reference-r15/README.md:98` (heading: "**LIMIT — passing Vitest test identities.**"): "The default reporter provides counts per file and names failing tests, not a complete list of passing test IDs. A rename inside a file, or removing one test and adding another in the same file, can leave its count unchanged and go undetected." And: "A future JSON report cannot reconstruct passing IDs from this historical log, so a comparable baseline must also be obtained or the remaining baseline limitation explicitly accepted."
- `ev16/reference-r15/README.md:94`: "The diff compares file counts and named failures, not passing test IDs." / "the script does not itself flag missing `TOTAL` runs as a strict failure."
- `ev16/reference-r15/README.md:92`: "Thus there is no hosted R15 separate SDK run result to compare here; the R14 TSV does include one." (SDK boundary run was skipped after `npm test` failed.)
- `ev16/qualification-95948b45/RESULTS.md:8`: "Note: R15 side has per-file counts, not passing ids (known limit)."
- `ev16/qualification-95948b45/RESULTS.md:9`: App Lanes hand-compared — "Hand-compared logs; no comparator tool for this format."; `RESULTS.md:13`: E2E "hand-compared by a small parser, not a comparator tool."
- `ev17/cut-baseline-2026-12-03/README.md:28`: "These are failure-summary comparisons; passing or missing test IDs are not established. All three cut workflows are red."
- `ev17/cut-baseline-2026-12-03/README.md:30`: "This gives stronger App Vitest coverage, but does not establish literal full-ID equality or establish Node tests, Lanes or E2E passing IDs." / "Each report also has 17 duplicate file/name occurrences, so those identities are not unique."
- `ev17/forward-baseline-2026-12-04/app/README.md:7`: "Both artifacts contain 17 duplicate occurrences across 14 identities, so identity-level ambiguity remains."
- `ev17/forward-baseline-2026-12-04/app/README.md:11`: "These comparisons do not compare passing, skipped, not-run or missing IDs and do not establish whole-run equivalence."

### (d) Missing for a complete served-R16 by-ID reference set — astrid-app

- Served R16 App head SHA and served Tests/Lanes/E2E run ids: **NOT FOUND** (`checks.md:25` "pending"; `inputs.md:45` requires served-manifest/App-deployment readbacks "after publication").
- Served Vitest passing-ID list: **NOT FOUND**, and for the R15 baseline it is stated to be unrecoverable from the historical log (`ev16/reference-r15/README.md:98`). A served set therefore needs either a JSON-reporter run on the served head retained as a file, or the explicitly accepted limitation that `checks.md:19` requires to be recorded — that approval, for a served set, is **NOT FOUND** in these files. (The cut comparison's JSON-artifact method is described at `ev17/cut-baseline-2026-12-03/README.md:30`, but applied to cut/qualification runs, not to a served run.)
- Served Lanes/E2E passing-ID lists: **NOT FOUND** (only failing IDs + counts exist, even for R15/cut).
- Retained Vitest JSON artifacts for any compared run: **NOT FOUND** in this workspace (only `vitest-comparison.txt` outputs retained).
- Log expiry: **NOT FOUND** (no file states App log expiry; the stated gaps are identity/method gaps above).

---

## 4. vibecomfy (VibeComfy)

### (a) R16 head SHA(s) and CI run id(s) recorded as the reference

**Served R16: NOT FOUND.** Explicitly:

- `ev17/cut-baseline-2026-12-03/vibecomfy-reference.md:1`: "# VibeComfy R16 candidate reference — recovered, not yet served".
- `ev17/cut-baseline-2026-12-03/vibecomfy-reference.md:3`: "This is historical candidate evidence, not an observed served R16 reference or a new R17 run."
- `ev17/cut-baseline-2026-12-03/vibecomfy-reference.md:7`: "Do not assume the eventual served manifest pins this candidate head until publication and readback".
- `checks.md:26`: previous-release head = "pending".

**Not served — R16 qualification candidate (local runs, no CI run id):**

- Head `c6c897c24556cadf6b36b0ec2e8235bcfad3600c` (frozen head and `origin/release/16/main` at fetch, 2026-12-03 07:30Z): `ev16/qualification-95948b45/1d-vibecomfy/README.md:11`; `ev16/qualification-95948b45/README.md:3`.
- Two local scoped fast-suite runs on that head, each 758 passed / 9 failed / 9 skipped: `ev17/cut-baseline-2026-12-03/vibecomfy-reference.md:3`; pass table at `ev16/qualification-95948b45/1d-vibecomfy/README.md:74`.
- CI/hosted run id for the R16 candidate: **NOT FOUND** (both passes are local runs with `-rA` logs; no Actions run is cited for row 1d).
- Previous R16 head `cf4724e274fb465756a30bec0550cffaa13bc186` was outside the comparison: `ev16/qualification-95948b45/1d-vibecomfy/README.md:15`.

**R15 references (two different things — do not merge them):**

- Hosted R15: run `45696815800`, `ci`/`push` on `main`, head `55c3948212d23cf037fae8a4c6faad77d33e7279`, failure: `ev16/reference-r15/README.md:11`. The hosted `test` job failed before pytest, so this run produced no unit-test IDs (see (c)).
- Local R15 fast reference: same head `55c3948212d23cf037fae8a4c6faad77d33e7279`, two local passes 758 passed / 9 failed / 9 skipped: `ev16/reference-r15/vibecomfy-fast/README.md:6`; results table at `ev16/reference-r15/vibecomfy-fast/README.md:72`.

### (b) By-ID reference set files that already exist

Served R16 by-ID set file: **NOT FOUND**.

R15 local fast reference (retained, with per-ID pass/fail):

- `ev16/reference-r15/vibecomfy-fast/vibecomfy-r15-fast-ids.tsv` — 773 ID rows plus header (774 lines on disk): 758 `passed (both runs)`, 9 `failed (both runs)`, 6 skipped rows (5 quarantined-spine + 1 PIL-import aggregate row covering 4 cases). Each ID carries a combined outcome for the two passes. Outcomes are stated at `ev16/reference-r15/vibecomfy-fast/README.md:77` ("Per-ID combined outcomes are in [vibecomfy-r15-fast-ids.tsv]").
- `ev16/reference-r15/vibecomfy-fast/vc-r15-fast-1.log` / `vc-r15-fast-2.log` — complete per-pass logs with `-rA` per-ID outcomes; identical 9 failing IDs on both passes (`ev16/reference-r15/vibecomfy-fast/README.md:75`).
- `ev16/reference-r15/vibecomfy-fast/vibecomfy-r15-flaky-ids.txt` — empty (0 lines): "There were no flaky IDs" (`ev16/reference-r15/vibecomfy-fast/README.md:75`).
- `ev16/reference-r15/vibecomfy-r15-failing-ids.txt` — the 9 failing IDs (9 lines). Note the provenance split: the hosted-run extraction of this filename was empty (`ev16/reference-r15/README.md:34`), while the local fast reference replaced it ("Replaces the empty vibecomfy-r15-failing-ids.txt from #2254: row 1d reference now exists", `ev16/reference-r15/vibecomfy-fast/README.md:1`).
- Hosted required checks: only per-job counts exist — workflow-bundle-imports jobs 36 passed each (Windows/Ubuntu), `test` and `browser-boot` jobs `NO-RESULT`: `ev16/reference-r15/README.md:49`; `ev16/reference-r15/per-job-counts.tsv`. No hosted unit ID list exists for run `45696815800`.

R16 candidate (retained logs + comparator buckets; no standalone candidate TSV):

- `ev16/qualification-95948b45/1d-vibecomfy/vc-r16-fast-1.log` / `vc-r16-fast-2.log` — complete logs; "All 767 parsed test IDs had the same outcome in each candidate pass and each R15 reference pass" (`ev16/qualification-95948b45/1d-vibecomfy/README.md:78`). Per-ID pass/fail is in the logs (`PASSED`/`FAILED` summary lines), 758 passed / 9 failed per pass.
- `ev16/qualification-95948b45/1d-vibecomfy/compare/{preexisting,regression,no-baseline,fixed,missing}.txt` + `summary.md` — strict comparison vs R15: 767 parsed IDs per side, 9 preexisting, all other buckets 0 (`ev16/qualification-95948b45/1d-vibecomfy/README.md:189`). Only the 9 preexisting (failing) IDs are listed as a file; passing IDs exist only inside the logs.
- Independent re-parse recorded later gives the same shape: "767 unique IDs per log (758 passed, 9 failed), with identical ID sets and outcomes across all four logs" (2 R16 + 2 R15): `ev17/cut-baseline-2026-12-03/vibecomfy-reference.md:5`.

### (c) Comparator limits explicitly stated (quoted)

- `ev16/reference-r15/README.md:34`: "`vibecomfy-r15-failing-ids.txt`: **empty**. This is not evidence that the VibeComfy unit suite passed: the `test` job failed before pytest, so it produced no unit-test result and no hosted unit-test IDs can be extracted from this run."
- `ev16/reference-r15/README.md:53`: "Hosted `ci` did **not** run the VibeComfy unit suite in run `45696815800`: whole-job log `139496254928` shows `make ... ci` ending at `Makefile:162: root-clean` before the `fast` target."
- `ev16/reference-r15/README.md:55`: "Current hosted `ci` therefore still does not reach unit tests." (no newer hosted main `ci` run had resumed unit tests at check time).
- `ev16/reference-r15/README.md:66`: "Do not treat a failed `root-clean` job as a unit-suite baseline."
- `ev16/reference-r15/README.md:70`: "A GitHub job log without a pytest summary is reported as `NO-RESULT`; it contributes no unit-test pass or failure IDs. In particular, this prevents an assertion about VibeComfy hosted unit failures from run `45696815800`."
- `ev16/reference-r15/vibecomfy-fast/README.md:85`: "The results are a local Python fast-gate reference at the specified Release 15 checkout and environment. They do not establish broad-suite, CI, GPU, network-backed, or platform-matrix results."
- `ev16/reference-r15/vibecomfy-fast/README.md:83`: the interrupted first attempt at pass 2 "is incomplete and was excluded from all counts and comparisons"; `:84`: "They remain skips, not passes." (the nine skips).
- `ev17/cut-baseline-2026-12-03/vibecomfy-reference.md:5`: "This count excludes the nine skipped outcomes and applies to the scoped suite, not a whole-product run." / "The independent four-log comparison above checks parsed passed/failed IDs and outcomes; it does not rerun the historical comparator."
- `checks.md:33` (Q1 gap): "VibeComfy candidate logs recovered" — recovery, not a served reference.

### (d) Missing for a complete served-R16 by-ID reference set — vibecomfy

- Served R16 head SHA: **NOT FOUND** (candidate `c6c897c2…` explicitly not to be assumed as the served pin, `ev17/cut-baseline-2026-12-03/vibecomfy-reference.md:7`).
- Served R16 CI/hosted run id and hosted by-ID logs: **NOT FOUND**. For R15 the hosted `ci` never reached the unit suite (`root-clean` failure), so even the R15 hosted set does not exist; the retained R15/R16 sets are local fast-suite logs only.
- Standalone R16 candidate ID/outcome file (TSV equivalent of the R15 one): **NOT FOUND** — outcomes live in the two retained logs + comparator buckets; a served set needs its own retained per-ID file (or an approved limitation recorded per `checks.md:19`).
- Whole-product coverage beyond the scoped 28-argument fast selection: **NOT FOUND** by design of the retained evidence (`ev16/reference-r15/vibecomfy-fast/README.md:10`: "Only that scoped selection was run.").
- Log expiry: **NOT FOUND** as stated expiry. The recorded problem is the opposite for the candidate logs — they had to be "recovered" / "preserved on the R16 evidence branch … they are not yet on main" (`ev17/cut-baseline-2026-12-03/vibecomfy-reference.md:3`).

---

## 5. poms_packs (shipped packs / tool pins)

Repo name as recorded in manifests: `https://github.com/banodoco/poms_packs` (e.g. `ev16/dry-run-2026-12-02/tuple.json:59`). Pack ids in evidence: `astrid_motion`, `h3_nkd_steering`.

### (a) R16 head SHA(s) and CI run id(s) recorded as the reference

**Served R16 pack pin: NOT FOUND.** No file records an observed served manifest pinning a poms commit. The files state the served pin must still be observed:

- `checks.md:27`: "astrid-pinokio and any shipped pack / tool pin" — previous-release head "pending", reference set "exact published identity, required journey/pack checks".
- `ev17/cut-baseline-2026-12-03/engine-coverage.md:15`: "final served pins must be observed separately"; "Q4 remains unqualified until the served pin and R17 installed proof are observed."
- `ev17/cut-baseline-2026-12-03/engine-coverage.md:21`: "publication has not happened" (Interim successor paragraph); the successor "still has placeholder `source` and `app` values" and "requires reproof on the actual rendered Final bytes".
- `ev17/cut-baseline-2026-12-03/vibecomfy-reference.md:7`: "Do not assume the eventual served manifest pins this candidate head until publication and readback" (stated for VibeComfy; same publication gate is stated for pack pins above).
- Poms CI run id (any release): **NOT FOUND** in the searched files. No Actions run for `banodoco/poms_packs` is cited; pack evidence is manifest pins, pack-tree digests and installer staging logs.

**Candidate pins recorded (none labelled served):**

- Cut manifest pins only `astrid_motion` at poms `349a40bf4ab78c10afad0b2075fe79c8d393d8a6`; that tree "has no case-insensitive `nkd` path": `ev17/cut-baseline-2026-12-03/engine-coverage.md:13`.
- R15-era/dry-run tuple manifest: `astrid_motion` repo `poms_packs`, commit `2379ab54aca522019ff4f869cfdf9375bdb56dfc`, digest `75234c10217e67ec0f111a4cb6be4a6252e172a9cd382506498d07ce1d241029`: `ev16/dry-run-2026-12-02/tuple.json:58`.
- R16 successor (App `ae34bed2…`): both packs pinned at poms `81dcf0b499217532140b3392b723b28575e6f7af` — `astrid_motion` digest `be6abd1f…cf77cf`, `h3_nkd_steering` digest `faeb64ca…f22c52`: `ev16/qualification-95948b45/RESULTS.md:57`; `ev17/cut-baseline-2026-12-03/engine-coverage.md:19`; `ev16/qualification-95948b45/VERDICT.md:33`.
- Same successor pin read back on the later landed App head: "both `astrid_motion` and `h3_nkd_steering` pinned to Poms `81dcf0b499217532140b3392b723b28575e6f7af`, with pack-tree digests" at App `a35281c4`: `ev17/forward-baseline-2026-12-04/app/README.md:15`. Source readback only — "does not prove a served manifest" (same line).
- CS-11 scratch-manifest pin (mechanism proof only, not a cut/served witness): poms `601ae1a2ea19079191c410085f6b4fa1af403a9e`: `ev17/cut-baseline-2026-12-03/engine-coverage.md:15`.
- Proof-only CS-11 witness run is an **App** run, not a poms run: App run `47179203370` succeeded with eight passing cases via `Backend.stage`: `ev17/cut-baseline-2026-12-03/engine-coverage.md:19`.

### (b) By-ID reference set files that already exist

By-ID test reference set for poms_packs: **NOT FOUND**. No poms test-ID list, pass/fail-per-ID file, or poms CI log set exists in `ev16/`/`ev17/` as searched.

What exists instead (pin/digest/staging evidence, no per-ID outcomes):

- Manifest pin records in candidate/tuple JSON: `ev16/dry-run-2026-12-02/tuple.json:58` (R15-era pin, above); candidate tuple identities without pack pins at `ev16/dry-run-2026-12-02/candidate-final.json:2` (agent/app/runtime/pinokio + `manifest_sha256` only — pack commits are inside the manifest blob, not listed in this file).
- Installer staging-log lines in journey evidence recording both pack commits/digests during update: `ev16/qualification-95948b45/RESULTS.md:57` (journey run `47176437373`, log line 973).
- CS-11 witness receipt summary (8 passing cases) described at `ev17/cut-baseline-2026-12-03/engine-coverage.md:19`; the `cs11.json` artifact itself: **NOT FOUND** in this workspace.

### (c) Comparator limits explicitly stated (quoted)

- `ev17/cut-baseline-2026-12-03/engine-coverage.md:13`: "Source inference: a fresh environment cannot get this soft companion through the cut release-default path. An independently installed companion may be retained, and this is not an installed failure or proof of every possible delivery path."
- `ev17/cut-baseline-2026-12-03/engine-coverage.md:15`: CS-11 "used a scratch manifest … It is not a cut-manifest witness." / "confirms the receipt is mechanism proof only, knows of no alternate default route or actual-manifest installed witness".
- `ev17/cut-baseline-2026-12-03/engine-coverage.md:21`: "This interim successor still has placeholder `source` and `app` values." / "requires reproof on the actual rendered Final bytes, and publication has not happened."
- `ev16/qualification-95948b45/VERDICT.md:37`: staged-pack log line is "an installer log line during an update, not a fresh-install witness and not an independent filesystem digest check."
- `ev16/qualification-95948b45/RESULTS.md:57`: "This is the installer's own staging log during the update, NOT a fresh-install witness, NOT an independent installed-filesystem digest check, and not a receipt-validation field."
- `ev17/forward-baseline-2026-12-04/app/README.md:15`: "This resolves that source gap on the landed App head, but does not prove a served manifest, installed R17 default path, or generated output; Q4 remains unqualified."

### (d) Missing for a complete served-R16 by-ID reference set — poms_packs

- Served/observed manifest readback naming the exact poms commit(s) + digests for R16: **NOT FOUND** (required by `inputs.md:45` "all exact published pins" and `checks.md:27` "exact published identity"; both still say pending/observe-after-publication).
- Any poms by-ID test set (run id, ID list, per-ID pass/fail): **NOT FOUND** entire category — there is no poms CI reference to inventory.
- Independent installed-filesystem digest check / fresh-install witness for the served pins: **NOT FOUND** (explicitly distinguished from the staging log line at `ev16/qualification-95948b45/VERDICT.md:37`).
- Reproof on the actual rendered Final manifest bytes: **NOT FOUND** (`ev17/cut-baseline-2026-12-03/engine-coverage.md:21`).
- Log expiry: **NOT FOUND** (no file states poms/pack log expiry; the gaps are identity/witness gaps above).

---

## Summary table

| Repo | Served R16 head + run recorded? | Retained served by-ID file (per-ID pass/fail)? | Closest retained sets in workspace |
|---|---|---|---|
| astrid-agent | Yes: `d6e0ef63…` / run `47052288252` (unit+Darwin) | No — only 43-ID absences list + job/hash inventory | R15 counts (lists not kept); cut/qualifier buckets (35,823 CI / 2,255 Lanes parsed) |
| astrid-runtime | NOT FOUND | NOT FOUND | R15 failing list (507, no passes); cut/forward per-job buckets |
| astrid-app | NOT FOUND | NOT FOUND | R15 counts + failing IDs; cut E2E summaries + Vitest comparison output (JSON not retained) |
| vibecomfy | NOT FOUND (candidate `c6c897c2…`, local only) | NOT FOUND | Local fast logs R15+R16 (767 parsed IDs, 758 pass / 9 fail); hosted run has no unit IDs |
| poms_packs | NOT FOUND (candidate pin `81dcf0b4…` in successor manifests) | NOT FOUND (no by-ID set exists) | Manifest pins/digests + staging-log lines only |

End of inventory. No file other than this one was edited.



## Raw readback hash

`install-manifest.json` served 12 Dec 2026, sha256 `ec1de5b0e012cd9cad12d7c908302f4027e19a39883925afd589ea78574cae4b`.

## Independent review of the draft support matrix (S unit, fresh Opus, 12 Dec)

Reviewed: the draft section in `plans/124-release-17-qualification/checks.md`, inputs D1–D3, this file. The reviewer's QP-1 file check failed only because that file is in PR #4329, not yet merged.

Accepted and fixed:

- Windows and macOS rows now carry the full lifecycle legs, forced rollback and lived-in state and refusal witnesses (silent weakening).
- Restored: other existing install/update routes, managed Windows/Linux setup with the preview-in-scope note and the 94-J limit, existing media / substantial project / render / task recovery, MPS and NVIDIA "proof-only", "Every plan's remaining claims".
- Split OpenShell (Tier 3, R18) from other OS, versions and vendors (unqualified-marked, no withdrawal, no blanket VRAM floor).
- Removed the Windows #779 "passed" and macOS Darwin examples from the Today column (could read as partial credit; the Darwin gate recorded 13 inherited failures and 1 regression).
- Removed the invented row id `QP3-LINUX-INSTALL` and "Cloud Linux machine" (no machine is authorized); removed "arm64" for hosted runners (not established).
- Corrected the by-ID claim: no retained served per-ID pass/fail file for any repo.
- Labelled the tuple as a manifest readback, not an installed tuple or by-ID reference; added served VibeComfy, lifecycle and source pins; Pinokio identity marked not read; listed all six recorded App SHAs.
- Corrected "appears only in the live manifest" for `a35281c4`; fixed the wrong "above/below" directions; resolved the "who arranges native runs" contradiction (Lead arranges with the owner; the owner names machines).
- Added definitions for unqualified-marked, and "NOT RUN" replaces "pending" in the existing-environment row.

Partly accepted: finding 4.1/5.4 (the term pending-native). The ruling it rests on is Lead RULING #2757 7659289499, item 5; it is linked from the matrix. The draft now keeps the existing term unqualified-native and says it is shown as pending a native run, so the H3 join's wording stays consistent. The ruling itself is not copied into inputs.md here; that is for the Lead to record.

Rejected: none.
