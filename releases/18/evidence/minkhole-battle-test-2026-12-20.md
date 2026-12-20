# Minkhole R18 battle-test — friction ledger and issue routing

20 December 2026 · [Release 18](../../18.md) · [Plan 135](../../../plans/135-release-18-friction-sweep/plan.md) · [Plan 38](../../../plans/38-one-process-identity/plan.md) · [Plan 136](../../../plans/136-shot-windows-and-sound/plan.md) · [Plan 146](../../../plans/146-deployment-pin-registry-and-dogfood-gate/plan.md)

**Verdict: recorded.** A read-only end-to-end battle-test of Release 18 (source install → import `Minkhole-Explainer-R22d.astrid` → HiveMind research → Modal L40S ACE Music Flash covers → Remotion render/assemble) produced **32 distinct observations**. Every observation is classified, given one primary home, and — where it needs a change — filed as an issue with the check that closes it. No deploys, no paid GPU calls and no repository writes were made by the test itself; this record and its referrals are the only writes.

**Live baseline:** `banodoco/astrid-dev` `main` @ `7e4074346902eba9cd21bd7adc4e3cf8015c347b` (2026-12-20T18:17Z) read for this record; evidence pack compiled from `banodoco/astrid-dev` `main` @ `78aa06c9…` (17:35Z) and `banodoco/otto` `main` @ `c1d7b146…`.

## Scope split — the 32 observations

| Class | IDs | Count | Meaning |
| --- | --- | --- | --- |
| Product / behavioural (astrid surfaces) | `F1–F20` | 20 | R18 install, pack-host registration, `cloud_tools`, overlays, generation CLIs, timeline naming, creative outputs |
| Host / infra (EC2 worker `i-09a7e0ff309b28d3c`) | `H1–H8` | 8 | `omp-job`, `omp-vertex`, fleet lease, SSM/IAM, orphan processes |
| Net-new pre-flight / blocker items | `P2`, `P3`, `B2`, `B9` | 4 | HiveMind search; OMP routing; host-only paid-call approval; import-first workflow verb |
| **Total distinct** | | **32** | |
| Non-bug design boundaries (deliberate) | `B2`, `H6/P7`, `F16/B3`, `F18/B12`, `B9` | 5 | Host-approved paid calls; single-op-per-host lease; 600 s machine ceiling; 2 GiB payload cap; import-first verb |
| Post-32 findings | `H3-F1` (refuted), `H2-F1 ≡ H3-F2`, `H3-DSML` (external) | 3 | SheetSage2 `use_abc=false` (**not a bug**); cover duration-fit; OMP auto-thinking DSML fallback |

**Alias discipline (no double-counting):** `P1≡F8`, `P4≡H1`, `P5≡H2`, `P6≡H5`, `P7≡H6`; `B1≡F10`, `B3≡F16`, `B4≡B11≡F12`, `B5≡F17`, `B6≡F15b`, `B7≡F14`, `B8≡F11`, `B10≡F13`, `B12≡F18`. Only `P2`, `P3`, `B2` and `B9` are net-new. `H2-F1` and `H3-F2` name the same duration-fit finding. Count: `F1–F20` (20) + `H1–H8` (8) + `P2`,`P3` (2) + `B2`,`B9` (2) = **32**.

## Full observation ledger

Type: Bug · Structural Gap · Design Boundary · Agent Mistake. Sev: BLOCKER · MAJOR · MINOR · COSMETIC · INFO. **One primary home per row.**

