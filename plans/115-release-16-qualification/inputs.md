# Inputs — Release 16 qualification

[Plan](plan.md) · [Tasks](tasks.md) · [Checks](checks.md)

## Planning evidence

**Scope decision:** Accepted — the owner chose, on 30 November 2026 in the Release 16 Lead's session, to make release qualification a normal project type, and to convert Release 16's qualification to a plan of that type at once ([the template](../../templates/project/qualification/template.toml)).

**Prior art:**
- The [release qualification workstream](../../agent/shared/workstreams/release-qualification.md) held the procedure; Release 15's `releases/15/qualification.md` was the model for the page this plan replaces.
- [Plan 112](../112-release-16-friction-sweep/plan.md) and the speed template built the `template.toml` seam's second and third production templates; this is the fourth, with one board document.

**Approach:** Reuse the seam: one board document, `checks.md`, whose headings are in the template manifest; a qualification plan's `tasks.md` holds the units that build `new` rows plus one standing task for running the checklist. The Qualifier is the plan's manager. Rejected: a standing page per release (the old form), which had no task list, no owner field and no template check.

**Challenge:** Not needed — a conversion of an existing record into the template's shape, with every fact mapped to its new home; nothing was added to the bar or the rulings.

**Proof and limits:** `python3 scripts/astrid_dev.py check` accepts the pack. The Release 16 states in `checks.md` are read from the Qualifier's posts on [#2235](https://github.com/banodoco/astrid-dev/issues/2235) up to 15:36Z on 30 November 2026; the Qualifier updates them from there.

**Review rounds:** None — a bounded conversion of records; the Qualifier's own harness code is reviewed per task in `tasks.md`.

