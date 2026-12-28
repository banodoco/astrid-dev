# PC-1 — Pinned base tuple, frozen simplified envelope metadata and synthetic fixtures (`148a`)

| Metadata | Value |
|---|---|
| Plan | 148 — Personal cloud workspaces (`148a`) |
| Task | `PC-1` — "Pin compatible base tuple, freeze simplified envelope metadata, and build synthetic positive/negative fixtures" |
| Route | `N` (bounded fixture task, explicit inputs and thresholds) |
| Date | 2026-12-28 |
| Base tuple verified | 2026-12-28T04:05Z |
| Authority | Owner rulings [`#5476/8107943419`](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8107943419) (idle capacity, synthetic `PC-1`, no machine launch, no `PC-4`, no release merge), [`#5476/8110790197`](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8110790197) (draft envelopes and synthetic fixtures only), [`#5476/7950495359`](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-7950495359) item 1 (`AOT-FC` simplified envelope metadata) |
| Findings addressed | Pass-2 `V2-2` (conditional mandatory client-side encryption), `V2-4` (stale-but-valid checkpoint must refuse terminate), `V2-7` (whole-workspace `A+B` recovery distinct from the A-only realm), `V2-8` (explicit Plan 80 producer choice) |
| Constraints honoured | draft envelopes + synthetic fixtures only · zero Python CAS store (`cas/sha256/`) · zero product-repo edits · zero merges into `release/18`, `release/19` or any release branch · no machine launch or new spend |
| Deliverables | `evidence/pc-1-baseline-and-fixtures.md` (this file), `evidence/envelope-v1.schema.json`, `evidence/generate_pc1_fixtures.py`, `evidence/fixtures/` |

## 1. Re-derived four-repo base tuple

Isolated `project/148a-cloud-workspace` branches were cut from `origin/main` (`astrid-dev`) and `release/19/main` (`astrid-agent`, `astrid-app`, `astrid-runtime`) as recorded in the Owner ruling. Every value below was read live from the GitHub API on 2026-12-28, not copied from planning text.

| Repository | Ref | Commit | `runtime.lock.json` `source_commit` |
|---|---|---|---|
| `banodoco/astrid-dev` | `project/148a-cloud-workspace` | `d234195999e95decfec4900d369b3fee8558494a` | n/a |
| `banodoco/astrid-agent` | `project/148a-cloud-workspace` | `9d44f3f966510bc28e8a208890cc88f17e39d05b` | `603972c9bdbd4001eb8cab32b4352b83fd481e0a` |
| `banodoco/astrid-agent` | `release/19/main` | `9d44f3f966510bc28e8a208890cc88f17e39d05b` | `603972c9bdbd4001eb8cab32b4352b83fd481e0a` |
| `banodoco/astrid-agent` | `main` (R18) | `2f46c6bb8d357d283bc7e41340f4efec865c4f9f` | `319f9492eb8ce8237cd335e706cad25509489fe3` |
| `banodoco/astrid-agent` | `release/19/plan-80` | `9dccfcd5184a5608a4f02bc785c8b8cfb8e7f73b` | `3fa2265c7937a903c0d8362ced4d6a10b1f555e9` |
| `banodoco/astrid-app` | `project/148a-cloud-workspace` | `9b8e50b79cd6cad7968817262a6e40ea24320401` | `e0213fc22c659ac5731a58e756e0f6a55360b381` |
| `banodoco/astrid-app` | `release/19/main` | `9b8e50b79cd6cad7968817262a6e40ea24320401` | `e0213fc22c659ac5731a58e756e0f6a55360b381` |
| `banodoco/astrid-app` | `main` (R18) | `fcbaec4fff91e7783064570d19d80219508d1899` | `319f9492eb8ce8237cd335e706cad25509489fe3` |
| `banodoco/astrid-runtime` | `project/148a-cloud-workspace` | `7bc42ec217d418ed53341909b9172c4e6f201110` | n/a (is the pinned source) |
| `banodoco/astrid-runtime` | `release/19/main` | `7bc42ec217d418ed53341909b9172c4e6f201110` | n/a |
| `banodoco/astrid-runtime` | `main` (R18) | `bf2ee05eafed234a94e75b0b94f0549181bfb75c` | n/a |

`astrid-agent@release/19/plan-80` is **7 commits ahead / 919 behind** `release/19/main` (`compare` status `diverged`). `astrid-app#568` — "R19 Plan 35 App landing — forward-merge `release/19/main` into `release/19/plan-35`" — is **OPEN**.

