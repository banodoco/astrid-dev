# Release 17 QP-3 re-cut reconciliation — 16 December 2026

Qualification's independent comparison is complete for the [18:53 UTC source re-cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7782088062), subject to the limits below. This is a QP-3 reconciliation, not a freeze, QP-4 pass, green decision or release approval. The [owner-signed QP-2 reference and matrix](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7678099339) remain in force.

| Source | Release branch head |
| --- | --- |
| Agent | `4bb39aa88ff51e25ed661cd4f963d134e6874b79` |
| Runtime | `759fa41ed83e8004abd610966379a6e942902c29` |
| VibeComfy | `ebce92abb03a5f669ccbaf33cb96c39528bd800d` |
| App | `7ca231ebc348ee0a6ffa24c05fffb2e2876bd4d7` |
| Dev release branch | `6432a167cc0e65cafb7beb65dcd454a92765385d` |

The App source manifest SHA-256 is `2a6fb67fd502db31002818640fe8e8f6e55e8233dfd62475399cbd42b50824f3`. It names App parent `b46360c7` as metadata; the selected App checkout is `7ca231eb`. The observed served R16 App build is `ee1c866a92980468bdce2b1f82c88aa5ea1a1fb7`, distinct from manifest App metadata. Preserve actual installed and served readbacks separately.

## Q1: full-run comparisons and limits

- Agent [CI push 49877312845](https://github.com/banodoco/astrid-agent/actions/runs/49877312845), Linux unit shards, versus reviewed 49666309112: 37,182 IDs each, zero new, 969 inherited, zero fixed or missing. Versus served CI 47052288252: zero new, 969 inherited, 119 fixed, 66 missing. The [66-case mapping](https://github.com/banodoco/astrid-agent/pull/816#issuecomment-7774457249) is retained; omissions are not passes.
- Darwin has 15 failed IDs common to the reviewed run; two are new against served. Their changed push failure causes were separately [accepted by the owner](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7786664761) only for this Agent/Runtime pair. Neither render produced verified output. Windows has the separately [accepted five-second CIM timeout](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7782642051), with 42 absent IDs and another 21-test step skipped; preserve the actual failure and skips. These dispositions do not cover other errors, versions or supported harm.
- Agent [Lanes push 49877312888](https://github.com/banodoco/astrid-agent/actions/runs/49877312888) versus reviewed 49666318618: 2,280 IDs each, zero new, 843 inherited, one fixed, zero missing. Against 47111121695, the R16 same-head **cut** control at `6d621e40` rather than a served-Lanes run: zero new, 843 inherited, 12 fixed and one retired selector missing. Its [two replacement tests](https://github.com/banodoco/astrid-agent/commit/363f7e5d3) pass; keep the raw absence visible. The Lead reports no new or missing IDs against noon cut run 49438788982. Equal test IDs alone do not prove equal failure causes.
- App [Tests push 49877345172](https://github.com/banodoco/astrid-app/actions/runs/49877345172): 21,780 passing assertions and one inherited workflowPins failure, zero new failing IDs versus reviewed and served App push 47465485216. The one apparent missing passing identity is a timestamped title variant. App [E2E 49877345153](https://github.com/banodoco/astrid-app/actions/runs/49877345153) has 87 failure occurrences matched by the [H3/Lead comparison](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7783285852); four visual cases did not run. App [Lanes 49877345110](https://github.com/banodoco/astrid-app/actions/runs/49877345110) passed all five jobs. Full archive hashes, scopes and details are in [qualification status](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7785500246) and [App comparison](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7783745373).

## QP-4 evidence still required

Selected Linux fresh install and controlled rollback/re-update were independently inspected as [rehearsals](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7776902031) and [rollback evidence](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7778783835), not frozen proof. The rollback rehearsal supplied the fresh row's old-launcher reference; the rollback executor did not consume that field. The final transient updater's disappearance was not observed. Require the correct provenance, serial timing repeats and explicit cleanup on frozen inputs.

- Q2/Q4 installed Linux CPU no-target refusal and run-owned attached generation: [#5021](https://github.com/banodoco/astrid-dev/issues/5021). Existing audio tasks do not cover this; default H3/NKD remains separate.
- Q5/Q6 installed editor save/reopen, prior project and real render: [#4909](https://github.com/banodoco/astrid-dev/issues/4909); offline controls and source tests are not the installed browser witness.
- Q7 in-flight render cancellation and unclean restart/queued intent: [#4905](https://github.com/banodoco/astrid-dev/issues/4905), [#4906](https://github.com/banodoco/astrid-dev/issues/4906), both unproved. Three [#4867](https://github.com/banodoco/astrid-dev/issues/4867) host-only failures remain red; supported-path impact is not waived.
- Q10 integrated journey, Q11 final served bytes and owner exact-SHA approval, and Q12 prior-release performance remain pending. Native Mac and Windows remain unqualified pending hardware. No support reduction, incorrect output, lost work or broken installation is waived.

The Lead owns readiness, candidate freeze, venue authority and a separate QP-4 GO. Every changed input requires revalidation. No new run or publication is authorized by this record.
