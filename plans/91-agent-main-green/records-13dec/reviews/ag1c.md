ACCEPT

# Re-review: AG-1c, moving-group expiry (fails closed)

- Repo: /home/user/wt/91-AG-1c (astrid-agent), branch ag/91-AG-1c
- Diff: `git diff origin/release/18/plan-91 HEAD`, three commits: 6641e6fcc (WIP), f8c4f8bda (review fixes), b328f0fe1 (datetime import moved to the top). Files changed: `scripts/ci/agent_ceiling_compare.py` (+33/-7) and `tests/ci/test_agent_ceiling_compare.py` (+96).
- Review date: 2026-12-13. Read-only. All runs used scratch copies in /tmp/claude-0/s/347072209355/scratchpad (ag1c/, mut/). No repo file was edited, and no moving-group rows were proposed. The repo's `ci/agent-moving-groups.tsv` is unchanged.

The blocking issue from the first review is fixed. An expired member that is on the ceiling is now a new failure, and the gate is no longer looser after an expiry. Every CHANGES item was applied as specified, and I found no new problem.

## 1. Correctness

- `read_moving(path, now=None)` (scripts/ci/agent_ceiling_compare.py:532) returns `(rows, expired)`. The module global is gone, and no other caller of `read_moving` or `classify` exists in the repo (grep).
- `now`: `if now is None` gives UTC now. A naive `now` raises ValueError.
- Column count: fewer than 4 columns is an error (unchanged). More than 5 is an error ("expected 4 or 5 columns").
- Expiry: `re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z", cols[4])` runs on the raw, unstripped cell, then `strptime`. It is UTC-aware.
- Rejected values, all ValueError and exit 2 from `main`: unpadded (`2099-1-1T0:0Z`), lowercase `t`/`z`, padded with spaces, blank, an empty fifth cell (trailing tab), no `Z`, seconds, `+00:00`, a space instead of `T`, month 13, `2026-02-30`, hour 24, Arabic-Indic digits (`\d` lets them through and `strptime` then rejects them), `garbage`. A trailing `\r` is removed by `splitlines()` and is fine.
- Boundary: `now >= expiry`. The row is valid strictly before its expiry minute. This is documented in the docstring and tested.
- A 4-column row is unchanged: it is kept and nothing goes into `expired`.

## 2. Fail-closed check (scratch logs from ag1-09140fb2, scratch moving files)

"inj" is the injected off-ceiling failure from the first review: the scratch `lanes/5_opt-in.txt` row `...readback[None]` renamed to `...::test_ag1c_injected_member`. "ceiling member" is the real shared-redo-archive id (ci/agent-ceiling.tsv:324).

| logs + moving file | new | known | moving | RESULT | exit |
|---|---|---|---|---|---|
| inj + all rows 2099-01-01T00:00Z | 0 | 1928 | 2 | PASS | 0 |
| inj + all rows 2020-01-01T00:00Z | **2** (ceiling member + inj, both "member of moving group G expired 2020-01-01T00:00Z") | 1928 | 0 | **FAIL** | 1 |
| ceiling member, non-matching regex, 2099 (live) | 1 ("failed with another message") | 1929 | 0 | FAIL | 1 |
| ceiling member, non-matching regex, 2020 (expired) | **1** ("expired 2020-01-01T00:00Z") | 1929 | 0 | **FAIL** | 1 (was PASS/0 at 6641e6fcc) |
| ceiling member, partial: `history_unavailable` row expired, `store_membership_missing` row live (log message carries history_unavailable) | 1 ("failed with another message") | 1929 | 0 | FAIL | 1 |
| 5-column rows with an empty expiry cell | (exit 2, bad expiry '') | | | | 2 |
| `2099-13-01T00:00Z` / `2099-1-1T0:0Z` / `2099-01-01T00:00` | (exit 2, bad expiry) | | | | 2 |

Expired members are new failures whether or not they are on the ceiling. A partially expired group still fails a message that only the expired regex matched. Nothing became more permissive.

## 3. State

- `expired` is a local in `main` (line 716), passed to `classify` (line 736) and printed from the local (line 754). It is deduplicated with `sorted(set(expired))`, so the two-row group prints once.
- Without `--moving`, `expired` is `[]`, so nothing leaks between in-process runs. `test_expired_report_does_not_leak_between_runs` covers this.
- The EXPIRED line sits in the report body (stdout and `report.txt`), after "failing on the ceiling (known)". Its text "its members fail as new failures" is now true. The binding signal is the `FAIL` line under "new failures" and `RESULT: FAIL`.

## 4. Regression

- `python3 -m pytest -p no:cacheprovider --noconftest -q tests/ci/test_agent_ceiling_compare.py` gives **74 passed** (51 existing + 23 new, including the parametrised cases). `/home/user/wt/91-AG-1c.env` is missing, and the root conftest needs `runtime_protocol`, so `--noconftest` is used. The test file loads the script by path and has its own fixtures.
- `ruff check` on both files: all checks passed.
- f7efe996 logs + repo `ci/agent-moving-groups.tsv`: **RESULT: PASS**, exit 0, known 1929, 1 moving (shared-redo-archive), new 0.
- ag1-09140fb2 logs (unmodified scratch copy) + repo moving file: **RESULT: PASS**, exit 0, the same counts.
- Mutation check: in a scratch copy, removing the `elif key in expired_keys` branch makes exactly `test_an_expired_moving_member_on_the_ceiling_is_new_not_known` fail; the other 20 expiry tests pass. So the regression test pins the fix.

## Tests present (tests/ci/test_agent_ceiling_compare.py, from line 844)

1. `test_moving_row_without_expiry_is_kept_and_unchanged`
2. `test_moving_row_with_future_expiry_is_kept`
3. `test_moving_row_past_expiry_is_dropped_and_reported`
4. `test_moving_row_at_exact_expiry_is_expired`
5. `test_moving_row_malformed_expiry_is_an_error` (11 parametrised values, including `""` and `"   "`)
6. `test_moving_row_with_a_sixth_column_is_an_error`
7. `test_moving_header_with_expiry_column_is_skipped`
8. `test_a_naive_now_is_rejected`
9. `test_an_expired_moving_member_with_its_message_is_new`
10. `test_an_unexpired_moving_member_with_its_message_is_moving`
11. `test_an_expired_moving_member_on_the_ceiling_is_new_not_known` (the regression test; the mutation check confirms it)
12. `test_a_malformed_expiry_exits_2`
13. `test_expired_report_does_not_leak_between_runs`

## Notes (non-blocking, no change required)

- Once an owner adds an `expiry` header column, any row without an expiry must have exactly 4 cells. A trailing empty tab cell is rejected with exit 2. That is fail-loud, not fail-open, and it is documented in the docstring.
- `test_an_expired_moving_member_on_the_ceiling_is_new_not_known` also asserts `"expired 2000-01-01T00:00Z" in out`, which the EXPIRED info line alone would satisfy. The binding asserts are `code == 1` and `FAIL opt-in | MEMBER`, and those are enough. Optional: assert `f"FAIL opt-in | {MEMBER} | member of moving group flaky expired"`.
- When one id has expired rows in more than one group, `expired_keys` keeps the last row's group in the reason text. This affects only the wording, not the verdict.