### 1.1 Runtime pin drift reconciliation

The planning text (`plan.md`, `tasks.md`, `inputs.md`) cites three Runtime pins: `759fa41e…`, `889a4159…`, `8ec76ce0…`. All three are **stale**. The live re-derived pins are:

| Drift slot | Planning-time value (stale) | Live value (2026-12-28) | Where the live pin lives |
|---|---|---|---|
| Runtime pin held by Agent `main` / R19 at planning time | `759fa41ed83e8004abd610966379a6e942902c29` | `603972c9bdbd4001eb8cab32b4352b83fd481e0a` | `astrid-agent@project/148a-cloud-workspace` and `@release/19/main` `runtime.lock.json` |
| `astrid-runtime@release/19/main` | `889a4159bb84699a6be51a7e886291446d3bb938` | `7bc42ec217d418ed53341909b9172c4e6f201110` | the Runtime branch itself |
| `astrid-runtime@main` (R18) | `8ec76ce0b7812fcdd06ea9c0bd37040f74d5a896` | `bf2ee05eafed234a94e75b0b94f0549181bfb75c` | the Runtime branch itself (the `canonical_schema.py` read for §3 is the R19 line, fetched separately) |

`astrid-app` carries its own Runtime pin (`e0213fc2…` on both `project/148a-cloud-workspace` and `release/19/main`; `319f9492…` on `main`), which does **not** match the Agent pins. This is expected: the App and the Agent pin the Runtime independently. The compatible `148a` tuple is the **`project/148a-cloud-workspace` set only** — Agent `9d44f3f9` + App `9b8e50b7` + Runtime `7bc42ec2` + astrid-dev `d2341959`. No Agent/App/Runtime pin was re-pointed by this task (zero product-repo edits).

## 2. Plan 80 producer disposition (`V2-8`)

Verified live against `banodoco/astrid-agent`:

| Ref | `astrid/sdk/remote.py` producers present | `import_media_file`? |
|---|---|---|
| `release/19/plan-80` (`9dccfcd518`) | `import_file` `:1941`, **`import_media_file` `:1997`**, `import_directory` `:2121` | **yes** |
| `release/19/main` (`9d44f3f9`) | `import_file` `:1829`, `import_directory` `:1909` | no |
| `main` R18 (`2f46c6bb`) | `import_file` `:1828`, `import_directory` `:1908` | no |

`import_media_file` was introduced by commit `4d570387e8` ("Plan 80 IP-1: place an import result or a `variant:<id>` handle, and the CLI single-file route", committed 2026-12-22T11:32:34Z), with `e745facfbb` ("Plan 80 IP-3: the Agent clones first") on the same branch. The Pass-2 report cites `remote.py:1907,1940`; those line numbers belong to an earlier `release/19/plan-80` revision — the live numbers are `:1941`/`:1997`.

**Disposition (the explicit choice `V2-8` requires).**

1. **Synthetic fixtures proceed unblocked now.** They are draft envelopes over a synthetic closure and depend on no Agent producer code. The producer contract they pin is the *readability* one: every take carries `object_id` + `generation_id` + `variant_id` (`envelope-v1.schema.json` `$defs.take`, required), and `digest_coverage.media_digests` is keyed by object id. This is exactly the "resulting object digest and generation/variant IDs must be readable" requirement, and `--verify` fails if any of the three fields is empty.
2. **Live Plan-80 import-producer integration waits.** It is not on `release/19/main` (`9d44f3f9`) and therefore not on the `148a` base tuple. It lands only when Plan 80 reaches `release/19/main`, or via an explicit isolated cherry-pick of `4d570387e8` (+ `e745facfbb`) onto a `project/148a-cloud-workspace` branch inside `PC-3a`/`PC-3`. `PC-1` performed **no** cherry-pick and made no product edit.
3. **No compatible-tuple ambiguity remains:** the `148a` tuple is the four `project/148a-cloud-workspace` commits in §1. The producer is a *producer-side* dependency of `PC-3`/`PC-3a`, not of `PC-1`.

## 3. Plans 35/146 state classification

Line numbers below are from the live R19 `canonical_schema.py` (`banodoco/astrid-runtime@release/19/main` `7bc42ec2`, downloaded byte-for-byte to `/tmp/r19_canonical_schema.py`, 581 lines; `CANONICAL_FORMAT_ID = "astrid-runtime-sqlite-v1"` at line 10, `runtime_schema` at lines 54–58). `CREATE TABLE <name>` block ranges are given inclusive of the closing `);`.

