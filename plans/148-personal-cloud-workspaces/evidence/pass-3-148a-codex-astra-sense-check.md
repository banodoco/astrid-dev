# Plan 148 — Independent Pass 3: Fix Verification Sense Check

| Metadata | Value |
|---|---|
| Plan | 148 — Personal cloud workspaces (`148a` + conditional `148b`) |
| Review | Independent Pass 3 — fix verification |
| Route | `plan_judgment` |
| Reviewer | `aws/us.openai.gpt-6.3-astra` |
| Reviewer session | `astrid-148a-pass3` |
| Date | 2026-12-28 |
| Reviewed `origin/main` | [`d234195999e95decfec4900d369b3fee8558494a`](https://github.com/banodoco/astrid-dev/commit/d234195999e95decfec4900d369b3fee8558494a) |
| Latest Plan 148 commit | [`eb669994`](https://github.com/banodoco/astrid-dev/commit/eb669994) — [PR #5757](https://github.com/banodoco/astrid-dev/pull/5757) |
| Revision verification | Local `main` matches `origin/main`, zero ahead/behind, clean working tree; latest commit affecting the Plan 148 directory is `eb669994`. |
| Previous review | [Independent Pass 2 — fix verification](pass-2-148a-148b-codex-astra-sense-check.md), **HOLD**, six blocking and three non-blocking findings |
| Authority | Owner rulings [#5476/7952707427](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-7952707427), [#5476/7953749108](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-7953749108), [#5476/7950495359](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-7950495359), [#5476/8107943419](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8107943419) and [#5476/8110790197](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8110790197), as supplied |
| Complexity | Tier 2 — cross-repository security, durability and interoperability contracts |
| Findings | **4 blocking at their respective execution boundaries; 3 non-blocking** |
| Verdict | **HOLD** — the committed pack does not yet support unconditional downstream dispatch. The separately authorized synthetic `PC-1` work may continue. |

## 1. Independent judgment

**Keep the Owner-approved architecture and split. Do not restart scope planning.** The revised proposal is materially stronger than the proposal examined in Pass 2. Its remaining deficiencies are concentrated in execution order, readiness records, security rehearsal and benchmark reproducibility.

The committed pack correctly restores a usable fork-and-return workspace rather than an exploration-only exercise. It preserves the ≤300 LOC thin-verb constraint, reuses shipped `.astrid` and Runtime backup capabilities, leaves storage internals to Rust, and avoids shared-write custody machinery. The revised durability invariant directly addresses the stale-checkpoint counterexample. The conditional relationship between `148a` and `148b` is substantially clearer.

However, the committed revision predates the Owner's 27 December execution rulings. It consequently still instructs readers to start `PC-1` and `PC-3a` together, retains older release-specific waits, and lacks several resource-specific dispatch conditions. Additionally, two Pass-2 blocking findings have been converted into instructions to supply acceptance criteria later rather than fully specified acceptance criteria.

The distinction matters:

- **The Owner has already authorized isolated synthetic `PC-1` and this independent review in parallel.** Neither needs to wait for the browser venue, AWS, a bucket, or a release landing.
- **The committed pack is not yet a sufficient instruction to dispatch `PC-3a`.** The startup record, completed `PC-1` handoff and corrected execution order must be established first.
- **The remaining `PC-2` and `PC-4` acceptance gaps need not serialize independent synthetic implementation.** They must be closed before their respective cards become runnable.
- **No aspect of this review grants machine-launch, service-access, spend, real-film, termination or release-integration authority.**

The smallest satisfactory correction is a bounded amendment to the startup records and affected card proofs. No additional architecture, cross-host protocol, Python CAS store, unconditional proxy implementation or additional planning review round is justified.

### Owner ruling compliance

| Requirement | Assessment | Committed evidence |
|---|---|---|
| Usable `148a` fork-and-return; conditional `148b` | **PASS** | `plan.md:21–42`; `inputs.md:7,25–26`; `tasks.md:17–21,23` |
| ≤300 LOC thin verbs; no Python CAS store | **PASS** | `plan.md:28`; `tasks.md:19,23` |
| Fresh sibling return; original and unrelated sibling protected | **PASS** | `plan.md:29`; `tasks.md:19,23` |
| Isolated `project/148a-cloud-workspace` branches | **PASS in principle; update execution wording** | `plan.md:27,54`; `tasks.md:5,17–23`; `releases/20.md:25,74` |
| No merge into **any** release branch | **PARTIAL** — R20 prohibition is explicit in the release record; plan-local prohibitions remain limited to R18/R19 while R18 ships | `plan.md:27,50,75`; `inputs.md:15,33`; `tasks.md:5,17,22`; `releases/20.md:74` |
| Draft envelope and synthetic fixtures only pending Durable-Format Freeze | **PARTIAL** — correct ownership and draft limitation, but incompatible freeze language remains | `plan.md:60,75`; `inputs.md:29`; `tasks.md:17,19,23`; `releases/20.md:75` |
| R20 optional and non-gating | **PASS in release scope; cross-plan dependency needs correction** | `releases/20.md:25,74–75`; `plans/130-adopt-open-timeline-format/tasks.md:44` |
| `PC-1` (N) ∥ independent Pass 3 → `PC-3a` behind both | **FAIL in committed critical-path prose** | `plan.md:13,27,54,75`; `inputs.md:15`; `tasks.md:7,23` |
| `PC-2` waits on `astrid-app#568` | **PARTIAL** — historical Plan 35 wait exists, but the current concrete landing dependency is missing | `tasks.md:7,18`; `plans/35-one-home-for-user-state/tasks.md:160` |
| `PC-4` `owner_only`, no new spend or service access under current authority | **PARTIAL** — technical prerequisites appear; explicit authority boundary is absent | `tasks.md:20`; `plan.md:54,58,71` |

## 2. Pass-2 findings — disposition

Line references in the first column refer to [the previous Pass-2 report](pass-2-148a-148b-codex-astra-sense-check.md). Other unqualified file references are relative to `plans/148-personal-cloud-workspaces/`.

| Finding | Pass-3 disposition | Verification against committed evidence |
|---|---|---|
| **V2-1** — Revision identity (`40–49`) | **RESOLVED** | The revised proposal is committed. `origin/main` is exactly `d234195999e95decfec4900d369b3fee8558494a`; the latest Plan 148 commit is `eb669994`. The three operative files contain the revised usable `148a`/conditional `148b` proposal, not the old exploration-only sequence. See `plan.md:21–42`; `inputs.md:7,25–29`; `tasks.md:5–7,17–24`. The subsequent startup record must bind its actual reviewed plan revision. |
| **V2-2** — Mandatory client-side encryption (`50–57`) | **RESOLVED** | `plan.md:32`, `inputs.md:28` and `tasks.md:19–20` now consistently require private scoped S3 and SSE-KMS as a minimum, plus client-side protection where operators are outside the trust boundary — explicitly the adopted case. Independent non-colocated key custody and missing-protection refusal are mandatory. SSE-KMS alone cannot satisfy the adopted trust decision. |
| **V2-3** — First-session binding and executable Linux proof (`58–74`) | **PARTIALLY RESOLVED — BLOCKING FOR PC-2** | `plan.md:33–34` and `tasks.md:11,18` correctly require the flagged hosted build, enumerated ports, expected realm/instance/actor/project, a wrong-first-target refusal before editing, reconnect against original and replacement instances, `403` versus `503` semantics, and App fencing. However, `tasks.md:18` instructs the worker to *name* the HTTPS origin, Runtime configuration and certificate setup in future evidence. It does not actually supply those values, a runnable Linux harness invocation or a confirmed venue/availability wait. The first-contact contract is resolved; execution reproducibility is not. See V3-2. |
| **V2-4** — Stale-but-valid checkpoint termination (`75–93`) | **RESOLVED at the acceptance-contract level** | `plan.md:30`, `inputs.md:27`, `tasks.md:19,23` now require fencing writes, flushing, durable verification and `snapshot_head == live_head` before termination. Both the fake-S3 preparation and integrated proof require stale-checkpoint refusal, explicitly covering acknowledged `R2` with only verified `R1` uploaded. The actual Otto termination-boundary witness remains an execution dependency under V2-6, not a reason to reinstate the original design finding. |
| **V2-5** — Deterministic benchmark adjudication (`94–113`) | **PARTIALLY RESOLVED — BLOCKING FOR PC-4 ADJUDICATION** | `plan.md:37`, `inputs.md:25` and `tasks.md:20` establish the best original-media arm, p95 `<500 ms`, all 20 seeks retained, max reported, proxy comparison excluded from original-media acceptance, and invalid measurements blocking adjudication. But the seek timing boundary is absent, and the stall threshold and chat acknowledgement window remain unnamed “pre-stated” values. `plan.md:41` and `tasks.md:21` also revert to unqualified `seeks < 500 ms` wording. See V3-3. |
| **V2-6** — Execution prerequisites and mechanical readiness (`114–131`) | **OPEN — STAGED MECHANICAL AND AUTHORITY CONDITIONS** | `plan.md:7–13` remains queued/unassigned; `inputs.md:19` remains Pending. The evidence directory has no `card-check.md`. `tasks.md:18–20,23` does not encode all current resource and authority waits. The reported startup PR is the appropriate place to remedy the accountable-session and run-start records; its contents are not part of this reviewed SHA. See V3-1, V3-4 and the exact staged conditions below. |
| **V2-7** — Whole-workspace recovery versus selective archive return (`132–139`) | **RESOLVED in scope; NON-BLOCKING proof placement remains** | `plan.md:61` explicitly requires a separate synthetic A+B recovery root, inventory, Runtime-backed preferences and versions, fresh actor provisioning, and exclusion of device settings, deployment pins and bearer credentials. This is the requested semantic fix. The implementing cards do not yet carry that complete assertion in their focused proof. See V3-5. |
| **V2-8** — Plan 80 producer choice (`140–147`) | **PARTIALLY RESOLVED — NON-BLOCKING** | `inputs.md:9,33,38` and `tasks.md:17` correctly identify the historical Plan 80 producer and require reconciliation and an import receipt. `plans/80-use-media-in-place/tasks.md:19` corroborates `4d570387e`. The card still does not expressly choose a compatible isolated producer-containing tuple or separate the producer-dependent wait, and does not explicitly require readable generation/variant IDs. Re-derived pins and the actual `PC-1` receipt can close this without stopping independent fixture preparation. See V3-6. |
| **V2-9** — Independent preparation versus integrated door proof (`148–155`) | **RESOLVED as a dependency split; superseded dispatch wording remains blocking** | `tasks.md:23` correctly separates `PC-3a` from `door.py`/`client.ts`, depends on `PC-1`, and uses fake S3. `tasks.md:19` correctly joins `PC-3a` and `PC-2` for integrated `cloud open`. However, `tasks.md:7` and `plan.md:54,75` still advertise `PC-1 ∥ PC-3a`, contradicting both the row and the newer Owner order. The remaining issue is dispatch consistency under V3-1, not a need to rejoin independent implementation to the browser work. |

**Disposition summary:** V2-1, V2-2 and V2-4 are fully resolved as planning findings. V2-3 and V2-5 retain bounded blocking gaps at their respective downstream proof boundaries. V2-6 remains mechanically open. V2-7 is substantively resolved, V2-8 retains a non-blocking handoff refinement, and V2-9's intended decomposition is correct but its start order must follow the newer ruling.

## 3. New or remaining numbered findings

### V3-1 [BLOCKING] — The advertised start order and branch authority contradict the current Owner ruling

**Evidence:** `plan.md:13,27,54,75`; `inputs.md:15,19,25,33`; `tasks.md:5,7,17–18,22–23`; `releases/20.md:25,74`; Owner [#5476/8107943419](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8107943419) and [#5476/8110790197](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8110790197).

The task row gives `PC-3a` a `PC-1` dependency, yet the critical path and plan completion text say that both start now. Neither presentation encodes the completed independent Pass-3 prerequisite. The branch prohibition is also repeatedly expressed as an R18/R19 restriction lasting while R18 ships, rather than the current prohibition on merging into any release branch.

A fresh dispatcher following the overview rather than the row could start implementation against an unverified tuple and an unfinished fixture schema.

**Minimum fix:** In the startup PR, make the operative status, handoff and critical-path text agree with the Owner's current order:

```text
PC-1 (N; synthetic fixtures and re-derived pins)
    ∥
Independent Astra Pass 3
    ↓ both complete, startup authority recorded,
      applicable pre-PC-3a conditions satisfied
PC-3a (X; isolated synthetic implementation only)
    ↓
PC-2 (X; current producer landing and venue waits)
    ↓
PC-3 (X; integrated PC-3a + PC-2 proof)
    ↓
PC-4 (N; owner_only, separately authorized)
    ↓
PC-5 (conditional valid benchmark failure, otherwise skip)
    ↓
RS1 (one independent read-only round)
    ↓
PC-6 (manager handoff)
```

Record `project/148a-cloud-workspace` as the isolated product branch in each touched repository, with re-derived pins and **zero merges into any release branch**. Retain batched `astrid-dev` records PRs. The Release 20 branch-table entry at `releases/20.md:131` is not authority to cut or use a product integration branch.

This finding does not revoke or delay the separately authorized `PC-1` work.

### V3-2 [BLOCKING] — PC-2 still delegates its executable security rehearsal to the worker

**Evidence:** `plan.md:33–34`; `inputs.md:9,44`; `tasks.md:11,18`; `plans/35-one-home-for-user-state/tasks.md:160`.

The security assertions are now meaningful. A fresh browser must establish the intended target before an edit; established-session replacement detection is no longer mistaken for first-contact validation.

The remaining gap is operational: the card requires future evidence to name its trusted origin, matching launch configuration and certificate setup, but does not give a worker the actual reproducible invocation. The hosted build command alone does not establish a functioning secure Linux journey.

The current landing dependency also needs a concrete pointer. Plan 35 now has `S35-LAND-R19` addressing the `astrid-app#568` landing repair. An older generic reference to “Plan 35” does not establish that the producer revision is available.

**Minimum fix before PC-2 starts:**

1. Record the landed `astrid-app#568` producer revision and demonstrate that the re-derived isolated candidate consumes it. Reconcile the historical Runtime `#183` prerequisite against the current tuple instead of assuming an old branch pin remains valid.
2. Identify the trusted HTTPS test origin, certificate/trust provisioning, matching Runtime launch configuration and executable Linux Playwright journey invocation, reusing `direct-journey.yml` where applicable.
3. Identify the available isolated network namespace or already authorized equivalent venue and its accountable supplier. If unavailable, mark `PC-2` waiting.
4. Preserve the wrong-first-target, original/replacement reconnect, authenticated Range, CSRF, fresh actor and simultaneous-local-Runtime assertions already specified.

No new browser infrastructure or paid machine is authorized by this requirement.

### V3-3 [BLOCKING] — The benchmark still permits different verdicts from the same observations

**Evidence:** `plan.md:37,41,78–79`; `inputs.md:11,15,25`; `tasks.md:20–21`; `releases/20.md:25,74`.

The revised original-media selection and invalid-measurement rules are correct. The remaining placeholders are not merely editorial.

For example, with 19 seeks below 500 ms and one seek above 500 ms, an all-seeks threshold and a nearest-rank p95 threshold can yield different verdicts. A 300 ms playback interruption could also be classified differently by two reviewers when neither has an agreed stall-duration threshold. The same issue applies to the unspecified agent acknowledgement window.

**Minimum fix before PC-4 measurement:** Record a single benchmark protocol, shared by `PC-4` and conditional `PC-5`, defining:

- The seek start event and end event, with an explicit percentile calculation over all 20 observations.
- The numeric stall/rebuffer threshold and observation method.
- The numeric chat acknowledgement window and observable acknowledgement event while playback continues.
- The original-media selection rule: a valid original-media arm must satisfy **all** acceptance criteria; metrics cannot be combined across arms to manufacture a passing result.
- The existing rule that incomplete or invalid evidence blocks adjudication rather than enabling proxies.

Use consistent `p95 seek <500 ms` language in the activation, skip and repeat-benchmark records. Retain the maximum, individual samples, bytes moved and cold-restore metrics.

This does not require deciding new thresholds during Pass 3 or running a benchmark now. It requires fixing the remaining measurement definitions **before** measurement, under the appropriate authority.

### V3-4 [BLOCKING] — Run readiness and resource authority must be recorded at the boundary that consumes them

**Evidence:** `plan.md:7–13,54,58,71`; `inputs.md:17–19`; `tasks.md:17–20,23`; `scripts/otto_dev.py:585–604`; `scripts/records.py:567–569,600–655`; `scripts/astrid_dev.py:225–226`.

At the reviewed SHA, the accountable Owner field is unassigned, `Run start` is Pending, and the required card-check evidence is absent. The supplied startup context explains why these are pending but is not itself a committed authorization record.

There is a separate resource issue: `plan.md:58,71` assigns Otto the external Runtime host service and tunnel lifecycle. A design boundary under Otto `#646` is not evidence that an available, permitted implementation exists. Likewise, a private SSE-KMS bucket is necessary but insufficient authority to execute `PC-4`.

**Minimum fix:** Complete the following staged readiness conditions. Do not require resources needed only by later cards as a prerequisite for synthetic work.

#### Before `PC-3a`

- [ ] Land the startup record naming the accountable session in `plan.md` and replacing Pending `Run start` in `inputs.md`.
- [ ] Bind the actual plan SHA and Owner authorization. Populate the applicable run-start fields: Go, Covers, Plan SHA, Accountable, Workers, Release and landing, May do alone, Needs the owner, Advisor and Check-ins.
- [ ] Record this independent verdict, its dispositions, and the corrected execution order from V3-1. Do not represent this HOLD as an unconditional ACCEPT.
- [ ] Record `evidence/card-check.md`, preserving the downstream waits. The card check in §4 supplies the review content; the accountable manager owns the record write.
- [ ] Complete and verify `PC-1`: fresh compatible repository pins, isolated branches, state classification, draft envelope, positive and independent negative synthetic fixtures, and the producer-dependent receipt required by the selected tuple.
- [ ] Restrict `PC-3a` to the thin verbs, external-key propagation and local fake-S3 tests. No `door.py`/`client.ts` writes, no real film, no service access, no machine launch and no new spend.
- [ ] Validate the resulting committed run-start structure with the repository's `python3 scripts/astrid_dev.py run check-start 148` and applicable record checks. This reviewer did not run those commands.

The Owner's separately authorized synthetic `PC-1` and review do not depend on these downstream conditions.

#### Before `PC-2`

- [ ] Satisfy the Owner's preceding-card order and the `PC-1` fixture dependency.
- [ ] Confirm the `astrid-app#568` landing and consume the compatible producer revision on the isolated candidate.
- [ ] Reconcile the current Runtime base against the historical dependency.
- [ ] Supply the executable browser rehearsal and authorized isolated venue specified in V3-2.
- [ ] Keep all writes isolated and within the authorized local/synthetic scope.

#### Before integrated `PC-3`

- [ ] Consume the exact accepted `PC-3a` and `PC-2` implementation revisions.
- [ ] Identify the concrete Otto host-service and tunnel interface, or its producing dependency and accountable supplier.
- [ ] Prove that the final checkpoint permission is consumed at the actual termination boundary, not just returned by an isolated helper. A stale, wrong-fork or mismatched verified bundle must not authorize termination.
- [ ] If the integrated host-service proof would require service access or a machine not covered by current authority, leave that proof waiting for explicit authorization.

#### Before `PC-4`

- [ ] Mark `PC-4` **`owner_only`** explicitly and obtain a separate Owner go. No authority is inferred from `PC-1`, Pass 3, a successful `PC-3`, an available machine or an existing bucket.
- [ ] Record successful `PC-2` and integrated `PC-3` evidence on the exact candidate.
- [ ] Establish the authorized disposable host, its termination and replacement permission, private scoped SSE-KMS bucket, independent key custody, approved service access and spend limit.
- [ ] Obtain real-film authorization, an available concurrent agent session and the required clean-Mac recovery venue.
- [ ] Fix the benchmark protocol in V3-3 before any measurement.
- [ ] Complete the mandatory security checklist with synthetic inputs before admitting any real film; demonstrate refusal without required protection.

The requirements are staged deliberately. An absent paid venue is a legitimate `PC-4` wait, not a reason to block `PC-1` or properly authorized synthetic `PC-3a`.

### V3-5 [NON-BLOCKING] — Attach the whole-workspace recovery assertion to its implementing card

**Evidence:** `plan.md:61`; `tasks.md:17,19,22–24`.

The substantive V2-7 requirement now exists, but it is described under interoperability handoff rather than included in the implementing card's focused proof.

A worker could otherwise pass the A-only archive return, the backup key tests and the fresh actor test independently without ever restoring the complete A+B workspace into a separate recovery root.

**Minimum fix:** Add the `plan.md:61` A+B recovery assertion to `PC-3a`'s synthetic proof or `PC-3`'s integrated proof, and require `RS1` to inspect that result. Compare inventory, Runtime-backed preferences and versions, fresh actor provisioning, and absence of machine-local secrets, deployment pins and device settings. Keep this root distinct from the A-only remote realm.

No additional card is needed.

### V3-6 [NON-BLOCKING] — Close the Plan 80 producer choice with the actual PC-1 receipt

**Evidence:** `inputs.md:9,33,38`; `tasks.md:17`; `plans/80-use-media-in-place/tasks.md:19,28`.

The historical producer is correctly identified, but the 22 December references are not automatically the correct 28 December candidate tuple. The later Owner ruling already requires pins to be re-derived.

**Minimum fix:** In the `PC-1` result, identify the compatible isolated Agent candidate containing the managed-import producer, its Runtime compatibility witness, and the import receipt with readable object digest and generation/variant identities. If unavailable, hold only the producer-dependent fixture and continue independent state mapping and draft-schema work.

Do not merge an isolated Plan 148 change into a release branch to manufacture compatibility.

### V3-7 [NON-BLOCKING] — Keep draft envelope ownership and R20 dependency direction unambiguous

**Evidence:** `plan.md:28,60,75`; `inputs.md:26,29`; `tasks.md:17,19,23`; `releases/20.md:25,74–75`; `plans/130-adopt-open-timeline-format/tasks.md:44`.

The release record correctly makes `148a` optional and expressly prohibits a mandatory R20 gate from waiting on it. However, Plan 130's `AOT-FC` task currently lists `PC-1` as a dependency and records itself as waiting on Plan 148. That is inconsistent with the non-gating release direction.

The Plan 148 texts also alternate between draft synthetic metadata and a “frozen” schema or envelope. `inputs.md:29` says “no extra fork ID,” while Plan 130 `AOT-FC` explicitly includes a fork ID. The safe reading is one canonical fork identity, not a separately invented duplicate.

**Minimum fix:** Treat `PC-1` as producing draft synthetic input that `AOT-FC` may consume, not as a mandatory R20 predecessor. Route the inverse wait to the Plan 130/release record owner for correction. In Plan 148, distinguish a pinned test-fixture revision from a durable-format freeze, and defer canonical field ownership and cross-language vectors to `129`/`130`.

`PC-1` must neither wait for a frozen `AOT-FC` page nor claim to freeze it itself. The Durable-Format Freeze remains HOLD independently of Plan 148 progress.

## 4. Card check

| Card | Route | Disposition | Required evidence or wait |
|---|---|---|---|
| **PC-1** | N | **RUNNABLE — separately authorized synthetic preparation** | Re-derive compatible pins on isolated branches; classify state; produce draft-envelope synthetic positive and independent negative fixtures. Record the managed-import producer receipt or isolate its specific wait. No real film, new machine, service access or spend. `tasks.md:17`; V3-6, V3-7. |
| **PC-3a** | X | **FIX / WAITING on PC-1 + Pass-3 disposition and startup binding** | Correct the contradictory dispatch prose, record the accountable run start and card check, consume the verified `PC-1` tuple, and satisfy the applicable V3-1/V3-4 conditions. Then implement only the ≤300 LOC verbs, external-key propagation, fake-S3 fork/missing-object/stale-checkpoint tests and synthetic recovery proof. No door or App-client conflict. `tasks.md:23`. |
| **PC-2** | X | **FIX / WAITING on current producer landing and isolated browser venue** | Respect the Owner's execution order; wait for `astrid-app#568`, reconcile the Runtime pin, and supply the reproducible HTTPS/Runtime/Playwright invocation and venue. Exercise wrong-first-target refusal before editing and both reconnect cases. `tasks.md:11,18`; V3-2, V3-4. |
| **PC-3** | X | **WAITING on PC-3a + PC-2 + consumable Otto boundary** | Integrate rather than duplicate the prepared verbs. Prove admission encryption, selective A-only transfer, fresh A₂ return, preservation of A₀ and edited B, whole-workspace recovery, and current-fork checkpoint authorization at the actual termination boundary. `tasks.md:19`; V3-4, V3-5. |
| **PC-4** | N | **WAITING — `owner_only`** | Requires separate Owner authorization, successful integrated proof, authorized host/bucket/keys/termination/spend/film/agent/clean-Mac venue and a fixed benchmark protocol. Security acceptance precedes real-film admission. Complete both exit tests on the exact candidate. `tasks.md:20`; V3-3, V3-4. |
| **PC-5** | N | **CONDITIONAL / INACTIVE** | Activate only after a valid, complete original-media benchmark failure. A passing proxy comparison cannot rescue `148a`; invalid evidence cannot activate `148b`. On valid PASS record the skip. On valid FAIL, deliver disposable 540p previews, original-only final-render proof, portable recipe fixtures and repeat the same benchmark under appropriate authority. `tasks.md:20–21`. |
| **RS1** | S | **WAITING on PC-4 + PC-5 disposition** | One independent read-only execution-review round is proportionate. Inspect exact candidates, all branch and authority limits, security refusals, termination witness, recovery evidence and benchmark disposition. The reviewer writes no code or records; the manager records the returned verdict. `tasks.md:22`. |
| **PC-6** | N | **WAITING on accepted RS1 or resolved findings** | The accountable manager owns the Plan 103 input PR, fixture references, standalone Runtime fix/issue confirmation and Owner summary. Do not claim a canonical format freeze or release integration that has not been authorized. `tasks.md:24`. |

The implementation routes remain proportionate. `PC-3a`, `PC-2` and `PC-3` merit `X` because their consumer-visible behavior crosses security, identity, recovery and durability boundaries. No implementation card requires an `S` route. Retain the single independent `RS1` execution review; this planning verification is not an `RS1` round.

## 5. Review limits and final verdict

This was a fresh, independent, strictly read-only review of the following committed material:

- [plan.md](../plan.md)
- [inputs.md](../inputs.md)
- [tasks.md](../tasks.md)
- [Pass-2 fix-verification report](pass-2-148a-148b-codex-astra-sense-check.md)
- [Release 20 scope and rulings](../../../releases/20.md)

I also examined the relevant Plan 35 landing card, Plan 80 producer evidence, Plan 130 `AOT-FC` task, local run-start/readiness predicates, evidence inventory and Git revision identity. The five Owner rulings were applied as supplied in the review brief; I did not independently retrieve their live issue-comment bodies.

I did not inspect an uncommitted startup PR, certify the parallel `PC-1` result, execute product tests, validate a browser session, consume cloud services, launch or terminate a machine, access real films, or measure benchmark performance. No files were modified.

The distinction between proposal verification and execution verification is intentional. The revised plan now states a credible current-head durability invariant and mandatory encryption contract. It does not yet demonstrate that their implementations pass, and this review does not purport to supply those witnesses.

**Final verdict: HOLD.**

This is a bounded HOLD on the committed pack, **not** a rejection of the `148a`/`148b` split and **not** a stop on the separately authorized synthetic `PC-1` work.

The startup PR should correct V3-1, complete the applicable pre-`PC-3a` conditions in V3-4, and record the dispositions of the downstream findings. V3-2 and V3-3 belong at their respective browser and benchmark boundaries; they do not justify blocking otherwise authorized synthetic preparation. The non-blocking refinements can be incorporated into their existing cards and receipts without adding another planning phase.

Once those applicable conditions are recorded and satisfied, `PC-3a` has a credible isolated implementation path without waiting for service access, real-film authorization, the `PC-4` venue or a release integration. `PC-4` remains `owner_only`. The Durable-Format Freeze remains HOLD. Plan 148 remains optional and non-gating for R20, with **zero merges into any release branch**.
