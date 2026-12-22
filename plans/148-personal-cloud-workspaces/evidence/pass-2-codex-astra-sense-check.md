# Pass 2 — Independent Deep Sense Check & Fix Verification: Plan 148

| Metadata | Value |
|---|---|
| Plan | 148 — Personal cloud workspaces |
| Reviewer model | `aws/us.openai.gpt-6.3-astra` |
| Route | `plan_judgment` |
| Date | 2026-12-22 |
| Pass 1 base | `834c51c496ec21558769cdf38a41cd41a897c086` |
| Reviewed head | `2a2bd6866ae8744f4d29cb2000538ecc775bae5d` — PR #5625, confirmed checked-out HEAD |
| Complexity tier | Tier 2 — cross-repository interfaces, custody, recovery and release sequencing |
| Verdict | **HOLD** |
| Findings | **7 blocking, 4 non-blocking** |

**Keep the narrowed exploration. Do not dispatch it as written.** The release boundaries and simpler fork-and-return alternative are sound. The remaining blockers concern executable proof, an unsupported recovery guarantee, decision sequencing and mechanical readiness. None requires expanding Plan 148 into product implementation.

## 1. Independent judgment

The owner's question contains three independently useful experiments:

1. **Recoverability:** Can a fresh installation recover a complete workspace, including actor-bound state, without depending on the old machine or copying its credentials?
2. **Portability:** How much of an existing project actually survives a round trip through today's supported archive path?
3. **Remote interaction:** Can the ordinary App edit and play media against a privately forwarded Runtime at tolerable latency, alongside another client?

The smallest useful design is to run these experiments on disposable local fixtures, record the losses and refusals, and pass the resulting requirements to the native Runtime and cloud owners. No AWS deployment, second hosted backend, leased project implementation, EBS lifecycle or new archive format is needed to answer the preliminary questions.

The revised pack gets substantially closer to that design. It still leaves the first experiment mostly theoretical and assumes an existing browser harness can perform the third when its source explicitly prevents that execution.

A forked timeline returning beside its original is a useful **loss-measurement baseline**, not a substitute for the owner's desired preservation of project identity, assets, settings and history.

## 2. Grounding and limits

I compared the revision against the specified base, read all six requested plan/evidence documents and the sense-check procedure, and inspected the live programme, readiness validators, local Otto checkout and product sources through read-only GitHub API calls.

| Repository | Source inspected |
|---|---|
| `astrid-dev` | `2a2bd6866ae8744f4d29cb2000538ecc775bae5d` |
| `astrid-runtime` | `8ec76ce0b7812fcdd06ea9c0bd37040f74d5a896`; R19 `889a4159bb84699a6be51a7e886291446d3bb938`; Agent pin `759fa41ed83e8004abd610966379a6e942902c29` |
| `astrid-app` | `c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c`; R19 `857acedc05305576a2d998579e697004e46068ee` |
| `astrid-agent` | `4b85af52990e4655ff3bbabf8df1b1ce4559f289`; R19 `895d76957cac23c8628673cfc33094444d6bb571`; Plan 80 producer `4d570387e` |
| `otto` | Local `878aa5583e408d1df9d32905ebf0a155eff109ee` |

The R19 heads above are observations, not an assertion that they form a compatible release tuple. The R19 Agent lock still names Runtime `759fa41e`.

This was a source and card-executability review. I checked local tool availability and both Dev validation CLI entrypoints. I did not run product tests, create fixtures, launch a browser, alter networking, invoke a mutating readiness transition or perform cloud operations. UI conclusions below are source-grounded; actual browser behavior remains unproved. Otto's live issue #646 and the availability of future lane capacity were not independently confirmed beyond the supplied evidence and local records.

## 3. Pass 1 fix verification

**Verified** means the revised planning obligation is supported by the inspected source. It does not mean the future experiment has passed. **Gap** means a substantive part of the claimed disposition remains incomplete or contradicted.