| Class | Portable? | Carrier | Live `canonical_schema.py` lines |
|---|---|---|---|
| **`project`** | yes | realm SQLite | `runtime_schema` 54–58 · `realm` 60–63 · `projects` 64–69 · `objects` 70–73 · `project_objects` 74–78 · `task_specs` 79–82 · `runs` 83–87 · `tasks` 88–96 · `events` 97–101 · `timelines` 155–158 · `timeline_shots` 159–163 · `timeline_references` 164–167 · `project_documents` 168–173 · `generations` 193–198 · `generation_variants` 199–209 · `timeline_revisions` 210–215 · `media_relations` 224–231 · `recovery_checkpoints` 242–250 · `command_idempotency` 251–257 · `managed_output_associations` 348–371 |
| **`user`** | yes, **rebindable to a fresh actor** | realm SQLite, `actor_id`-keyed | `project_document_owners` **174–180** (row key is `document_id`; the table *carries* `actor_id TEXT NOT NULL CHECK (length(actor_id) > 0)`) · `user_preferences` **181–185** (PK `actor_id`) · `user_app_state` **186–192** (PK `(actor_id, key)`) · `project_selections` **297–301** (PK `(actor_id, scope)`) |
| **`device`** | **no** — excluded from portable export | App client storage, not the realm DB | absent from `canonical_schema.py` by construction (`astrid-app` `src/shared/settings/settingsStore.ts`) |
| **`machine`** | **no** — excluded | deployment pins, not the realm DB | absent from `canonical_schema.py` by construction (`astrid-agent` `runtime.lock.json` `source_commit`) |
| **`secrets`** | **no** — excluded | Runtime auth store / OS keychain, never the realm DB | absent from `canonical_schema.py` by construction (bearer credentials, SSE-KMS data keys, backup HMAC keys) |
| **`realm` lifecycle (custody, not portable state)** | — | realm SQLite | `realm_lifecycle` 232–236 · `runtime_lifecycle` 237–241 |

### 3.1 Corrections to the planning citations

`tasks.md` cites `canonical_schema.py:174-185,290-294`. Both spans are wrong in detail:

- **`174-185` straddles two tables.** It covers `project_document_owners` (174–180) *and* `user_preferences` (181–185). The actor-state group is really `174–192`.
- **`290-294` is not `project_selections`.** Lines 288–295 are `reference_links` (`CREATE TABLE reference_links` at 288, `CHECK (from_reference_id <> to_reference_id)` at 294, `);` at 295). `project_selections` begins at **297** and ends at **301**; hence `297-301`.
- **"three `actor_id`-keyed tables" needs a membership correction.** Exactly three tables are *keyed* by `actor_id` — `user_preferences`, `user_app_state`, `project_selections`. `project_document_owners` is keyed by `document_id` and merely carries a `NOT NULL actor_id` column. So the four-table actor-state group is *three `actor_id`-keyed tables plus one `document_id`-keyed table that carries an actor*. The envelope schema records this in the `project_document_owners` description so no downstream reader re-derives the wrong rule.
- `objects` is `70-73` and `runs` is `83-87` as cited — those two spans are correct.

The exclusion of `device`, `machine` and `secrets` is proven *structurally*, not merely asserted: `envelope-v1.schema.json` sets `additionalProperties: false` at the envelope root and at `archive`, so an envelope that carried `device`, `machine` or `secrets` fails schema validation. `--verify` additionally asserts the absence of those three keys on every generated envelope.

## 4. Frozen simplified envelope metadata (`130 AOT-FC`, ruling item 1)

`envelope-v1.schema.json` (JSON Schema draft 2020-12, `$id` = the repository URL of the file). It is a **per-plan draft** consumed by `130 AOT-FC`; the canonical contract page and cross-language golden byte vectors remain owned by `AOT-FC` (Plan 130), and Plan 148 redefines nothing.

Distinct version fields, never one collapsed field:

| Field | Rule |
|---|---|
| `envelope_version` | `const "148a.draft.v1"` — any other value **fails closed** as `unsupported_envelope_version` |
| `archive_version` | `formatVersion` string, `.astrid` archive transport version |
| `timeline_version` | `formatVersion` string, Open Timeline document version |

`formatVersion` itself forbids `"148a.draft.v1"`, and the consumer enforces pairwise distinctness of the three fields (`duplicate_format_version`) because JSON Schema has no cross-field inequality keyword. This is recorded in the schema `description` rather than silently assumed.