**Run start:** Go: the owner's restart of qualification, about 13:45Z on 30 November 2026 in the Lead's session (the Qualifier's [STATUS](https://github.com/banodoco/astrid-dev/issues/2235#issuecomment-7280298373); recorded in [#2362](https://github.com/banodoco/astrid-dev/pull/2362)), superseding the narrower direction of 00:36Z that day ([#2235](https://github.com/banodoco/astrid-dev/issues/2235#issuecomment-7265413244)), and the one RunPod GPU run for row 2e (D2); Covers: QP-1 to QP-6; Plan SHA: `5c5321be4bdaeecbb3ce1999a3586b266ad4f440`; Accountable: the Qualifier, session `session_011EzfW1rnjNYwXyeXnWgUW5` (`r16-qualifier`), a manager route, the owner's go above, the Lead holds the verdict; Workers: Codex workers in the Qualifier's container ([workstream](../../agent/shared/environments/codex-in-claude-cloud.md)), never a Claude sub-agent, reviews of its S-route harness code by Codex Astra `xhigh`, then Opus; Release and landing: harness code on `release/16/q-<topic>` into `release/16/main` in each product repository through the Lead's by-id gate, evidence as astrid-dev PRs from `task/16Q/<id>` that the Lead merges; May do alone: read GitHub, dispatch one CI run at a time in a free slot, run its own harnesses, post evidence, and file plan-code failures on that lane's board; Needs the owner: publishing, paid runs, GPU use beyond D2, her machine, install and media, any change to the bar, the interim-tuple push (allowed once, 29 November) and branch deletions its auto mode refuses; Advisor: none; Check-ins: hourly at :35 by a durable `send_later` chain, until the verdict is given.

## Owner decisions

- **D1 — Qualifier scope (owner, 30 November 2026, in the Lead's session; restart, replacing the 00:36Z "harness only, then stop"):** the harness has landed (astrid-agent `4d9d06e9`). The Qualifier now prepares the freeze, then runs Phase 1. Before the freeze it finishes row 4's harness from `release/16/q-agent-writes-open`, landing through the Lead's by-id gate; closes row 1's App per-test comparison, or proposes a named limit by 18:00Z Tue 1 Dec; prepares row 2e; and runs one diagnostic dry run of the whole checklist on the current `release/16/main` tuple on Wed 2 Dec, reporting each row as ready, failing or missing. At the freeze it runs Phase 1 on the frozen heads, timing-sensitive rows twice, and gives the Lead a one-page verdict against Release 15. It runs nothing broad on moving code before the dry run.
- **D2 — Row 2e (owner, 30 November 2026):** one RunPod GPU run of `astrid generate` on the frozen candidate, a few dollars at most, through the runpod-lifecycle package. The pod is released straight after, and the evidence and cost are recorded. It is prepared now; no pod is started before the freeze. The Qualifier has no RunPod credential: the owner saves one at the freeze.
  - **Runbook and go (owner, 30 November 2026, about 18:50Z, in the Lead's session):** the attended runbook is approved as proposed: one RTX 4090, `--max-usd 1` plus a $2 reserve ($3 at most), a 60-minute deadline, the three spending commands run one at a time, and the read-only `runpod_check.py` before and after. The owner gave the Qualifier `RUNPOD_API_KEY` and gave the go for this one run on the frozen candidate. Still needed at the freeze: the owner's UTC takeover time and her console check before and after.
- **D3 — Interim tuple (owner, 29 November 2026, about 19:55Z, in the Qualifier's session):** the Qualifier may push the test-only pin commits as `q-interim/<sha8>` in astrid-agent and astrid-app, with no PR, deleted after use.
- **D4 — Release 17 obligations (owner, 28 November 2026):** the matrix rows owned by P09, P10, P30, P90, P04 and P63 are Release 17 obligations, as written in [checks.md](checks.md#claims-and-support-matrix).
- **D5 — Who proves what (owner and Lead, 29 November 2026, [pipeline](../../agent/shared/pipeline.md#who-proves-what)):** plans prove narrowly and hand up `claims left:`; the Qualifier is the one broad-proof place.
- **D6 — Focused-proof workflow R16-Q-F (owner and Lead, 29 November 2026):** on a push to `task/**`, or `workflow_dispatch` with a ref, it runs only the tests on the head commit's `Proof:` trailer (space-separated selectors) or the dispatch input on `ubuntu-latest`, uploads a per-test report and fails if no test ran. Built on `release/16/q-focused-proof` in the three product repositories (astrid-agent#707, astrid-runtime#140, astrid-app#416; Runtime and App merged).

## Source identities

Release 15 reference, the heads this plan's comparisons are measured against (the published Release 15 tuple, served manifest of 28 November 2026, release 15, required 15):

| Repository | Release 15 head | Reference set |
| --- | --- | --- |
| astrid-agent | `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5` | CI 45658943056, Lanes 45658943220; ids in [by-id](../../releases/15/evidence/qualification-cc1d48f0/by-id/) |
| astrid-app | `cc1d48f016fde55ad6b0609c619d8a4bcec56823` | Tests 45668919908, Lanes 45668919952, E2E 45668919978; ids in [by-id](../../releases/15/evidence/qualification-cc1d48f0/by-id/) |
| astrid-runtime | `686ca695469bda48cd40a70824c4ccef2a137284` | CI 45534428426 (push to `release/15/main`) |
| VibeComfy | `55c3948212d23cf037fae8a4c6faad77d33e7279` | ci 45696815800 |

[qualification-cc1d48f0](../../releases/15/evidence/qualification-cc1d48f0/README.md) is Release 15's own comparison. Release 16's frozen heads do not exist until the freeze; before it, the current `release/16/main` heads and an interim tuple are diagnostic only. The row-by-row use of these references is in [checks.md](checks.md#previous-release-reference).

## References

- The Qualifier's board, [#2235](https://github.com/banodoco/astrid-dev/issues/2235), and the Lead's gate, [#2030](https://github.com/banodoco/astrid-dev/issues/2030).
- [Release 16](../../releases/16.md), its [timeline](../../releases/16.md#timeline) and the [dependable lane brief](../../releases/16/briefs/dependable.md).
- The [immutable SYN matrix](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md#7-exact-support-negative-and-preservation-matrix).
- [Plan 31](../31-releases-from-astrid-dev/inputs.md#owner-decisions), D1 to D3, for the versions row.
