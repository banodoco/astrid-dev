# Release 17 · Agent 122 landing check, 11 December 2026

**Initial hold on [Agent #778](https://github.com/banodoco/astrid-agent/pull/778).** The [Lead decision](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7636291279) keeps the shared Agent client and lock changes behind this gate. Runtime 38 already landed. No release branch moved in this check.

## Exact inputs

| Run | Commit | Matched job | Test IDs |
| --- | --- | --- | ---: |
| [Release base](https://github.com/banodoco/astrid-agent/actions/runs/48770648105) | `fc7f52217183ef595262af63df6bab43e8863234` | [Ubuntu unit 1 of 8](https://github.com/banodoco/astrid-agent/actions/runs/48770648105/job/149933597696) | 6,013 |
| [PR](https://github.com/banodoco/astrid-agent/actions/runs/48868412190) | `5c48d63d8f9559c0db2950312295b37d457dc96d` | [Ubuntu unit 1 of 8](https://github.com/banodoco/astrid-agent/actions/runs/48868412190/job/150277945781) | 6,019 |

Full logs of the matched jobs give **[1 regression](regression.txt), [2 failures without a baseline](no-baseline.txt), [90 inherited](preexisting.txt), 0 fixed and [16 missing](missing.txt)**. No manual exclusions. Both logs have terminal pytest summaries. The aggregate unit job failed on this shard. The landing reference and fast checks passed. The run reader refused because [boundary](https://github.com/banodoco/astrid-agent/actions/runs/48868412190/job/150277945513) still reported in progress despite a success conclusion, a completion timestamp and all ten steps complete. The shard comparison below does not clear the run.

## What must be resolved

- [SW-1a follow-up #4056](https://github.com/banodoco/astrid-dev/issues/4056) covers the two new HostedBindingTests. Ordinary CI loaded a checkout module where the test expected the installed module and lacked the focused workflow’s source-binding record. Keep the existing assertions and negative control.
- The cancellation test observed two attempts instead of one with a caller-owned root. [The previous PR run](https://github.com/banodoco/astrid-agent/actions/runs/48867991887/job/150276440739) at the same head failed both parameter values. The test file is unchanged. Check the execution path and reproduce before assigning cause.
- All missing IDs come from unchanged `tests/core/generation/test_listing.py`. The PR selects one shard. Compare all shards before deciding whether coverage moved or disappeared.
- The [separate Lanes run](https://github.com/banodoco/astrid-agent/actions/runs/48779480319) had 843 inherited failures, no new failures and no missing IDs against [its base](https://github.com/banodoco/astrid-agent/actions/runs/48770647972). The [full CI dispatch](https://github.com/banodoco/astrid-agent/actions/runs/48884883058) tests the original head. A repair needs its own proof on the updated head.

## Reproduce the matched shard comparison

From astrid-dev in a fresh scratch directory for the logs, run the following. Expect exit 1 for the recorded pair.

```sh
gh api repos/banodoco/astrid-agent/actions/jobs/149933597696/logs > base.log
gh api repos/banodoco/astrid-agent/actions/jobs/150277945781/logs > proof.log
python3 -I env/baseline-diff.py --strict --baseline r17=base.log --candidate proof.log --out by-id
```

## Cancellation follow-up

[Issue #4059](https://github.com/banodoco/astrid-dev/issues/4059) tracks the duplicate cancellation. Five alternating local invocations per revision tested both ownership modes in fresh Python 3.11.11 processes with the same locked Runtime source `35a1cda7701f0b58f0bc012efaac2e80ffb4577b`. The execution subtree and test file match across the two Agent inputs. I checked the imported host, Runtime, protocol and client locations.

| Iteration | Release base | Candidate |
| --- | --- | --- |
| 1 | Both passed | Both passed |
| 2 | Both passed | Both passed |
| 3 | False failed | False failed |
| 4 | Both passed | Both passed |
| 5 | True failed | False failed |

Each failure observed two attempts instead of one at the unchanged assertion on line 285. The exact True case therefore reproduces on the release base. Treat it as a pre-existing intermittent failure for the integration comparison and keep it open for product investigation. These Mac diagnostics supplement the hosted results. The two new binding failures and the missing coverage still need disposition.

## Repair verification, 11 December 23:47 UTC

The [repair](https://github.com/banodoco/astrid-agent/commit/296f8869e70045b5e0e85f10b80fe0c768a7347a) changes only the binding tests. The [locked](https://github.com/banodoco/astrid-agent/actions/runs/48887525898) and [explicit peer](https://github.com/banodoco/astrid-agent/actions/runs/48888465587) focused proofs passed. The [ordinary Ubuntu job](https://github.com/banodoco/astrid-agent/actions/runs/48888293115/job/150347863311) also passed both [original failing IDs](no-baseline.txt), including the check that refuses a wrong import origin.

The ordinary job still failed overall. Using the full logs of jobs 149933597696 and 150347863311 with the same strict comparison gives 6,013 base and 6,019 candidate IDs. The [90 inherited IDs](preexisting.txt) and [16 missing IDs](missing.txt) match the earlier files exactly. There are zero regressions, zero new failures and zero fixes against the release base on this shard. The strict comparison remains open for coverage. All 16 listing IDs passed on [shard 2 of the original full run](https://github.com/banodoco/astrid-agent/actions/runs/48884883058/job/150335900952). Verify their presence separately on the repaired tree.

On macOS, compare [job 150347862943](https://github.com/banodoco/astrid-agent/actions/runs/48888293115/job/150347862943) with [149933597704](https://github.com/banodoco/astrid-agent/actions/runs/48770648105/job/149933597704). Each ran 62 IDs. All 13 failures were inherited. There were no missing or newly failing IDs.

Hold integration pending full comparison against the release branch and served baselines. This checkpoint grants no landing or qualification credit.

## Full repair comparison, 12 December

[Full CI 48888293115](https://github.com/banodoco/astrid-agent/actions/runs/48888293115) ran on `296f8869e70045b5e0e85f10b80fe0c768a7347a`. Its only parent is the previous PR head. No pins changed. The full [original candidate run](https://github.com/banodoco/astrid-agent/actions/runs/48884883058) had the same two new binding failures. The repaired head passes both. All 16 listing IDs passed on [repaired shard 2](https://github.com/banodoco/astrid-agent/actions/runs/48888293115/job/150347863206).

Compare the complete logs using `python3 -I env/baseline-diff.py --strict`. Combine the eight Ubuntu unit logs for each side in shard order. Keep Darwin separate. The repaired unit job IDs, in order, are 150347863311, 150347863206, 150347863123, 150347863025, 150347863414, 150347863299, 150347863237 and 150347863212.

| Test group | R17 base IDs | Repair IDs | Newly failing | Inherited failures | Fixed vs R17 | Missing vs R17 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ubuntu unit | 36,659 | 36,708 | 0 | [1,073](full-unit-inherited.txt) | [2](full-unit-fixed.txt) | 0 |
| Darwin | 62 | 62 | 0 | [13](full-darwin-inherited.txt) | 0 | 0 |

The [R17 base](https://github.com/banodoco/astrid-agent/actions/runs/48770648105) is `fc7f52217183ef595262af63df6bab43e8863234`. All 49 added unit IDs are present without new failures. The head passed fast checks, boundary, both wheel builds and the Windows native installer job. The unit and Darwin jobs remain red on the listed inherited failures.

Adding the [served R16 baseline](https://github.com/banodoco/astrid-agent/actions/runs/47052288252) at `d6e0ef6334ec20598eb9a6d9c290989dde7bd727` gives 35,740 served unit IDs and no additional regressions. The combined strict comparison reports [43 missing served IDs](served-only-absences.txt). I checked all 43 against all eight R17 base logs. None was present before this change. Treat them as a pre-existing release coverage gap, with no deletion attributed to this PR. Keep them visible for release reconciliation. The combined comparison reports one fixed unit ID and the same 13 inherited Darwin failures.

The Lead fast-forwarded [Agent #778](https://github.com/banodoco/astrid-agent/pull/778) to the tested repair. The [PR subset](https://github.com/banodoco/astrid-agent/actions/runs/48907494623) received a separate disposition below. No release ref or qualification decision follows from this record alone.

## Final PR gate · 12 December 2026

RULING — I clear the inherited red unit check and its aggregate for [Agent #778](https://github.com/banodoco/astrid-agent/pull/778) on 296f8869e70045b5e0e85f10b80fe0c768a7347a into fc7f52217183ef595262af63df6bab43e8863234 only. This is a plan landing decision. No candidate, pin, publication or qualification approval.

`ci compare: proof 48907494623 vs base 48770648105 (fc7f5221, given with --base): new 0, already failing 90, fixed 0, missing 16`
`ci compare: proof 48888293115 vs base 48770648105 (fc7f5221, given with --base): new 0, already failing 1086, fixed 2, missing 0`

[PR shard](https://github.com/banodoco/astrid-agent/actions/runs/48907494623/job/150414083723) omits 16 test_listing.py IDs. All passed on shard 2 of the [full run](https://github.com/banodoco/astrid-agent/actions/runs/48888293115) on this same head. [Full, inherited and served comparisons](https://github.com/banodoco/astrid-dev/tree/main/releases/17/evidence/2026-12-11-agent-122) retain all R17 coverage. All 43 served-only gaps predate this change. No new failure is excused. Windows, boundary, fast checks, chat, reference, execution-size and proof passed. Synthetic merge tree a4f4dc0894c813b54371b21222f258ff4a314dff equals the tested head. The [Lead ruling](https://github.com/banodoco/astrid-dev/issues/2690#issuecomment-7642703463) applied after rechecking both inputs.

[PR comparison output](repaired-pr-comparison.txt) · [inherited failures](preexisting.txt) · [listing IDs on shard 2](missing.txt)

### Landing receipt

[Merge 5dc3c137](https://github.com/banodoco/astrid-agent/commit/5dc3c1370b476cb315b3246312cc77971297641c) landed at 02:48:02 UTC with parents `fc7f5221` and `296f8869`. Its tree is exactly `a4f4dc0894c813b54371b21222f258ff4a314dff`. All 6,019 PR shard IDs and results matched full shard 1. [Full shard 2](https://github.com/banodoco/astrid-agent/actions/runs/48888293115/job/150347863206) passed the 16 listing IDs. The duplicate release pushes for [CI](https://github.com/banodoco/astrid-agent/actions/runs/48921355907), [Lanes](https://github.com/banodoco/astrid-agent/actions/runs/48921355814), [Chat](https://github.com/banodoco/astrid-agent/actions/runs/48921355842) and [Windows](https://github.com/banodoco/astrid-agent/actions/runs/48921355840) were cancelled after verification under the [identical-tree rule](../../../../agent/roles/leader/lane-orchestrators.md#at-each-lead-check-in). [Core owns 38-L](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7642720837). Installed qualification remains separate.

Plan 122 changed two repositories. [Dev #4042](https://github.com/banodoco/astrid-dev/pull/4042) and [Agent #778](https://github.com/banodoco/astrid-agent/pull/778) cover those changes. The [completed tasks](../../../../plans/122-release-17-friction-sweep/tasks.md) use the Runtime and App as inputs. Neither had a Plan 122 branch on the remote when checked on 12 December. Both uncut placeholders are retired from the branch table. No branch was deleted or credited as merged.