| ID | Pass 1 blocking | Result | Verification |
|---|---|---|---|
| F1 | Yes | **Verified** | `inputs.md:24–25` and `tasks.md:19` now compare a real fork-and-return against custody. Both SDK entrypoints exist. The destination-project setup and archive boundaries need clarification, P2-4. |
| F2 | Yes | **Gap** | The port pairing and HTTPS constraint are correct, but the named build command does not build, the named browser harness refuses Linux and the card still supplies no runnable origin/forwarding arrangement. P2-1. |
| F3 | Yes | **Gap** | The bitrate, RTT, bandwidth, thresholds, simulation label and separation from recovery storage are adopted. No executable shaping method or capability prerequisite makes the measurements reproducible. P2-1. |
| F4 | Yes | **Verified** | External links are removed. `plans/80-use-media-in-place/inputs.md:40–41,90` and Runtime `canonical_schema.py:70–78` support managed CAS. The actual Plan 80 producer is not on the inspected Agent R19 main, P2-3. |
| F5 | Yes | **Gap** | All nine interleavings are present, but the claim that a pre-admission checkpoint prevents double billing is stronger than the available witness. P2-5. |
| F6 | Yes | **Verified** | `plan.md:43–61` removes the Python delivery track and respects `releases/21.md:60` and `releases/22.md:57,61`. No second custody implementation remains. |
| F7 | No | **Verified** | `plan.md:41` and `inputs.md:23` recommend queued/shared-lane placement rather than a dedicated lane. The historical trace still recommends both alternatives, P2-11. |
| F8 | No | **Verified** | The five cases have a named receiver, testable-output requirement and landed-PR criterion. `plans/103-native-workspace-runtime/tasks.md:11–14` supplies the appropriate consuming sequence. The handoff writer needs correcting, P2-8. |
| F9 | No | **Verified** | The plan no longer waits for H6 to change and requires a host service outside the agent job. Otto's driver distinguishes job continuation from Runtime persistence (`deploy/aws/driver/README.md:60–64,83–87`). This is an appropriate proposed division, not evidence that Otto has delivered the service. |
| F10 | No | **Gap** | The standalone issue is correctly identified, but `tasks.md:20–21` still schedules drafting and filing behind PC-1 and RS1 despite `plan.md:57` declaring it independent. P2-8. |
| F11 | No | **Verified** | The fresh-token/existing-actor experiment is justified by actual credential provisioning, not just JSON parsing. See P2-9 for the necessary positive and negative observations. |
| F12 | No | **Verified** | The six specific corrections in Pass 1 match Runtime `8ec76ce0`. Separate stale actor-schema references remain, P2-11. |
| F13 | No | **Gap** | The split, route explanations and refreshed header are present. The App command/harness is incorrect, and the inventory heading does not satisfy the readiness parser. P2-1 and P2-7. |
| F14 | No | **Verified** | `tasks.md:5,18` and `inputs.md:15` correctly distinguish synthetic writes from product edits and R19 qualification. |

**Result: 9 verified, 5 gaps.** The statement that all 14 changes were adopted is an accurate record of intended dispositions, not proof that all 14 are executable.

## 4. Numbered findings

### P2-1 — PC-2's prescribed build and browser route cannot execute on the stated venue

**Blocking: yes**

**Evidence:** `tasks.md:9–12,18`; `plan.md:25,66`.

- App `c53bbbb7`, `scripts/hosted-build-origin.mjs:1–9`, exports a resolver. Running it with Node does not invoke a build.
- `scripts/build-hosted.mjs:1–9` actually sets `VITE_RUNTIME_ORIGIN` and builds with Vite. `package.json` exposes `build:hosted`.
- `scripts/astrid-release/hosted-browser.mjs:7–18,28–34` asserts Darwin, GitHub-hosted execution and `refs/heads/p61/rb-6`. It expects an installed editor tree and opens an HTTP editor URL using its installed port. The same guards are present at App R19 `857acedc`.
- Runtime `8ec76ce0`, `astrid_runtime/cli.py:197–198,261`, supports `--hosted-origin` and `--door-port`. `runtime_protocol/door.py:470,595–598` binds loopback and checks the exact host and origin.
- This Linux review venue has Chromium, FFmpeg, Node and `ip`; `tc` was not found on PATH and the process has `CapEff: 0000000000000000`.

**Impact:** A normal worker following the card gets no hosted bundle, then an immediate platform assertion. Even with those corrected, a simulated remote Runtime and its identical local forward cannot both bind `127.0.0.1:17341` in one network namespace. The stated latency measurement has no established venue.