| ID | Type | Sev / status | Home | Proof gate that closes it |
| --- | --- | --- | --- | --- |
| `F1` | Bug | BLOCKER (fixed in place) | `astrid-dev` `main` — `env/dev/venv.sh`, `env/install.sh` | `env/install.sh` completes the `skills` stage on clean Ubuntu 24.04 (`UV_VENV_SEED=1` + seeded `pip`) |
| `F2` | Bug | BLOCKER (fixed in place) | `astrid-agent` — `cloud_tools/cli.py`, `modal_worker.py`, `pyproject.toml` | `astrid cloud_tools --help` exits 0 with no `modal` installed and reaches the graceful refusal |
| `F3` | Structural Gap | BLOCKER (fixed) | `astrid-dev` `env/install.sh` (existing `astrid-runtime workspace create/up` + valid profile) | scripted workspace + valid `source-profiles/astrid.json`; `status`/`timelines` pass |
| `F4` | Bug | MINOR | Plan 135 (conditional intake) — `astrid-agent` `astrid/core/auth.py:39-60` | `astrid auth status` resolves a real launcher on a source install without breaking installed guidance |
| `F5` | Structural Gap | BLOCKER (fixed) | `astrid-dev` `env/dev/releases.py` — dynamic `runtime.lock.json` resolution | pin mode matches the pin (`b34b4e1b…`); ahead-of-Agent checkout preserved and mismatch reported |
| `F6` | Structural Gap | MINOR | Plan 38 (referral) — `astrid-runtime` / `astrid-agent` port + discovery | **rediscovery after restart + bounded first call** (not fixed/stable ports) |
| `F7` | Bug (label/warn) | COSMETIC | Plan 135 (conditional intake) — `astrid-agent` `core/generation/cli.py`, `pyproject.toml` | label reads "Release 18"; packaging warning handled or `Cause`-routed as its own row |
| `F8` | Bug | BLOCKER (fixed in place) | otto `deploy/aws/image/image.toml` | real `git lfs ls-files` hydration; `checkpoint.py` accepts `.astrid`; no `.gitattributes` edit without a demonstrated defect |
| `F9` | Bug / UX | MINOR | `astrid-marketing` (R22d rename) + `astrid-app` (rename-on-import) | R22d slug/name correct; rename-on-import works |
| `F10` | Bug | BLOCKER (operator pin) | Plan 146 (sole release-grade owner); R18 provides request/refusal path only | priced `--dry-run` succeeds; live proof under Plan 34 |
| `F11/B8` | Bug (security-adjacent) | MINOR | `astrid-agent` — `packs/cloud_tools/cli.py`, `core/util/credentials_scope.py` | CLI honours `astrid.env`; `modal` in `_PROVIDER_ENV`; no cross-provider leakage |
| `F12/B4/B11` | Structural Gap | MINOR | Plan 146 (proposed scope) | raw JSON resolves via trusted template metadata or an explicit unresolved refusal — never filename-inferred hashes |
| `F13/B10` | Bug | COSMETIC | Plan 135 (conditional intake) — `astrid-agent` `core/generation/cli.py` | `astrid generate audio --help` placement text matches accepted values (incl. `modal`) |
| `F14/B7` | Bug | MINOR | Plan 146 (held; proposed scope) — `modal_worker.py:275-285`, `packs/runpod/pins.json` | image rev equals the `recipe.linux-cu130.json` pin; automatic re-pin |
| `F15a` | Bug | MINOR (fixed in place) | `astrid-agent` `overlay.py:67-68` | `audio_encoders` root addressable; rejected roots still reject |
| `F15b/B6` | Bug | MINOR (open) | Plan 146 (proposed scope) — `overlay.py:67-68` | `hunyuan_foley/` directory addressable |
| `F16/B3` | Design Boundary | MINOR | Non-bug (documented); >600 s path owned by Plans 105/34 | 600 s machine ceiling documented |
| `F17/B5` | Bug (scope/pin) | BLOCKER-for-target | Plan 146 (proposed scope); operator dedicated-app pin is never merged | dedicated app runs ACE Music Flash nodes; shared recipe gated at Plan 146 |
| `F18/B12` | Design Boundary | INFO | Non-bug (documented) — `packs/cloud_tools/transfer.py` (`TransferLimits`) | 2 GiB cap documented; large inputs by reference |
| `F19` | Agent Mistake | MAJOR (fixed) | creative-work brief/skill pre-spend checklist | pre-spend target-clip check (clip id, frames, media sha256) |
| `F20` | Agent Mistake | MAJOR (fixed) | creative-work brief/skill pre-spend checklist | invariant diff — only declared sweep axes vary |
| `H1` | Bug | BLOCKER (fixed in place) | otto `~/.local/bin/omp-job:69` (`OMP_JOB_TIMEOUT_S`) | `--minutes` budget honoured end-to-end (driver → setup → worker); short and >1800 s tested |
| `H2` | Bug | BLOCKER (fixed in place) | otto `~/.local/bin/omp-job:70-77` | `$OMP_OUT` uploaded on `TimeoutExpired` **and** non-zero exit; original exit status preserved |
| `H3` | Bug | MAJOR | otto `#422` (`#426` + `#609`) | classified exit codes + redacted diagnostics; safe serial resume (a session, not exactly-once spend) |
| `H4` | Bug | MAJOR (fixed in place) | otto `#422` (`#427`) | no PPID-1 orphans after job death (cgroup/systemd reaping) |
| `H5` | Bug | MAJOR | otto `#422` (`#429` + `cost-accounting`) | in-process Vertex refresh, or an explicit session-lifetime contract; interim ≤55 min fresh-mint segments |
| `H6/P7` | Design Boundary | MAJOR | Non-bug (documented) — otto `deploy/aws/driver/dedication.py` (`DedicationRefused`) | single-op-per-host exclusive lease documented |
| `H7` | Bug / Gap | MINOR | otto `#422` (`#426`) — explicit acceptance criterion | guaranteed live mid-run checkpoint/output visibility |
| `H8` | Bug (IAM gap) | MAJOR | otto `#422` (`#428`) — explicit acceptance criterion | authorized read-only diagnostics without broad SSM grants / no IAM expansion |
| `P2` | Bug | BLOCKER | `banodoco/hivemind#3` (kept separate from `astrid-dev#768`) | snippet-only `hivemind_public_search`; hydrate after the limit; distinct `0-hit`/`57014`/`42P01` |
| `P3` | Bug | MAJOR | otto `otto/runtime/routing.py` (`sync-omp`) | `modelRoles` provisioned on the EC2 worker; worker-local `--check` clean |
| `B2` | Design Boundary | hard | Non-bug (documented) — `machine.py` `PaidCallIssuer` | programmatic host-approval flow documented; no CLI verb; host-only; `fixes[].then_argv` retained |
| `B9` | Design Boundary | low | Non-bug (documented) — `core/generation/cli.py` verb surface | import-first workflow documented |

