# Release 18 Pre-Final Active-Plan Split Proposal (15 + Plan 87)

> **PROPOSAL ONLY — UNMERGED DRAFT FOR OWNER REVIEW (`#6098/8095928302` & `#6098/8096060525`).**
> Automatic merge is **OFF**. Merging this draft requires an explicit owner decision. This proposal makes **no** change to `releases/18.md` (`State: Draft`), `releases/15.md`, `agent/`, protected product refs, pins, accepted risk, waivers, or spend. The actual Final transition PR and promotion PRs stay separate pending explicit owner approval.

- **Author:** `release-18-lead` (`i-0503dacef22a00b64`, single R18 author)
- **Base:** `banodoco/astrid-dev` `main@7d0d1590b75f` (post-`#6169` & `#6177`)
- **Primary proposal under review (`#6098/8095797875`, confirmed by `#6098/8096060525`):** **8 Carry to R19 (active, held)** + **8 Pause (paused, preserving every unfinished row/limit — none marked `done`)**
- **Plan 87 reconciliation incorporated:** `fixes-orchestrator` canonical receipt [`#4423/8095808710`](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-8095808710) + independent re-verification [`#4423/8095973187`](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-8095973187)
- **Parallel R19 Lead verification:** **COMPLETED** at [`#5140/8096297602`](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8096297602) (`15:14Z`, `$0`, read-only) — all 8 receiving lanes & prerequisites verified (`Plan 126` confirmed for `timeline-integration`, Plan 87 held behind full `38-LAND` + quiet Linux `>=35 GiB`, stale 16 Dec R18 `agent-green` custody splits for `67/CS-T1`, `87-03/05`, `126/R1.5` retired on R19 intake, zero new R19 lane/host required; technical preference to select the recorded alternative carrying `66/R` alongside `67`).

## 1. Proposed 8 Carries to Release 19 (`active`, held on prerequisites)

