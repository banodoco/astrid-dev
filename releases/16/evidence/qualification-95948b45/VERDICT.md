# Release 16 qualification verdict (Qualifier, Thu 3 Dec 2026, ~14:10Z)

**Shipping tuple.** Agent pin `d6e0ef63…` (landed head `6d621e40`, tree-equal); Runtime `d4274c6b…`; App `3d3fbe07163083e1b5237842da9e3e387bc8cfe2` (App #431, landed 13:57Z; tree `dcaeba63…` equals the tested `d977a46e`, four files; base `5aeb9dfb`); VibeComfy `c6c897c2…`; Pinokio: the **Release 15 launcher `1e4c1e77`, a placeholder** (no Release 16 Pinokio exists, so no Pinokio proof). Every run named below used these commits, except where marked (Agent CI/Lanes ran on frozen `95948b45`, pins-only different).

## Tier 1
| Row | Result | Evidence (run ids) |
| --- | --- | --- |
| 1a Agent | **Equal to same-head control by id; not "no new failures vs Release 15".** CI: 0 new Linux ids vs control; 1 Darwin-only id (`test_text_card_render_smoke`, one trial). vs R15: 3 CI ids (Darwin transition render, watermark compile, side-store ratchet) and 27+1 Lanes ids fail that did not in R15; all fail on release main too. 25 R15 passes are not run (same in control) | CI 47060150320, Lanes 47094390623; controls 47055544095, 47055544089 |
| 1b App | **Equal to base by id; vs R15 inherited new ids.** Tests: 0 new vs base; vs R15 1 new failing test (`workflowPins`, 40-char SHA) and 1 file 5 to 0 tests. Lanes: 0 new vs R15. E2E: 19 new vs R15 (18 new Vision specs, 1 timeline-devices), all on the base. R15 has no passing-id list (limit) | 47111534316, 47112057421, 47112127778; base 46999107953/84/25 |
| 1c Runtime | **Equal to control by id** (0 regressions, 500 inherited). vs R15 1 id (`test_installed_pack_custody_spawn…`), also in control | 47052197643 (on `d4274c6b`), pair 47042322942 |
| 1d VibeComfy | **Ready.** 758 / 9 failed / 9 skipped, twice, 9 inherited ids, 0 regressions | local, `c6c897c2` |
| 2a-2d | **Not in this release** (Lead, #2235 7354998763); not run | none |
| 2e GPU | **Deferred to Release 18** (Lead, 4 Dec, [decision](https://github.com/banodoco/astrid-dev/issues/2235#issuecomment-7402220665)): needs an installed Release 16, which cannot exist before publication; it is Release 18's first paid row (owner's one-run authorization: 1x RTX 4090, `--max-usd 1`, 60 minutes, $3). Read-only census authenticated (0 pods); nothing claimed or spent | census 07:30Z Thu, 00:35Z Fri |
| 3 Update/rollback | **PASS** on the shipping pair: 13 of 13 stages, receipt-validation `[]`. Quit-first variant PASS (see known issue) | 47058051812; variant 47055913148 |
| 4 Agent writes open | **Known issue #2284**: 132 passed, 2 failed (`track.create`, `track.set`), also in R15; offline claim only; Runtime-routed writes unproven | 47112177781 |
| 5 versions | Not run by me (Plan 31 R16-31-6 owns it) | none |
| 6, 7 | Judgement / the owner's go | none |

## Tier 2
T2a: App direct journey PASS (47112230543); Agent journey = row 3. T2b-T2d: not in this release. 

## Known issue
A Release 15 Linux Runtime owner that is **not** a systemd user service (started from a terminal or by Pinokio) refuses the update with `Runtime native cleanup refused: … owner authority unavailable`. Workaround proven: quit Astrid, then update (variant run). The update then runs from a restored systemd service, not a never-started install.

## Limits (plain)
- **Literal bar not met:** "no new failures vs Release 15 by id" fails for Agent CI/Lanes and App E2E/Tests, because ids that fail on release main today did not fail in R15. They equal the same-head controls; whether that is acceptable is the Lead's and owner's call.
- Row 3 proof is one hosted Linux run from served Release 15 (App `8c594aa2`) on a scratch App commit (`49c6cf26`); the promotion's manifest and CLI-surface bytes are identical to it. No macOS/Windows or Pinokio proof.
- Row 1a Agent runs are on `95948b45`, not `6d621e40`; Agent diff is pins only. Darwin-only id is one trial.
- Two promotion attempts: `e856b43a` failed `boundary`; `d977a46e` passes.
- Nothing here is the owner's go (row 7). I merged nothing, spent nothing.

## Addendum, Thu 3 Dec ~19:45Z: App `ae34bed22a2d12cfc9b27b79cdc91d71623aaba7` (NKD default delivery, Route A)
Tuple: App `ae34bed2` (tree `5746ebeb`, manifest blob `4186db3a`, packs `astrid_motion` + `h3_nkd_steering`), Agent `d6e0ef63`, Runtime `d4274c6b`, VibeComfy `c6c897c2`, Pinokio R15 placeholder. `ea2c62bb` skipped (superseded).
- **Row 3: PASS** (run 47176437373, quit-first setup): 13 of 13 stages, receipt-validation `[]`.
- **App Tests 47173760976 and Lanes 47173760946: equal to `3d3fbe07` by id** (0 new; same inherited failures).
- **App E2E 47173760971: equal to `3d3fbe07` by id in all six jobs.** Five jobs on attempt 1; `playwright-default` was cancelled at about 60 minutes on attempt 1 and re-run (attempt 2, job 144552269527, completed failure): its 48 failing ids equal both landed-head controls exactly (0 candidate-only; the orchestrator's independent comparison agrees).
- **NKD default delivery is a NEW claim, witness pending.** The orchestrator's installed-adapter receipt (#2030 7388312353) shows the default group applied with both packs and no `missing_approved_pin`; its witness job is red and no unchanged CS-11 pass or independent filesystem digest pass is claimed. My row 3 journey's installer log (update-bootstrap.log, re-update and failure legs) prints the staging proofs for both `astrid_motion` and `h3_nkd_steering` at poms `81dcf0b4` with the manifest's digests and no `missing_approved_pin`: an installer log line during an update, not a fresh-install witness and not an independent filesystem digest check.
