# AOT-1 - Pin the Astrid integration candidate

[Task index](../tasks.md) | [Plan](../plan.md) | [Inputs](../inputs.md) | [Candidate contract](../integration.md) | [Authoring journeys](../authoring.md) | [Lane brief](../../../releases/19/briefs/timeline-integration.md)

**Row:** `130 AOT-1` (route `N`, depends on Plan 129 `OCD-12` + the exact product baseline). **Deliverable:** the single integration candidate - release base branches, App/Agent/Runtime identity, schema artifacts, renderer ids, installed/declared dependency pins, the active changes in Plans 125/126/128, the shipped behaviour of Plans 18/63/121/131, the consumers and copied project set, and the current operation/render traces - so that a second maintainer can reconstruct one revision and match captured outputs to it.

**Authority (read-only).** Owner go recorded 20 Dec 2026 in [the lane brief](../../../releases/19/briefs/timeline-integration.md); Dev-only read-only source/authority trace with **no authorization step**. `$0`. No product change, probe, build, product test, GPU, paid provider or migration was performed. Every path, symbol and line below was **re-resolved at the section 1 SHAs**, not against earlier planning snapshots. Verification was read-only: `curl` against `raw.githubusercontent.com` and `api.github.com`, then blobless `git` clones (`--filter=blob:none --no-checkout`) of the three product repositories once the unauthenticated Contents API rate limit was exhausted (60 requests/hour; `x-ratelimit-remaining: 0` observed).

---

## 1. Pinned tuple and read locations

| Repository | Branch (read) | Commit (pin) | Transport for content reads |
| --- | --- | --- | --- |
| `banodoco/astrid-runtime` | `release/19/main` | `889a4159bb84699a6be51a7e886291446d3bb938` | `raw.githubusercontent.com` + blobless clone |
| `banodoco/astrid-agent` | `release/19/main` | `895d76957cac23c8628673cfc33094444d6bb571` | `raw.githubusercontent.com` + blobless clone |
| `banodoco/astrid-app` | `release/19/main` | `857acedc05305576a2d998579e697004e46068ee` | `raw.githubusercontent.com` + blobless clone |
| `banodoco/astrid-dev` | `main` | `4cc945391900b11be8af539c8567833b8ec4943b` | local worktree `wt-tick2040` (HEAD == pin) |
| Otto pinned dependency | - (dev-owned pin file) | `d0eb3775714513accd155825ba89aaab6acbc8ee` | none: declared in `astrid-dev` `otto.toml:4` |

**Branch-tip equality.** For all three product repositories the tip read over `https://api.github.com/repos/<owner>/<repo>/branches/release/19/main` equals the pin, and the blobless clone's `git rev-parse HEAD` after `--branch release/19/main` equals the pin (`889a4159…`, `895d7695…`, `857acedc…`). A `git fetch origin <sha>` from the same clone also resolves, so each pin is reachable, not merely a moving tip.

**Read transport caveat.** Directory listings came from `api.github.com/repos/<owner>/<repo>/contents/<dir>?ref=<sha>` until the rate limit was exhausted, then from `git ls-tree -r -l <pin>` on the blobless clones. This is read-only and does not touch the product repositories' write paths. **`pinokio` is OUT OF SCOPE for this host's broker read** and is recorded as an evidence deficit (section 10), not a capability gap.

**Intended but absent branches.** The lane brief (`releases/19/briefs/timeline-integration.md:23`) names the intended row destinations `banodoco/astrid-runtime: release/19/plan-130`, `banodoco/astrid-agent: release/19/plan-130`, `banodoco/astrid-app: release/19/plan-130`, `banodoco/astrid-dev: release/19/plan-130`. **None of these branches exists at the pinned tuple** (deficit D-1). The candidate therefore is the three `release/19/main` tips plus `astrid-dev` `main`; the plan record itself says the same at `plans/130-adopt-open-timeline-format/inputs.md:34` ("No branch has been cut by this placement").

---

## 2. md5-verified file list

Every file whose **content** is cited below, fetched raw at the pin in section 1 and hashed locally. `Bytes` is the fetched byte count; `md5` is `md5sum` of the fetched bytes.

### 2.1 `banodoco/astrid-runtime` @ `889a4159bb84699a6be51a7e886291446d3bb938`

| Repo | Path | Bytes | md5 |
| --- | --- | --- | --- |
| runtime | `pyproject.toml` | 1315 | `208f4e4da3e9711ea8e3c74e186c73b9` |
| runtime | `runtime_protocol/contract_metadata.py` | 3279 | `2c836739f721a08d607bd5af6afb0708` |
| runtime | `runtime_protocol/service.py` | 674348 | `c0a8690a30efe139431c805fcfa92cbc` |
| runtime | `runtime_protocol/cas.py` | 9848 | `3b75f1a1e2ef502d63dbe23f18486c8e` |
| runtime | `runtime_protocol/timeline_commit.py` | 2847 | `98668a46b3d75c6a336f44242c0dad80` |
| runtime | `runtime_protocol/timeline_commit_types.py` | 34122 | `da95968ff4bc9908f51c259471a0c722` |
| runtime | `runtime_protocol/timeline_commit_provider.py` | 3566 | `5461877dae1131c99872c141791d8574` |
| runtime | `runtime_protocol/timeline_commit_port.py` | 73553 | `93aa4e5ab14efa9aad32afc7f2a74136` |
| runtime | `runtime_protocol/timeline_commit_baseline.py` | 28495 | `7997a67aed12352c820cfb6ab3c60155` |
| runtime | `contract/manifest.json` | 1335 | `88e78a728c11b6c796a1d32b83f857d4` |
| runtime | `contract/component-manifest.json` | 5830 | `ad3445b92203493265d9d5c1f6257731` |
| runtime | `contract/artifacts.json` | 10563 | `ad7cf23ba3763def876db1aea4b2f6a2` |
| runtime | `contract/schemas/timeline-config.schema.json` | 14105 | `bb18280406835f7366265999e6f2b291` |
| runtime | `contract/schemas/timeline-commit.json` | 40320 | `d7a4751daaf58b36960f98a4a3eb0341` |
| runtime | `contract/schemas/shot-composition.json` | 13339 | `42a3f8ea5ccb05d900f76c272f9f5c30` |
| runtime | `tests/test_timeline_commit_film_fixture.py` | 6040 | `63ec7566b0c208c9b0e95a9faa25a11a` |
| runtime | `tests/timeline_commit_film_fixture.py` | 2359 | `2cd5ac00fd83293d336a434f7260928f` |
| runtime | `tests/precut_realm_fixture.py` | 8433 | `78b1d604af2d6d2f490e3b45e5b06720` |

### 2.2 `banodoco/astrid-agent` @ `895d76957cac23c8628673cfc33094444d6bb571`

| Repo | Path | Bytes | md5 |
| --- | --- | --- | --- |
| agent | `pyproject.toml` | 15140 | `0d66c6620be7a80ea5863582688a5857` |
| agent | `package.json` | 844 | `263c9404f7ce6d35628c7ec9c82eb906` |
| agent | `runtime.lock.json` | 3800 | `700765e415e92a6d81f8727258acb00d` |
| agent | `astrid_runtime_client/contract_metadata.py` | 3266 | `21e3198ff7c4d1022bb7ad7a83054b7c` |
| agent | `astrid/core/rendering/contracts.py` | 89875 | `ec3309de4972ae035dcf8e528dc2a968` |
| agent | `astrid/core/rendering/_remotion_package.py` | 5422 | `b9645c4572a499df9cdacaa0ef6659b9` |
| agent | `astrid/core/rendering/routing.py` | 2785 | `9125c067e9e68b53a7b4a990415b9a3b` |
| agent | `astrid/core/rendering/provenance.py` | 15984 | `6acfbe9d1bc39b989b00d86ae62c08ee` |
| agent | `astrid/core/timeline/schema/timeline-config.schema.json` | 14105 | `bb18280406835f7366265999e6f2b291` |
| agent | `astrid/core/timeline/banodoco_composer.py` | 12476 | `8424542a249f455dfddb8964d1bf392a` |
| agent | `astrid/sdk/timeline/commit.py` | 96541 | `820cdbb9833dcb30b9687514e443b5c3` |
| agent | `astrid/sdk/media_ids.py` | 5394 | `9e5039b6c3f69f899ce06ea5a7f44690` |
| agent | `astrid/packs/rendering/rendering/renderers/ffmpeg/renderer.yaml` | 815 | `def428a345e5beb1b07cfd7bd2ea8c9c` |
| agent | `astrid/packs/rendering/rendering/renderers/remotion/renderer.yaml` | 819 | `0166ffd40d5948970c37b6abefe2f041` |
| agent | `astrid/packs/rendering/rendering/renderers/threejs/renderer.yaml` | 709 | `66932c051fbf49beb9f768efdf26d56d` |
| agent | `astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py` | 25658 | `f6b3bbec74d621ce0bb573b29ae0e2c7` |
| agent | `astrid/packs/rendering/rendering/renderers/ffmpeg/python_adapter.py` | 16452 | `2c29bab580be0d219c850ef576e43c23` |
| agent | `astrid/packs/rendering/rendering/renderers/ffmpeg/support.py` | 57620 | `24c8aeb4ef68027bc273102798bb959b` |
| agent | `astrid/packs/rendering/rendering/renderers/ffmpeg/run.py` | 23261 | `06ca6481451875ac65299ae6f8adb0f1` |
| agent | `astrid/packs/rendering/rendering/renderers/ffmpeg/__init__.py` | 2209 | `761c61d9ee60726c0f0d65d8b2316282` |
| agent | `docs/timeline-authoring-capabilities.md` | 4607 | `5ea85e13a58d47067550973a55162ffd` |