| Plan | Residual rows preserved | Proposed R19 receiving lane | Accountable refs & prerequisites (held until met) |
| --- | --- | --- | --- |
| **67** | `CS-T1`, `CS-13`, `CS-15`, `R` (`0/1`, combined `66/68/70/67`) | `steerable-motion` | Preserves `astrid-agent` `release/18/plan-67@03cf5ea11f` (21 unlanded commits). Transfer `CS-T1` holder from retired `h3-orchestrator`; `CS-15` waits on next Runtime `SCHEMA_VERSION` bump. |
| **87** | `87-I9`, `87-03`, `87-05`, `87-06` | `fixes` (**held**) | Incorporates `#4423/8095808710` + `#4423/8095973187`. Preserves `release/18/plan-87` (`agent@a351cf5e51`, `app@c763e94043`, `dev@a6bc57d4eb`; `task/87/87-I9@0a0cfcbebc`; `astrid-runtime` not yet cut). **Held** behind: (i) R19 placement approval, (ii) Plan 38 Agent landing (`38-06`/`38-07`/`38-LAND`), (iii) owner-authorized quiet Linux >=35 GiB venue for `87-06` (D2), (iv) `astrid-runtime` branch cut. (`87-03` is a `$0` hosted Ubuntu 24.04 CPU smoke once placed; `RN-8`/`RN-10`/`87-04`/`87-04b`/`87-F1` already proved.) |
| **90** | `WS-3T`, `WS-12`, `WS-16`, `TR-1`, `UP-1`, `R-WS16`, `R-WS16.1..7` (HOLD `d5ff2f05`), `RS1.5-B`, `WS-3-REF`, `WS-3d-REST`, `WS-3v-PORT`, `WS-3v-WIN` | `fixes` | Held pending R19 intake & blocking `R-WS16.1..7` rework on `d5ff2f05`; `TR-1` pairs with Plan 35 `S35-4`; `WS-3T`/`WS-3v-WIN` & `56/WS-L` remain tester/owner-gated. **Plan 56 stays `paused`** (`LE-15` landed in `astrid-agent#590`; prevents duplicate execution). |
| **116** | `P1-C1`, `P1-C2`, `P1-C3` | `steerable-motion` | Held behind Plan 38 Agent landing (`P1-C1`/`P1-C3`) & RunPod pack writer release (`P1-C2`). Preserves `VibeComfy` `release/18/plan-116@dcedfdeb39` (2 unlanded commits: `206ed32d`, `ea27d0c4`). |
| **121** | `R1.1`, `R1.5` (`R` `1/1` HOLD) | `fixes` | Held behind Plan 38 `38-R18` Agent re-vendor (`R1.1`) & installed Q5 comparator venue (`R1.5`). Preserves `astrid-agent@5c51d3a76f` (+43 commits) & `astrid-runtime@71385655b2` (+19 commits). |
| **125** | `EA-2f`, `EA-2g`, `EA-2h`, `EA-3b`, `R` (`0/1`) | `portable-generation` | Held behind Plan 128 landing (`EA-4` already moved to Plan 128 `CR-1`/`CR-2`); `EA-3b` Safari + HEVC-alpha fixture gated. Preserves `astrid-agent` `release/18/plan-125-ea-2f@cc71e23c1d`. |
| **126** | `RS1.15`, `R1.5`, `R18-TAGS`, `R18-TS19`, `R18-B3`, `LAND-R`/`A`/`P` (`RS1` 2/2, `R` 1/1) | `timeline-integration` *(confirmed by `release-19-lead` `#5140/8096297602`)* | Held pending 3-repo forward-merge onto `release/19/main` + Runtime lock re-pin (`R1.5`) + Plan 38/`125/EA-2f` join (`RS1.15`). 3-repo timeline-document semantics required by Plan 130 (`Move A`); retire stale 16 Dec `agent-green` custody split on intake. Preserves `Agent@0c00e8ff03`, `App@a19f08f03d`, `Runtime@56fd5cd09a`. |
| **138** | Unfinished Remotion clip-copy carry ONLY (`R342.1` Option b — **owner-approved `#6098/8107586180`**); **all 34 checked R18 rows remain closed/landed on `release/18/main`** | `timeline-integration` | Held behind Plan 128 and Plan 125/`EA-2f` landings (hands off to Plan 130). Corrected renderer scope: `astrid/core/rendering/registry.py`, `astrid/packs/rendering/actions/render/task_adapter.py`, real registered descriptor/recipe, and clip-render test selectors (`test_clip_render.py`, `test_clip_render_host.py`, `test_clip_render_http.py`, `test_stage_copy_identity.py`, `test_remotion_element_generation.py`). TF-4 + Remotion part of TF-3 recorded unsupported on frozen R18; zero re-opening of the 34 checked R18 rows. |

## 2. Proposed 8 Pauses (`Status: paused`, named custodian & restart condition)

Every unfinished row, open review, gated proof, and historical unqualified case is preserved intact in its `tasks.md`; none is marked `done`.