**Minimum fix:** Specify one executable Linux rehearsal, for example:

- Build using `ASTRID_APP_DIRECT_DOOR_PORT=17341 npm run build:hosted` in the provisioned App checkout.
- Serve `dist` on a named trusted test origin such as `https://localhost:8443`, with the Runtime configured for that exact origin and port `17341`.
- Use an isolated second network namespace or approved isolated host for the remote loopback door and matching local forward. If that facility is unavailable, record the venue wait and who supplies it. Do not disable origin checks.
- Use an evidence-local Playwright driver borrowing the existing interaction assertions, **not** the guarded release script as an executable. Name the harness command and certificate setup.
- Name a shaping mechanism available on that venue: isolated `netem` plus bandwidth limiting with the necessary capabilities, or a calibrated unprivileged forwarding harness. Demonstrate the effective RTT and throughput before measuring playback. Do not modify shared-host networking.

Specify cold-cache first frame and an uncached seek into a sufficiently long clip; report measured network bytes and any threshold failure as valid experimental results. Keep the existing simulated thresholds. A failed performance threshold is not a reason to fabricate an ACCEPT or build a bucket in this plan.

### P2-2 — PC-2 requires the wrong refusal for a stale instance

**Blocking: yes**

**Evidence:** `tasks.md:18` requires wrong-Host/wrong-Origin/stale-instance `403`.

Runtime `8ec76ce0`, `door.py:595–605`, refuses invalid Host and Origin with `403`. Its product-credential mismatch path at `:674–685` instead returns `503 runtime_identity_mismatch`. R19 `889a4159` has the corresponding checks at `:598–600,687`.

App R19 `857acedc`, `scripts/build-hosted.mjs:4–7`, clears expected actor, realm and instance build variables. `src/integrations/runtime/client.ts:492–515,621–630` checks the previously observed identity and fences or raises an identity compatibility error when the observed instance changes.

**Impact:** The normal App can correctly refuse continued use of an old session without the server ever returning the required `403`. A fresh hosted App session can also bind its first observation; its existence alone is not evidence of a preselected AWS target.

**Minimum fix:** Separate the controls:

1. Wrong Host and wrong Origin → door `403`.
2. Replaced Runtime after an established App session → existing App identity fence; no edit reaches the replacement under the stale binding.
3. Fresh session → record the observed realm, instance, actor and project against the fixture's expected target before writing. Report any missing target-pinning guarantee as a finding for the receiving owner.

Do not change the product to manufacture an HTTP status for the experiment.

### P2-3 — PC-1 depends on a Plan 80 producer not present in its nominal R19 base

**Blocking: yes**

**Evidence:** `tasks.md:17`; `inputs.md:32`; `plans/80-use-media-in-place/tasks.md:19`.

Plan 80 IP-1 is recorded as merged to `release/19/plan-80` at Agent `4d570387e`, not `release/19/main`. The producer's `astrid/sdk/remote.py:1907,1940` defines `import_media_file` and calls `import_project_media`. At inspected R19 Agent `895d7695`, the same file has `import_file` at `:1828` but no `import_media_file` definition.

The R19 Agent `runtime.lock.json` still records `759fa41ed83e8004abd610966379a6e942902c29`, not Runtime R19 `889a4159`.

**Impact:** A worker can select a legitimate R19 main tuple and still be unable to produce the specifically required Plan 80 import. Substituting an older generic object upload silently changes the fixture.

**Minimum fix:** Name IP-1 `4d570387e` as the producer. Either permit its explicitly pinned compatible R19 plan candidate for this disposable experiment, or mark the Plan 80-specific fixture step waiting for its inclusion on the selected base. Require actual import receipts and a successful read of the resulting managed object and generation/variant IDs.

Permit tuple discovery, the state inventory and independent synthetic fixture construction to proceed without waiting for the producer. Do not repin any product repository.

### P2-4 — The archive experiment does not define its destination projects or isolate intentional refusal fixtures

**Blocking: yes**

**Evidence:** `tasks.md:17,19`; `plan.md:26,32`.

