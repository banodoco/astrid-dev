| Metadata | Value |
|---|---|
| Plan | 148 — Personal cloud workspaces (`148a` + conditional `148b`) |
| Review | Independent Pass 2 — fix verification |
| Route | `plan_judgment` |
| Reviewer | `aws/us.openai.gpt-6.3-astra` |
| Date | 2026-12-22 |
| Requested commit | `a395e64ffa8ebbc7bb8f48e232b47a7739702fa7` |
| Reviewed material | Requested commit **and** uncommitted revised `plan.md`, `inputs.md`, `tasks.md` |
| Previous review | `2a2bd6866ae8744f4d29cb2000538ecc775bae5d` — HOLD |
| Authority | [Owner ruling #5476/7952707427](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-7952707427), [Owner ruling #5476/7953749108](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-7953749108), as supplied |
| Complexity | Tier 2 — cross-repository security, durability and interoperability contracts |
| Findings | **6 blocking, 3 non-blocking** |
| Verdict | **HOLD** |

## 1. Independent judgment

**Keep the split. The revised architecture matches the Owner's direction, but the pack is not yet executable as a reliable acceptance contract.**

The isolated delivery track, thin orchestration verbs, fork-only return, Rust-owned storage internals and conditional proxy implementation are the correct scope. Do not restore the previous exploration-only framing, shared-write custody machinery or Python CAS proposal.

The remaining issues concern revision identity, mandatory encryption, executable security proof, durability, benchmark adjudication and card readiness. None requires expanding the Owner's scope.

## 2. Owner ruling compliance

| Requirement | Assessment | Evidence |
|---|---|---|
| Parallel isolated `148a`; no R18/R19 main merges | **PASS** in revised pack | `plan.md:25–28`; `tasks.md:5,17–19,22` |
| ≤300 LOC thin verbs, four-field envelope, no Python CAS | **PASS** | `plan.md:28,60,67`; `tasks.md:17,19,22` |
| Fresh fork identity, preserved lineage, original and sibling untouched | **PASS**, with proof refinements | `plan.md:29`; `tasks.md:17,19` |
| Verified S3 checkpoint before terminate | **PARTIAL** — stale checkpoint remains possible | `plan.md:30`; `tasks.md:19–20` |
| Mandatory security acceptance before real films | **PARTIAL** — inconsistent encryption requirement and incomplete admission proof | `plan.md:31–34`; `inputs.md:28`; `tasks.md:18–20` |
| Exit Test (a): kill and cold-restore | **PASS** as specified outcome | `plan.md:36,78`; `tasks.md:20` |
| Exit Test (b): real-film comparative benchmark | **PARTIAL** — workload correct, verdict ambiguous | `plan.md:37,41`; `tasks.md:20–21` |
| Conditional `148b`, disposable 540p previews, original-only renders, recipe fixtures | **PASS** in scope; activation depends on resolving benchmark ambiguity | `plan.md:39–42,79`; `tasks.md:21` |
| Independent review and manager handoff | **PASS** | `tasks.md:22–23`; `plan.md:80` |

## 3. Numbered findings

### V2-1 [BLOCKING] — The requested commit does not contain the revised proposal

**Evidence:** At `a395e64f`, `plan.md:23` expressly prohibits product changes; `tasks.md:5–7,17–21` still defines the exploration-only `PC-3a`/`PC-3b` sequence; `inputs.md:7,19` retains pending scope and earlier placement requirements.

The working-tree versions of all three files differ from that commit. The previous Pass 2 report matches the commit.

**Impact:** An ACCEPT attached to the requested SHA would approve materially different work from the revised proposal.

**Minimum fix:** Commit the revised pack and bind verification and subsequent run authority to its actual SHA. Findings below apply to the revised working-tree text.

### V2-2 [BLOCKING] — PC-3 weakens mandatory client-side encryption

**Evidence:** `plan.md:32` and `inputs.md:28` require client-side encryption when cloud operators are outside the trust boundary. `tasks.md:19` calls that wrapper **optional**. `tasks.md:20` permits SSE-KMS **or** client-side encryption without recording the applicable trust decision.

**Impact:** An implementation using SSE-KMS alone could pass PC-3 and PC-4 even when the Owner's trust boundary requires client-side protection.

**Minimum fix:** Make the condition mandatory in both cards. Record the chosen trust boundary before real-film admission, require the corresponding encryption configuration and independently held keys, and demonstrate refusal when required protection is absent.

### V2-3 [BLOCKING] — PC-2 corrects the build command but leaves first-session target binding and Linux proof incomplete

**Evidence:** `tasks.md:11,18`; `inputs.md:9,43`; previous report `P2-1:78–94`, `P2-2:102–114`.

The corrected `ASTRID_APP_DIRECT_DOOR_PORT=17341 npm run build:hosted`, Linux Playwright driver, isolated forwarding topology, `403`/`503` distinction and established-session App fence are sound.

Two gaps remain:

- No named trusted HTTPS origin, matching Runtime configuration, certificate setup, harness invocation or confirmed isolated venue.
- No explicit first-contact check of expected realm, instance, actor and project before permitting an edit. An established-session fence does not prevent a fresh browser binding to the wrong forwarded Runtime.

**Impact:** A worker can prove replacement detection while failing to prove initial target selection or a reproducible secure browser session.

**Minimum fix:** Specify the trusted test origin and matching Runtime launch, Linux harness command and venue prerequisite. Add a wrong-first-target negative case and require no edit to reach an unintended Runtime. Exercise reconnection against both the original and a replaced instance.

The old synthetic traffic-shaping requirement need not return: the Owner now requires a real comparative benchmark.

### V2-4 [BLOCKING] — A valid but obsolete S3 checkpoint could authorize termination

**Evidence:** `plan.md:21,30,77`; `inputs.md:27`; `tasks.md:19–20`.

PC-3 tests missing and mismatched SHA-256 values, but does not require the verified bundle to cover the **latest acknowledged fork state** at the termination boundary.

**Counterexample:**

1. Checkpoint revision R1 successfully to S3.
2. Accept edit R2 while termination preparation proceeds.
3. Verify the valid R1 bundle SHA-256.
4. Terminate the machine and restore R1.

The existing checksum assertion can pass despite losing R2.

**Minimum fix:** Bind termination permission to the fork identity, checkpoint revision and verified durable bundle. Quiesce writes during final checkpointing or recheck the head and invalidate permission on intervening edits. Test the stale-but-valid checkpoint race and the actual Otto termination boundary.

This is a local shutdown invariant, not a cross-host lease or fencing protocol.

### V2-5 [BLOCKING] — PC-4 does not yield a deterministic `148b` activation decision

**Evidence:** `plan.md:37,39–42,78–79`; `tasks.md:20–21`.

The workload is correct: cold gallery open, 60 seconds across cuts, 20 random seeks, concurrent agent edits, three comparative arms and bytes moved. The decision rule is incomplete.

For example, SSM fails, SSH passes and hand-made proxies pass. The cards do not say whether `148a` passes. Nor do they define the observable meaning of responsive chat or distinguish an invalid benchmark from a measured failure.

**Impact:** Two managers can reach opposite `148b` decisions from identical evidence. A passing hand-made proxy arm could incorrectly conceal an original-media failure.

**Minimum fix:** Before measurement, specify:

- Which original-media transport result determines `148a` acceptance.
- The per-seek measurement boundary and treatment of all 20 seeks.
- The observable chat responsiveness criterion and stall definition.
- That the hand-made proxy arm is comparative evidence, not original-media acceptance.
- That missing or invalid measurements block adjudication rather than activating implementation.

Keep PC-5's existing skip receipt, original-only render tests, portable recipes and repeat benchmark.

### V2-6 [BLOCKING] — Execution prerequisites and mechanical readiness remain open

**Evidence:** `plan.md:7–13,58,71`; `inputs.md:17–19,32`; `tasks.md:17–20`; `scripts/otto_dev.py:539–595`; `scripts/checks.py:341–381`.

The accepted scope, reviewed challenge, literal test inventory and one-round RS1 budget are corrected. However:

- `Run start` remains pending and the accountable session is unassigned.
- No `evidence/card-check.md` is present.
- PC-2 requires an isolated browser/forwarding venue without an explicit availability wait.
- PC-3 consumes an Otto host service outside agent jobs, while `plan.md:71` assigns that capability to Otto without a pinned available implementation or dependency.
- PC-4 requires AWS/S3 access, an authorized disposable host and termination, real-film authorization and a usable agent session without recording who supplies or clears those prerequisites.

**Impact:** Scope approval alone cannot satisfy the readiness predicate or establish authority to handle real films and incur cloud spend.

**Minimum fix:** Record the actual authorized run-start record, card check and resource-specific waits. Identify the consumable Otto interface or its producer dependency. Preserve independent synthetic work while external prerequisites are outstanding.

Do not manufacture authority or reintroduce an R19 lane dependency contrary to the new ruling.

### V2-7 [NON-BLOCKING] — PC-3 should distinguish complete backup recovery from selective archive return

**Evidence:** `plan.md:21,46`; `tasks.md:17–20`; `plans/137-predictable-timeline-archives/plan.md:21–25`; previous report `P2-9:235–250`, `P2-10:252–267`.

The fork fixture and external-key restore checks are improved. However, a verified `.astrid` timeline closure and an external-key adoption test do not independently prove recovery of the complete A+B workspace, including actor-bound state.

**Minimum fix:** Require a synthetic whole-workspace backup and restore into a separate recovery root. Compare A+B inventory, Runtime-backed preferences and versions, fresh actor provisioning and exclusion of device settings, deployment pins and bearer credentials. Keep this root distinct from the A-only remote realm.

### V2-8 [NON-BLOCKING] — PC-1 should make the Plan 80 producer choice explicit

**Evidence:** `tasks.md:17`; `inputs.md:32,37`; `plans/80-use-media-in-place/tasks.md:19`.

The producer identification is now correct: Agent `4d570387e` landed on `release/19/plan-80`. The revised card requires a receipt, but still leaves the compatible tuple selection implicit.

**Minimum fix:** Explicitly permit a compatible isolated candidate containing that producer, or mark only the producer-dependent fixture waiting. Require the resulting object digest and generation/variant IDs to be readable. Independent state mapping and schema work need not wait.

### V2-9 [NON-BLOCKING] — The critical path unnecessarily serializes independent PC-3 preparation

**Evidence:** `plan.md:54`; `tasks.md:7,18–19`.

PC-3's integrated `cloud open` proof consumes PC-2. Its external-key passthrough, envelope handling, synthetic fork tests and checkpoint refusal tests do not inherently require the completed browser harness.

**Minimum fix:** Permit independent PC-3 preparation after PC-1, reserving the hardened door and integrated open proof as the join before PC-4. Keep the single RS1 review.

## 4. Previous Pass 2 disposition

| Previous finding | Verification | Revised evidence |
|---|---|---|
| P2-1 — Executable hosted build and browser rehearsal | **Partial** — build corrected; secure executable venue incomplete | `tasks.md:11,18`; V2-3 |
| P2-2 — `403` versus `503` and App identity fence | **Partial** — correct refusal semantics; initial target binding missing | `tasks.md:18`; V2-3 |
| P2-3 — Plan 80 producer and Runtime pin drift | **Substantially resolved** — producer and drift identified; selection refinement remains | `inputs.md:32–37`; `tasks.md:17`; V2-8 |
| P2-4 — Explicit destinations and isolated negative fixtures | **Resolved** | `tasks.md:17,19` |
| P2-5 — Paid-job settlement boundary | **Resolved** — no exactly-once claim; unknown settlement stops and reconciles | `plan.md:30,47`; `inputs.md:27`; `tasks.md:19` |
| P2-6 — Circular decision sequence | **Resolved** by Owner rulings and recorded decisions | `inputs.md:7,25–28`; `plan.md:13` |
| P2-7 — Mechanical readiness | **Partial** — planning fields corrected; authorization and card evidence outstanding | `inputs.md:7,13,17,19`; `tasks.md:9,22`; V2-6 |
| P2-8 — Reviewer versus manager writes | **Resolved** | `tasks.md:22–23` |
| P2-9 — Fresh actor provisioning | **Partial** — provisioning specified; recovery observations incomplete | `tasks.md:17–19`; V2-7 |
| P2-10 — Backup and concurrent agent evidence | **Partial** — real agent benchmark required; complete A+B recovery proof remains implicit | `tasks.md:19–20`; V2-7 |
| P2-11 — Source citations and historical recommendations | **Resolved in operative records** | `inputs.md:32,42–45`; `plan.md:46–49,58` |

## 5. Card check

| Card | Disposition |
|---|---|
| PC-1 | **Runnable after authority**, subject to the explicit producer choice in V2-8. |
| PC-2 | **FIX / WAITING** — V2-3, V2-6; PC-1 fixture and isolated venue. |
| PC-3 | **FIX / WAITING** — V2-2, V2-4, V2-6; integrated proof consumes PC-2. |
| PC-4 | **FIX / WAITING** — V2-2, V2-5, V2-6; no real film before verified security acceptance. |
| PC-5 | **CONDITIONAL** — remain inactive until a valid PC-4 benchmark failure; otherwise record skip. |
| RS1 | **WAITING** — PC-4 and PC-5 disposition; one independent read-only round is proportionate. |
| PC-6 | **WAITING** — accepted review or resolved findings; manager owns all writes. |

## 6. Review limits and conclusion

Read-only review of the four requested files, committed-versus-working-tree contents, local readiness predicates and relevant Plan 80/137 records. Product implementation, browser behavior, AWS availability and benchmark performance were not exercised or independently certified. No files were modified.

**Final verdict: HOLD.** Preserve the Owner-approved `148a`/`148b` split. Correct V2-1 through V2-6, bind the corrected revision and record genuine execution authority before dispatch. No additional architecture, Python CAS implementation, shared-write protocol or unconditional proxy work is warranted.