| Plan | Preserved open rows / limits | Named custodian | Exact restart condition |
| --- | --- | --- | --- |
| **34** | `MS2`, `MS3`, `Q3`, `R` (`0/1`) | `portable-generation-orchestrator` (`#4080` / `#4086`) | Written owner spend GO (`34 D2` spend/trial caps, `MS2` <=$2 / `MS3` <=$5), pinned release candidate, and `133/M7a`+`M8`. |
| **66** | `R` only (`0/1`, linked to `Plan 67/R`; 76/76 code rows landed via `#811`) | `steerable-motion-orchestrator` (`#4869`, via `67/R`) | `Plan 67` open rows (`CS-T1`, `CS-13`, `CS-15` disposition) cleared in R19 so combined H3 closing review `67/R` (`66/68/70/67`) runs. |
| **79** | `LM-6` (`task/79/LM-6@2d71dc77`), `R` (`0/1`; `LM-4` already landed `#418`) | `fixes-orchestrator` (`#4423`) | Owner-authorized quiet Linux real-stack venue on frozen installed tuple (`<256 MiB` RSS gate) for `LM-6`, then fresh `R`. |
| **93** | `CD-5` (`#1952`), `CD-0L` (`#2414`), `R` (`1/1` incomplete; `release/18/plan-93` preserved) | `fixes-orchestrator` (`#4423`) | Served/tester release build + owner tester handoff on `#2414`/`#1952` with a real Windows ComfyUI Desktop host. |
| **94** | `94-G`, `94-P` (`ER-P1`; paid RunPod disabled & unadvertised) | `fixes-orchestrator` (`#4423`) | `90/WS-16` landing (for `94-G`); Plan 36 + Plan 35 `S35-4c` + Plan 38 `38-11..13` + explicit owner paid-route GO (for `94-P`). |
| **118** | `RC-9` only (owner-run real scene; 33/33 code/review rows landed via `RC-8`) | `@peteromallet` (tracked by `steerable-motion-orchestrator` `#4869`) | Owner-scheduled real-scene proving run on an installed release build (`RC-9`; Lead/workers forbidden to dispatch or infer from CPU). |
| **124** | Historical R17 qualification archive (`QP-1`, `QP-4 [~]`, `QJ-3..5 [-]`, `Q7-A/B [-]`, `QJ-1`, `QG-4`, `QG-6`; `QG-8` landed R18) | `release-18-lead` / `astrid-initiative-lead` (`#5476`) | None for R17 (historical record preserved intact; unrun installed/OS cases stay tracked in subsequent release qualification rather than re-opening R17). |
| **127** | Live-proof `claims left` on `DP-7` & `DP-8` (all 24/24 Dev rows `[x]` merged `#5482`/`#5481`) | `fixes-orchestrator` (`#4423`) / Chairman (`peteromallet/2nd-Renaissance-Man#1`) | Named session runs live `DP-7` `unit_helper.py` Modal/GLM smoke + Chairman/owner records disposition/retirement of retired Claude Cloud `DP-8` smoke before closing `done`. |

## 3. Three Recorded Alternatives (from `#6098/8096014400`, per `#6098/8096060525`)

Recorded here in the same diff for single-pass owner selection (no second author, no separate PR):

| Plan | Primary proposal (this diff) | Alternative disposition | Key invariant preserved in both |
| --- | --- | --- | --- |
| **34** | **Pause** (custodian `portable-generation-orchestrator`) | **Carry → R19 `portable-generation` (held)** | Remains strictly gated on separate written owner spend GO (`34 D2`, `MS2`/`MS3`); zero spend authorized. |
| **66** | **Pause** (custodian `steerable-motion-orchestrator` via `67/R`) | **Carry `66/R` → R19 `steerable-motion` (held on `67/R`)** *(R19 Lead technical recommendation `#5140/8096297602`)* | Outstanding closing review `66/R` stays linked to `67/R` (not falsely marked `done`). *(Note: pausing 66 is tooling-safe and adds `[Plan 66]` to `strategy.md` `0.3` unallocated; selecting the alternative carrying `66/R` alongside `67` keeps `strategy.md` unchanged and keeps `66/R` co-located with `67/R`.)* |
| **138** | **Carry** Remotion clip-copy only → R19 `timeline-integration` *(Option b **APPROVED** by owner `#6098/8107586180`, `#4449/8107585236`; `#6179` as a whole stays unmerged pending remaining 15 plans)* | *(Superseded by owner Option b approval `#6098/8107586180`)* | All 34 checked R18 rows remain closed/landed on `release/18/main`; TF-4 + Remotion half of TF-3 recorded unsupported on frozen R18; only Remotion clip-copy support + real-identity recipe (`R19-CC1`) carry behind Plan 128 + Plan 125/`EA-2f`. |