Agent `4b85af52`, `astrid/sdk/timeline_import.py:151–172,263–266,294–319`, resolves an existing target project, uploads missing media and then commits the prepared timeline. The R19 implementation at `895d7695:167,266,306–320` retains that sequence.

Runtime `8ec76ce0`, `contract/openapi/workspace-v1.yaml:327–333`, atomically imports **one prepared timeline closure and its transcripts into this project**. It neither creates the project nor atomically moves all previously uploaded objects.

Agent R19 `895d7695`, `timeline_export.py:420–425,445,552–557,578–591`, exports a saved current head, rejects project-pack custom effects and refuses missing or mismatched media. Its default transcript selection is not a complete project backup.

**Impact:** An empty remote realm is not yet an import target. Importing into the source A, the currently selected B, or a newly created sibling all produce different observations. A missing object or unavailable custom effect in the positive timeline can prevent the round trip entirely. The proposed evidence could confuse archive limitations with fixture failures.

**Minimum fix:** Define:

- Valid laptop `A₀` plus `B`; pre-create empty remote project `A₁`; pre-create a distinct laptop destination `A₂`.
- Export a named valid saved timeline/revision from `A₀`, explicitly import into `A₁`, edit it and export/import into `A₂`. Compare `A₀`, `A₁` and `A₂`, including their distinct project IDs.
- Place missing-object and nonportable-effect cases in separate negative fixture variants. Record refusal and any orphaned upload/project state separately.
- Take B's comparison baseline **after** the intended local B edit and before return. Require B's resulting rows, head and referenced bytes to be unchanged by return; separately require original A to remain intact.
- Assert that B-only object digests never reach the remote realm. Shared digests are expected.

This is fixture specification, not a new archive implementation.

### P2-5 — A pre-admission checkpoint is not an exactly-once paid-job guarantee

**Blocking: yes**

**Evidence:** `inputs.md:26`; `tasks.md:20`; `plan.md:51,59`. Runtime `8ec76ce0`, `canonical_schema.py:83–87`, stores `UNIQUE(project_id, idempotency_key)` in the local `runs` table. Local Otto `deploy/aws/driver/README.md:169–172` explicitly distinguishes session continuation from exactly-once spend and stops on unknown settlement.

**Counterexample:**

1. Persist checkpoint C off-host.
2. Admit job J after C and send the paid request.
3. The provider accepts or charges J.
4. The machine disappears before the admission/settlement record is durably recoverable.
5. Restore C. Its database has no evidence that J was admitted. Retrying can charge again.

Even checkpointing a pending intent before dispatch leaves an uncertain provider outcome after a lost reply. The local database constraint cannot independently resolve it.

**Impact:** D2 currently offers the owner a false assurance: checkpoint before admission, “so cold restore never double-bills.”

**Minimum fix:** Require PC-3b to identify the durable admission identity, the external settlement witness and the legal recovery action. A valid exploration result is **unsupported — stop and reconcile unknown settlement; never automatically retry it**. Reuse the established Plan 25 and execution-receipt contracts where available. Also distinguish a checkpoint's acknowledged-edit loss window from its paid-job guarantee.

No new payment ledger or provider implementation belongs in Plan 148.

### P2-6 — D2 is simultaneously a start prerequisite and an output of the work

**Blocking: yes**

**Evidence:** `plan.md:13`; `inputs.md:19,24–27`; `tasks.md:19–21`.

The waiting and run-start text require owner decisions D1–D3 before execution. D2 explicitly asks for choices **after** PC-3a/PC-3b evidence. RS1 must verify the resulting recommendation.

**Impact:** The owner must either select custody and recovery policy without the experiment or leave the experiment permanently waiting for its own result. The optional custody case also gives independent PC-3b a decision that PC-3a is supposed to inform.

**Minimum fix:** Separate **permission to measure** from **permission to implement**:

- Before start: approve bounded exploration, placement, one review round, synthetic-only state, no credentials transferred, no spend and no real data.
- During PC-3b: trace both fork and conditional lease outcomes without choosing one.
- After the measured evidence: present D2's custody and loss-window choice, with hosted encryption/key custody left to the designated R22 decisions.

If the owner wants to prescribe the acceptable loss ceiling before exploration, record that ceiling separately. It need not settle custody.

