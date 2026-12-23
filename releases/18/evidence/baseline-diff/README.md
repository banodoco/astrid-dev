# Release 18 — `env/baseline-diff.py` bucket evidence

Per-test-family bucket output of `env/baseline-diff.py --allow-base-mismatch --out`, sorting each R18 CI
candidate against the **R17 served cut**. Every `regression.txt` / `no-baseline.txt` / `preexisting.txt` /
`fixed.txt` / `missing.txt` / `summary.md` set below was written **directly by the tool** (exit 0 or 1; never
exit 2). One id per line; empty buckets are still written as 0-byte files (the tool always emits all five).

- **Measurement (UTC):** `2026-12-23T06:06Z`
- **Tool:** `/home/ec2-user/astrid/astrid-dev/env/baseline-diff.py` (branch `qual/r18-checks`, PR `#5728`)
- **Recipe:** `python3 env/baseline-diff.py --allow-base-mismatch --baseline r17=<R17 logs> --candidate <R18 logs> --out <family>`
- Mode: `--allow-base-mismatch` (R17 and R18 sit on different bases by construction); each `summary.md` keeps its `STALE BASE:` note.

## Headline (astrid-agent primary families only — see caveat)

| Bucket | Count |
|---|---:|
| regression | **55** |
| no-baseline | **6** |
| **true R18 regressions (reg + no-base)** | **61** |
| preexisting (inherited from R17) | **1,798** |
| fixed since R17 | **26** |
| missing | **21** |

Totals = `linux-unit` + `darwin-native` + `windows-native` + `lanes-integration` + `lanes-optin`.
**`lanes-integration-507f4b21-partial` is a supplementary 507f4b21 view and is NOT counted here.**

## Family index

### astrid-agent — `banodoco/astrid-agent` @ `507f4b210e6b1c3053e0cedb5db49109ceebf310`

R17 baseline: `banodoco/astrid-agent` @ `4bb39aa88ff51e25ed661cd4f963d134e6874b79`
— CI run `49877312845`, Lanes run `49877312888` (2026-12-16T18:52:58Z).

| Family dir | Candidate SHA | Candidate run (job id) | R17 run (job id) | reg | no-base | pre | fixed | missing |
|---|---|---|---|---:|---:|---:|---:|---:|
| `astrid-agent/linux-unit` | `815185992a889d7c63c351c024252041454dae82` ¹ | CI `51103156591` (shards 1–8: `157803477101`,`157803476708`,`157803476826`,`157803477188`,`157803476900`,`157803476363`,`157803476575`,`157803477150`) | CI `49877312845` (shards 1–8: `153703268220`,`153703267669`,`153703268061`,`153703267839`,`153703268058`,`153703268092`,`153703268076`,`153703267826`) | 39 | 2 | 947 | 18 | 20 |
| `astrid-agent/darwin-native` | `507f4b21…` ² | CI `51239782555` (job `158273138261`) | CI `49877312845` (job `153703267503`) | 1 | 0 | 14 | 1 | 0 |
| `astrid-agent/windows-native` | `507f4b21…` ² | CI `51239782555` (job `158273138249`) | CI `49877312845` (job `153703267778`) | 0 | 0 | 0 | 1 | 0 |
| `astrid-agent/lanes-integration` | `815185992a88…` ¹ | Lanes `51103156980` (shards 1–4: `157803477140`,`157803476676`,`157803477490`,`157803476574`) | Lanes `49877312888` (shards 1–4: `153703268221`,`153703268450`,`153703267851`,`153703268032`) | 15 | 4 | 825 | 6 | 1 |
| `astrid-agent/lanes-optin` | `507f4b21…` ² | Lanes `51239782702` (job `158273138255`) | Lanes `49877312888` (job `153703267781`) | 0 | 0 | 12 | 0 | 0 |
| `astrid-agent/lanes-integration-507f4b21-partial` ³ | `507f4b210e6b…` ² | Lanes `51239782702` (shards 1–2: `158273139094`,`158273139041`) | Lanes `49877312888` (shards 1–4) | 0 | 0 | 466 | 5 | 743 |
| `astrid-agent/pr979-cluster1-8e582d66` ⁴ | `8e582d66d4…` (PR `#979`) | Local `pytest -rA` (exact 11 Cluster 1 IDs) | Base `507f4b210e6b` local `pytest -rA` (11 IDs) | 0 | 0 | 0 | 11 | 0 |

