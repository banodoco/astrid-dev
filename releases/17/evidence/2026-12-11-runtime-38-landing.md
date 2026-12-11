# Release 17 landing comparison · 11 December 2026

[Runtime #159](https://github.com/banodoco/astrid-runtime/pull/159) merged at `6887d5ffa3791ea2751a3b3cac453f561c82bd47` into `release/17/main`. This is the Runtime half of 38-L. The Agent update, integrated checks and installed proof remain open.

## Comparison before landing

The [PR run](https://github.com/banodoco/astrid-runtime/actions/runs/48791666741) at `475fad790efa2586ec5a41013489445ffc7c4b88` was compared with the [release base](https://github.com/banodoco/astrid-runtime/actions/runs/48103808910) at `caa904db90f63f66afc05206b847ecadc3cb6d89` using the complete test IDs. Reproduce from astrid-dev with the pinned Otto package.

```sh
python3 scripts/ci_compare.py 48791666741 --repo banodoco/astrid-runtime --base 48103808910
```

[Lead disposition](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7633767432) covers this pair only. Zero new failures, 499 inherited failures, one fixed and zero missing. The fixed test was `tests/test_installed_pack_custody_spawn.py::test_real_custody_spawn_launches_granted_installed_pack_and_refuses_ungranted`.

| Failed check | Shared failures | Regressions | Missing |
| --- | ---: | ---: | ---: |
| Sandbox process control | 488 | 0 | 0 |
| Unit Ubuntu | 477 | 0 | 0 |
| Unit macOS | 476 | 0 | 0 |
| Portability Ubuntu | 7 | 0 | 0 |
| Portability macOS | 8 | 0 | 0 |

Counts overlap across jobs. Darwin native passed 33 tests. The three host-spawn jobs each passed three tests and had no matching job on the base.

## Remaining checks at handoff

The Lead compares the [post-merge run](https://github.com/banodoco/astrid-runtime/actions/runs/48869191185) with 48103808910. Core reconciles the divergent Agent history without dropping either side. Wait for [Agent #778](https://github.com/banodoco/astrid-agent/pull/778) and the post-merge check before re-vendoring. Confirm the lock and packaged copy against the same integrated Runtime. Recheck all dependent release branches before lifting holds.
