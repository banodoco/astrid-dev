# Stopped CPU fixture attempts: SM-4 and SM-15

Read-only reconciliation on 17 December 2026: both original attempts were acknowledged but their supervisor and worker stopped without a terminal receipt or reported usage. The original task worktrees are clean at `1b18a647f70528076156d6b9867d4684bab0e148`; neither remote task branch exists. No worker output or implementation is claimed.

| Card | Original holder | Released | Archived receipt SHA-256 | Ledger attempt |
| --- | --- | --- | --- | --- |
| SM-4 | `steerable-motion-140-SM-4-1` | [release](https://github.com/banodoco/astrid-dev/issues/4873#issuecomment-7789331701) | `e27aa3b68adef2f527dde272dce1dc116d0d03d314bf5661a5f24c01b9e5b4ce` | `deepseek-20261216T231829Z-1ba7094c` |
| SM-15 | `steerable-motion-140-SM-15-1` | [release](https://github.com/banodoco/astrid-dev/issues/4873#issuecomment-7789335725) | `ba2118dc57cc1aec7eeba967036a93b506579a26b8f26ac2bc7c4ed1ad0b4358` | `deepseek-20261216T231828Z-551210b2` |

The ledger's read-only liveness check reports both attempts as gone; the named processes are defunct. Each ledger entry remains uncertain with its original $10 reservation retained. The provider's actual charges are unknown. No reconciliation amount is asserted here. The original delivery was not replayed; the separate owner-directed attempts below do not settle the original charges.

## Fresh local recoveries, 17 December

The owner directed separate fresh local attempts. Both workers exited successfully, and their scoped work was committed locally. Their original holders and receipts remain recorded pending review and proof.

| Card | Fresh holder | Local commit | Independent local focused test |
| --- | --- | --- | --- |
| SM-4 | `steerable-motion-140-SM-4-2` | `d7daa1c5f09f754bd310c344c301dc40194c4e3d` | 29 passed, 2 hardware cases skipped |
| SM-15 | `steerable-motion-140-SM-15-2` | `18125ac19fab2f25d913039f347a1d72063c59a0` | 30 passed |

These are CPU fixtures with ComfyUI stubs. They do not establish installed behavior, GPU or real-worker behavior, hosted proof, or task acceptance. Four vendored source files were independently checked byte-for-byte against their pinned upstream revisions; the local verification record is `logs/sm-fresh-upstream-verification-20261217.json` in the dispatch workspace. The [local result report](https://github.com/banodoco/astrid-dev/issues/4870#issuecomment-7804868004) records the worker results. Shared CI and PR activity remain on hold.
