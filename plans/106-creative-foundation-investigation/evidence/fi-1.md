# FI-1 — Pin shipped/candidate sources and select trace journeys

[Task index](../tasks.md) · [Investigation brief](../investigation.md) · [Inputs](../inputs.md) · [Plan 100](../../100-language-independent-foundation/plan.md)

**Row:** `106 FI-1` (route `N`, no dependencies). **Deliverable:** the exact source tuple, the source-vs-installed distinction, the actual trace inputs, the existing plan overlap and the authorized proof limits that every later lane (`FI-2…FI-8`) and Plan 100 `NF-1` consumes.

**Authority (read-only).** Owner go recorded 20 Dec 2026 in [the lane brief](../../../releases/19/briefs/timeline-integration.md); Dev-only read-only source/authority trace with **no authorization step**. No product change, probe, GPU, paid provider, test execution or migration was performed to produce this record. Nothing here is a run pin for product work; the product repositories stay read-only.

## 1. R19 candidate tuple (the run pins this lane works against)

Verified read-only on 20 Dec 2026 from the base branches, not from a working tree copy:

| Repository | Branch | Commit |
| --- | --- | --- |
| `banodoco/astrid-runtime` | `release/19/main` | `889a4159bb84699a6be51a7e886291446d3bb938` |
| `banodoco/astrid-agent` | `release/19/main` | `895d76957cac23c8628673cfc33094444d6bb571` |
| `banodoco/astrid-app` | `release/19/main` | `857acedc05305576a2d998579e697004e46068ee` |
| `banodoco/astrid-dev` | `main` | `f48ce7612a632b2dff5c5ea1fe2879e0aab454f7` |
| Otto (pinned dependency) | `otto.toml` | `d0eb3775714513accd155825ba89aaab6acbc8ee` |

Notes that matter to the lanes:

- `banodoco/astrid-dev` has **no `release/19/main` branch**; astrid-dev records and evidence PRs target `main`, and this plan's `tasks.md`/`inputs.md` live on `main`. Only the three product repositories carry a `release/19/*` line.
- All three product `release/19/main` tips are still the **Release 18 forward-merge heads** (`Release 18: merge Release 17 forward` / `release/18/lead-proof-*` / `release/18/lead-ci-rep-*`). No Release 19 product commit has landed: the R19 read-only gate has produced no product write, as the brief requires.
- The candidate is therefore **identical to Release 18's integration line** for the investigated path. Any FI-2…FI-8 finding stated against these SHAs is a finding about the R18-era product, which is the correct subject for an R19 read-only trace.

## 2. Planning baseline vs run pin (source-vs-installed, first cut)

The investigation's earlier observations are **not** run pins ([inputs § Source identities](../inputs.md)). Recorded 26 November 2026 and reused only as prior art:

| Repository | Planning observation (26 Nov 2026) | R19 candidate (§1) |
| --- | --- | --- |
| runtime | `686ca695469bda48cd40a70824c4ccef2a137284` | `889a4159…` |
| agent | `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5` | `895d7695…` |
| app | `cc1d48f016fde55ad6b0609c619d8a4bcec56823` | `857acedc…` |
| dev | `97d6fbe7142168363446c52ed459e6bfb5e3aff9` | `f48ce761…` |

Each lane must **re-resolve paths, symbols and line ranges against the §1 SHAs**, not against the 26 November reading; the investigation brief already warns that any line numbers will have moved.

## 3. Contract and provenance identity (grounds "what actually ships together")

The candidate tuple is not three independent heads: the agent carries a **content-addressed lock of the runtime contract**, so the runtime↔agent seam is pinned by digest, not by hope.