### 2.3 `banodoco/astrid-app` @ `857acedc05305576a2d998579e697004e46068ee`

| Repo | Path | Bytes | md5 |
| --- | --- | --- | --- |
| app | `package.json` | 19253 | `c49c8bb39564d8363b6633f6034257a4` |
| app | `package-lock.json` | 352741 | `89a66454c81431e150f42438af3a5825` |
| app | `config/vite/vite.config.ts` | 9339 | `b3a5ee54a303460f9d485532af4520f6` |
| app | `src/tools/video-editor/compositions/TimelineRenderer.tsx` | 71934 | `32d63ac72bb841e12da9cc11e1589ebc` |
| app | `src/tools/video-editor/data/timelineOutputProjection.ts` | 5069 | `b3bcfcf113b5f9fe0374aadd1e26f4d3` |
| app | `src/tools/video-editor/types/index.ts` | 24857 | `9028295e40fe563fbde840738dcdd29d` |
| app | `src/integrations/runtime/contract-metadata.ts` | 1972 | `55fe8cb80a0f5581ca8f1cd56a7ae28c` |
| app | `src/integrations/runtime/generated-contract-metadata.ts` | 3364 | `aad0560fe854d899dbe1d4c138892eaa` |
| app | `src/integrations/runtime/runtime-update-contract.mjs` | 1971 | `2d7e0e8279d451c354c0e8d12cac3f80` |
| app | `src/integrations/runtime/timeline-commit-types.ts` | 27405 | `addecd2ac701e6a5afed2e6912d329a9` |
| app | `vendor/timeline-schema/package.json` | 995 | `a92c7943a99fc0c6299f22c1a21c62b6` |
| app | `vendor/timeline-schema/python/banodoco_timeline_schema/timeline.schema.json` | 14105 | `bb18280406835f7366265999e6f2b291` |
| app | `vendor/timeline-ops/package.json` | 949 | `acfc10f9f8456f4056ca681fc0f47186` |
| app | `vendor/timeline-ops/typescript/src/ops.ts` | 12382 | `4f865e581be21aa5d7efe35536c067c5` |

### 2.4 `banodoco/astrid-dev` plan records @ `4cc945391900b11be8af539c8567833b8ec4943b`

These are the **plan record**, not a product pin ([inputs.md](../inputs.md) line 36 calls the planning snapshot a pointer, not a pin). Hashed for auditability of the citations in sections 4-5.

| Repo | Path | Bytes | md5 |
| --- | --- | --- | --- |
| dev | `plans/130-adopt-open-timeline-format/plan.md` | 8918 | `49bf63a6734b68fe9c0f0e6e27777d41` |
| dev | `plans/130-adopt-open-timeline-format/tasks.md` | 13261 | `a4adfacffe236167eced52932587c386` |
| dev | `plans/130-adopt-open-timeline-format/inputs.md` | 6531 | `e26eb6fc818a78bf476b964f41e259a0` |
| dev | `plans/130-adopt-open-timeline-format/authoring.md` | 12802 | `b89cd552443fd8094c2f178dd4d9983f` |
| dev | `plans/130-adopt-open-timeline-format/integration.md` | 10033 | `3f77c78cd1128ed88ba40a23df75d98a` |
| dev | `releases/19/briefs/timeline-integration.md` | 21534 | `1266d6531439fc04d367e8220613133e` |
| dev | `plans/125-element-runtime-adapters/tasks.md` | 59853 | `57daeeab9863202b67d4e4ab1fa628de` |
| dev | `plans/126-timeline-statuses/tasks.md` | 90698 | `b56985f3ecff7f2d77ff57cad251b9b1` |
| dev | `plans/128-pack-renderers-assembled/tasks.md` | 53292 | `db9fc85a293dabb2fc3248f4808e9321` |
| dev | `plans/121-timeline-commit-contract/tasks.md` | 43388 | `b3356dd03a31298b3ab77deee0506d6b` |
| dev | `plans/18-timeline-editing/tasks.md` | 55861 | `a5da22d03fe74b63ac2db8edef0c6c0b` |
| dev | `plans/63-dependable-saving/tasks.md` | 117642 | `1921cb1b60a5b8e885989985face80cc` |
| dev | `plans/131-media-short-ids-follow-up/tasks.md` | 26693 | `92d958b75484d00afbaf90e30d67be1d` |
| dev | `otto.toml` | 7726 | `0f2c52545faa8f399b3fa525989ee27a` |

### 2.5 Two-transport integrity check (API `sha` == git blob SHA-1 == local `git hash-object`)

For the files fetched over the Contents API, the API's `sha` field (a git blob SHA-1) was compared with the blob SHA-1 of the same path at the same pin obtained from the blobless clone. Verified equal on a representative span covering all three repositories and all four hash-bearing directories:

| Path (at pin) | API `sha` field | local `git rev-parse <pin>:<path>` | Verdict |
| --- | --- | --- | --- |
| runtime `tests/test_timeline_commit_film_fixture.py` | `d7b59f7ee9adc93e7848a9dd654273b869b60d5d` | `d7b59f7ee9adc93e7848a9dd654273b869b60d5d` | equal |
| runtime `contract/schemas/timeline-config.schema.json` | `968cf070e312f7d156fcee6a6c60307c8fb59d00` | `968cf070e312f7d156fcee6a6c60307c8fb59d00` | equal |
| runtime `contract/manifest.json` | `8e7df0be3780394e0ca9b86f16d5fccede1e32b2` | `8e7df0be3780394e0ca9b86f16d5fccede1e32b2` | equal |
| runtime `contract/component-manifest.json` | `a19ad0f0077ab7e54dd3ec8608cca34ebc8829f4` | `a19ad0f0077ab7e54dd3ec8608cca34ebc8829f4` | equal |
| runtime `contract/artifacts.json` | `799a2ec728b3f953bb90d6226bae2906838e9c80` | `799a2ec728b3f953bb90d6226bae2906838e9c80` | equal |
| runtime `runtime_protocol/service.py` | `4264414d5c35b0698586633f8f2c6be4c522b859` | `4264414d5c35b0698586633f8f2c6be4c522b859` | equal |
| runtime `runtime_protocol/cas.py` | `81a5a250aaac81200750d5b6df032017ffa4484b` | `81a5a250aaac81200750d5b6df032017ffa4484b` | equal |
| runtime `runtime_protocol/contract_metadata.py` | `a8c8ae7bb8e6564a808285f394ce2937d37fa58a` | `a8c8ae7bb8e6564a808285f394ce2937d37fa58a` | equal |
| agent `astrid/core/rendering/contracts.py` | `8f234aa4bd23862f3cf152b99e17db2a45aacdbc` | `8f234aa4bd23862f3cf152b99e17db2a45aacdbc` | equal |
| agent `astrid/core/rendering/provenance.py` | `0d3f6bb396734b6fe8a709ad3af5141d0cc6f7b2` | `0d3f6bb396734b6fe8a709ad3af5141d0cc6f7b2` | equal |
| agent `astrid/core/rendering/_remotion_package.py` | `1a3ae5b01fd2bdb44d6988cf4fe69fd038b72719` | `1a3ae5b01fd2bdb44d6988cf4fe69fd038b72719` | equal |
| app `vendor/timeline-schema/package.json` | `b9451b1c9bcb71d39ddb123ed21ff587cf82373d` | `b9451b1c9bcb71d39ddb123ed21ff587cf82373d` | equal |
| app `vendor/timeline-ops/package.json` | `4c0d7a1cc1503435e3755b4c9a98b25fbe0f0fe8` | `4c0d7a1cc1503435e3755b4c9a98b25fbe0f0fe8` | equal |
| app `vendor/timeline-schema/python/.../timeline.schema.json` | `968cf070e312f7d156fcee6a6c60307c8fb59d00` | `968cf070e312f7d156fcee6a6c60307c8fb59d00` | equal |

**Third transport: the checked-in digest lock.** `astrid-agent` `runtime.lock.json:3-6` records, for the agent-side copy `astrid/core/timeline/schema/timeline-config.schema.json`, `"from": "contract/schemas/timeline-config.schema.json"` with `"sha256": "sha256:599f6fc2ff76a3385f99427f5861a81f3eb1b5c4232a5017fc143f0a154741cf"`. Locally computed `sha256sum` values agree exactly: the runtime `contract/schemas/timeline-config.schema.json`, the agent `astrid/core/timeline/schema/timeline-config.schema.json`, and the app `vendor/timeline-schema/python/banodoco_timeline_schema/timeline.schema.json` are all `599f6fc2ff76a3385f99427f5861a81f3eb1b5c4232a5017fc143f0a154741cf`. Separately, `sha256sum contract/component-manifest.json` = `7b74a8df08c86bbd8168d11272f13abd3e76becc2bcb4cbed799f11dc2f85f34`, exactly the value all three repositories declare.

---

## 3. Selected release / App / Agent / Runtime / schema identity

### 3.1 Release base and identity