### P2-7 — `plan ready 148` will still reject the pack after owner answers alone

**Blocking: yes**

**Evidence:** `tasks.md:9`; `inputs.md:7,13,17,19`; `scripts/otto_dev.py:508–534,539–595`; `scripts/check_project_planning.py:20–28,73–80`; `scripts/checks.py:343–381`.

The readiness predicate searches specifically for `**Test inventory:**`. The current heading is `**Test & command inventory (no product edits; exact commands to reuse):**`. It does not match.

Accepted scope additionally requires a traceable `Accepted — …` record and a challenge beginning `Reviewed — …` or `Not needed — …`. The latter is presently `Pass 1 completed …`. A reviewed challenge must have a recognized source reference. The current pending Run start is valid for planning but not readiness.

**Impact:** Resolving D1–D3 and replacing only the pending markers will not make the transition pass. Passing general Dev checks on the queued draft is not proof of readiness.

**Minimum fix:**

1. Use the template's literal `**Test inventory:**` field.
2. Record the accepted scope with an actual owner-decision URL or pin.
3. Record `**Challenge:** Reviewed — …` with a recognized link or exact revision and the final verdict/dispositions.
4. Record the agreed `RS1` maximum of one and retain `rounds used: 0 of 1`.
5. Replace pending Run start only with actual authority: a valid matching running-lane pointer that includes Plan 148, or the complete appropriate authorization record.
6. Land the card-check evidence and resolve or explicitly record the waits below before invoking readiness.

The existing task columns and one-round formulation need no redesign. `plan ready` leaves the plan queued; it is not permission to dispatch.

### P2-8 — RS1 combines an independent read-only review with writes its reviewer cannot perform

**Blocking: no**

**Evidence:** `tasks.md:20–21`; `plan.md:57,69`; `agent/roles/manager/review.md:33–34,47–51`.

The review row asks the independent reviewer to land a Plan 103 PR and file a Runtime issue. The review procedure explicitly forbids that reviewer from editing or merging. The external-key issue is independently actionable: Runtime `workspace_adopt.py:46` omits the key while `backup.py:514,823–832` accepts it.

**Impact:** A literal assignment either exceeds reviewer authority or finishes with an ACCEPT but no receiving record. Filing an unrelated issue is also unnecessarily serialized.

**Minimum fix:** Keep RS1 as one independent read-only review. Name the accountable manager as the writer of the Plan 103 inputs PR and decision memo after the reviewed evidence is accepted or its blockers are resolved. File/link the external-key issue independently as soon as authorized; retain its link as completion evidence, not a custody-review dependency.

The one-round limit is proportionate. On HOLD at the limit, use the existing finding-resolution procedure, not an automatic extra review.

### P2-9 — The actor experiment should exercise fresh provisioning, not a credential-file substitution on reconnect

**Blocking: no**

**Evidence:** Runtime `8ec76ce0`:

- `astrid_runtime/bootstrap.py:587–606,783–792,1298–1300` reads the stored actor separately and passes actor and token to provisioning.
- `astrid_runtime/runtime_boundary.py:192–209` provisions through `POST /v1/credentials` only when the one-time bootstrap credential is available; reconnect is intentionally a no-op.
- `runtime_protocol/server.py:867–881` accepts a separate actor and credential under the provisioning authority, excluding the shared worker actor.
- `runtime_protocol/auth.py:187–196` publishes that pairing.
- `runtime_protocol/door.py:674–685` requires the actual credential to resolve to the same actor.
- App `settingsStore.ts:8–10,123,444–469` distinguishes browser snapshots and device state from backed Runtime values.

**Impact:** Editing a live installation's JSON file is not proof of registration. Conversely, a fresh browser's cached setting is not proof of restored Runtime state.

**Minimum fix:** Use separate disposable support roots and fresh provisioning against a restored synthetic realm. Compare (a) a newly derived actor and (b) the restored actor with a newly generated bearer. Verify authenticated actor, Runtime preference/app-state values and versions, project selection, and non-transfer of device settings and deployment pins. Use a clean browser profile. Never capture tokens in evidence.

The source supports testing this before proposing a new identity service. It does not establish that an arbitrary restored actor has a valid real-world ownership grant.

