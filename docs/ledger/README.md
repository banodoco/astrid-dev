# Process ledger archive

Friction, ideas and fixes in astrid-dev itself: its skills, templates, checks and workflow. Findings about the product go to [astrid-dev's issues](../../agent/shared/workstreams/report-issue.md#issues) instead. Rows 1–51 are in the [archive](../process-ledger.md).

**Frozen archive.** The entries below preserve the process ledger through 28 November 2026. Do not add or remove entries or change their contents; the check allows only filling an entry's `Resolved by:` field. Record new friction in Astrid-dev as a [`meta` issue](../../agent/shared/workstreams/report-issue.md#issues). `frozen-entries.sha256` records the portable snapshot used by the check, whose digest is pinned in the checker. With `--base` (including pull request CI), the check compares entries and the snapshot against that trusted Git revision; locally without `--base` it compares against HEAD, including uncommitted changes. A history-free copy still checks the snapshot and entry format, but cannot detect reversal of a previously filled `Resolved by` field; the check reports this limitation. See [issue #2172](https://github.com/banodoco/astrid-dev/issues/2172).

**One file per archived entry**, named `YYYY-MM-DD-<short-slug>.md` (lowercase letters, digits and hyphens). Format:

```
Date: 2026-11-08
Kind: papercut | issue | idea | fix
Source: where it came from (a plan, PR, run or person)
Resolved by: — (or the file name of the fix entry, without .md)

One short paragraph. A fix entry ends with "Follows: 2026-11-08-xyz".
```

The existing entry format remains validated by `python3 scripts/astrid_dev.py check`. Existing `Resolved by:` references may be filled in when a fix lands; new friction and fixes are tracked on the corresponding `meta` issue.