- **Selected release:** Release 19 (`releases/19/briefs/timeline-integration.md:4`). The lane runs the read-only `AOT-1..AOT-5` staging/conversion rehearsal and stops; `AOT-6`/`AOT-7` and the atomic `130 + 102` Rust+WASM write cutover are Release 20 (`plans/130-adopt-open-timeline-format/inputs.md:7`).
- **Candidate identity (#1, load-bearing):** the runtime contract metadata reports `PROTOCOL = "workspace.v1"`, `COMPONENT_MANIFEST_SHA256 = sha256:7b74a8df08c86bbd8168d11272f13abd3e76becc2bcb4cbed799f11dc2f85f34`, `SCHEMA_DIGEST = sha256:86801699731fb0f308b0bf575cfa09a94cec400205c77ef67beb9210cd4bbade`, and 142 operations (`runtime` @ pin, `runtime_protocol/contract_metadata.py:3-6`). The Agent client and App client at the same tuple report `CONTRACT_VERSION = 0.2.15` and the **same** `COMPONENT_MANIFEST_SHA256` but a **different** `SCHEMA_DIGEST = sha256:b34b4e1b7efeab23c7c85508a5b5249a0da496863babe7dd982bacd96b4abd22` (`agent` `astrid_runtime_client/contract_metadata.py:3-6`; `app` `src/integrations/runtime/generated-contract-metadata.ts:3-6`). The declared manifest digest is *true* at the pin — `sha256sum contract/component-manifest.json` = `7b74a8df…` — so the two clients disagree with the runtime on the **schema** set only, not on the component manifest.

### 3.2 Schema artifacts (three vendored copies, byte-identical)

`timeline-config.schema.json` is the open timeline format artifact. It exists as **three byte-identical copies** at the pin — all `14105` bytes, all md5 `bb18280406835f7366265999e6f2b291`, and all three the **same git blob SHA-1 `968cf070e312f7d156fcee6a6c60307c8fb59d00`** (verified with `git rev-parse <pin>:<path>` in each of the three repositories):

| Location | Path | Repo |
| --- | --- | --- |
| runtime contract | `contract/schemas/timeline-config.schema.json` | `astrid-runtime` |
| agent vendored schema | `astrid/core/timeline/schema/timeline-config.schema.json` | `astrid-agent` |
| app vendored schema (npm `@banodoco/timeline-schema`) | `vendor/timeline-schema/python/banodoco_timeline_schema/timeline.schema.json` | `astrid-app` |

The App consumes that npm package via a local file dependency: `"@banodoco/timeline-schema": "file:vendor/timeline-schema"` (`app` `package.json:138`). The runtime contract also carries `contract/schemas/timeline-commit.json` (40320 bytes) and `contract/schemas/shot-composition.json` (13339 bytes) at the pin.

The **open format declared version is `0.0.2`** (the vendored npm package version, `app` `vendor/timeline-schema/package.json:3`). The App's vendored TypeScript surface at the pin is `vendor/timeline-schema/typescript/src/index.ts`, `generated.ts` and `resolveTheme.ts` — **there is no `typescript/src/schemas.ts` in the vendored copy at the pin** (that filename is the upstream opensource `banodoco/timeline-schema` layout cited only as prior art in `plans/130-adopt-open-timeline-format/inputs.md:9`). This is the only open-timeline artifact set present; that is the AOT-1 candidate schema surface.

### 3.3 Renderer identities (three declared renderers)

The Agent pack declares three renderers, each `schema_version: 1` with `protocol_version: 1`:

| Renderer id | Manifest path (`astrid-agent` @ pin) | Declared version | Operations | Declared clip types |
| --- | --- | --- | --- | --- |
| `rendering.ffmpeg` | `astrid/packs/rendering/rendering/renderers/ffmpeg/renderer.yaml:1-30` | `1.1.0` (`:4`) | `render`, `support` (`:10-11`) | `media`, `audio`, `text` (`:14-17`) |
| `rendering.remotion` | `astrid/packs/rendering/rendering/renderers/remotion/renderer.yaml:1-30` | `1.0.0` (`:4`) | `render`, `support` (`:10-11`) | `media`, `video`, `image`, `audio`, `hold`, `text` (`:14-19`) |
| `rendering.threejs` | `astrid/packs/rendering/rendering/renderers/threejs/renderer.yaml:1-17` | `1.0.0` (`:4`) | `support`, `render` (`:7`) | `text`, `media`, `haus.astrid.liveScene` (`:9`) |

Each manifest names its own entry point (`command:`) — the ffmpeg and remotion packs run `python3 run.py` (`:6-8`), the threejs pack runs `python3 rendering/renderers/threejs/run.py` (`:6`) with `required_binaries: [node, npx, ffprobe]` (`:17`) and `capture_host: remotion` (`:15`). The canonical string constants live at `astrid/core/rendering/contracts.py:26-27` (`REMOTION_RENDERER_ID = "rendering.remotion"`, `FFMPEG_RENDERER_ID = "rendering.ffmpeg"`); `SCHEMA_VERSION = 1` at `contracts.py:23`. Note the cross-link: `haus.astrid.liveScene` is declared by the **threejs** renderer (`renderer.yaml:9`) and is simultaneously excluded from the ffmpeg element pass (`ffmpeg/support.py:149,151`).

### 3.4 Installed / declared dependency pins

| Surface | File (`repo` @ pin) | Key pins |
| --- | --- | --- |
| Runtime Python | `astrid-runtime` `pyproject.toml:9-13` | `requires-python >= 3.11`; deps `jsonschema>=4.18`, `referencing>=0.30`; extras test `pytest>=8`, `pytest-timeout>=2.4`, `pytest-xdist>=3`, `PyYAML>=6` |
| Runtime pytest config | `astrid-runtime` `pyproject.toml:20-23` | `pythonpath = ["tests", "packages/python"]`, `testpaths = ["tests"]`, `addopts = "-ra -m 'not integration and not darwin_native and not live'"`, `timeout = 600` |
| Agent Python | `astrid-agent` `pyproject.toml` (15140 bytes) | project deps only; pinned by `requirements/runtime.lock` (305872 bytes) |
| Agent runtime lock | `astrid-agent` `runtime.lock.json:2-71` | A flat `files` map (`:2-67`) of runtime-relative digests, then `"manifest": "contract/artifacts.json"` (`:68`), `"producer": "astrid-runtime"` (`:69`), `"producer_version": "sha256:7ecaafc397b8c86026df9f1e8d6f6adfcee4dbb5978cd750e3385d07f0091f74"` (`:70`), `"source_commit": "759fa41ed83e8004abd610966379a6e942902c29"` (`:71`). No `source_branch` field exists. The agent's vendored `timeline-config.schema.json` digest is recorded at `:3-6` as `sha256:599f6fc2…` |
| Agent native package | `astrid-agent` `package.json` (844 bytes) | native aggregate package metadata |
| App Node | `astrid-app` `package.json` | `engines.node = ">=20.19.0"` (`package.json:6-7`), `packageManager = "npm@10.8.2"` (`:204`); `remotion 4.0.509`, `@remotion/media 4.0.509`, `@remotion/three 4.0.509`, `three 0.185.1` (`:143,162,167,169`) |
| App vendored | `astrid-app` `package.json:136-139` | `@banodoco/timeline-composition file:vendor/artifacts/banodoco-timeline-composition-0.0.19.tgz`; `@banodoco/timeline-ops file:vendor/timeline-ops`; `@banodoco/timeline-schema file:vendor/timeline-schema`; `@banodoco/timeline-theme-2rp file:vendor/timeline-theme-2rp` |
| App composition package | `astrid-agent` `astrid/core/rendering/_remotion_package.py:9,12-22` | name `@banodoco/timeline-composition` (`:9`), version `0.0.19` (`:12`), required exports `.`, `./evaluation`, `./theme-api`, `./registries`, `./effects.generated`, `./animations.generated`, `./transitions.generated`, `./registry.generated` (`:13-22`); install command at `:25` (`python3 scripts/reshape/remotion_gate.py install`) |
| Otto | `astrid-dev` `otto.toml:4` | `commit = "d0eb3775714513accd155825ba89aaab6acbc8ee"` |

The composition-package version pin is guarded by `tests/core/rendering/test_remotion_package_pin.py` in the Agent (named at `_remotion_package.py:10` comment) and, on the App side, is deduped in the Vite config: `dedupe: ['react','react-dom','react-reconciler','remotion','@banodoco/timeline-composition','@banodoco/timeline-theme-2rp']` (`app` `config/vite/vite.config.ts:180`), with an `ASTRID_CHECKOUT` (or bundled browser source) requirement failure at `vite.config.ts:66` and aliases at `vite.config.ts:157-161`.

---

## 4. Active changes in Plans 125, 126 and 128

The candidate consumes the *product surfaces* named by these plans; the plans are records on dev `main`, not product revisions. Each is resolved to the pinned product SHAs, and each row states plainly whether the surface is present at the pin. Row arithmetic is quoted only as a count of the literal `[x]`/`[ ]` cells in each record's Progress column at `4cc94539`.

### 4.1 Plan 125 - Element runtime adapters (route `N`)

- **What it ships:** the two execution adapters behind the ffmpeg renderer (`REMOTION_ADAPTER = "remotion"` and `PYTHON_ADAPTER = "python"`, `astrid-agent` `astrid/packs/rendering/rendering/renderers/ffmpeg/elements.py:36-37`) and the element adapter id resolution (`elements.py:317`, with the `REMOTION_ADAPTER` default at `:322`; `clip_adapter` at `:325`, returning `REMOTION_ADAPTER` at `:333`) with a python-side render entry (`_render_with_python` at `elements.py:430`, python dispatch at `:394,489`; the module is imported at `ffmpeg/run.py:34` and probed at `run.py:161,170`, `_element_adapter_of` at `run.py:174`).
- **Present at the pin:** the adapters and the pack `__init__` exposing `BACKEND_ID = "rendering.ffmpeg"` (`ffmpeg/__init__.py:7`) and `BACKEND_VERSION = "1.0.0"` (`:8`). The record at `plans/125-element-runtime-adapters/tasks.md` has 34 task rows and **7 not `[x]`**: `EA-2f` ("quality-aware managed clip copy", not started), `EA-2g` (waiting on Agent #784 / CR-3d landing), `EA-2h` (not started), `EA-3b` (waiting on the owner for a real Safari venue and genuine HEVC-alpha CPU fixture), `EA-4` ("Moved to Plan 128 as CR-1 and CR-2 by the owner, 7 Dec 2026"), `RS1.16` ("declined: closed by Lead disposition, no film proof") and `R` ("rounds used: 0 of 1"). The other 27 rows carry `[x]` receipts.
- **Mixed-version consequence:** the element pass exists at the pin, and the non-element clip types are enumerated at `ffmpeg/support.py:149` (`_NON_ELEMENT_CLIP_TYPES`), whose members include `"effect-layer"`, `"haus.astrid.liveScene"` and an audio-reactive colour effect id (`support.py:151`), with the membership test at `:163`. So the element pass handles only clips outside that set; `liveScene` clips remain on the non-element path. This is the mixed combination the candidate must not blur.

### 4.2 Plan 126 - Timeline statuses (route `N`)

- **What it ships:** one extendable **status** record `{id, label, colour, renders, description}` replacing the two-value track role, with built-ins `output` (renders), `reference` (today's `source`), `previs`, `guide` and `draft`; effective status resolves clip → track → shot → `output`; and old `role` documents are **refused, not aliased** (`plans/126-timeline-statuses/plan.md`, "Outcome and scope" and "Compatibility").
- **NOT landed at the pin (load-bearing, #3):** the pinned open-format schema has **no `status`**. Parsing `timeline-config.schema.json` (all three copies, md5 `bb18280…`) yields `"role"` ×1 and `"status"` ×0; there is no `renders` key, no `previs`, no `x-temp-vo`. The App still declares `TrackRole = 'output' | 'source'` (`astrid-app` `src/tools/video-editor/types/index.ts:58`), uses `role?: TrackRole` on the track type (`:82`), and its only `status` fields are unrelated (`'unbaked' | 'partial' | 'complete'` at `:215`; `'pending' | 'claimed' | 'resolving' | 'resolved' | 'failed' | 'expired'` at `:559`). The Agent still keys the export drop on the old field: `banodoco_composer.py:141` tests `track.get("role") == "source"`.
- **Record state (counted):** `plans/126-timeline-statuses/tasks.md` has 62 task rows and **10 not `[x]`** (`RS1` rounds 2 of 2; `RS1.15`; `R1.5`; `R18-TAGS`; `R18-TS19`; `R18-B3`; `R` rounds 1 of 1; `LAND-R`; `LAND-A`; `LAND-P` — the last six "waiting on Release 18: carried" / LAND rows on `release/18/plan-126 …`). So 52 rows carry `[x]` receipts **on the plan's own branches**, and the `status` model is **not present on `release/19/main`**. The candidate therefore pins the `output|source` split and nothing finer; treating Plan 126's `status` as available at the pin would be wrong.

### 4.3 Plan 128 - Pack renderers assembled (route `N`)

- **What it ships:** the three renderer manifests (`rendering.ffmpeg`, `rendering.remotion`, `rendering.threejs`) with declared ids/versions/protocols (section 3.3) and the assembly of the rendering pack under `astrid-agent` `astrid/packs/rendering/`.
- **Landed at the pin:** all three `renderer.yaml` manifests are present, as are the ffmpeg renderer's `elements.py`, `python_adapter.py`, `support.py`, `run.py`, `__init__.py`. The renderer selection order lives at `astrid/core/rendering/routing.py:47` (`choose_renderer`) with the reasoning tables `remotion_routing_reasons` (`routing.py:22`) and `element_pass_reasons` (`routing.py:35`).
- **Record state (counted):** `plans/128-pack-renderers-assembled/tasks.md` has 24 task rows and **5 not `[x]`**: `RS1.3a` (waiting on the owner), `CR-9` (waiting on the owner; carries forward), `CR-10` (Release 18, `release/18/plan-128 d7fce4e3…`), `R` (Release 18) and `HF-4445a` (not started). **The threejs renderer is declared but its behavior is not exercised by any read in this record** (deficit D-6).

---

## 5. Shipped Plan 18 / 63 / 121 / 131 behaviour

"Shipped" below means **verified present in the pinned product source**; the dev plan records are quoted only for their literal progress cell, and where a record carries no done-marker that is stated rather than inferred into "shipped".

### 5.1 Plan 18 - Timeline editing (route `N`)

- **Present at the pin:** the Agent-side render payload assembly (`astrid-agent` `astrid/core/timeline/banodoco_composer.py`, 12476 bytes) and the App projection/render path (`astrid-app` `src/tools/video-editor/data/timelineOutputProjection.ts`, `src/tools/video-editor/compositions/TimelineRenderer.tsx`).
- **Record state (plain):** `plans/18-timeline-editing/tasks.md` at `4cc94539` carries **0 rows marked done** — `grep -c '\[x\]'` is 0 and the Progress column holds 38 `[ ]` cells across the file's tables. The Plan 18 record does **not** assert landed state; it is a Release 17 planning table whose Progress column is prose/empty. Any claim that Plan 18's rows are "largely landed" is therefore **not** supported by this record (deficit D-7). No product writes were made to test editing.

### 5.2 Plan 63 - Dependable saving (route `N`)

- **Present at the pin:** the save/recovery surface the App preview host and the runtime commit path depend on; the runtime commit path is authoritative (`astrid-runtime` `runtime_protocol/service.py:3337` `commit_timeline`, `:3347` `operation="commitTimeline"`, `:3354` `_execute_timeline_commit`), and the App preview host is `astrid-app` `src/tools/video-editor/components/PreviewPanel/` (`RemotionPreview.tsx`, `TimelineFramePreview.tsx`).
- **Record state (counted):** `plans/63-dependable-saving/tasks.md` (117642 bytes, the largest of the four records) is a multi-table document. Counting every `|`-prefixed table row, **16 carry `[x]`** with merged-commit or proof-only accepted receipts (e.g. `eae1a387…`, `8f5bd885…`, `64c2997d…`, `7525fa40…`, `f678d791…`, `9bfbce19…`) and **21 carry `[ ]`** (including "blocked", "not started" and "waiting on a fresh, cause-bounded Lead ruling" rows). Every other row is a plan-table row whose Progress column is prose, a state word (`Partly done`, `Not started; premise changed`, `Not started`), or a disposition ("moved to Plan 121", "moved to Release 18 with Plan 79", "Release 19 (owner, 12 Dec 2026)"). The record therefore does not yield a single done/total ratio and none is asserted here.
- **Mixed-version flag:** a prior-version Runtime whose `schema_digest` is not in the App's accepted set is rejected (section 5.3) — the recovery/banner surface for that is `astrid-app` `src/tools/video-editor/pages/RuntimeConnectorRecoveryBanner.tsx`, but its behaviour was not exercised read-only (deficit D-8).

### 5.3 Plan 121 - Timeline commit contract (route `N`)

- **Present at the pin:** the full-v2 Timeline commit ABI gating in the App: `supportsFullV2Commit()` requires `PROTOCOL === 'workspace.v1'`, `CONTRACT_VERSION === '0.2.15'`, `COMPONENT_MANIFEST_SHA256 === 'sha256:7b74a8df…'`, `SCHEMA_DIGEST ∈ FULL_V2_SCHEMA_DIGESTS`, and **both** `commitTimeline` and `listTimelineCommits` in `OPERATIONS` (`astrid-app` `src/integrations/runtime/contract-metadata.ts:31-37`).
- **Present at the pin:** the operation vocabulary at the runtime (`runtime_protocol/contract_metadata.py:6`, 142 operations) includes `commitTimeline` and `listTimelineCommits` (verified by parsing the tuple); `service.py:3347` sets `operation="commitTimeline"` on the dispatch, and the invocation literal is declared at `runtime_protocol/timeline_commit_types.py:79`.
- **Record state (counted):** `plans/121-timeline-commit-contract/tasks.md` has 27 task rows: **24 carry `[x]`** merged receipts (`bd74d015…`, `17405482…`, `e56dbfc2…`, `f7af1155…`, `22067a15…` ×6, `a77b06e3…`, `a13adcf1…`, `cd623939…`, `48f4a0dd…`, `a8d0a8d9…`, `007ad520…`, `a3e0ffca…`, `13161426…`, `5c51d3a7…`, `3bca8fde…`, `13b5201b…`). The three rows that are **not** `[x]` are the review row (`rounds used: 1 of 1; reviewer: r17-p121-review-chatgpt-r1`), `R1.1` (Release 18, core-orchestrator, 14 Dec 2026; the Agent half of Plan 38's re-vendor) and `R1.5` (`[~] carried to Release 18`, Plan 124 Q5). The `CC-13` family — `CC-13D`, `CC-13R` and `CC-13-14` — is **`[x]` merged**, not open (`cd623939…`, `a13adcf1…`).
- **Mixed-version flag (load-bearing, #2):** the App/Agent client accepts `RUNTIME_ACCEPTED_SCHEMA_DIGESTS = {b34b4e1b…} ∪ LEGACY_RUNTIME_SCHEMA_DIGESTS`, where the legacy list is 9 digests (`astrid-app` `src/integrations/runtime/runtime-update-contract.mjs:5-24`: `2c6a76e1…`, `9061d498…`, `9081570c…`, `3605a9c5…`, `53bc985a…`, `d4b3e46a…`, `ec06fbc6…`, `a36913ec…`, `b5c178e4…`). The pinned **runtime tip reports `86801699…`, which is in neither set** (verified: `grep -c 86801699` over `runtime-update-contract.mjs` is 0). Consequently, against the runtime at `889a4159`, the App at `857acedc` and the Agent at `895d7695` see a Runtime contract they do not accept, and `supportsFullV2Commit()` cannot return true. This is the mixed-version combination the candidate must pin, not paper over. (The runtime also *enforces* the reverse direction: `service.py:8848-8849` rejects a body whose `schema_digest` differs from its own.)

### 5.4 Plan 131 - Media short ids follow-up (route `N`, queued)

- **Present at the pin:** the Agent short-id resolver the plan names: `resolve_media_id` / `resolve_project_media` (`astrid-agent` `astrid/sdk/media_ids.py:31,32,122`), the prefix contract `MIN_PREFIX`, `MediaIdError` (`:42`) and the explicit rejection message "media id … is too short: give the full sha256 or at least N hex characters of it" (`:98`). The plan record states that this first slice was "built outside this plan on astrid-agent `release/17/media-short-ids`" (`plans/131-media-short-ids-follow-up/tasks.md:9`), i.e. the resolver predates the plan's own rows.
- **Present at the pin:** the runtime-side content-addressed identity machinery (`astrid-runtime` `runtime_protocol/cas.py:43` `ContentAddressedStore`; `stage` `:55`, `publish` `:159`, `put` `:184`, `read` `:200`, `verify` `:222`).
- **Record state (counted):** `plans/131-media-short-ids-follow-up/tasks.md` has 14 task rows, **all `[ ]`** (`grep -c '\[x\]'` is 0) plus the `R` row (`rounds used: 0 of 1`). The plan is therefore **queued, not landed**, at `4cc94539`: the resolver surface shipped under an earlier slice, but the MS-1…MS-13 rows are not.

---

## 6. Consumers and the copied project set

### 6.1 Consumers of the candidate (search of the pinned trees)

| Consumer | Path (`repo` @ pin) | What it consumes |
| --- | --- | --- |
| Runtime protocol service | `astrid-runtime` `runtime_protocol/service.py:3337,3347,3354` | the `commitTimeline` operation, `SCHEMA_DIGEST`, `PROTOCOL` |
| Runtime commit port | `astrid-runtime` `runtime_protocol/timeline_commit_port.py` (73553 bytes); `runtime_protocol/timeline_commit.py:13,19,34,59,60` | `CommitRejected` (`:13`), `StaleHead` (`:19`), `RuntimeCommitPort` protocol (`:34`), `preview` (`:59`) and `accept` (`:60`) |
| Runtime commit types | `astrid-runtime` `runtime_protocol/timeline_commit_types.py:79,96,97,101,102,114` | `Invocation` (literal operation `commitTimeline` \| `restoreProjectParentCompositionRevision`), `CommitAccepted`, `CommitPreview`, `CommitFailureDetails`, `CommitFailure`, `CommitOutcome` |
| Runtime commit provider | `astrid-runtime` `runtime_protocol/timeline_commit_provider.py:16-18,21,55` | `PROVIDER_ID = "astrid-v1"` (`:16`), `INTERFACE_VERSION = 1` (`:17`), `PROVIDER_FACTORY = "astrid.sdk.timeline.commit.create_runtime_commit_service"` (`:18`), `TimelineCommitUnavailable` (`:21`), `validate_timeline_commit_provider` (`:55`) |
| Runtime baseline reader | `astrid-runtime` `runtime_protocol/timeline_commit_baseline.py:363,379` | `verify_baseline`, `verify_revision_source` |
| Runtime CAS | `astrid-runtime` `runtime_protocol/cas.py:43-222` | content-addressed media objects |
| Agent runtime client | `astrid-agent` `astrid_runtime_client/contract_metadata.py:3-6` | `CONTRACT_VERSION`, `PROTOCOL`, `COMPONENT_MANIFEST_SHA256`, `SCHEMA_DIGEST` |
| Agent SDK commit | `astrid-agent` `astrid/sdk/timeline/commit.py:1110,1111` | `provider_id`, `interface_version` (and `SCHEMA_DIGEST` import at `:1610-1612`) |
| Agent composition | `astrid-agent` `astrid/core/timeline/banodoco_composer.py` (12476 bytes) | render payload assembly; drops `role: "source"` tracks |
| Agent render contracts | `astrid-agent` `astrid/core/rendering/contracts.py` (89875 bytes) | render request/result/plan/manifest types |
| Agent render routing | `astrid-agent` `astrid/core/rendering/routing.py:22,35,47` | renderer selection |
| Agent render provenance | `astrid-agent` `astrid/core/rendering/provenance.py` (15984 bytes) | render provenance |
| App generated contract client | `astrid-app` `src/integrations/runtime/generated-contract-metadata.ts:3-6` | `CONTRACT_VERSION`, `PROTOCOL`, `COMPONENT_MANIFEST_SHA256`, `SCHEMA_DIGEST`, `OPERATIONS` |
| App compatibility shim | `astrid-app` `src/integrations/runtime/contract-metadata.ts:9-17,31-37` | accepted digest list + `supportsFullV2Commit()` |
| App accepted-digest list | `astrid-app` `src/integrations/runtime/runtime-update-contract.mjs:5-24` | 9 legacy digests + the current digest |
| App timeline commit types | `astrid-app` `src/integrations/runtime/timeline-commit-types.ts` (27405 bytes) | the TS mirror of the runtime commit types |
| App renderer call-site | `astrid-app` `src/tools/video-editor/compositions/TimelineRenderer.tsx` (71934 bytes) | the composition that renders the timeline |
| App projection | `astrid-app` `src/tools/video-editor/data/timelineOutputProjection.ts:11,23,49,59,90,132` | output projection (`projectOutputTimelineConfig` `:90`, `outputClipBelongsToTrack` `:132`) |
| App preview host | `astrid-app` `src/tools/video-editor/components/PreviewPanel/RemotionPreview.tsx`, `TimelineFramePreview.tsx` | the in-editor preview host |
| App vendored ops | `astrid-app` `vendor/timeline-ops/typescript/src/ops.ts` (12382 bytes) | the open-format operation vocabulary |

### 6.2 Copied / migrated project and fixture set

The copied project set is the runtime **pre-cut realm fixture** family under `astrid-runtime` `tests/fixtures/` at the pin:

| Artifact | Blob SHA-1 | Bytes |
| --- | --- | --- |
| `tests/fixtures/precut-v31.tar.gz` | `4577745007293f934309eb0ea5a665b34da23114` | 26257 |
| `tests/fixtures/precut-anchor-v31.tar.gz` | `2437ed2ee860f2dd703bdd6e51d803d650dc6e52` | 27325 |
| `tests/fixtures/precut-baseline-v31.tar.xz` | `67dae6262bad3fc5510256e561ba249d87aa1e45` | 33016 |
| `tests/fixtures/precut-cutover-v31.tar.xz` | `5bb85bd749b8a61871e3a575c00cc2374958e635` | 11196 |
| `tests/fixtures/precut-raw-v31.tar.gz` | `e5fa4bb0013551d513cb2ccbf2447eb75c34c1fa` | 27735 |
| `tests/fixtures/precut-music-documents-v31.tar.gz` | `439641074d0ff9108dc21a957304ff7caf3c0ce5` | 28319 |
| `tests/fixtures/precut-repeat-media-v31.tar.xz` | `f87ff4ca428a53e1055e4b4ec9493ed977976176` | 12032 |
| `tests/fixtures/precut-direct-render-legacy-shot-v31.tar.gz` | `3f3eec81d9354ce076a501f7af8ea89bd7179f79` | 16852 |
| `tests/fixtures/precut-direct-render-nested-shot-v31.tar.gz` | `d1a8722408d8a7624ba775ed7b2761f9ec11e30e` | 15986 |
| `tests/fixtures/upstream-app-state-v31.tar.gz` | `920b69844e2955a618c72f07f7f5f8c781240043` | 46989 |

The loader `tests/precut_realm_fixture.py` (8433 bytes) names the primary archive at `:23` (`ARCHIVE = fixtures/precut-v31.tar.gz`) and the variant archives at `:24-27` (`music-documents`, `anchor`, `raw`), labels the fixture `schema31/pre-cut80973d3` at `:28`, and sets `SCHEMA_VERSION = 31` at `:29`. It extracts the archive into a caller-owned temp directory and uses the Runtime backup/restore implementation — it does **not** install rows or synthesize history (`precut_realm_fixture.py:1-7`). The film loader `tests/timeline_commit_film_fixture.py:28-45` restores the captured film into **two independent roots** (`copy_roots[0]`, `copy_roots[1]`) and reads only the duplicate, preserving the captured source.

---

## 7. Operation and render traces

### 7.1 Operation vocabulary

- The runtime exposes **142 operations** in `OPERATIONS` (`astrid-runtime` `runtime_protocol/contract_metadata.py:6`). Verified members include `health`, `handshake`, `getRealm`, `doctor`, `createBackup`, `restoreBackup`, `exportRealm`, `tombstoneRealm`, `recoverRealm`, `purgeRealm`, `listProjects`, `createProject`, …, `commitTimeline`, `listTimelineCommits`. **`getTimeline` and `commitTimelinePatch` are NOT in the vocabulary** at the pin (verified by parsing the tuple) — if any reader depends on them, that is a gap.
- The App gates the full-v2 ABI on both `commitTimeline` **and** `listTimelineCommits` being present (`contract-metadata.ts:35-36`), so the vocabulary satisfies the App's operation presence check but not its schema-digest check (section 5.3).
- The runtime dispatch entry is `commit_timeline` (`service.py:3337`), setting `operation="commitTimeline"` (`:3347`) and dispatching to `_execute_timeline_commit` (`:3354`).
- The runtime **handshake** returns `{"protocol": PROTOCOL, "schema_digest": SCHEMA_DIGEST, "session_id", "actor_id", "realm_id", "scopes", "capabilities": [TARGETED_EXECUTION_BINDING_CAPABILITY, "rendering.render.historical_revision.v1", VERIFIED_TIMELINE_HEAD_CAPABILITY]}` (`service.py:1062`), with `TARGETED_EXECUTION_BINDING_CAPABILITY = "execution_binding.targeted.v1"` (`:68`) and `VERIFIED_TIMELINE_HEAD_CAPABILITY = "timeline.verified_head.v1"` (`:69`). The App's `RUNTIME_TARGETED_EXECUTION_CAPABILITY` agrees (`app` `contract-metadata.ts:17`). The **doctor** operation returns the same `schema_digest` (`service.py:1013`), and a request body whose `schema_digest` does not equal the runtime's is rejected with `ValidationError("schema_digest does not match the runtime contract")` (`service.py:8848-8849`).

### 7.2 Render path

- Renderer selection: `choose_renderer` (`astrid-agent` `astrid/core/rendering/routing.py:47`), annotated by `remotion_routing_reasons` (`:22`) and `element_pass_reasons` (`:35`).
- Render request contract: `RenderRequest` (`contracts.py:741`), `RenderPlan` (`:1426`), `RenderSegment` (`:1367`), `LayerRef` (`:1303`), `RenderProfile` (`:417`), with `FrameWindow` (`:353`) validating a half-open `[start_frame, end_frame)` plus `fps_rational`/`source_range`/`speed`; identity digest via `compute_request_digest` (`:181`).
- Render results: `RenderResult` (`:1617`), `RendererError` (`:1706`), `SupportReport` (`:901`), `AudioOwnership` (`:329`), and the wire parser `parse_wire_result` (`:2264`).
- Manifests: `RendererManifest` (`:2159`, with `REQUIRED_OPERATION = "render"` per the class body), `PlannerManifest` (`:2203`), `FinalizerManifest` (`:2229`).
- App call-site: `TimelineRenderer.tsx` composes the render (71934 bytes); the projection helper `projectOutputTimelineConfig` (`timelineOutputProjection.ts:90`) and `outputClipBelongsToTrack` (`:132`) decide which clips reach the renderer; `TrackRole` (`types/index.ts:58`) separates `output` from `source`.

### 7.3 Projected vs decoded output (where the source distinguishes)
- **Runtime commit:** the port distinguishes `preview` (`timeline_commit.py:59`) from `accept` (`:60`); the types distinguish `CommitPreview` (`timeline_commit_types.py:97`) from `CommitAccepted` (`:96`). The literal status vocabulary is `CommitAccepted.status ∈ {accepted, rebased, merged}` (`:96`), `CommitPreview.status = "preview"` with `would_status ∈ {accepted, merged}` (`:97`), and `CommitFailureDetails.status ∈ {conflict, refused, invalid}` (`:101`); `CommitOutcome` is the union `CommitAcceptedMutation | CommitPreviewResponse | CommitFailure` (`:114`), and `CommitFailure` (`:102`) carries the failure path. A *provider-level* unavailability is a separate code, not a status literal: `TimelineCommitUnavailable` (`timeline_commit_provider.py:21`) carries `reason: "runtime_unavailable"` (`:30`), and `service.py:3285,3288` map to `provider_unavailable` / `history_unavailable`. The App mirrors the same literal set verbatim (`app` `src/integrations/runtime/timeline-commit-types.ts:94,95,99,100`). The earlier planning vocabulary "accepted/merged/refused/unavailable" is **not** the pinned literal set — this record fixes it.
- **Runtime baseline read:** `verify_baseline` returns "detached, scoped main ledger facts, or refuse **without any writes**"; receipt results retain their stored compacted witness when replay expired — "this is verification, never reconstruction of a scene-dependent response" (`timeline_commit_baseline.py:363-367`). That is the explicit decoded-vs-projected distinction: the baseline returns *decoded* facts, and refuses rather than projecting.
- **Agent render:** `SupportReport` (`contracts.py:901`) is the declared capability set, while `RenderResult` (`:1617`) is the produced artifact — i.e. declared/projected support vs decoded output.
- **Agent composer:** the payload passed to the renderer is *projected* through `_exclude_source_tracks` (`banodoco_composer.py:127`), so `role: "source"` tracks and their clips never reach the decoder.

---

## 8. Reproduce-the-build checklist

A second maintainer reproduces one revision as follows. All steps are read-only and `$0`.

1. **Checkout the exact revision.** `git clone --filter=blob:none https://github.com/banodoco/astrid-runtime && cd astrid-runtime && git checkout 889a4159bb84699a6be51a7e886291446d3bb938`. Repeat with `895d76957cac23c8628673cfc33094444d6bb571` (`astrid-agent`) and `857acedc05305576a2d998579e697004e46068ee` (`astrid-app`). The dev record is `banodoco/astrid-dev` `4cc945391900b11be8af539c8567833b8ec4943b`.
2. **Verify the pins.** `git rev-parse HEAD` after `git checkout` equals the pin in step 1; `git fetch origin <sha>` also resolves, so the pin is reachable.
3. **Verify the artifacts.** `md5sum` each file in section 2 against the recorded md5, and confirm the runtime contract `COMPONENT_MANIFEST_SHA256`/`SCHEMA_DIGEST` (`runtime_protocol/contract_metadata.py:3-6`) against the agent/app generated clients (section 3.1).
4. **Runtime environment.** Python `>= 3.11`; install the runtime's `test` extra (`pytest>=8`, `pytest-timeout>=2.4`, `pytest-xdist>=3`, `PyYAML>=6`) plus `jsonschema>=4.18` and `referencing>=0.30` (`astrid-runtime` `pyproject.toml:9-13`). `python3 -m pytest` works from the runtime root because `pythonpath = ["tests","packages/python"]` (`pyproject.toml:21`) resolves both the `tests/`-local modules and the `runtime_protocol` package.
5. **Agent environment.** Install the Agent's **requirements lock** `astrid-agent` `requirements/runtime.lock` (305872 bytes) **and** the separate **producer lock** `astrid-agent` `runtime.lock.json` (3800 bytes, md5 `700765e415e92a6d81f8727258acb00d`). *(RS1.15: these are two distinct artifacts — the requirements lock is the flattened dependency set; the producer lock is the flat `files` map whose `source_commit = 759fa41ed83e8004abd610966379a6e942902c29` differs from the runtime pin — see §14.)* Node per `astrid-agent` `package.json`.
6. **App environment.** Node `>= 20.19.0`, npm `10.8.2`; `npm ci` against `astrid-app` `package-lock.json` (352741 bytes). The editor build requires `ASTRID_CHECKOUT` or a bundled browser source (`config/vite/vite.config.ts:66`).
7. **Match captured outputs.** Run the focused selector in section 9 and compare the fixture-derived facts (`fixture_facts`, `timeline_commit_film_fixture.py:53-66`) and the baseline (`verify_baseline`, `timeline_commit_baseline.py:363`) against the recorded expectations.

**What could NOT be reproduced read-only:** no build, install, `npm ci`, test run or render was executed (section 9 fixes the exact commands but does not run them); the Agent's `runtime.lock.json` pins a different runtime commit than the runtime pin (step 5), so a lock-consistent install does not reproduce the pinned runtime; and `pinokio` is out of scope (deficit D-2).

---

## 9. Proof-boundary note

- **Required check:** the selected Runtime checkout **contains** `tests/test_timeline_commit_film_fixture.py` (6040 bytes, md5 `63ec7566b0c208c9b0e95a9faa25a11a`) and the copied-film loader `tests/timeline_commit_film_fixture.py` (2359 bytes, md5 `2cd5ac00fd83293d336a434f7260928f`), which restores the captured film into two roots (`:28-45`) via `tests/precut_realm_fixture.py` (8433 bytes, md5 `78b1d604af2d6d2f490e3b45e5b06720`).
- **Exact focused selector:** `python3 -m pytest -q tests/test_timeline_commit_film_fixture.py` **run from the Runtime root**. This is **supported** at the pin: `pyproject.toml:21` puts `tests` and `packages/python` on `pythonpath`, so the test's bare imports (`from timeline_commit_film_fixture import …`, `from precut_realm_fixture import …`, `from runtime_protocol.service import RuntimeService`) resolve without installing the package. The `addopts` marker filter (`pyproject.toml:23`) excludes `integration`/`darwin_native`/`live`, so this file runs in the default selection.
- **What it establishes:** a historical baseline (schema 31 / pre-cut `80973d3` data), **not** migration success. The fixture label is `schema31/pre-cut80973d3` (`precut_realm_fixture.py:28`) and `SCHEMA_VERSION = 31` (`:29`).
- **Not executed.** No test was run; the environment is fixed by `pyproject.toml:9-13,20-23` and section 8.
- **Corresponding conversion / render / recovery tests identified (not executed):** the Runtime test tree at the pin holds 396 `tests/test_*.py` modules including the conversion/cutover/recovery family (`precut-cutover-v31`, `precut-direct-render-*`, `test_import_migration`, `test_upgrade_migration`, `test_recovery`, `test_render`, `test_generation`), the Agent tree holds 2057 test files and the App tree 1598 `*.test.ts(x)`/`.mjs` files. The exact selectors for those cards are to be enumerated at AOT-2 and recorded in [inputs.md](../inputs.md) before those cards start.

---

## 10. Evidence deficits and unverified items

- **D-1 - Plan 130 branches absent.** `release/19/plan-130` does not exist on `astrid-runtime`, `astrid-agent`, `astrid-app` or `astrid-dev` at the pinned tuple; the lane brief intends them (`releases/19/briefs/timeline-integration.md:23`) but the plan record confirms no branch was cut (`inputs.md:34`). The candidate is the three `release/19/main` tips.
- **D-2 - `pinokio` OUT OF SCOPE.** The host's broker read cannot reach `pinokio`; recorded as an evidence deficit, not a capability gap.
- **D-3 - Schema-digest mismatch unresolved read-only.** The runtime reports `SCHEMA_DIGEST = 86801699…` while the agent/app clients report `b34b4e1b…` and neither accepts `86801699…` (section 5.3). `contract/artifacts.json` does not contain `86801699…`, so the runtime schema digest cannot be derived from the checked-in artifact manifest alone. The **consequence** (the App's `supportsFullV2Commit()` cannot return true against the runtime tip) is `[INFERENCE]` from the code read; it was not executed.
- **D-4 - Dependency lock divergence.** `astrid-agent` `runtime.lock.json:71` pins `source_commit = 759fa41ed83e8004abd610966379a6e942902c29`, which differs from the runtime pin `889a4159…`. Reproducing the pinned runtime therefore requires overriding or regenerating this lock. The lock is a flat `files` map plus producer metadata; its full dependency closure was **not** enumerated (the 305872-byte `astrid-agent` `requirements/runtime.lock` was not read line-by-line) and no `source_branch` is recorded. The lock's recorded sha256 for the vendored schema *does* match the runtime file (section 2.5), so the divergence is one of revision, not of corrupt content.
- **D-5 - Otto pin not resolvable here.** `otto.toml:4` pins `d0eb3775714513accd155825ba89aaab6acbc8ee`; this object is not present in the local `astrid-dev` worktree ("bad object"). The Otto repository was not fetched, so the pin's content is unverified.
- **D-6 - Threejs renderer unexercised.** The `rendering.threejs` renderer manifest is declared (709 bytes) but no read resolved its behavior; the `@remotion/three 4.0.509` and `three 0.185.1` deps are declared (`app` `package.json:167,169`) but not exercised.
- **D-7 - Plan-record row statuses are records, not product.** The `[x]`/`[ ]` counts in sections 4-5 are literal Progress-column cells read from the dev records at `4cc94539`; a row marked `[x]` on a plan branch is **not** thereby present on `release/19/main`. Plan 18's record carries no `[x]` markers at all, so its landed state is not derivable from the record (section 5.1).
- **D-8 - Recovery banner behavior unexercised.** `RuntimeConnectorRecoveryBanner.tsx` exists in the App pages directory but its behavior against a mismatched-digest runtime was not read line-by-line or run.
- **D-9 - App tree not fully local.** The App's blobless clone fetched trees and specific blobs on demand; a full `git grep` of the App tree timed out and was not completed. Consumers in section 6.1 are those resolved from fetched blobs and listings, not an exhaustive App-wide search.
- **D-10 - No builds, installs, tests, renders or migrations were performed.** Every command in section 8 is a prescription, not an executed fact.
- **D-11 - `md5` is the exchanged-content check only.** It is not the git blob SHA-1; the two-transport comparison in section 2.5 used the API `sha` field for the blob identity, and section 2.5's third check used `sha256sum` against the checked-in lock. No value in this record is quoted with an ellipsis except inside prose where the full value appears earlier.
- **D-12 - Plan 126 `status` absent from the pin.** The 52 `[x]` rows of `plans/126-timeline-statuses/tasks.md` are on the plan's own branches (`release/18/plan-126 0c00e8ff…`, `56fd5cd0…`, `a19f08f0…`); the pinned `release/19/main` trees carry `role: output|source` and no `status` (section 4.2). Nothing here proves the plan's `status` model works, or that its "refuse old `role`" rule has been exercised.
- **D-13 - Cross-repository consumer search is partial.** Section 6.1 lists consumers resolved from fetched blobs and directory listings. A complete `git grep` across all three product trees was not possible within the read budget (the App grep timed out, D-9), so the list is representative, not exhaustive.
- **D-14 - The dev plan records are context, not pins.** Section 2.4 hashes them at `4cc94539` for auditability; `inputs.md:36` states the planning snapshot is a pointer ("Product source links are initial reference only"), so no product claim in this record rests on a plan-record statement alone.

## 11. RS1.1 correction — the independent open format is the OCD-12 reissue, not a legacy donor

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.1` of the `plan-130-reviewer` round-1 finding [`#7897699931`](https://github.com/banodoco/astrid-dev/issues/5303#issuecomment-7897699931). No product repository is checked out on this host, so every product fact below **restates the cited record** and is not re-verified here.*

**What §3.2 got wrong.** §3.2 calls `timeline-config.schema.json` "the open timeline format artifact", the vendored npm version `0.0.2` "the open format declared version", and `vendor/timeline-ops` "the open-format operation vocabulary". Those three are the **legacy Astrid `TimelineConfig` schema, its npm packaging version and its operation vocabulary** — legacy *donors*. Byte-identical legacy schema blobs do not establish the independent open-format handoff.

**The independent open format — the actual target of the mapping** ([`plans/129-open-creative-documents/evidence/ocd-12-reissue-1.md`](../../129-open-creative-documents/evidence/ocd-12-reissue-1.md) `Identity`; manifest json alongside it):

| Subject | Value |
| --- | --- |
| Candidate repository | `banodoco/teimlein` (independent of runtime/agent/app) |
| Candidate revision | `771cdf80dbcda29e18d2cda9bd1fbb2dca73332e` on `release/18/plan-129` |
| Merge / tag commit | `69596fb7058cf59a10dd287aae5ac3275f00e556` (Teimlein PR #29; lightweight tag `open-timeline-0.0.0.dev0`, owner, 13 Dec 2026; **no registry upload**) |
| Archive | `open-timeline-0.0.0.dev0.tar.gz`, SHA-256 `2fbdd8011067c6ac6240cd021fc04af5e14c4c08668559688c2d45dcde805db0`, 124 files |

**Disposition of the artifacts §3.2 named:**

- `timeline-config.schema.json` (runtime `contract/schemas/…`, agent `astrid/core/timeline/schema/…`, app `vendor/timeline-schema/python/…`; three byte-identical copies, md5 `bb18280406835f7366265999e6f2b291`, blob `968cf070e312f7d156fcee6a6c60307c8fb59d00`) — **legacy donor**, not the open format. Recorded separately as legacy.
- App npm `@banodoco/timeline-schema` version `0.0.2` — **legacy packaging version**, not the open-format version.
- App `vendor/timeline-ops/typescript/src/ops.ts` — **legacy operation vocabulary**, not the independent operation vectors.

**Absent integrations — recorded as absent.** AOT-1 does **not** establish the corresponding independent package, parser, bindings, profile, operation vectors and loss matrix as the target of the mapping (findings RS1.5/RS1.7 own that matrix; `AOT-3` owns the approved mapping). The paired legacy↔OCD-12 artifact comparison does not exist in this record and is not claimed.

**Resolves:** `RS1.1` (identity/pin half; the operation matrix and reverse mapping belong to `RS1.5`/`RS1.7`).

## 12. RS1.2 correction — reproducible tuple, and `supportsFullV2Commit()` is **true** at the pin

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.2` of the `plan-130-reviewer` round-1 finding [`#7897699931`](https://github.com/banodoco/astrid-dev/issues/5303#issuecomment-7897699931). Read-only: the App files below were fetched raw at the pin (`raw.githubusercontent.com`); no product repository is checked out on this host.*

**What §3.1 got wrong.** §3.1 concluded the App's `supportsFullV2Commit()` "cannot return true" against the pinned Runtime because the App generated `SCHEMA_DIGEST` (`sha256:b34b4e1b…`) differs from the Runtime `SCHEMA_DIGEST` (`sha256:86801699…`). That compares the wrong two values: `supportsFullV2Commit()` reads **module constants**, not the connected server's digest.

**Verified at `astrid-app@857acedc05305576a2d998579e697004e46068ee`, `src/integrations/runtime/contract-metadata.ts`.** The function body is:

```ts
return PROTOCOL === 'workspace.v1' && (CONTRACT_VERSION as string) === '0.2.15'
  && COMPONENT_MANIFEST_SHA256 === 'sha256:7b74a8df08c86bbd8168d11272f13abd3e76becc2bcb4cbed799f11dc2f85f34'
  && FULL_V2_SCHEMA_DIGESTS.has(SCHEMA_DIGEST)
  && (OPERATIONS as readonly string[]).includes('commitTimeline')
  && (OPERATIONS as readonly string[]).includes('listTimelineCommits');
```

Every operand is a literal from `src/integrations/runtime/generated-contract-metadata.ts` at the same pin: `PROTOCOL = "workspace.v1"`, `CONTRACT_VERSION = "0.2.15"`, `COMPONENT_MANIFEST_SHA256 = "sha256:7b74a8df08c86bbd8168d11272f13abd3e76becc2bcb4cbed799f11dc2f85f34"`, `SCHEMA_DIGEST = "sha256:b34b4e1b7efeab23c7c85508a5b5249a0da496863babe7dd982bacd96b4abd22"` — which is a member of `FULL_V2_SCHEMA_DIGESTS` (`contract-metadata.ts`, comment "Release 17 Runtime 35a1cda7") — and `OPERATIONS` includes **both** `commitTimeline` and `listTimelineCommits`. **All six predicates hold, so `supportsFullV2Commit()` returns `true` at the pin.** §3.1's opposite conclusion is withdrawn.

| Component | Pin | Reports |
| --- | --- | --- |
| `astrid-runtime` | `889a4159…` | `SCHEMA_DIGEST = sha256:86801699…`, `COMPONENT_MANIFEST_SHA256 = sha256:7b74a8df…` (`runtime_protocol/contract_metadata.py:3-5`) |
| `astrid-agent` | `895d7695…` | `CONTRACT_VERSION = 0.2.15`, same manifest, `SCHEMA_DIGEST = sha256:b34b4e1b…`; `runtime.lock.json` `source_commit = 759fa41e…` |
| `astrid-app` | `857acedc…` | generated `CONTRACT_VERSION = 0.2.15`, same manifest, `SCHEMA_DIGEST = sha256:b34b4e1b…` |

**The digest divergence is by design, and it is what the static gate is built to tolerate.** The App/Agent generated client names its own `SCHEMA_DIGEST` (`b34b4e1b…`), while the connected Runtime pin serves `86801699…`. The **live** compatibility path is the separate accepted-set check: `contract-metadata.ts` exports `RUNTIME_ACCEPTED_SCHEMA_DIGESTS = [RUNTIME_SCHEMA_DIGEST, ...LEGACY_RUNTIME_SCHEMA_DIGESTS]` from `src/integrations/runtime/runtime-update-contract.mjs`, which lists ten legacy digests. **`sha256:86801699…` is not among them at the pin**, so the *static* commit-ABI gate passes but the *live* handshake against this exact Runtime pin is **not yet shown**; `AOT-3` must confirm it on the installed candidate. This is the "separate live compatibility check" RS1.2 asks to trace (`runtime-update-contract.mjs`, not `contract-metadata.ts`).

**Reproducible tuple / update matrix (source-derived).** Installed baseline = Runtime `889a4159…` + Agent `895d7695…` + App `857acedc…`, manifest `sha256:7b74a8df…` on all three. The update matrix is the App's accepted digest set: `b34b4e1b…` (generated current) plus the ten `LEGACY_RUNTIME_SCHEMA_DIGESTS` (`runtime-update-contract.mjs`). A candidate Runtime whose served digest is outside that set is **not** a compatible installation and must be blocked or given an explicit override; no such override exists at the pin.

**Resolves:** `RS1.2` — tuple recorded, the false `supportsFullV2Commit()` conclusion corrected, and the live handshake against `86801699…` carried to `AOT-3` as an open installed-check.

## 13. RS1.3 correction — narrowing the AOT-1 claim and the baseline proof index

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.3` of the same finding. No product repository is checked out on this host; nothing below is re-executed.*

**What §5/§7 overclaimed.** §5 and §7 read as if AOT-1 established shipped native-edit and dependable-save **behaviour**; a read-only source record cannot. AOT-1 delivers a **source inventory and a proof index**, not a captured-output comparison and not installed renderer behaviour. The two are separated here.

**(a) Source inventory — the load-bearing consumers AOT-1 did resolve.** From §3.1/§6.1 at the pin:

| Shipped behaviour | Consumer at the pin | Class |
| --- | --- | --- |
| Native edit → immutable commit (Plan 18/121) | `astrid-agent astrid/sdk/timeline/commit.py` (96541 B) → Runtime `commitTimeline` (`runtime_protocol/service.py:3337`); App client `src/integrations/runtime/timeline-commit-types.ts` (27405 B) | source inventory |
| Dependable save / handoff (Plan 63) | App `src/tools/video-editor/hooks/useTimelineSave.ts` → `createTimelineLocalSaveHandoff` → Runtime receipt; inverse at `src/tools/video-editor/hooks/timelineLocalSaveHandoff.ts:408` | source inventory |
| Copied-film selector (Plan 121) | `astrid-runtime tests/test_timeline_commit_film_fixture.py` + `tests/timeline_commit_film_fixture.py` | focused selector (below) |
| Media short-id (Plan 131) | `astrid-agent astrid/sdk/media_ids.py` | source inventory |

**(b) Baseline proof index — what is *runnable* vs what is *deferred*.** The one read-only selector AOT-1 can name with certainty on the Runtime checkout is `python3 -m pytest -q tests/test_timeline_commit_film_fixture.py` (Runtime root; the row itself records it as a historical baseline, not migration success). The **captured-output comparison and installed renderer behaviour are AOT-4/AOT-5 obligations** (`integration.md:14`) and are explicitly **not** claimed at AOT-1; recording them here as run would overstate a source trace.

**(c) Completion accounting (honest residual).** Section 6.1's consumer list is **representative, not exhaustive** (D-13: the App `git grep` timed out). Completing it to an exhaustive per-file census needs an unrestricted grep over the three product trees, which the read budget at this host did not permit. Recorded as residual **D-13 (unresolved)** with the oracle: a maintainer with the three checkouts runs `git grep -n <symbol> <pin>` per repo and appends the hits to §6.1. No claim in this record depends on the list being exhaustive.

**Resolves:** `RS1.3` — the claim is narrowed to a source inventory + proof index; captured-output/installed-renderer proof is reassigned to AOT-4/AOT-5; the inventory residual is D-13 with a named oracle. Not a migration-safety blocker at R19's read-only gate.

## 14. RS1.15 correction — provenance and readiness claims made internally consistent

*Records-only correction (timeline-integration-orchestrator, 21 Dec 2026), resolving Plan 130 `RS1.15`. Read-only: the product files were fetched raw at the §1 pins; no product repository is checked out on this host. This section is the **provenance/consistency** repair for AOT-1/AOT-2; it asserts no technical acceptance.*

**What was inconsistent, and the correction.**

1. **"Every cited file is hashed" + a `lines` column (AOT-2 §1, §7, §16, §271, §280).** Withdrawn. AOT-2 §1's columns are `Repo | Path | Bytes | md5` — there is **no `lines` column**. Coverage was extended to the files the finding named as omitted; fetched raw at the §1 pins:

| Repo | Path | Bytes | md5 |
| --- | --- | --- | --- |
| agent | `astrid/core/rendering/profile.py` | 10698 | `0a9cf69668b7075879499bd177254f41` |
| agent | `astrid/core/timeline/banodoco_schema.py` | 24347 | `c04dd04eec11e9b9dc4e84d2444831d3` |
| app | `src/tools/video-editor/data/shotCompositionTiming.ts` | 5561 | `900394df3c71f5d4e58c44a05cc3f51c` |
| app | `src/tools/video-editor/hooks/useTimelineSave.ts` | 70964 | `a6c8f5624a868d4541ab430bf07824c5` |

Every citation not in this table or in §2 (AOT-2) is labelled **unverified at this host** rather than implied hashed.

2. **Requirements lock vs producer lock (AOT-1 §8 step 5, corrected in place).** The two are distinct: the **requirements lock** is `astrid-agent requirements/runtime.lock` (305872 B), the **producer lock** is `astrid-agent runtime.lock.json` (3800 B, md5 `700765e415e92a6d81f8727258acb00d`) whose `source_commit = 759fa41e…` ≠ the runtime pin `889a4159…`. A producer-branch receipt is **not** candidate behaviour.

3. **Dev pin abbreviated.** The reviewed dev revision is `banodoco/astrid-dev main` `4cc945391900b11be8af539c8567833b8ec4943b` (AOT-1/AOT-2 review) and the current reviewed head is `5bf1ee8cdc12e3a1f0858a49fbf018655efbcbaf`; both are recorded full-40-hex, never abbreviated.

4. **`inputs.md` — actual overlap/base disposition, not a planning snapshot.** Recorded now in [`inputs.md`](../inputs.md) `Source identities` (RS1.15): no `release/19/plan-130` branch was cut (AOT-1 D-1), the candidate is the three `release/19/main` tips + dev `main`, and **pin invalidation** applies — any change to a §1 pin or blob invalidates every dependent claim in AOT-1/AOT-2 until re-fetched.

5. **Progress vs the reviewed head; no inferred acceptance.** `AOT-2` is recorded complete at the requested reviewed SHA `c8fb8f9e0e6aa08d02766fc5e0d0834f5849c6fc` ([#5329](https://github.com/banodoco/astrid-dev/pull/5329)). RS1's **single round is consumed** (rounds used 1 of 1, verdict HOLD) and the **AOT-3 hold is retained** until every RS1 finding has an explicit disposition — a merged records PR is **not** technical acceptance.

**Resolves:** `RS1.15` — hash coverage corrected to the named files with bytes+md5, the two locks separated, the dev pin recorded full-40-hex, `inputs.md` given the real base/overlap+invalidation rule, and readiness claims reconciled against the exact reviewed head with the AOT-3 hold retained.