### P2-10 — The backup and alongside-agent questions lack direct evidence in the narrowed experiments

**Blocking: no**

**Evidence:** `plan.md:5,21,65–69`; `tasks.md:17–21`; Runtime `backup.py:678,715,823–832`; Runtime R19 `door.py:24–28,803–808`.

The cards exercise archive transfer and one App edit. They do not explicitly require creating and restoring the complete A+B backup or observing another client modify A while the App is open. A working door does not imply a working chat agent: `/acp` can return `503 acp_unavailable` without a registered chat service.

**Impact:** All five rows could finish without demonstrating whether whole-workspace restore preserves the fixture or whether the App observes work done by a second client. `/v1/events` polling alone is not an agent interaction.

**Minimum fix:** Within the existing cards:

- PC-3b: produce the actor-rebinding fixture through a real `create_backup` → explicit-key `restore_backup` into a separate recovery root, with A+B inventory and missing-key refusal. Keep this whole-workspace recovery root separate from PC-2's A-only remote realm. Clearly report the different `workspace_adopt` limitation.
- PC-2: make a second authorized disposable SDK client perform a small edit and observe its event and resulting head in the App without stale overwrite. Record the result as a **second-client simulation**, not a paid/model-backed agent session. If ACP is unavailable, record that fact explicitly.

No live infrastructure or model spend is needed. If omitted, list both as unproved owner questions in the decision memo rather than implying the exploration tested them.

### P2-11 — Some references still point workers at the wrong revision or historical recommendation

**Blocking: no**

**Evidence:** `inputs.md:42`; `plan.md:32`; `evidence/step-0-source-trace.md` sections 1, 4 and 5.

- Runtime `8ec76ce0`, `canonical_schema.py:174–185,290–294`, contains the three actor-bound tables, not the cited `166–176,257–261` ranges.
- `timeline_export.py:406` is correct for Agent `4b85af52`; on inspected R19 `895d7695`, the export entrypoint is `:578`, with the reviewed selection machinery at `:420–425,570–591`.
- The source trace still presents six cases and a possible dedicated lane, whereas the revised plan has five cases and recommends queued/shared-lane admission.
- The local Otto driver is a lifecycle/job interface, not evidence that an H4 daemon reaper or SSM forward has already shipped.

**Impact:** Workers may mistake historical observations for selected execution inputs, or infer that an unverified Otto capability exists.

**Minimum fix:** Correct the actor-table references, label Agent line references by revision, and add a short historical/superseded notice to the Step 0 recommendation and six-case list. Describe H4 as a design constraint for the future service unless its implementation is separately pinned.

## 5. Card check

These are the card-check dispositions for the reviewed revision, not dispatch authority.

| Card | Disposition | What clears it |
|---|---|---|
| PC-1 | **FIX — P2-3** | Name the actual Plan 80 producer and compatible-branch choice; distinguish independent preparation from the producer-dependent import. Record deterministic positive and negative fixture variants. |
| PC-2 | **FIX — P2-1, P2-2; WAITING on PC-1** | Provide executable Linux build, origin, isolated forwarding and calibrated shaping; use the real App identity-fence oracle. Require the A-only fixture and compatible tuple. |
| PC-3a | **FIX — P2-4; WAITING on PC-1** | Pre-create explicit destination projects, isolate refusal cases and define B's comparison point. |
| PC-3b | **FIX — P2-5; WAITING on PC-1 for empirical proof** | Trace the actual durable paid-job witness or declare unsupported. Use fresh actor provisioning. Independent interleaving analysis can start before fixture publication. |
| RS1 | **WAITING on PC-2, PC-3a, PC-3b; FIX — P2-8** | Review the joined evidence once; assign subsequent writes to the accountable manager. |

All cards additionally wait on actual run authority. The current `inputs.md:19` correctly grants none.

### Command and venue audit