- `astrid-agent@895d7695` `runtime.lock.json` maps runtime sources into the agent tree by `sha256`, for example `astrid/core/timeline/schema/timeline-config.schema.json ← contract/schemas/timeline-config.schema.json` (`sha256:599f6fc2…`) and the runtime client / conformance response fixtures (`commit_conflict_409.json`, `events_page_1_200.json`, …). The lock is the exact "what the agent believes the runtime contract is" statement and is the first thing any lane that crosses runtime↔agent must check.
- `astrid-runtime@889a4159` carries the canonical schema set under `contract/schemas/` (`document.json`, `edit-command.json`, `envelope.json`, `event.json`, `app-state.json`, `project.json`, `media-relation.json`, `generation.json`, …) and the cross-product conformance fixtures under `conformance/` (`second-client-core-v1.yaml`, `fake-second-product.ts`, `typescript/`, `responses/`). These are the shared-contract subjects for `FI-2` (identities/operations) and Plan 100 `NF-2` (black-box reference and negative cases).
- `astrid-app@857acedc` exposes the public SDK surface under `src/sdk/` (`context.ts`, `manifest.ts`, `capabilities.ts`, `commands.ts`, `contracts.ts`, `core/`, plus its own `boundary.test.ts`, `extension-security-boundary.test.ts`, `dispose.test.ts`) — the subject for `FI-3` (view replaceability) and `FI-6` (extension execution/trust).
- `astrid-agent@895d7695` carries the pack declaration schema at `astrid/core/pack/schemas/v3/pack.json` — the subject for `FI-4` (one contribution declaration).
- `banodoco/astrid-pinokio` is the Pinokio **host** repository (the name is `banodoco/astrid-pinokio`, not `banodoco/pinokio`). Its `main` resolved read-only to `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` on 21 Dec 2026, and `pinokio.js:11-23` exposes the lifecycle entries. This is a **source-access correction** (R1.9): an earlier record named the wrong repository and reported a refusal for it. It is not verification of an installed Pinokio version.

## 4. Source vs installed — method and honest limit