Stable lineage and identity: `source_project_id`, `source_timeline_id`, `fork_id`, `parent_revision`. Exactly one fork id; no second lineage field exists.

Exact digest coverage (`digest_coverage`): `archive_sha256` (SHA-256 over the canonical archive closure), `timeline_sha256`, `media_digests` (object id → `sha256:<64 hex>`, non-empty), `snapshot_head` and `live_head`. Digests are named **once**; nothing is restated elsewhere in the envelope.

Explicit encryption/trust metadata (`encryption`): `trust_boundary` ∈ {`cloud_operators_inside`, `cloud_operators_outside`}, `sse_kms_required` `const true`, `client_side_encryption_required` (boolean), `key_custody` `const "external_non_colocated"`.

Fail-closed rules encoded in the schema itself:

- `additionalProperties: false` at the envelope root, `digest_coverage`, `encryption`, `archive`, and every fixed-shape object in `$defs` (self-checked by `--verify`, which fails if any object-with-`properties` subschema lacks it).
- **`V2-2`** — `allOf` → `if`/`then`: when `trust_boundary == "cloud_operators_outside"` then `client_side_encryption_required` must be `true`. SSE-KMS alone is not sufficient and the case is rejected at the schema level as well as by the semantic gate.

Absent by construction (zero duplicate metadata, zero speculative negotiation, zero Python CAS store layout): no capability-negotiation block, no extra fork/lineage field, no duplicated version or identity field inside `archive`, and no `cas/sha256/` path, index or store description anywhere in the schema.

## 5. Fixtures

`generate_pc1_fixtures.py` is stdlib-only Python 3, strictly deterministic (fixed ids, fixed `2026-12-27T00:00:00Z` timestamps, sorted keys, one trailing newline). It offers `--output-dir <dir>` (default `fixtures`) and `--verify`, which validates the schema file itself, re-derives every fixture in memory and compares it byte-for-byte against disk, validates every positive envelope against the schema, runs the semantic refusal gate, and asserts the per-fixture invariants. Exit status is 0 only when all of that holds.

| Fixture | Kind | Expectation |
|---|---|---|
| `positive_workspace_a0_b.json` | positive | two-film workspace `A₀`+`B`: one managed CAS digest shared by both, A₀-only and B-only digests, nested edits depth 0/1/2 and an unselected take in A₀, `actor_id`-keyed Runtime user state, and `device`/`machine`/`secrets` marked excluded; `remote_fork` records that B-only digests must never reach realm `A₁` |
| `positive_envelope_a0.json` | positive | schema-valid draft envelope wrapping `A₀`; **zero** refusal codes |
| `positive_whole_workspace_ab_backup.json` | positive | `V2-7` whole-workspace `A+B` backup restored into a recovery root distinct from realm `A₁`, fresh actor provisioning with `bearer_tokens_copied: false`, equal inventory, excluded `device`/`machine`/`secrets` |
| `negative_missing_object.json` | negative | refuses `missing_object` — declared media digest absent from the archive closure (semantic, on a schema-valid envelope) |
| `negative_nonportable_custom_effect.json` | negative | refuses `nonportable_project_pack_effect` — project-pack effect with `portable: false` (semantic, on a schema-valid envelope) |
| `negative_unsupported_envelope_version.json` | negative | fails closed `unsupported_envelope_version` — `envelope_version: "148a.draft.v999"` (schema **and** semantic rejection) |
| `negative_stale_checkpoint_head.json` | negative | refuses `stale_checkpoint_head` — `snapshot_head: "rev-001"` vs `live_head: "rev-002"` (`V2-4`; semantic, on a schema-valid envelope) |
| `negative_missing_client_encryption.json` | negative | refuses `missing_required_client_encryption` — `trust_boundary: "cloud_operators_outside"` with `client_side_encryption_required: false` (`V2-2`; schema **and** semantic rejection) |
| `index.json` | index | generated manifest of the eight fixtures above with their SHA-256 digests and expected refusal codes |

`--verify` asserts that each negative fixture produces **exactly one** refusal code (isolation), that `negative_unsupported_envelope_version` and `negative_missing_client_encryption` are *schema-invalid* (true fail-closed), and that the other three negatives are *schema-valid but semantically refused* (proving the refusal is a semantic gate, not a parse failure).

## 6. Digests

SHA-256 over the exact bytes of each artefact, produced 2026-12-28:

