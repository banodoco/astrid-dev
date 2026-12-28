# Release 19 landing gate — `banodoco/astrid-agent#1142`

- **PR:** [`banodoco/astrid-agent#1142`](https://github.com/banodoco/astrid-agent/pull/1142) (`release/19/runtime-pin-7bc42ec217` → `release/19/main`)
- **Ruling:** `R19-TI-1142-BEFORE-1066` ([#5140/8154829793](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8154829793), [#4076/8156328766](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8156328766))
- **Base:** `9d44f3f966510bc28e8a208890cc88f17e39d05b` (baseline CI run `52217769031`, `unit shard 1 / 8` job `161476298959`)
- **Candidate:** `766930a0b27641bc986a062e2cc22b820e592dd3` (CI run `52314181967`, `unit shard 1 / 8` job `161792067982`, completed `2026-12-28T16:04:05Z`)
- **Merge commit (`--no-ff`):** `4688eb0999fbb744a7692492faac47130e22b862`
- **Pinned Runtime:** `7bc42ec217d418ed53341909b9172c4e6f201110` (`producer_version: sha256:184974d964bec3e889e6245b6abb11411799b9e7654b55c9ecc938ea58ec8c18`)

## Other active checks (`52314181967`)

11/11 `SUCCESS`: `fast checks`, `boundary`, `engine deps`, `landing reference`, `execution-size`, `chat`, `Fresh Windows install (long paths on/off)`, `Windows task host journey (pwsh.exe/powershell.exe)`, `windows-runtime-retention`.

## By-id comparison (`env/baseline-diff.py`)

Command:

```sh
python3 env/baseline-diff.py --baseline r19-main-9d44f3f9=/tmp/base-shard1.log --candidate /tmp/cand-1142-shard1.log
```

| Side | Tests run |
| --- | --- |
| r19-main-9d44f3f9 | 4959 |
| candidate | 4959 |

| Bucket | Count |
| --- | --- |
| regression | 0 |
| no-baseline | 0 |
| preexisting | 80 |
| fixed | 0 |
| missing | 0 |