| Proposed proof | Result |
|---|---|
| `pytest -q tests/test_workspace_adopt.py tests/test_door_transport.py` | Both paths exist on Runtime R19. Use the provisioned Runtime Python environment; bare `pytest` was not on this review host's PATH. These tests are baselines, not sufficient proof of a complete cross-root restore. |
| `npx vitest run --config config/testing/vitest.config.ts src/integrations/runtime/client.runtimeOrigin.test.ts` | Config and test paths exist on App R19. The tests cover URL/base resolution, not actual browser admission or playback. |
| `ASTRID_APP_DIRECT_DOOR_PORT=17341 node scripts/hosted-build-origin.mjs` | **Invalid as a build command.** Use the actual hosted build entrypoint. |
| `scripts/astrid-release/hosted-browser.mjs` | **Invalid as the Linux rehearsal executable.** Darwin, CI and branch assertions are explicit. |
| `pytest -q tests/sdk/test_timeline_export.py tests/sdk/test_timeline_import.py` | Both paths exist on Agent R19. The repository also provides `bash scripts/worker-env/agent-pytest.sh tests/sdk/test_timeline_export.py tests/sdk/test_timeline_import.py` after environment setup. Neither suite alone proves the two-realm experiment. |
| `python3 scripts/astrid_dev.py check && otto check` | Both CLI entrypoints exist and advertise `check --base`. General validation is not the `plan ready` predicate. |
| Shaped link | **Unspecified runnable venue.** Local Chromium and FFmpeg are available; shaping privileges/tooling and separate loopback namespaces have not been established. |

### Sequence and routes

The correct joined critical path is still **PC-1 → (PC-2 ∥ PC-3a ∥ PC-3b empirical proof) → RS1 → manager handoff**.

Withhold the Plan 80 producer: state mapping, archive source analysis, the nine interleavings and the standalone backup-key issue can still proceed. Withhold the browser venue: PC-3a and PC-3b can still finish. Withhold the custody decision: both alternatives can still be measured and traced.

Use separate fixture copies, support roots, browser state and evidence paths for parallel workers. They must not mutate the same A+B database while claiming independent before/after results.

- **PC-1 and PC-3a:** `N` is reasonable after their fixture and producer choices are explicit.
- **PC-2:** `N` is justified only after the venue and replacement harness are specified. As written, discovering an isolated Linux browser/network topology is additional design work.
- **PC-3b:** `X` is justified by coupled checkpoint, admission and recovery witnesses. No separate `S` implementation is necessary.
- **RS1:** one independent high-judgment round is sufficient. No second final review row is warranted.

## 6. Programme fit and placement

| Plan / release | Independent assessment |
|---|---|
| **25 — R18 cloud assist** | Preserves local database authority and existing consent/cost/result contracts. It cannot alone supply a remote project workspace. Consume its contracts; do not duplicate them. |
| **35 — R18 state ownership** | Correct basis for the state map. Preserve distinct user, project, timeline, draft, boot and device meanings even if the transfer table groups them into fewer portability categories. Do not infer that every browser snapshot is authoritative. |
| **80 — R19 managed import** | Correct semantic choice. Explicit producer inclusion is necessary, P2-3. No external-reference or Mac clone prerequisite. |
| **100 / 130 — R19→R20** | No conflict from exercising today's `/commit` on synthetic fixtures. `releases/19.md:94,101,107,249–250` reserves the new write path and qualification; `releases/20.md:57–61,67–70` reserves the atomic cutover and writer activation. No Python timeline shim or competing writer is proposed. |
| **132 — R19 transfer** | Reuse manifest/digest-verified transfer reasoning where applicable. No dependence on rented GPU timing or permission to run that venue. |
| **137 — R18 archives** | Correct primary portability baseline. `releases/18.md:301–303` records the merged plan branches. The real SDK exports timeline closure, not a whole project. |
| **146 — R19 deployment pins** | Correctly excluded from portable state. A future EC2 binding must not turn a deployment target or local credential into project data. |
| **147 — R19 friction sweep** | `releases/19.md:92` authorizes a bounded sweep, not this exploration. Reuse the non-gating/freeze-stop precedent, not its scope or authority. No Plan 147 pack is present at the reviewed Dev head. |
| **103 — R21 native Runtime** | `releases/21.md:27–28,54–60` requires tenant-scoped storage, object-store, auth and event-replay interfaces before freeze. The proposed cases fit as conformance inputs. Deliver to NR-1 before its invariant map and contract review; do not require 103 to implement hosted policy. |
| **105 — R22 placement/custody** | Correct sole owner of runtime placement, custody and any resulting fencing policy. The optional epoch case is an interface requirement only. |
| **26 — R22 hosted persistence/export** | Correct sole owner of hosted persistence, tenancy and hosted export. `releases/22.md:52–57,61–64,134` retains the four owner gates and preservation of identity, history and editability. An archive fork cannot satisfy that release claim by itself. |
| **Otto** | Owns compute lifecycle and future private connectivity; Astrid owns project authority, backup/restore, credentials, App target selection and recovery semantics. The host service must not depend on survival of an agent job. No EBS or H6-fix dependency is warranted. |