| Artefact | SHA-256 |
|---|---|
| `evidence/envelope-v1.schema.json` | `80cdf7d96f6a025684feaed5aa387f92dfea60510805d4f2c5217a2c5298d74a` |
| `evidence/generate_pc1_fixtures.py` | `dc88ee37e957d19cb305b32291390e595fe1b61bb09b0a05d04ce876152d9bb9` |
| `evidence/fixtures/index.json` | `bcc751b084489ef42dad33ebf5a7b36601bca38adab08e25510ff9ee50ddd421` |
| `evidence/fixtures/positive_workspace_a0_b.json` | `a9ef3d55a3921163de3e6cd240b766d305a711293b547c55ec6c9920b4e05c8c` |
| `evidence/fixtures/positive_envelope_a0.json` | `ee8e099ae21828433b1bc0d2904f8ed97c53e584d5bba448cfbde1b8a9120fd2` |
| `evidence/fixtures/positive_whole_workspace_ab_backup.json` | `249dbb756c1ad8bdfc90ed16a8dd89d35457b6b08cd0dec151e48e413e7cea17` |
| `evidence/fixtures/negative_missing_object.json` | `186c5534fbb170845f8cbfbac33502cf25dbfe77db9c807f58127f7b76de4818` |
| `evidence/fixtures/negative_nonportable_custom_effect.json` | `1ff72abcaf479e346712a1890fbbd5e74130565ef5131a7c5a49921f77697555` |
| `evidence/fixtures/negative_unsupported_envelope_version.json` | `f2e086cc13bb2353b3943e11dcc4087302ddba60494f9ad5d480636dc99fa958` |
| `evidence/fixtures/negative_stale_checkpoint_head.json` | `e820ae85f74f2b7d0ad55d08d07511f410329208f070fa202941731fda2e389c` |
| `evidence/fixtures/negative_missing_client_encryption.json` | `569c8c367b776191d0bb6826990520568d4349605153f1b6dfdc772e97f97d23` |

## 7. Verification

Command, run from `plans/148-personal-cloud-workspaces/evidence/`:

```
python3 generate_pc1_fixtures.py --output-dir fixtures --verify
```

**Exit status: `0`.** Verbatim output:

```
wrote 9 files to fixtures
sha256 bcc751b084489ef42dad33ebf5a7b36601bca38adab08e25510ff9ee50ddd421  index.json
sha256 569c8c367b776191d0bb6826990520568d4349605153f1b6dfdc772e97f97d23  negative_missing_client_encryption.json
sha256 186c5534fbb170845f8cbfbac33502cf25dbfe77db9c807f58127f7b76de4818  negative_missing_object.json
sha256 1ff72abcaf479e346712a1890fbbd5e74130565ef5131a7c5a49921f77697555  negative_nonportable_custom_effect.json
sha256 e820ae85f74f2b7d0ad55d08d07511f410329208f070fa202941731fda2e389c  negative_stale_checkpoint_head.json
sha256 f2e086cc13bb2353b3943e11dcc4087302ddba60494f9ad5d480636dc99fa958  negative_unsupported_envelope_version.json
sha256 ee8e099ae21828433b1bc0d2904f8ed97c53e584d5bba448cfbde1b8a9120fd2  positive_envelope_a0.json
sha256 249dbb756c1ad8bdfc90ed16a8dd89d35457b6b08cd0dec151e48e413e7cea17  positive_whole_workspace_ab_backup.json
sha256 a9ef3d55a3921163de3e6cd240b766d305a711293b547c55ec6c9920b4e05c8c  positive_workspace_a0_b.json
schema 80cdf7d96f6a025684feaed5aa387f92dfea60510805d4f2c5217a2c5298d74a  envelope-v1.schema.json
OK: fixtures deterministic, schema fail-closed, refusal invariants hold
```

Determinism check: the command was run **twice** into the same directory; `sha256sum` over the two directory states (`diff <(sha256sum run-1/* | sort) <(sha256sum run-2/* | sort)`) reported **no differences** — all nine files are byte-identical across runs, and the nine printed digests match the table in §6.

## 8. Limits

Read-only against the four remotes (GitHub API) plus local inspection of `/tmp/r19_canonical_schema.py`. No product repository was modified, no release branch was merged into, no machine was launched, no AWS/S3 resource was created, and no Python CAS store was introduced. The fixtures are synthetic: they do not exercise the live Runtime, door transport, S3 durability, or the Plan 80 producer. `PC-1` therefore claims schema-level and fixture-level proof only; `PC-3a`/`PC-3`/`PC-4` carry the executable and live evidence.
