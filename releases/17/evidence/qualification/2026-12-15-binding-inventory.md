# Release 17 QP-3 producer bindings · 15 December 2026

The [noon cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563) fixes the source commits below. The [installer guard failed](2026-12-15-guard-and-baseline.md). All 37 mapped files match the frozen sources. The three locks still identify earlier producer commits. [#4857](https://github.com/banodoco/astrid-dev/issues/4857) tracks the discrepancy.

| Consumer | Frozen commit |
| --- | --- |
| astrid-agent | `6f8d0f18bb2a37036cb58f3a9be9e2de2e6cf505` |
| astrid-app | `7a259204c6b40a3c49e86158b8decc1e8116b5e8` |

| Lock at frozen consumer | Recorded producer | Frozen producer | Matching files |
| --- | --- | --- | --- |
| astrid-agent `runtime.lock.json` | `35a1cda7701f0b58f0bc012efaac2e80ffb4577b` | astrid-runtime `759fa41ed83e8004abd610966379a6e942902c29` | 16/16 |
| astrid-app `runtime.lock.json` | `35a1cda7701f0b58f0bc012efaac2e80ffb4577b` | astrid-runtime `759fa41ed83e8004abd610966379a6e942902c29` | 14/14 |
| astrid-app `config/astrid-cli-surface/vendor.lock.json` | `363f7e5d349ab6bc029d43e217f5edf60083d216` | astrid-agent `6f8d0f18bb2a37036cb58f3a9be9e2de2e6cf505` | 7/7 |

## Reproduction from Git objects

For each lock read `git show <consumer>:<lock>` in the consumer repository. For each entry in `files`, compare the bytes at the consumer key with `git show <producer>:<from>` in the producer repository. Verify the SHA-256 digest of those producer bytes against the entry's `sha256`. Separately compare `source_commit` with the frozen producer. The Agent root lock and `astrid/resources/runtime.lock.json` are identical. Runtime `contract/artifacts.json` is identical at the two Runtime commits.

Agent `scripts/vendor_lock.py` and App `scripts/vendor-lock.mjs` enforce producer identity. Preserve the exact-source checks and review the pinned expectation in Agent `tests/test_vendor_lock.py`. This inventory covers only the mapped files. App `config/vite/astridSource.ts` selects checkout or vendored sources, so record the selected editor catalog and actual build inputs separately.

## Paired proof still due

Runtime `tests/astrid-agent.pin` selects `f9e0e964ce1fa75f409dee79749586076f0c64cc`. Inspect `.github/workflows/focused-proof.yml` and `scripts/worker-env/runtime-setup.sh` before relying on a result. Require evidence of the actual Agent import and Runtime source on Linux.

When authorized, settle Runtime and VibeComfy first. Check Agent's generated outputs and both locks. Bind App once to the accepted Agent and Runtime, then check the CLI surface, catalog and installer inputs using the release procedure. Repeat affected checks on any re-cut. Installed startup, update, rollback and re-update remain unproved.