This is consistent with `strategy.md:19,27,33–35`, the local-first principle's explicit and reversible custody choice, and the separate closure requirements of `F-005` and `F-006`. Plan 148 supplies evidence toward those gaps; it closes neither.

### Placement recommendation

**Keep Plan 148 queued.** Admit it to one existing R19 lane only when the Release 19 Lead confirms capacity, scope and authority under #5140. Prefer the lane that can supply the compatible fixture and browser venue without diverting the timeline cutover or the generation-speed critical path.

`releases/19.md:58–61` identifies three existing lanes. The Step 0 capacity snapshot is not a current slot reservation. A dedicated fourth lane would add coordination disproportionate to four exploration cards and one review.

If capacity never appears before freeze, defer the evidence work to an explicitly authorized preparation window, preserving the **before-103-freeze** delivery deadline. `releases/21.md:54` gives no reason to make R19 publication depend on this exploration.

Do not use “guest rows” to bypass the actual lane record, plan inclusion, run-start pointer or one-active-lane rule.

## 7. Plan 103 handoff quality

Keep the five-case structure. Each case should contain concrete input, expected observation and a failing example on the selected fixture:

| Case | Required discriminating observation |
|---|---|
| Selective snapshot/restore | Return A while B has independently advanced; B's head and rows remain unchanged. Missing referenced media refuses an incomplete result. |
| Conditional custody epoch | Restoring an older database must not restore obsolete authority. If fork-and-return wins, mark the lease-specific case conditional rather than mandating an epoch implementation. |
| Object-store Range parity | Authorized partial read returns the correct bytes and range metadata; unsatisfiable range returns `416`. B-only media is absent from the remote realm. |
| External verification and scoped state | Recovery works with an independently supplied correct backup key; wrong/missing key refuses. Restored actor state is visible under fresh provisioning, while device settings, deployment pins and bearer tokens do not travel. |
| Replay, recovery and identity | A lost acknowledgement, replaced host or ambiguous paid request cannot silently create a second accepted effect. Identify the durable witness or an explicit unsupported/stop condition; host replacement is not proof that an old writer is dead. |

The manager should land these as inputs to `plans/103-native-workspace-runtime/inputs.md`, with a direct reference for NR-1. The handoff is evidence and interface pressure, not authorization to start R21 or R22.

## 8. Owner decision and readiness recommendation

Present the owner with the bounded decision now, not an implementation commitment:

1. **D1:** Approve queued, non-gating shared-lane placement when capacity exists, stopping at freeze; otherwise defer.
2. **D2:** Authorize measurement of both custody alternatives. State any non-negotiable loss ceiling now; make the final custody decision from the measured losses and recovery table. Do not promise zero duplicate spend without a settlement witness.
3. **D3:** Approve refusal of incomplete transfers, A-only remote fixtures, no bearer transfer, fresh actor provisioning and machine-local device/pin state.

Keep the distinction between integrity and confidentiality explicit: the existing HMAC-authenticated backup is not encrypted. Client-side encryption and server-side KMS represent different trust boundaries; choosing one for real creator data remains outside this CPU-only exploration.

**Readiness today: not clean.** Even after the owner answers, P2-1 through P2-7 must be resolved, the accepted planning fields and actual run authority recorded, and card-check evidence landed. The optional third planning pass should be a fresh, focused verification of those fixes against the corrected revision, not another reconsideration of settled release ownership.

**Final verdict: HOLD.** Preserve the narrowed scope, the lease-free comparison, disposable compute, direct private playback hypothesis, single review stop and Rust-only receiving owners. Fix the executable experiments and the recovery claim before declaring Plan 148 ready.