¹ **pre-#970 parent** `815185992a889d7c63c351c024252041454dae82` — used because the eight `507f4b21` unit
shards (`158273138442`,`158273138523`,`158273138370`,`158273138522`,`158273138616`,`158273138411`,`158273138510`,`158273138472`)
and integration shards 3–4 (`158273139034`,`158273139035`) were **still `in_progress`/`queued` at
`2026-12-23T06:06Z`**. (The complete pre-#970 runs are `51103156591` CI / `51103156980` Lanes.)

² **`507f4b21` head** `507f4b210e6b1c3053e0cedb5db49109ceebf310` — push CI `51239782555` / Lanes `51239782702`.

³ **Supplementary**: only the two `507f4b21` integration shards that had completed (`158273139094` shard 1,
`158273139041` shard 2, both `failure`) vs all four R17 shards. `missing=743` = shards 3–4 of `507f4b21`
never ran. **Not** part of the headline 61/1,798/26/21.

⁴ **PR `astrid-agent#979` Cluster 1 exact-ID verification (`2026-12-23T06:14Z`):** base `507f4b210e6b` failed 11/11 (`KeyError: 'dry_run'` at `astrid/sdk/generation.py:2091`, `30.35s`); candidate `8e582d66d4` passed 11/11 (`359.44s`, 0 failures, 0 new regressions).

**SHARD PROVENANCE (815185992 vs 507f4b21):** `linux-unit` and `lanes-integration` are the **complete
`815185992` runs**. `darwin-native`, `windows-native` and `lanes-optin` are the **`507f4b21` jobs** (all
completed). The only `507f4b21` shard-level data lives in `lanes-integration-507f4b21-partial` (shards 1–2).
**No `linux-unit-507f4b21-partial` directory exists** — zero of the eight `507f4b21` unit shards had completed.

### Exact ID lists & `missing` root-cause inventory (`astrid-agent`)

- [`astrid-agent/missing-21.md`](astrid-agent/missing-21.md) — all 21 `missing` Agent test IDs (20 `linux-unit`, 1 `lanes-integration`) with exact git commit and cause per ID (12 renamed, 7 parametrize ID/shape changed, 1 became parametrized, 1 gained `@pytest.mark.remotion` and moved out of `linux-unit`; **0 silently deleted**).
- [`astrid-agent/tiers-61.md`](astrid-agent/tiers-61.md) — complete cluster & tier breakdown of all **61** true R18 Agent regressions (`55 regression + 6 no-baseline`), backed by disjoint plain-text ID lists:
  - [`astrid-agent/tier-a-ids.txt`](astrid-agent/tier-a-ids.txt) — **29 exact IDs** (Tier-A HARM / MUST-FIX, `R315.1`: Cluster 1 = 11, Cluster 2b+2c = 6, Cluster 3a = 8 [6 Lanes int + 2 Linux unit `RemotionValidationError`], Cluster 4b + Cluster 8 `source-overrun` = 4).
  - [`astrid-agent/tier-b-ids.txt`](astrid-agent/tier-b-ids.txt) — **32 exact IDs** (Tier-B NON-HARM / WAIVED FOR R18 FREEZE, `R315.1`: includes `tests/packs/test_renderer_parity.py::test_element_only_ffmpeg_remotion_parity` solely in Tier-B). **29 + 32 = 61 exact disjoint IDs.**

### astrid-runtime — `banodoco/astrid-runtime` @ `ee56b544d1cee829fd08758c72971372826c29fa`

R17 baseline: `banodoco/astrid-runtime` @ `759fa41ed83e8004abd610966379a6e942902c29`
— run `49062105491` (2026-12-13T03:33:17Z).

Per-job-family (distinct jobs, generated cleanly):

| Family dir | R18 job id | R17 job id | reg | no-base | pre | fixed | missing |
|---|---|---:|---:|---:|---:|---:|---:|
| `astrid-runtime/ubuntu-unit` | `158016208595` | `150915868927` | 1 | 0 | 472 | 5 | 0 |
| `astrid-runtime/macos-unit` | `158016208184` | `150915868935` | 1 | 0 | 476 | 0 | 0 |
| `astrid-runtime/ubuntu-portability` | `158016208528` | `150915868908` | 0 | 0 | 7 | 0 | 0 |
| `astrid-runtime/macos-portability` | `158016208684` | `150915868841` | 0 | 0 | 8 | 0 | 0 |
| `astrid-runtime/sandbox-process-control` | `158016208748` | `150915868906` | 1 | 0 | 483 | 5 | 0 |

R18 run `51163960425` (completed `failure`, locked). Roll-up `astrid-runtime/ci` (all five logs combined,
`reg 1 / no-base 0 / pre 494 / fixed 5 / missing 0`) also generated cleanly; per-job-family chosen as the
primary view because each job is a distinct test family.

The **single distinct** runtime regression id (identical across `ubuntu-unit`, `macos-unit`,
`sandbox-process-control`) is `tests/test_skip_registry.py::test_declared_xfail_registry_has_required_metadata_and_is_within_cap`
(8 xfail entries past their 14-day ISO window) — waived/non-harm per `R315.1` item 2.

### astrid-app — `banodoco/astrid-app` @ `c319703525bb47373c358bc7a9cc2cf9e80bd677`

R17 baseline: `banodoco/astrid-app` @ `7ca231ebc348ee0a6ffa24c05fffb2e2876bd4d7` — run `49877345153`.

| Family dir | R18 run | R17 run | Result |
|---|---|---|---|
| `astrid-app/e2e` | E2E `51239789376` | E2E `49877345153` | **Playwright, not pytest → `baseline-diff.py` exits 2.** Exact Playwright ids in `astrid-app/e2e/`: 82 distinct R18 failures, all 82 inherited, **0 new / 0 fixed**. See `astrid-app/e2e/summary.md`. |

E2E job ids — R18 `51239789376`: `playwright-default 158273160322`, `playwright-timeline 158273159597`,
`playwright-timeline-chrome-export 158273159980`, `extension-visual 158273160000`,
`extension-accessibility 158273160205`, `extension-cross-browser 158273160427`; R17 `49877345153`:
`playwright-default 153703382510`, `playwright-timeline 153703382791`,
`playwright-timeline-chrome-export 153703382603`, `extension-visual 153703382849`,
`extension-accessibility 153703382699`, `extension-cross-browser 153703382960`.

## Notes

- `env/baseline-diff.py --out` always writes **all five** bucket files (`regression.txt`, `no-baseline.txt`,
  `preexisting.txt`, `fixed.txt`, `missing.txt`) plus `summary.md`, even when a bucket is empty (0 bytes).
- Non-pytest families cannot be bucketed by the tool; `astrid-app/e2e` is documented with raw Playwright ids
  and the tool is **not** run to fake pytest output there.
- Linked from [`releases/18/checks.md`](../../checks.md).
