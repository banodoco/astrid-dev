# Release 18 Approved Pre-Final 13-Plan Split (5 Carry + 34 D2 + 7 Pause)

**Owner approval:** [`#6098/8127783753`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127783753) §4 (27 Dec 2026 18:46Z, `@peteromallet`), approving the `#6179` split after Plans `125`, `126`, and `138` (Option b) already landed via `#6253`.
**Supersedes:** unmerged Draft proposal `#6179` (`PROPOSAL ONLY — DO NOT MERGE`, which overlapped already-landed `#6253`).
**Parallel R19 Lead verification:** [`#5140/8096297602`](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8096297602) (`release-19-lead`). Lane dispatcher lists remain untouched until each receiving orchestrator runs canonical `plan claim`.

## 1. Five Carries to Release 19 (`active`, held on prerequisites)

| Plan | Residual rows preserved | R19 receiving lane | Accountable refs & prerequisites (held until met) |
| --- | --- | --- | --- |
| **67** | `CS-T1`, `CS-13`, `CS-15`, `R` (`0/1`, combined `66/68/70/67`) | `steerable-motion` | Preserves `astrid-agent` `release/18/plan-67@03cf5ea11f` (21 unlanded commits). Transfer `CS-T1` holder from retired `h3-orchestrator`; `CS-15` waits on next Runtime `SCHEMA_VERSION` bump. |
| **87** | `87-I9`, `87-03`, `87-05`, `87-06` | `fixes` (**held**) | Incorporates `#4423/8095808710`, `#4423/8095973187`, and `#5181/8128051866`. Preserves `release/18/plan-87` (`agent@a351cf5e51`, `app@c763e94043`, `dev@a6bc57d4eb`; `task/87/87-I9@0a0cfcbebc`; `astrid-runtime` not yet cut). **Held** behind Plan 38 Agent landing (`38-06`/`38-07`/`38-LAND`), authorized quiet Linux `>=35 GiB` venue for `87-06` (D2), and `astrid-runtime` branch cut. |
| **90** | `WS-3T`, `WS-12`, `WS-16`, `TR-1`, `UP-1`, `R-WS16`, `R-WS16.1..7` (HOLD `d5ff2f05`), `RS1.5-B`, `WS-3-REF`, `WS-3d-REST`, `WS-3v-PORT`, `WS-3v-WIN` | `fixes` | Held pending R19 intake & blocking `R-WS16.1..7` rework on `d5ff2f05`; `TR-1` pairs with Plan 35 `S35-4`; `WS-3T`/`WS-3v-WIN` tester/owner-gated. Plan 56 stays `paused` (`LE-15` landed in `astrid-agent#590`). |
| **116** | `P1-C1`, `P1-C2`, `P1-C3` | `steerable-motion` | Held behind Plan 38 Agent landing (`P1-C1`/`P1-C3`) & RunPod pack writer release (`P1-C2`). Preserves `VibeComfy` `release/18/plan-116@dcedfdeb39`. |
| **121** | `R1.1`, `R1.5` (`R` `1/1` HOLD) | `fixes` | Held behind Plan 38 `38-R18` Agent re-vendor (`R1.1`) & installed Q5 comparator venue (`R1.5`). Preserves `astrid-agent@5c51d3a76f` & `astrid-runtime@71385655b2`. |

*(Previously carried via `#6253`: Plans **125**, **126**, and **138** Option (b) — confirmed in `#6098/8127783753`.)*

## 2. Plan 34 D2 + Seven Pauses (`Status: paused`, named custodians & restart conditions)

| Plan | Preserved open rows / limits | Named custodian | Exact restart condition |
| --- | --- | --- | --- |
| **34** *(D2)* | `MS2`, `MS3`, `Q3`, `R` (`0/1`) | `portable-generation-orchestrator` (`#4080` / `#4086`) | Live spend caps routed to R19 `$0` evidence planning (`#6098/8109847425`, `#6098/8127783753`); restarts only on written owner spend GO (`MS2` <=$2 / `MS3` <=$5), pinned candidate, and `133/M7a`+`M8`. |
| **66** | `R` only (`0/1`, linked to `Plan 67/R`; 76/76 code rows landed via `#811`) | `steerable-motion-orchestrator` (`#4869`, via `67/R`) | `Plan 67` open rows (`CS-T1`, `CS-13`, `CS-15`) cleared in R19 so combined H3 closing review `67/R` (`66/68/70/67`) runs. |
| **79** | `LM-6` (`task/79/LM-6@2d71dc77`), `R` (`0/1`; `LM-4` landed `#418`) | `fixes-orchestrator` (`#4423`) | Owner-authorized quiet Linux real-stack venue on frozen installed tuple (`<256 MiB` RSS gate) for `LM-6`, then fresh `R`. |
| **93** | `CD-5` (`#1952`), `CD-0L` (`#2414`), `R` (`1/1` incomplete; `release/18/plan-93` preserved) | `fixes-orchestrator` (`#4423`) | Served/tester release build + owner tester handoff on `#2414`/`#1952` with a real Windows ComfyUI Desktop host. |
| **94** | `94-G`, `94-P` (`ER-P1`; paid RunPod disabled & unadvertised) | `fixes-orchestrator` (`#4423`) | `90/WS-16` landing (for `94-G`); Plan 36 + Plan 35 `S35-4c` + Plan 38 `38-11..13` + explicit owner paid-route GO (for `94-P`). |
| **118** | `RC-9` only (owner-run real scene; 33/33 code/review rows landed via `RC-8`) | `@peteromallet` (tracked by `steerable-motion-orchestrator` `#4869`) | Owner-scheduled real-scene proving run on an installed release build (`RC-9`; Lead/workers forbidden to dispatch or infer from CPU). |
| **124** | Historical R17 qualification archive (`QP-1`, `QP-4 [~]`, `QJ-3..5 [-]`, `Q7-A/B [-]`, `QJ-1`, `QG-4`, `QG-6`; `QG-8` landed R18) | `release-18-lead` / `astrid-initiative-lead` (`#5476`) | None for R17 (historical record preserved intact; unrun cases tracked in subsequent release qualification). |
| **127** | Live-proof `claims left` on `DP-7` & `DP-8` (all 24/24 Dev rows `[x]` merged `#5482`/`#5481`) | `fixes-orchestrator` (`#4423`) / Chairman (`peteromallet/2nd-Renaissance-Man#1`) | Named session runs live `DP-7` Modal/GLM smoke + Chairman/owner records disposition/retirement of retired Claude Cloud `DP-8` smoke before closing `done`. |
