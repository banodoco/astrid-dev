# Plan 121 joined selector readback — 3 December 2026

This is local CPU evidence on candidate trees, not a Release 16 qualification or installed proof. The Lead confirmed the frozen peer binding in #2696 comment 7372882549. No hosted product CI, paid venue, GPU or tracked pin change was used.

## Agent AG-A8, AG-B7 and AG-B10

Agent candidate `4de5fbac8b6391b2bf714c6ecaac32d565b63026`, base `95948b453bb1572f7efc7aadc82fb19839016daa`; Runtime `6312cb56f92127f799df59095edc6c462f205239`; Python 3.13.14, pytest 9.0.2. The separately provisioned environment used locally verified pinned Runtime, VibeComfy `c6c897c24556cadf6b36b0ec2e8235bcfad3600c` and lifecycle `9f88ef7640bc664f697112d966ecefa123d44340` objects. Installed Runtime and client Python files were byte-compared with the pinned Runtime sources. An environment-local .pth placed the Agent checkout before VibeComfy to prevent its tests package shadowing Agent subprocess helpers; no tracked source changed. This is not a completed stock setup.

All 124 IDs from `plans/91-agent-main-green/evidence/release-15-514499de/cards/AG-{A8,B7,B10}.tsv` collected with integration explicitly selected. [agent-by-id.tsv](agent-by-id.tsv) records latest individual results and baseline observations. B7: 15 failed on candidate and the same 15 on clean base. B10: 13 failed on candidate and the same 13 on clean base. A8: 26 failed and 70 setup errors on the latest per-ID readback; 89 encounter Runtime refusal involving opaque fields after local prerequisites were supplied, and three representative cases also fail on clean base. Seven require historical Runtime `6634a17` and are not proof for the joined pair. Baseline was not run for every A8 ID. Historical IDs and current failures are evidence, not an instruction to weaken checks.

The DS-4 five-file focused selection at this candidate returned 321 passed, 5 failed, exit 1; the same five IDs failed on clean base in the comparable Python 3.13 environment. The full stock Agent setup was not completed. New outcome regressions: 25 passed. Do not treat the full focused selection as passing.

## Runtime RN-4 and RN-5

Runtime candidate `60600287ee2feb3813c21cb8a0bd9e0e92ccd8d9`, base `6312cb56f92127f799df59095edc6c462f205239`; joined Agent `95948b453bb1572f7efc7aadc82fb19839016daa`; Python 3.13.14. The separate joined venv loaded the Agent provider from its installed location and byte-checked commit.py against the pinned checkout. Five mapped functions in `tests/test_timeline_history_assembly.py` collected 71 current parametrizations: 44 passed, 27 failed, exit 1. [runtime-by-id.tsv](runtime-by-id.tsv) lists all 71 outcomes. The first 24 failures reported missing expected RuntimeErrorBase; the last three had empty verified-node sets. These are candidate results, not a frozen baseline or installed proof.

The CC-4 required selection returned 29 passed, 1 failed in both the stock environment (Agent `0e1543e0da2215db9cb3320cfd1083174c3c62a9`) and the separate joined environment. The same imported-media metadata assertion failed before edits. The orchestrator's #2691 comment 7373026134 retains that assertion and holds the overlapping import-only fix for single-writer coordination. Both product candidates remain local, incomplete and unpushed.