"Shipped", "installed" and "candidate" are three different things and this record separates them explicitly rather than conflating them (the investigation brief's first instruction):

- **Candidate** = the §1 branch heads. Verified here by direct ref read.
- **Shipped / installed** = the tuple a creator's machine actually runs, which is the last **qualified** release plus whatever the installer/updater resolved. **This record does not claim the installed deployment.** R1.9 correction: the Release 17/18 **qualification record is not absent** — the FI-1 Dev pin already includes `releases/17.md:136,394,398-403,710-723` and its linked qualification records. What is unverified is only the *machine's installed/deployed state*, a product-environment step outside the read-only gate; it is named as an **evidence deficit with a proposed oracle** (§7), not asserted.

The only installed-facing fact this host can state as verified: the agent's `runtime.lock.json` digest pins bind the runtime contract the agent accepts, so a runtime whose `contract/` files hash differently from the lock is a mismatch the loader can detect — the seam is **verifiable** even though the installed deployment is not verified here.

The published/frozen and candidate identities are separately recorded at the pins (R1.9). The **frozen App manifest** at `7ca231ebc348ee0a6ffa24c05fffb2e2876bd4d7` reproduces SHA-256 `2a6fb67fd502db31002818640fe8e8f6e55e8233dfd62475399cbd42b50824f3`; the **candidate manifest** has SHA-256 `36c94a41850dd2ea30823f4881b31a11aff0bca5b0553f99ebe6ecac900bae19`. Their parsed difference is `source.sha`, **not** the advertised product tuple. The Release 17 record distinguishes the App **metadata parent** from the **built App source**, so "published/frozen tuple", "App metadata parent", "built App source", "advertised candidate manifest" and "candidate source heads" are five separate identities, all readable here; only the actual installed/deployed state is unknown.

## 5. Trace inputs — the journeys the lanes run

Each lane traces an intent from a public entrypoint to an observed result, on the §1 SHAs. FI-1 selects the entrypoints; the lanes own their findings.

| Lane | Card | Public entrypoint (at the §1 pin) | Runtime/Agent/App seam |
| --- | --- | --- | --- |
| A | `FI-2` | UI trim / SDK-CLI trim | runtime `contract/schemas/document.json`, canonical SQLite schema, timeline commit provider/port/store; app dataProvider, operationHost; agent SDK timeline + authoring rules |
| B | `FI-3` | installed whole-tool / extension slot | app `src/sdk/context.ts`, `manifest.ts`, `core/`, contribution kinds, `TimelineEditorShellCore` |
| C | `FI-4` | one built-in op, one pack backend action, one session tool | agent `pack/schemas/v3/pack.json`, `agent_index`, registry/loader, MCP server, CLI/SDK schemas; app extension manifest |
| D | `FI-5` | open/bind/arrange/focus with explicit target | app extension-state repo, IndexedDB/provider variants, stores, commitOutbox; agent project config; runtime documents/app-state/selections |
| E | `FI-6` | source edit → compile → admit → mount → hot update | app trust/security, extension loader, dynamic registry, activation lifecycle; agent pack install/permissions; Plan 15/78 |
| F | `FI-7` | custom element + 3D scene → preview and offline render | agent `core/rendering/contracts.py`, Remotion runtime, rendering schemas; app preview/playback/asset adapters; runtime CAS |
| G | `FI-8` | same task local vs remote worker; install/lifecycle | app bootstrap/launcher; agent installer/lifecycle bridge; runtime bootstrap/daemon/door; **Pinokio blocked (§3)** |

`FI-9` (independent-tool + second-domain witness design) consumes A–G and is not a trace input itself; `FI-10` reconciles.

### 5.1 Focused test/fixture/command index (R1.14)

The `tasks.md` test-inventory line asks FI-1 for actual focused test names, source revisions and proposed commands. This index names the existing fixtures the lanes read; **none was executed** (§7). "Reason not run" is the same throughout: the R19 gate authorises no product test or probe.

| Area | Test / fixture | Revision | Proposed command | Expected result | Reason not run |
| --- | --- | --- | --- | --- | --- |
| Runtime commit | `conformance/second-client-core-v1.yaml`, `conformance/fake-second-product.ts` | `889a4159` | `npx tsx conformance/fake-second-product.ts` | neutral second-client core paths pass; the commit path is **not** exercised | read-only gate |
| Agent commit provider | `tests/sdk/test_timeline_commit_provider_runtime.py`, `tests/editing_conformance/` | `895d7695` | `pytest tests/sdk/test_timeline_commit_provider_runtime.py tests/editing_conformance` | the provider contract holds against the Runtime port | read-only gate |
| Agent grants | `tests/test_user_grants.py` | `895d7695` | `pytest tests/test_user_grants.py` | grant-ledger service behaviour (no HTTP route; FI-6 §3.2) | read-only gate |
| Agent rendering | `tests/core/rendering/test_remotion_package_pin.py`, `tests/packs/rendering/test_managed_timeline_render.py` | `895d7695` | `pytest tests/core/rendering/test_remotion_package_pin.py tests/packs/rendering/test_managed_timeline_render.py` | composition-package pin and rendered frames | read-only gate |
| Agent capability sync | `tests/test_capability_matrix_sync.py` | `895d7695` | `pytest tests/test_capability_matrix_sync.py` | census lock and shipped matrix stay byte-equal | read-only gate |
| App SDK boundary | `src/sdk/boundary.test.ts`, `src/sdk/extension-security-boundary.test.ts` | `857acedc` | `npm test -- src/sdk/boundary.test.ts src/sdk/extension-security-boundary.test.ts` | the public surface stays as declared | read-only gate |
| App trim parity | `src/tools/video-editor/commands/clipTrimCapture.test.ts` | `857acedc` | `npm test -- src/tools/video-editor/commands/clipTrimCapture.test.ts` | the frozen App copy matches the Agent source-unit command | read-only gate |
| App import map | `config/vite/extensionImportMap.test.ts` | `857acedc` | `npm test -- config/vite/extensionImportMap.test.ts` | map equals lock and wrapper ordering holds | read-only gate |

Each lane repeats the row it owns in its own evidence file; this index is the pointer, not a result.

## 6. Existing plan overlap (do not re-own)

The lanes must reuse, not duplicate, the owners already recorded:

- **18** — command layer and pack-op semantics (`FI-2`, `FI-4`).
- **35 / 36 / 46 / 63 / 76** — state custody, credential path, client targeting/recovery, dependable save, co-editing (`FI-5`, and as consumers).
- **24 / 41 / 45 / 47 / 78 / 15** — layout/bind/open/focus, agent-managed tools, live custom-element editing, openshell safe execution (`FI-3`, `FI-6`).
- **27 / 69 / 75 / 79 / 80 / 85–89 / 99-proposal** — rendering, saving, measurement, media (`FI-7`).
- **29 / 38 / 62 / 83 / 93 / 94 / 25 / 26 / 32** — process, installation, local/cloud, providers (`FI-8`).
- **100** — the downstream contract/conformance owner; `NF-1` folds FI findings in asynchronously.

## 7. Authorized proof limits and evidence deficits

- **Authorized:** read-only source trace and a written disposition. No product test, benchmark, probe, GPU, paid provider, tracked-product edit, assertion change, sealed-holdout opening, user-project access, arbitrary pack execution or implementation task.
- **Evidence deficits (named, with proposed oracle and reason not run):**
  1. **Installed deployment unverified** (§4). Oracle: on a machine running the installed build, read the resolved runtime/agent/app versions and compare `contract/` file digests against `astrid-agent/runtime.lock.json`. Not run: no installed deployment on this read-only host, and starting one is a product-environment step outside the gate. The Windows/Linux **qualification evidence is not a deficit** — it is in the Dev pin (R1.9; `releases/17.md:136,394,398-403,710-723`), with its Linux-only proof and native-machine waivers recorded there.
  2. **Pinokio host source identity** (§3). The repository is `banodoco/astrid-pinokio` (not `banodoco/pinokio`); its `main` resolved read-only to `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` (`pinokio.js:11-23`). Oracle for anything beyond source identity: the installed Pinokio version on a real machine. Not run: only source identity was resolved, not an installed version (R1.9).
  3. **Actual installed/deployed tuple** for the shipped release. Oracle: the installed tree plus `node scripts/installer/pin.mjs --check`. Not run: this host has no installed build. The Release 17 qualification record **is** available (R1.9), so this is an installed-environment step, not a missing document.
- **Do not infer** GPU, platform or security support from source or CPU fixture results. A large file, many registries, multiple representations or an internal import are clues, not by themselves defects.

## 8. Handoff

- **To `FI-2…FI-8`:** trace against §1 SHAs; use §5 entrypoints; re-check every line range (the 26 Nov reading moved); obey §7 limits; report deficits in the §7 style.
- **To Plan 100 `NF-1`:** §1 tuple + §3 lock digests are the source pin the contract draft cites; no finding needs to wait on an FI lane.
- **To the orchestrator:** `FI-1` completeness is the source tuple (§1), the source-vs-installed separation (§2/§4), the trace inputs (§5), the overlap (§6) and the limits (§7).

## R1 corrections

R round 1 review (verdict HOLD, reviewer `plan-106-reviewer`, 21 Dec 2026): https://github.com/banodoco/astrid-dev/issues/5230#issuecomment-7903854719. Corrections to this record, each answering one finding:

1. **R1.9 — shipped/installed conflation and the "missing" qualification record.** §4 and §7 previously ran "shipped" and "installed" together and said the Release 17/18 qualification record was absent. Corrected: the FI-1 Dev pin already includes `releases/17.md:136,394,398-403,710-723` and its linked qualification records (Linux-only proof, native-machine waivers). The frozen App manifest at `7ca231ebc348ee0a6ffa24c05fffb2e2876bd4d7` reproduces SHA-256 `2a6fb67fd502db31002818640fe8e8f6e55e8233dfd62475399cbd42b50824f3`, and the candidate manifest SHA-256 `36c94a41850dd2ea30823f4881b31a11aff0bca5b0553f99ebe6ecac900bae19`; their parsed difference is `source.sha`, not the product tuple. Published/frozen tuple, App metadata parent, built App source, advertised candidate manifest and candidate source heads are now recorded separately (§4); only the machine's installed/deployed state is unknown. The Pinokio repository is `banodoco/astrid-pinokio` (`main` `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb`, `pinokio.js:11-23`), not `banodoco/pinokio`.
2. **R1.14 — focused test inventory.** §5.1 now carries the test/fixture/command index (repository SHA, proposed command, expected result, reason not run) that the `tasks.md` test-inventory line asked FI-1 to provide. It is an index of existing fixtures, not a result.
