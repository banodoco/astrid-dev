Cause: The test at tests/packs/test_portfolio_parity.py:124-125 bans top-level `extensions:` in v3 manifests, but v3 keeps `extensions:`.
Kind: stale-test for all three ids, because deliberate v3 schema and product changes after the test rule kept `extensions.astrid` blocks and live readers.
Evidence: Ran `bash scripts/worker-env/agent-pytest.sh -v -rA` on the three ids; each first failed at tests/packs/test_portfolio_parity.py:125 with `v3 manifest must not declare extensions:`.
Evidence: The v3 schema at astrid/core/pack/schemas/v3/pack.json lists `extensions` as an allowed object property and has no `content` property.
Evidence: Commit 71d43e003 (2026-10-14) created the v3 schema without `extensions`; commit 5aeba563e (2026-10-16) then added the test ban.
Evidence: Commit 30c9294d6 (2026-10-29, "36 G29 v3 generation extension schema") added `extensions` to the v3 schema, after the test rule.
Evidence: astrid/core/pack/permissions.py:124-190 allowlists `astrid` under extensions, and lines 198-238 validate `generation_availability` and `output_result_exemptions`.
Evidence: astrid/core/pack/canonical.py:621 freezes extensions for v3 too, and astrid/core/pack/loader.py:554-557 normalizes them via `_optional_pack_extensions`.
Evidence: `test_validator_accepts_pack` passed locally for runpod, training, vibecomfy, and rendering, so the product validator accepts these blocks.
Evidence: runpod at astrid/packs/runpod/pack.yaml:990 declares only `output_result_exemptions`; astrid/core/execution/capability_ledger.py:380-390 reads it and otherwise raises a missing-policy error.
Evidence: Commit a412d8a91 (2026-11-07) moved runpod exemptions into the manifest, and commit c0f505d4d (2026-11-10) added the claim actions.
Evidence: training at astrid/packs/training/pack.yaml:44 declares `generation_availability` and `output_result_exemptions`; astrid/core/generation/availability.py:40 reads the first block.
Evidence: Commit 353b0c74c (2026-11-05) added both training blocks, and commit 2caeb813f (2026-11-05) replaced availability.json with the pack extensions reader.
Evidence: vibecomfy at astrid/packs/vibecomfy/pack.yaml:1107 declares `skills.default`, `generation_availability`, and `output_result_exemptions`.
Evidence: astrid/skills/__init__.py:53 reads `skills.default`; commit 90dbf03fe (2026-11-10) added it, commit c28c736b7 (2026-11-08) restored generation availability, and commit a412d8a91 added exemptions.
Evidence: Eight shipped v3 packs declare `extensions:`, no shipped pack declares `content:`, and the v3 schema has no alternate field for these three blocks.
Evidence: The rendering id fails the same way locally, but it is outside this card and held live.
Proposed fix: Change only tests/packs/test_portfolio_parity.py:13-14, 117, and 123-125 to ban only `content:`, not `extensions:`; keep all pack.yaml files unchanged.
Proposed fix: This is the rule 3 stale-test fix, sourced by commit 30c9294d6 and the v3 schema file, both after the test rule in commit 5aeba563e.
Proposed fix: It changes an assertion's meaning in the test, so it needs the normal review; it changes no product deadline and no Runtime release.
Proposed fix: Prove it by rerunning the three ids with `-v -rA`, then the whole test file and `test_validator_accepts_pack` for the touched packs.
Proposed fix: The follow-up must wait for AG-P1b, because commit 9ae66a617 on task/91/AG-P1b edits the same test file, though at different lines.
Open questions: Commit dating here used parent objects in the shared shallow repository, because this worktree has depth 1; the orchestrator should confirm the same dates on the full history.
Open questions: The prune file evidence/release-15-b324d7c1/prune-candidates.md is absent in this checkout, so rule 0 could not be applied from local files.