Post-32 findings, accounted for but not in the 32: `H3-F1` (**refuted** — `use_abc=false` means "consume the wired ABC", so the ABC *is* consumed; not a bug), `H2-F1 ≡ H3-F2` (duration-fit, referred to Plan 136), `H3-DSML` (**external** — OMP harness `auto-thinking` DSML handling).

## Filed issues — exact cross-repository links

All Astrid observations below reach a tracked issue; the routing follows one primary home per observation, no second convention beside an existing one.

| ID(s) | Repository | Issue |
| --- | --- | --- |
| `F2` | `banodoco/astrid-dev` | [#5282](https://github.com/banodoco/astrid-dev/issues/5282) — `cloud_tools` CLI crashes with `ModuleNotFoundError` when the optional `modal` SDK is absent |
| `F11/B8` | `banodoco/astrid-dev` | [#5283](https://github.com/banodoco/astrid-dev/issues/5283) — `astrid cloud_tools status` ignores shared `astrid.env` (CLI vs host credential parity) |
| `F15a` | `banodoco/astrid-dev` | [#5284](https://github.com/banodoco/astrid-dev/issues/5284) — `cloud_tools` overlay `MODEL_ROOTS` omits `audio_encoders` |
| `F4` | `banodoco/astrid-dev` | [#5285](https://github.com/banodoco/astrid-dev/issues/5285) — `astrid auth status` prints a nonexistent `~/.local/share/astrid/run-astrid` path in source installs |
| `F7` | `banodoco/astrid-dev` | [#5286](https://github.com/banodoco/astrid-dev/issues/5286) — `astrid generate targets` prints a stale "Release 16" label on Release 18 |
| `F13/B10` | `banodoco/astrid-dev` | [#5287](https://github.com/banodoco/astrid-dev/issues/5287) — `astrid generate audio --help` placement text omits `modal` |
| `F1/F3/F5` | `banodoco/astrid-dev` | [#5288](https://github.com/banodoco/astrid-dev/issues/5288) — multi-repo source bootstrap fails on clean Ubuntu 24.04 (`uv pip` seed, missing Runtime profile/workspace, `runtime.lock.json` mismatch) |
| `F6` | `banodoco/astrid-dev` (plan:38) | [#5289](https://github.com/banodoco/astrid-dev/issues/5289) — Runtime pack-host rediscovery after restart and first-call discovery race |
| `H2-F1/H3-F2` | `banodoco/astrid-dev` (plan:136) | [#5290](https://github.com/banodoco/astrid-dev/issues/5290) — fit generated music cover duration to the exact timeline clip window at assembly (Minkhole 25 s/30 s vs 23.542 s) |
| `F12/F14/F15b/F17` | `banodoco/astrid-dev` | [#5291](https://github.com/banodoco/astrid-dev/issues/5291) — Plan 146 proposed scope: raw ComfyUI workflow metadata resolution, VibeComfy pin parity, `hunyuan_foley` root, shared-recipe ComfyUI ≥0.49 engine lifecycle |
| `F9` | `banodoco/astrid-app` | [#478](https://github.com/banodoco/astrid-app/issues/478) — allow renaming imported `.astrid` timelines on import (Minkhole R22d inherits stale R20 Flight name) |
| `H1/H2/F8/P3/H3/H4/H5/H7/H8` | `banodoco/otto` | [#646](https://github.com/banodoco/otto/issues/646) — AWS EC2 managed worker lifecycle gaps (refs `#422`–`#429`, `cost-accounting`) |
| `P2` | `banodoco/hivemind` | [#3](https://github.com/banodoco/hivemind/issues/3) (comment [7892250516](https://github.com/banodoco/hivemind/issues/3#issuecomment-7892250516)) — live `42P01`/`57014` vs a 0-hit distinct-error taxonomy for `hivemind_public_search` |

Four `astrid-dev` observations (`F2`, `F11/B8`, `F15a` product fixes plus bootstrap `F1/F3/F5`) were additionally submitted through the [release-contribution workflow](../../../agent/shared/workstreams/release-contribution.md) on the Release 18 Lead board [#4341](https://github.com/banodoco/astrid-dev/issues/4341) for placement; `F2/F11/F15a` are the three merge candidates gated on Plan 133 ownership being checked first.

## Independent review sign-off

Two independent end-state reviews were folded into the routing before filing. Both pass.

- **Opus (`opus-taste`) — logic / coherence: COHERENT.** The run kit no longer conflates a workspace deployment/price with release custody; the ledger has one primary home per observation and the alias ledger closes at exactly 32; the registry/forward-join and the Otto source-vs-S3 splits remove the prior "two owners" and "in-place edit" contradictions; the sequencing matches the live rails and the `R209(5)` quarantine.
- **Astra (`astra`, Stage D) — engineering & process: ACCEPT.** All seven findings (five blocking, two non-blocking) are incorporated — (1) split the run kit from release custody; (2) registry single-writer plus an explicit one-way `release/18/main → release/19/main` forward join recording consumed SHAs; (3) canary bootstrap that preserves ahead-of-Agent checkouts; (4) separate Otto source / deployment / continuation safety, with an interim ≤55 min fresh-mint Vertex segment cap; (5) Plan 135 conditional intake; (6) keep Plan 38 and Plan 136 as referrals; (7) keep `P2` with `hivemind#3`, separate from `astrid-dev#768`.

## Routing summary

- **Plan 135 (fixes lane):** `F4`, `F7`, `F13/B10` — conditional intake (triage/manager acceptance + independent red-first hosted regression each). `astrid-dev#768` is already landed on `release/18/plan-135` (`A768`) and is not reopened.
- **Plan 38:** `F6` — contract question, bounded rediscovery after restart.
- **Plan 136:** `H2-F1 ≡ H3-F2` — fit at assembly against the 23.542 s `room-to-sky` window (track A5, frames 2611–3176), without shifting the score or other uses.
- **Plan 146 (R19, sole registry owner):** `F10`, `F12`, `F14`, `F15b`, `F17` — proposed scope, gated on Plan 133 `M7a`/`M9` and the one-way forward join.
- **`astrid-app` / `astrid-marketing`:** `F9`.
- **otto fleet ops:** `H1`, `H2`, `H3`, `H4`, `H5`, `H7`, `H8`, `P3`, `F8`.
- **hivemind:** `P2`.
- **Design boundaries (no change):** `B2`, `B9`, `F16/B3`, `F18/B12`, `H6/P7`.

## References

- [Release 18](../../18.md) · [Release 18 issue triage](scoping/2026-12-12-issue-triage.md) · [Release 18 board handover](board-actions.md)
- [Plan 135](../../../plans/135-release-18-friction-sweep/plan.md) · [Plan 38](../../../plans/38-one-process-identity/plan.md) · [Plan 136](../../../plans/136-shot-windows-and-sound/plan.md) · [Plan 146](../../../plans/146-deployment-pin-registry-and-dogfood-gate/plan.md)
- Release contribution workflow: [agent/shared/workstreams/release-contribution.md](../../../agent/shared/workstreams/release-contribution.md) · Lead board [#4341](https://github.com/banodoco/astrid-dev/issues/4341) · dogfooding umbrella [#5082](https://github.com/banodoco/astrid-dev/issues/5082)
