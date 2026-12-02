# Release 17 hardening reconciliation — 30 November 2026

Snapshot on 30 November 2026. Recheck all refs and PRs at opening. [Release rulings](../../../17.md#rulings) govern repository-specific early bases, forward merges, shared capacity and continued branches. Create fresh product `release/17/plan-<PP>` branches at opening, except the continued-branch ruling; Dev records go to `main` by ordinary PR. “Stale” means the card needs reconciliation, not that its underlying work is complete. Preserve every existing assertion and review boundary.

**R17-0:** [Terra relevance check](../scoping/2026-12-02-relevance-09-30-10-80-terra.md): Plans 09, 30, 10 and 80 are needed but smaller; reuse Releases 15/16 work and rewrite stale cards. The owner decides the proposed 09 and 30 cuts; the pre-254 cut excludes Ubuntu 22.04 and Debian 12.

## Bases, branches and PRs

Remote refs via `git ls-remote`; open PRs via GitHub GET. Counts are R16-only / branch-only commits. Recheck at opening.

| Repository | `main` | `release/16/main` | Named refs and open PRs |
| --- | --- | --- | --- |
| astrid-agent | `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5` | `b9e7ea4b9b6b0fb39a42dfd6c70b8e31986d8578` | No matching R15–17 plan-04/63/90 refs or plan-09/30/10 refs; no matching open PRs. Donor `claude/bold-keller-m2v22v` `4d9c8e447a12e53b66889e54a983df1fbf726be3`: 3,242 / 0; `r13/installer-progress` `f9d526f175223ce62db2e10682e8ed57a78891d2`: 3,238 / 0. |
| astrid-runtime | `eb51fe56b78f871a05610aa80c192fa38293affb` | `7e0a7eb26e5b40b661f7c0bd3738652f8e593060` | No matching plan refs or open PRs for these plans in the queried set. |
| astrid-app | `8c594aa2452dcd2b6cb07e1feaf1ab58eac57fde` | `c4d13c9842bdb0aacb20651d24c8bd356e769dd7` | No matching R15–17 plan-04/63/90 refs or plan-09/30/10 refs. #363 (`4be44de85511889539fbf4c1f1e1ba455e322317` → `release/14/int-59-64-65`) open, 215 / 1; `r13/installer-progress` `cb3272a6b9792970b77d4ae5f2e013f82b4b13e8` 428 / 4. |
| VibeComfy | `55c3948212d23cf037fae8a4c6faad77d33e7279` | same | `release/16/plan-90` same as R16 (0 behind); open PR GET 403, unverified. |
| astrid-pinokio | `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` | absent | `pre-main` `d15c58b5cd1f7e24c1e699340b33961027f7c573`; donor refs `codex/astrid-updater-only-20261028-pinokio` `f8f1077eea22a729f7fe68b88acc1e4963495e18`, `codex/astrid-updater-integration-20261028-pinokio` `34d6416a6a69ec325c05a2e8eeaf2e6d3647033f`, `codex/tst-pinokio-20261028` `1df7e676ddfb53ea2b3fa41f15aa1100bc94f2d6`, `feat/pinokio` `c5b42701641889ecb916c60cde09a717f83d62ff`. No plan-10 ref; R16-behind count inapplicable. GET 403: open PRs unverified. Resolve served pin; main alone does not establish it. |
| astrid-dev | `9736eb16705b8ec89fb371e83aa4132037904f78` | absent | No queried R14–17 plan refs for these plans; no matching open PRs. Records use main. |

## Changed evidence and constraints

Runtime Plan 29 updater commits [21df9bfb](https://github.com/banodoco/astrid-runtime/commit/21df9bfb), `08df3451`, `0cf83d81`, `9269206f` implement transaction, cache, Windows refusal and autostart pieces: map these before proposing replacement. Agent Plan 93 `d3b94f28a` and Plan 94 `b9e7ea4b9` change setup/discovery and recovery; Plan 90's readiness work must inspect `b0ba00d35`, `6fed1dd0e`, `9679b5a2b`, `dd5ab731f`, `34c2836d0`, `75839edfc`. Plan 56 stage one shipped in R15; that does not prove Plan 90's remaining rows.

App `6976b017c` parks failed dropped files. Plan 79 LM-4 `20d8de26` is on `release/16/plan-79` only, not observed R16 main. Join its reviewed changes before DS-1 proof and leave #252 with Plan 79. Plan 38 38-06/07 are staged, not landed on observed R16; custody-dependent cards wait. Preserve the owner's supported-journey and no-harm rulings.

## Plan 90

[Cards](../../../../plans/90-workflow-setup-exact-plan/tasks.md). The R16 mapping remains a draft; keep Plan 56's consent distinctions and owner decisions.

| Card | Disposition |
| --- | --- |
| WS-2 | Stale: exact source/target digests and current VibeComfy inspection. |
| RS1 | Still good: review blocks consumers; review cap requires owner confirmation. |
| WS-9 | Stale: current readiness/envelope and Plan 93/94 selectors and consent. |
| WS-3 | Stale: reuse installer, fetch, alignment and staged publication. |
| WS-17 | Still good: recheck outcome wording after producer. |
| WS-4 | Stale: specify bounded evidence-based candidates and no-auto-install proof, using Plan 56 LE-5/16. |
| WS-12 | Still good: retain receipt hash and size; recheck path. |
| WS-16 | Blocked: Plan 32 F4 seam and WS-3. |
| TR-1 | Blocked: Plan 35 S35-4 grant/revoke/restore and owner D2. |
| UP-1 | Stale: current grant validation and working rollback. |
| R | Blocked: integrated cards and owner review-round decision. |

**R17-0 — X:** Re-base Agent, Runtime and VibeComfy, map Plan 56 residuals and current readiness, specify WS-4 and selectors, and card P32/P35 joins. Obtain D1, D2, D-SYN-3 and review decisions where still open; retain D1/D6/D7/D8/D12 consent distinctions from Plan 56.

## Plan 63

[Cards](../../../../plans/63-dependable-saving/tasks.md). The 25 November proposal remains a draft with its guardrails; the 28 November R16 scheduling and branch references are stale. Retain both CC and DS outcomes.

| Card | Disposition |
| --- | --- |
| DS-0 | Already done in the recorded R16 slice; preserve evidence. |
| DS-1 | Stale: #363 targets R14; port or prove equivalent and join reviewed LM-4. |
| DS-2 | Stale: preserve unresolved-save declines and expected-red registry. |
| DS-3 | Stale: unify current partial decoder and old responses. |
| DS-4 | Stale: recheck exact flight and head_busy handling. |
| DS-5 | Stale: shared LM-4 handoff and queue. |
| DS-6 | Stale: operation key and metadata; coordinate LM-5. |
| DS-R | Blocked: DS-1 through DS-6 integrated proof. |
| CC-4 | Stale: outcome constructors and Runtime compatibility. |
| CC-4b | Stale: attempt custody and writer identity. |
| CC-12 | Stale: paths and selectors. |
| CC-5a | Stale: seed, burst and staging. |
| CC-5b | Stale: optimistic queue, migration and LM-4. |
| CC-5c | Blocked: CC-13 inverse feasibility and CC-5b. |
| CC-10 | Stale: import/reload guard and Plan 79/29. |
| CC-7 | Still good: shared corpus requirement. |
| CC-3 | Stale: reuse gate; never grandfather security/custody errors. |
| CC-6 | Stale: reuse admission machinery. |
| CC-13 | Still good: prove real inverse route. |
| CC-14 | Blocked: CC-13 results. |
| CC-15 | Stale: preserve historical replay. |
| CC-16 | Stale: retain auth and ET-1/ET-4b decision. |
| CC-17 | Blocked: owner decision 5 and installed 2s/4s measurement. |
| R0 | Stale: remap Plan 04 and retain independent concurrency verdict. |

**R17-0 — X:** Reconcile CC and DS tables on current bases, port or card #363 residuals, map LM-4 and shared Plan 29/35/04 ownership, add exact integrated proof cards, and surface owner decisions 2, 5, 7 and D10 as applicable. DS-1–3 may start on go; DS-4 follows Release 16's #2576 fix under the Save path ruling; one writer owns the DS-3/4 fixture.

## Plan 04

[Cards and proposed reconciliation](../../../../plans/04-concurrent-edits/tasks.md). The proposals hold as a draft only, subject to retained evidence and equivalence, not as authority to change scope.

| Card | Disposition |
| --- | --- |
| CE-FINAL | Stale: map six missing of seven SDK selectors, original hosted eight-case wrapper, CE-0 and CE-LIMIT to exact R17 tuple; acceptance blocked pending evidence/equivalence. |
| CE-REPAIR | Still good conditionally: route demonstrated failures to CC-4b/5b/13/14. |
| CE-END | Stale: retain independent concurrency verdict and scope in Plan 63 R0. |
| CE-COMPOSE | Stale: use normal provider→Agent→App pins and rerun impacted tuple proof. |
| CE-REVIEW | Stale: retain named reviewer, verdict and rounds in Plan 63 R0. |
| CE-PROMOTE | Stale: Lead go on exact reviewed heads. |
| CE-REF | Superseded implementation: reference builder `9310bf3b8`, guard `11030fde6`, FIX-29 `022b29e4c`; verify journey assertions before closing. |

**R17-0 — X:** Re-base all three repositories, recover original controls and map each selector, add mapping and independent verdict cards, and seek owner equivalence decision only if the required evidence cannot be recovered. Coordinate Plan 63 without deleting either plan's acceptance.

## Plan 09

[Proposed cards](../../../../plans/09-install-and-update-confidence/tasks.md). Draft sequencing remains useful; replace R16 identities and preserve unchecked assertions. Scope changes remain owner decisions.

| Card | Disposition |
| --- | --- |
| IU-0 | Stale: freeze actual served/R16 tuple, origins and matrix. |
| IU-1 | Stale: trace existing Plan 29 transaction and card residuals. |
| IU-2 | Still good: three-OS busy/rollback proof. |
| IU-3 | Stale: actual predecessor and schema target. |
| IU-4 | Stale: Windows service and lock selector. |
| IU-5 | Stale: consume Plan 29/30 route inventory. |
| IU-6 | Still good: uninstall data proof. |
| IU-7 | Blocked: owner Windows refusal versus upgrade choice. |
| IU-8 | Stale: current typed Agent/Runtime contract and callers. |
| IU-9 | Stale: Linux service paths and environment witnesses. |
| IU-10 | Still good: real service captures. |
| IU-11 | Stale: generator and selectors; preserve digest assertions. |
| IU-12 | Stale: current job/custody paths and fix A. |
| IU-13 | Still good: six schema-changing lock-transfer witnesses. |
| IU-14 | Partially landed: donor `4d9c8e447` is an ancestor; verify all nine assertions before closure. |
| IU-15 | Still good: published-origin lived-in gate. |
| IU-16 | Stale: helper and credential compatibility. |
| IU-17 | Stale: roots and capabilities across OSes. |
| IU-18 | Stale: ownership paths; retain stronger assertion. |
| IU-19 | Still good: rollback-aware pruning and user preservation. |
| IU-20 | Partially landed: compare R13 donors and current P29 states; retain cross-OS fault proof. |
| IU-21 | Still good: rule and release skill with write-set. |
| IU-END | Stale: exact R17 candidate handoff, not pre-main promotion. |

**R17-0 — X:** Map current transaction, ownership and paths; rewrite stale IU cards and source proofs; close IU-14/20 only on full evidence; add explicit Plan 10 paired-recovery and Plan 30 shared-route witnesses. Owner decides IU-7 Windows choice.

## Plan 30

[Cards and proposed reconciliation](../../../../plans/30-update-everywhere/tasks.md). Draft points hold with the R17 tuple, current paths and owner choice retained.

| Card | Disposition |
| --- | --- |
| UR-15 | Stale: Plan 29 launch and query/settlement on systemd 249/252; Ubuntu 22.04 row needs owner approval after probe. |
| UR-16a | Still good: Runtime-owned shared helper schema. |
| UR-16b | Stale: normalized status schema outside contract; digest unchanged. |
| UR-17 | Stale: reuse reason table including installed-ahead/unknown. |
| UR-18a | Stale: discovery may start; real launcher Update needs PIN-2/3 and exact tuple. |
| UR-18b | Stale: reuse page→endpoint→launcher fixture. |
| LA-1 | Stale: read-only selected-installation resolution. |
| LA-2 | Stale: hosted/local schema and release-based behind. |
| LA-3 | Stale: no-op only when both halves current. |
| LA-4 | Stale: one Agent/App reason schema. |
| LA-5 | Stale: refuse service takeover. |
| LA-6 | Stale: repair existing route. |
| LA-7 | Stale: redacted App preparation failures. |
| UR-R | Stale: depend on all LA-1–7. |

**R17-0 — X:** Map landed Plan 29 helpers, selectors and suffixes; rewrite stale cards and explicit cross-plan fixture ownership. Seek owner approval before adding the Ubuntu 22.04 row.

## Plan 10

[Proposed cards](../../../../plans/10-pinokio-qualification/tasks.md). Retain the draft's controls and blank witness cells, with the actual served tuple and R17 base.

| Card | Disposition |
| --- | --- |
| PIN-0 | Stale: resolve served launcher pin and R17 base; map Task L, Plan 38 and Plan 93/94 interfaces. |
| PIN-1 | Stale: bounded readiness and Plan 09 durable paired recovery before promotion, including post-rename/bootstrap failure. |
| PIN-2 | Blocked: deployed Pinokio engine/API fixture and proven refusal-veto/settlement; investigation can start. |
| PIN-3 | Blocked: PIN-2 contract and reviewed Plan 38 provider; refresh observer identity. |
| PIN-4 | Stale: exact six OS×mode installed tuple, selectors and native canaries. |
| PIN-END | Still good: report witnessed results and explicit NEEDS. |
| PIN-PROMOTE | Stale: hand off exact accepted candidate to Plan 31, not separate pre-main publication. |

**R17-0 — X:** Resolve served launcher pin and current interfaces, rewrite PIN-0/1/4/PROMOTE and dependencies, add paired-recovery failure witness and bounded engine fixture/venue investigation. Escalate to owner if the supported engine lacks veto or scope must change; do not claim native veto without proof.
