# RS1.5 — approved snapshot, action record and restart/resume contract

**Author:** r16-p90-rs1-5-author · **To:** r16-p90-manager · **Date:** 1 December 2026

**Disposition:** contract draft for READY-REPORT. This is a prerequisite proposal for WS-3, not an implemented apply API, a new review round, or permission to land product changes. The orchestrator owns landing after final RS1.4 compatibility is checked.

## 1. Authority and source boundary

The [exact dispatch](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7318975942), [RS1.5 verdict](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7311148436), [Lead parallel ruling](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7318833372), [Plan 90 tasks](../tasks.md), and reconciliation [section 3](r16-90-0-reconciliation.md#3-current-source-evidence-and-receiving-contract) and [section 6](r16-90-0-reconciliation.md#6-deferred-cards-and-minimal-cross-plan-joins) bound this work. The Lead authorizes drafting against the current RS1.4 draft now; dependencies determine landing order. No product file, pin, existing fixture/assertion, consent rule or grant scope is changed here.

| Source | Exact identity used for the implementation inventory |
| --- | --- |
| astrid-dev task base | `43db640ef329edb0438dceb5b8627294ef12f2b2`, branch `task/90/rs1-5-contract` |
| Agent existing seams | `cf0708b161dd8e7bf2e4a65c7c1490a9404e5b04` |
| VibeComfy existing seams | `5e9a9177e811f6cd7b0dc26e0655c15de8b1dda5` |
| RS1.4 representation | [manager contract 7312092596](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7312092596), refined by [producer API draft 7319054202](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7319054202) |
| WS-9 integration boundary | [consumer seam 7319089944](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7319089944); this names draft functions, not a joined proof |
| WS-3 implementation reservation | [dispatch 7319057044](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7319057044): its own apply module and tests; preview/CLI/preflight functions remain with WS-9 |

The existing Agent pin still names VibeComfy `55c3948212d23cf037fae8a4c6faad77d33e7279`; reading a newer producer branch is not evidence that Agent executes it. Paired proof and eligible pins remain orchestrator/Lead work. Historical reconciliation text predates the merged requirements producer; the inventory below uses actual source at the identities above.

**Normative language below describes the proposed contract.** It does not assert that the current implementation meets it. Field labels for the new admission, journal and publication objects are logical fields for the receiving author; they are not a second production requirements schema. The [dedicated fixture](fixtures/rs1-5-contract-cases.json) is a symbolic, data-only oracle, not an accepted producer plan or execution authority.

## 2. Boundaries that remain unchanged

Keep [P56 D1/D6/D7/D8/D12](../../56-workflow-setup/inputs.md#owner-decisions) and [P90 D-SYN-3](../inputs.md#proposed-release-16-reconciliation--25-november-2026):

- **D1:** on a person's ComfyUI, refuse changing an installed package or existing pack directory. Approval names additions; it does not permit overwriting human work. Revalidate this on resume. A previously completed, verified addition may be skipped, not reinstalled over.
- **D6:** never execute `install.py`. Preserve the exact effective `requirements_txt` choice, ordered `pip_no_deps` strings and multiplicity. A failed recipe does not authorize an extra installer step.
- **D7:** preserve implemented `code=<12-hex-code>` matching, the informed warning and JSON/noninteractive refusal. Bare or stale code is not approval. The code is a speed bump an agent can type, not human authentication. A plan digest never replaces code consent, `user_env`, or separately required paid authority.
- **D8:** preserve exact P56 record/hash/code and revision-local custody. Source declarations, a contributed entry, a copied journal, an old root sidecar and a matching hash do not create approval authority. P56 binds repository, commit, recipe and **placement class**; bind the concrete target separately without changing that identity.
- **D12:** dependencies may resolve at install under the existing protected-package checks. Declared recipe bytes are not a complete immutable transitive lock. Failed pip work may leave environment effects even when a checkout is withdrawn.

RS1.4's draft public producer is `public_plan`, with unchanged `plan_digest` and fixed-code `PublicPlanRefused`. Use the same public callable/options on first preview, consent retry, initial apply refresh and resume refresh; never fall back to internal `plan`. Outer schema remains `vibecomfy.requirements-plan.v1`. The proposed semantic schema is `vibecomfy.public-workflow-counts.v1`; original semantic bytes are bound by `SHA256("vibecomfy.public-workflow-binding.v1" + NUL + canonical_original_semantics)` alongside source-member hashes/sizes. Counts retain order `max_tokens`, then `token_count`, and the exact-integer range `0..2**53-1`, excluding booleans. Recognized credentials are refused before omission. Agent must preserve the whole returned public JSON and original digest through normal and blocked transport; a redactor change is a refusal, never a reason to rehash.

The current public mode is JSON FILE. ENTRY, Python and supplied in-memory workflows remain refused. An internal resume record or a generated staged bundle must not become a back door into those public input modes. Checking a bundle produced by the existing entry transaction is an internal custody check, not public Python admission.

## 3. Five separate objects, one original plan identity

| Object | Contents and owner | Mutability and authority |
| --- | --- | --- |
| **Approved snapshot `P0`** | Exact public producer result, including original observations, approval inputs, gaps, byte totals and intended `actions`; digest `D0` | Immutable copy. It describes the exact request; it is not itself a capability. Never rewrite its `actions` into outcome rows. |
| **Admission record `A0`** | Trusted Agent capture of `D0`, source capture, selected target/installation identity, expected selected entry, exact action mapping, required consent/grant evidence and the applicable policy/adapter version | Immutable for this operation. Records how the existing authority admitted precisely this request. Cannot add an action, enlarge consent, or become reusable trust. |
| **Progress journal `J`** | Ordered, durable action attempts and verified outcomes referring to `A0` and `D0` | Append-only logical history; derived status may be rebuilt. A `done` flag alone proves nothing. It cannot mint approval. |
| **Live observation `L` / current public plan `Pt`** | Fresh selected-source/target/authority observations and the unchanged producer's current result | Recomputed, with its own real digest `Dt`. Never relabel it `D0`. It supplies applicability and readiness evidence. |
| **Published revision receipt `R`** | Frozen approved snapshot reference, exact staged bundle identity, admitted P56 sidecar, resulting existing-format lock and final action receipt | Immutable once the entry manifest selects that revision. It records that revision's effects; it is neither the mutable journal nor authority for future changed work. |

### 3.1 Preserve the v1 hash exactly

The current [producer](https://github.com/banodoco/VibeComfy/blob/5e9a9177e811f6cd7b0dc26e0655c15de8b1dda5/vibecomfy/requirements/_plan.py) computes:

```text
D(P) = SHA256("vibecomfy.requirements-plan.v1" + NUL
              + UTF8(json.dumps(P without only its top-level digest,
                                sort_keys=True, separators=(",", ":"),
                                ensure_ascii=True, allow_nan=False)))
```

No additional field is excluded. In particular, observations, approval inputs, gaps, capacity fields, byte totals and planned actions stay bound. Existing `test_exact_node_tree_recipe_and_existing_p56_approval_shape` deliberately requires a changed digest when approval records change; keep it. The producer returns ordinary mutable JSON today; immutability here means the consumer captures and protects its own detached copy, not a replacement producer API.

After two actions finish, `D(Pt)` may differ from `D0` because observed files, remaining actions or derived totals differ. Both results remain valid descriptions of their respective states. Resume confirms the saved `P0` and verifies the recorded transition; it does **not** make a fresh v1 plan hash stable by removing fields. A new preview always reports its own full `Pt` and `Dt`.

### 3.2 Admission record and action identity

`A0` must preserve the following facts, derived through the actual Agent authority:

- The complete `P0`/`D0`, source-member bytes or a verifiable immutable capture, public semantic binding, effective additions resolved once to full commits, ordered effective recipes and exact intended destinations.
- The selected target record/host identity, owner and placement class; root, ComfyUI/model/node roots; selected interpreter path **and executable bytes**; environment recipe/installation receipt and relevant lock identity. An endpoint string or a controller's filesystem is insufficient. Retain the selected venv path even when its executable is a symlink.
- The logical entry ID/destination and the actual selected revision/manifest/bundle identity expected at admission, or explicit absence for a new entry. Capture an existing entry through the revision authority, not a caller-supplied path. Existing entry identity is publication custody; it does not admit ENTRY as a public source.
- Exact consent scopes and P56 records with their authority origin: current exact consent, valid saved-entry authority, or exact shipped review witness. For a route requiring reusable trust, capture actor/scope/subject/grant ID/generation and current status through the accepted P35/TR-1 seam. A required unavailable grant blocks apply. `not_observed` is not authorization.
- A complete one-to-one mapping from approved executable intents to journal actions. Use `(D0, original action index, requirement ID, kind)` plus the complete original action/requirement descriptor; do not rely on a shortened requirement ID alone. Reject duplicate/ambiguous mappings, new actions, or substituted arguments. A deterministic dependency schedule may reference these frozen intents; it cannot change their recipe order or authorize unlisted writes.

These are bindings, not a new caller-supplied authority object. An immutable local admission record is scoped to the same operation, actor, target and action set. It may preserve the original accepted consent for that attempt only when its trusted custody is established; a writable source directory or arbitrary JSON import cannot supply it. The journal stores references to this admission, not independently accepted approval records.

If the finalized preview does not bind a fact that is necessary to distinguish authorized source/target/writes/current grant, apply must refuse pending the producer/consumer join. Do not silently add an undisplayed target or grant generation after approval, invent a second confirmation digest, or normalize missing identity to host defaults. The exact grant/selection transport and trusted admission storage are landing decisions in section 9.

### 3.3 Receiving journal and reconciliation shape

The WS-3 [coordinator seam 7319272289](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7319272289) may accept injected adapters while production integration is pending. This is the minimum logical shape for those adapters; names may be mapped explicitly to the final dataclasses without changing the semantics:

```text
Admission {
  operation_id, approved_plan: P0, approved_digest: D0,
  source_capture, target_binding, expected_entry_selection,
  consent_evidence, required_grant_bindings, adapter_policy_version,
  actions: [{action_ref, original_intent, complete_requirement, dependencies}]
}
JournalEvent {
  operation_id, admission_ref, sequence, previous_event_ref,
  action_ref | null, attempt, event,
  input_identity_ref, target_binding_ref, writer_ref | null,
  evidence_ref | null, known_effects,
  bounded_error_code | null, retry_disposition
}
ProgressReconciliation {
  approved_digest: D0, current_plan: Pt, current_digest: Dt,
  verified_done_action_refs, retryable_failed_action_refs,
  pending_action_refs, restart_barrier | null,
  explained_differences: [{path, before, after, rule, evidence_refs}],
  unaccounted_differences
}
```

The action reference identifies the original index/requirement/kind and remains unchanged across attempts. Admission is recorded once; event kinds include `admitted`, `action_started`, `action_verified`, `action_failed`, `restart_required`, `restart_observed` and `publication_observed`. A pending action has no started event. A failed action's later success appends another attempt, preserving the failure. The fixture includes the seven-event prefix that derives the specified partial state. Event references there are symbolic; concrete integrity encoding and persistence remain the storage decision, not a purported existing schema.

The reconciliation adapter must build its expected differences **from independently verified receipts and fixed effect rules**, not from caller assertions or by copying the actual diff. Compare the complete structural difference between `P0` and `Pt` to that expected difference, excluding only the two top-level digest values from the difference list after validating each with the unchanged hash function. Every other changed leaf, missing/added key, array order and derived value must be accounted for. Array matching must verify full identities and uniqueness, not pair unrelated rows by position. All unaccounted differences must be empty before a write; the returned sets must partition the original actions with no extra action. Runtime adapter failure, unsupported rule or unverifiable evidence refuses. A fake adapter returning `True` cannot discharge this production obligation.

This explicitly adds a trusted-resume admission path to WS-3; the producer's existing README first-apply fresh-digest rule is preserved and needs a receiving-consumer clarification when that path is implemented. No existing public producer hash or subordinate model-fetch confirmation rule is changed here.

## 4. Initial admission and remaining-only resume

### 4.1 First apply

1. Parse the supported public input and confirmation. Resolve the same selected target and exact sources read-only. Recompute the public plan and verify the requested `D0`, complete returned record and original producer digest before target writes, approval persistence or entry staging.
2. Obtain applicable exact consent through the existing P56 path and verify current target/user-environment authority. If a consent retry changes producer approval inputs, it produces a new public snapshot/digest: show/confirm that applicable result before mutation. Do not apply a pre-consent digest to the post-consent plan.
3. Validate source/target/interpreter/recipe/destination identity, conflicts, current grant where required, capacity/compute and protected-environment rules. Missing, unsupported or unknown required safety/authority evidence stops the operation. Disclosed install-time transitive resolution remains subject to D12; it is not permission to erase a blocking package-readiness gap. No automatic alternative target, rental, source pick or installation is implied.
4. Take the existing target install lock, then the operation journal lock. Re-read applicability after slow probes and under the lock before the first effect. For publication, acquire the short entry-selection lock last; all writers using this route must follow the same order. No entry lock is held while waiting for an operator restart.
5. Durably capture `P0`, immutable `A0` and initial pending journal before effectful action execution. An incomplete admission checkpoint is not resumable authority. Failure before admission leaves target and selected entry untouched.
6. Prepare and validate the actual unpublished bundle using the existing staged-entry seam. Check the captured source and all retained/added refs against the approved plan. If an importer retains an unapproved ref or produces different semantics, stop before target actions; never obtain authority from that authored bundle. Then execute only admitted actions through existing writers.

There is a race boundary before every new write, not just at command entry. Repeat selected identity, current authorization and action applicability after a long source/compute check, before each target action, and immediately before publication. A target lock does not freeze remote grant revocation; the authority adapter must define its current-status check/lease boundary. Loss of that authority stops new work.

### 4.2 Resume

The proposed same `--apply D0` route resumes only a uniquely resolved, trusted, matching pending operation. Zero, multiple, malformed, missing or untrusted journal matches refuse; never choose the newest record heuristically or bootstrap a fresh operation with a stale digest.

Resume must:

1. Verify the untouched snapshot with the original v1 function; validate admission custody, exact immutable header, action mapping, journal sequence and supported record version. Bind the request to the same actor/operation/target and expected entry selection.
2. Re-read original source bytes/semantic binding and exact pinned source evidence. Re-observe the selected target, interpreter, environment, paths and applicable current grant. An externally changed binding requires a new plan and applicable consent; resume cannot repair the mismatch by changing `P0` or `A0`.
3. Reverify **every** completed postcondition against the current target before any remaining write. For models, read the actual expected bytes and size; cached file metadata or listing is insufficient. For nodes, verify the approved repository/commit/tree/working bytes, exact recipe and interpreter effects, required lock and absence of an incomplete state. RS1.1's unverified Git views remain refusals.
4. Run the same public producer for current `Pt`, preserving its real `Dt`, and prove every difference from `P0` is either an exact verified effect of this operation or an explicitly approved unchanged observation rule. The transition rules below are closed; unclassified differences refuse.
5. Recheck conflicts, current space/compute and live restart barriers. Skip actions only when their original postconditions have just been independently reverified. Retry a failed action only under its existing proven retry policy. Execute pending or safely retryable failed actions, in the frozen schedule, through their original arguments.

**The transition relation is not a hash exception.** A receiver must implement named, tested effect projections. It cannot discard `observed`, `inputs.approvals`, `actions`, `gaps`, `bytes` or any other subtree and compare the rest.

| Difference in a current preview | Evidence required to account for it |
| --- | --- |
| Missing model becomes verified present; its action disappears and derived remaining bytes change | A matching admitted action, durable attempt/outcome, fresh full hash/size at the original destination and exact unchanged source declaration; derive only that row's resulting action/gap/total changes through producer rules |
| Missing node becomes verified present | Exact checkout/recipe/target verification and successful original controlled installer outcome. Package readiness is separate; existing producer `package_observation_unknown` must not be erased by a journal flag |
| Approval inputs/state change | Only the exact previously admitted P56 records from trusted attempt custody or final matching revision publication, with current applicable authority rechecked. An external added/removed/replaced record is not an owned effect |
| Installation lock/receipt changes due to an approved action | A receipt binding the prior state, that exact action and the verified resulting bytes; compare all unrelated members. Never allow arbitrary environment/recipe/interpreter drift |
| Process generation changes at an explicit restart gate | Same immutable target/root/interpreter/environment, expected restart boundary and fresh matching process/schema/readiness evidence; this is not target reselection |
| Fresh capacity or compute measurement | Revalidate through the existing safeguard. Preserve every capacity field already bound in `P0`; a changed bound value without a specified, verified transition requires a new plan. Do not import the reconciliation's proposed volatile-field exclusion into v1 |

Initial applicability still requires the exact fresh digest. Only a trusted, previously admitted operation uses the separate verified-transition resume path. A changed external source, target, interpreter, recipe, destination or grant never qualifies as self-progress.

## 5. Journal, failure and restart semantics

Each action event records the operation and original action identity, monotone sequence/attempt number, previous checkpoint reference, phase, actual selected target and writer, exact inputs, bounded outcome/error code, postcondition evidence and retry disposition. Record actual observed byte counts, digests and dependency effects where verified. Unknowns remain unknown; do not copy expected hashes into an observed receipt without reading bytes. No secrets, arbitrary stderr or raw rejected workflow values enter public records.

Persist logical append events with a complete atomic checkpoint or framed durable append; reject torn/truncated/duplicate/reordered/unknown-version records. Integrity hashes detect damage, not authorship. Choose concrete storage/format under section 9, with trusted ownership, symlink/path checks, bounded size and a single writer. A checkpoint must be durable before its status is used to skip work. Preserve prior events rather than replacing failure history with a final green summary.

| Action state | Meaning |
| --- | --- |
| `pending` | No started effect recorded; not completed |
| `running` | Durable intent exists; terminal effect may be unknown after interruption |
| `done` | The original action's complete postcondition was verified and its receipt durably recorded; must be reverified on resume |
| `failed` | Attempt ended unsuccessfully; record known effects and explicit safe-retry or manual-recovery disposition |
| `blocked` | An unmet dependency, restart gate or authority check prevents starting/resuming; no success claim |
| `indeterminate` | A crash or receipt failure leaves effects unproven; do not automatically replay or call done |

These are proposed **apply progress** states. They do not replace the existing readiness envelope's status, single-next-action ladder or strict-setup separation. Responses report original `D0`, current `Dt` when available, done/failed/pending IDs, actual effects, restart requirement, selected revision, publication state and a concrete safe next step. A blocked error must carry the same public plan unchanged. An empty action renderer or a saved approval is not readiness.

### Failure and crash windows

- Write durable intent before the first effect. If a writer finishes but receipt persistence fails, stop new actions. Recover only by verifying the exact persisted intent and actual postcondition through that writer's recovery contract; otherwise return `indeterminate`/manual recovery.
- An interrupted model transfer may reuse the existing private `.astrid-resume` partial under the same source/destination identity. Partial length is not completed work. Retain final full checksum and size verification, Range fallback and no-clobber publication.
- A failed node/pip action is not automatically retryable. The existing incomplete sentinel, protected-package check and unverified side effects stay visible. Do not clear the sentinel, rerun selected pip substeps, overwrite a directory or claim a full rollback merely to obtain remaining-only progress.
- A corrupt or missing completed file refuses before any further fetch/install or attempt to repair it. Report which completion could not be verified and retain the prior selected entry. Do not downgrade it to pending and silently redownload.
- Pre-admission or resume revalidation refusal performs no target, entry or approval writes. Return the refusal without rewriting trusted history. Once an admitted action has had effects, report them even when later checks/publication fail; “nothing was written” would be false.

### Restart gate

Installing bytes and having the live instance use them are different postconditions. When an action requires restart, durably record its verified installation outcome plus a pending restart barrier containing the same target identity, prior process generation and required live schema/validation. Stop all remaining work in the conservative first implementation, including every dependent action; do not publish readiness or the completed revision yet.

Release locks while awaiting the operator. Do not silently restart a person's ComfyUI, switch targets or infer completion from an elapsed delay, an open port or an unchanged `object_info` response. On resume reacquire locks, revalidate all bindings/authority/completed effects, and require the expected new live instance and positive schema/readiness evidence on the same target. Then clear only that barrier and continue remaining work. Restart denial, wrong instance, old process, missing classes or unknown readiness leaves it blocked. Existing model fetch continues to report `restarted: false`; models alone do not introduce a restart.

## 6. Required five-action witness

The dedicated fixture gives symbolic aliases for original frozen intents, not invented production requirement IDs or a runnable recipe. All sources, target I/O, installers and live responses are fake. The schedule is explicit so test writers can map it to real producer intents without assuming producer array order is execution order.

| Alias | Original intended action | State after first invocation |
| --- | --- | --- |
| A1 | Download model `encoder` to its approved model destination | `done`, full bytes/hash/size verified |
| A2 | Download model `weights` to its approved model destination | `done`, full bytes/hash/size verified |
| A3 | Download model `decoder` to its approved model destination | `failed`, interrupted private partial; no final file published; existing verified model-resume policy applies |
| A4 | Restore an approved fixture node with `requirements_txt=null`, empty `pip_no_deps`, no existing destination | `pending`; empty recipe avoids claiming arbitrary pip replay safety |
| A5 | Download the fixture node's declared model to its approved destination after A4 | `pending` |

Required first result: **two verified done, one failed, two pending; partial progress; old selected revision R0; no new entry receipts selected.** State exactly that A1/A2 exist, A3 has at most a private partial, and A4/A5 have not run. The two completed actions are immutable history, not removed from `P0`.

On a safe retry, rehash/reverify A1/A2 and validate A3's partial custody; keep `P0`/`D0` byte-for-byte, report the actual new `Pt`/`Dt`, and invoke only A3, A4 and A5. A1/A2 receive no second writer call. Verify each new postcondition, then verify the exact staged bundle and publish all receipts together. A fresh preview may now be ready with a different digest and no pending work; it does not retroactively change `D0`.

Restart variant: A3 succeeds, A4's bytes verify but the selected live instance needs restart. A5 is blocked and remains unexecuted; R0 is still selected. After an explicitly observed correct restart and complete revalidation, invoke only A5. A wrong or absent restart causes zero additional writer calls. A separate failed-pip control reports uncertain effects and manual recovery instead of replaying A4; it does not change this positive witness into a claim that arbitrary pip work is resumable.

## 7. Atomic staged publication and selected-entry custody

Reuse [VibeComfy `import_as_entry(..., before_publish=...)`](https://github.com/banodoco/VibeComfy/blob/5e9a9177e811f6cd7b0dc26e0655c15de8b1dda5/vibecomfy/entries.py). It builds an unpublished revision, invokes the hook on the actual staged bundle, then changes one selection point: replacement `entry.json`, or a new-entry directory rename. Old revision paths remain available to readers.

The WS-3 transaction must stage, validate and make durable **together in that exact revision**:

1. The actual generated bundle and revision-local manifest, whose source derivation/semantics and complete declared refs match the approved snapshot.
2. Existing-format P56 `code-approvals.json`, generated only from admitted authority and validated against the actual staged nodes. Keep `authorize_nodes(..., persist=False)` before the publication transaction; never publish an early root approval as a shortcut.
3. The resulting existing-format dependency/model lock or its agreed bundle placement, with exact bytes and action linkage. A lock records what its format proves; it is not a newly invented transitive guarantee.
4. The immutable snapshot/admission reference and a frozen final action receipt covering every approved action, actual verified target, completed journal checkpoint, restart/readiness evidence and bundle/sidecar/lock identities.

Use the existing staged hook to validate all required members before the single selection commit point. Re-read current target/authority and compare the currently selected entry to R0 while holding publication serialization. A changed selection causes refusal, never last-writer-wins replacement. For a new entry, any newly occupied destination refuses. The current import API does not expose a compare-and-swap expected revision or a durable unified journal; the receiving author must name the needed serialization seam, not assume a final `os.replace` alone prevents concurrent replacement races.

Avoid a receipt hash cycle: a final receipt may hash the bundle/approval/lock members and reference a journal checkpoint **before publication**. It does not include its own hash. Prepare its “all actions verified, ready to publish” content before selection; selection of the revision is the publication evidence. Append a separate journal publication-observed event after the commit point. Never select a receipt promising a future write to itself, or rewrite the selected receipt after publication.

On validation, approval/lock/action-receipt write, staging, restart or manifest-swap failure, the selected entry remains R0 and no partial set of receipts becomes selected. Target effects already performed remain honestly reported in the external operation journal. If another authorized writer has selected R-other, leave that selection intact rather than restoring R0 over it. Failed unselected stages may be removed by the existing importer; a retry must recreate and revalidate identical approved content, not resolve moving refs anew.

Crash after selection but before the journal's publication acknowledgement: inspect the selected revision and all exact receipt members. If they prove this operation's complete publication, recognize it idempotently and perform no target actions or second publication. Missing/mismatched members are a refusal, not an excuse to inherit older/root approvals. Crash before selection leaves the prior complete revision authoritative. Test complete old-or-new visibility and the receiving platform's durable-write assumptions; atomic visibility is not an unproved claim of power-loss durability across filesystems.

**Atomicity is limited to entry selection and its complete receipt bundle.** It cannot undo completed downloads, installer subprocess effects or an operator restart. Preserving R0 does not prove its original environment still runs after partial pip changes; retain explicit recovery/readiness diagnostics and UP-1's separate working-environment obligations.

## 8. Implementation seams and proof obligations

### 8.1 Existing code to adapt, not replace

All links here refer to the exact existing heads in section 1. Source inspection is not test execution.

| Owner and source | Existing seam | Receiving obligation / limit |
| --- | --- | --- |
| [VC requirements](https://github.com/banodoco/VibeComfy/blob/5e9a9177e811f6cd7b0dc26e0655c15de8b1dda5/vibecomfy/requirements/_plan.py) | `plan_digest`, `plan`; RS1.4 adds the drafted `public_plan` boundary | Capture exact public result; preserve all-fields digest and public mode refusals; producer `actions` remain intent |
| Agent WS-9 draft, [seam post](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7319089944) | `requirements.select_public_producer`, `resolve_source`, `selected_target`, `build_preview`, `main` | WS-3 owns a separate apply module/tests; orchestrator coordinates later CLI/preview wiring without competing edits |
| [Agent asset_gaps.py](https://github.com/banodoco/astrid-agent/blob/cf0708b161dd8e7bf2e4a65c7c1490a9404e5b04/astrid/core/generation/asset_gaps.py) | `plan_attached_model_download`, `apply_attached_model_download`, `_verify_confirmed_present`, `_fetch_into_folder`, `_stopped` | Keep subordinate wanted-set `plan_sha256`, confirmed-byte revalidation, post-compute recheck, safe partial and no-clobber writer. This hash is not v1 `D0`; no persisted unified journal exists here |
| [Agent asset_alignment.py](https://github.com/banodoco/astrid-agent/blob/cf0708b161dd8e7bf2e4a65c7c1490a9404e5b04/astrid/core/generation/asset_alignment.py) | `selected_target`, `ManagedAssetTarget.verify_installation/install_lock/verify_readiness`, `_install_pack`, `align`, `_align_selected` | Keep read-only selection, exact target Python, target lock, separate `user_env`/code consent and actual readiness. Existing Boolean align is not an exact-plan adapter or durable restart journal |
| [Agent managed_preparation.py](https://github.com/banodoco/astrid-agent/blob/cf0708b161dd8e7bf2e4a65c7c1490a9404e5b04/astrid/core/generation/managed_preparation.py) | `ManagedEnginePreparation._prepare` | Preserve LE-2a/2b admission before native I/O, actual judged-manifest recheck and target lock; no unapproved native fallback |
| [Agent node_approvals.py](https://github.com/banodoco/astrid-agent/blob/cf0708b161dd8e7bf2e4a65c7c1490a9404e5b04/astrid/core/generation/node_approvals.py) | `authorize_nodes`, `entry_approval_directory`, `read_entry_approvals`, `write_entry_approvals`, `_consent_retry` | Preserve source/authority separation, exact full-commit retry and revision-local custody. Sidecar replacement is atomic individually, not a transaction with selection/lock/action receipts |
| [VC installer](https://github.com/banodoco/VibeComfy/blob/5e9a9177e811f6cd7b0dc26e0655c15de8b1dda5/vibecomfy/node_packs/_install.py) | `validate_restore_approvals`, `restore_pack`, `install_required_packs`, `_install_pack_via_clone`, `_run_pip_step`, `_finalize_install` | Keep approval before mutation, staged checkout, exact recipe, selected interpreter and protected-package checks. Checkout rollback is not pip rollback; incomplete sentinel refuses unverified retry |
| [VC entries.py](https://github.com/banodoco/VibeComfy/blob/5e9a9177e811f6cd7b0dc26e0655c15de8b1dda5/vibecomfy/entries.py) and [Agent cli.py](https://github.com/banodoco/astrid-agent/blob/cf0708b161dd8e7bf2e4a65c7c1490a9404e5b04/astrid/core/generation/cli.py) | `import_as_entry(..., before_publish=...)`; nested `approve_staged_entry` | Extend the existing actual-bundle validation hook for the complete receipt set; coordinate expected-selection serialization. Do not add a competing publisher |

P32 F4 owns the common selected-target/action interface; WS-3 may demonstrate an authorized bounded existing-writer path before F4, but cannot claim WS-16 CLI/engine convergence or build a competing policy loop. P35/TR-1 owns current reusable-grant and restore/revocation authority. Unknown-hash first-use receipts remain WS-12; this positive fixture uses declared exact hashes. Remote unsafe setup routes must refuse until their approved staged path is proved; no real machine, GPU, package installation or paid service is part of this draft.

### 8.2 New fake scenarios to implement and prove

The fixture's scenario IDs below are **proposed test names**, not collected/passing tests. The receiving Agent module is proposed as `tests/core/generation/test_requirements_apply.py`; WS-3 may choose its reserved dedicated module and record the actual selectors. Tests must call the actual public producer, apply adapter, selected-target boundary and entry publisher with fake external I/O, not only a miniature reimplementation of this table.

| Proposed test suffix / fixture ID | Required oracle |
| --- | --- |
| `test_five_actions_partial_failure_and_exact_resume` | Initial 2 done / 1 failed / 2 pending; reverify done, retain `D0`, fresh `Dt` truthful, writer calls exactly A3/A4/A5 on safe retry; old selection until complete publication |
| `test_initial_digest_and_consent_retry_remain_exact` | Wrong/stale digest and post-consent changed digest refuse with zero effects; exact record/code retained; initial/retry use identical public producer selection |
| `test_restart_stops_then_revalidates` | A4 install verified, A5 not invoked; no implicit restart/publication; only A5 runs after correct new instance and complete revalidation |
| `test_changed_binding_refuses_before_remaining_writes` | Parameterize all source/target/interpreter/recipe/destination/authority changes in the fixture, including same URL with another root and changes during slow checks; zero remaining writes |
| `test_completed_effects_are_reverified_before_resume` | Changed/missing model bytes, changed node working bytes or unverified Git metadata refuse without repair, download or install; include valid unchanged control |
| `test_untrusted_or_damaged_journal_never_authorizes_resume` | Missing/foreign/source-authored/malformed/torn/reordered/duplicate/unknown-version journal, missing snapshot and forged done flag cannot authorize or skip work |
| `test_failed_pip_effects_require_verified_recovery` | Incomplete state or uncertain package effects produce truthful partial/manual result; no clearing sentinel, reinstall or invented package rollback |
| `test_receipts_and_selection_publish_together` | Inject failure at every staged member and final swap; readers see complete R0 or complete R1; staged approval/lock/action receipt all match actual bundle |
| `test_selection_race_and_crash_windows_are_idempotent` | Stale R0 cannot replace R-other; post-selection/pre-ack crash recognizes exact R1 without target replay; pre-selection failure leaves R0 |
| `test_apply_transport_preserves_public_snapshot` | Normal/error/partial/restart responses retain exact public `P0` and `D0`; any redactor change refuses; no credentials, hidden public mode admission or false readiness |

### 8.3 Existing selectors to preserve unchanged

These were located in source and were **not run by this report**. Use full modules for parameterized preservation; these anchors name the concrete obligations rather than an invented broad suite.

| Exact source module | Existing anchor tests |
| --- | --- |
| VC `tests/test_requirements_plan.py` | `test_exact_node_tree_recipe_and_existing_p56_approval_shape`; `test_ws2a_roundtrip_digest_field_boundaries_and_detached_inputs`; `test_each_selected_target_binding_invalidates_digest`; `test_node_binding_changes_invalidate_and_stale_consent_does_not_match`; `test_ws2a_recipe_order_and_multiplicity_keep_p56_identity` |
| Agent `tests/core/generation/test_attached_model_download.py` | `test_a_failed_file_says_what_finished_and_what_did_not`; `test_the_same_digest_then_fetches_only_the_rest`; `test_a_truncated_large_file_resumes_with_a_range_request`; `test_a_changed_url_or_sha256_still_refuses_with_plan_changed`; `test_rerun_refuses_a_listed_file_that_no_longer_matches_confirmation`; `test_rerun_refuses_when_comfy_lists_a_missing_confirmed_file`; `test_completed_confirmation_can_be_reapplied_without_network_or_file_writes`; `test_nothing_else_on_the_comfyui_is_touched_and_it_is_never_restarted`; `test_rerun_verifies_matching_symlinked_present_file_without_changing_it` |
| Agent `tests/core/generation/test_code_consent.py` | `test_no_bare_or_stale_consent_shows_informed_warning`; `test_consent_retry_pins_add_to_the_shown_full_commit`; `test_valid_dry_run_does_not_write_an_approval`; `test_target_refuses_source_authored_approvals_before_native_preparation`; `test_recipe_and_approval_reach_the_actual_target_lock` |
| Agent `tests/core/generation/test_node_approval_contract.py` | `test_record_shape_hash_and_token_are_stable`; `test_changed_identity_recipe_or_placement_detects_stale_approval_and_token`; `test_bare_or_malformed_consent_is_not_an_approval`; `test_entry_sidecar_round_trip_never_changes_or_approves_source_refs` |
| Agent `tests/core/generation/test_generate_align.py` | `test_apply_requires_explicit_consent_before_selecting_target`; `test_apply_reprobes_same_target_and_is_idempotent`; `test_corrupt_existing_file_is_reported_and_never_overwritten`; `test_apply_keeps_installed_source_integrity_gate`; `test_apply_holds_existing_engine_lock_for_all_mutations`; `test_ready_assets_do_not_bypass_managed_admission` |
| Agent `tests/core/generation/test_download_compute_gate.py` | `test_selected_compute_pass_precedes_any_probe_or_fetch`; `test_failed_or_unknown_compute_prevents_all_writes`; `test_wrong_evidence_cannot_authorize_transfer`; `test_managed_route_missing_authority_is_not_legacy_bypass` |
| Agent `tests/core/generation/test_entry_publication_transaction.py` | `test_retained_unapproved_node_ref_does_not_replace_entry`; `test_approval_write_failure_does_not_publish`; `test_successful_replacement_publishes_exact_revision_approval`; `test_v2_revision_path_or_manifest_damage_never_uses_root`; `test_stale_selected_entry_cannot_use_new_revision_approvals` |
| VC `tests/test_entry_publication_transaction.py` | `test_refused_staged_revision_never_publishes`; `test_staged_attachments_are_published_with_selected_bundle`; `test_direct_replacement_has_versioned_anchor_but_no_approval_inheritance` |
| VC `tests/test_node_restore_approval.py` | `test_apply_refuses_unapproved_code`; `test_existing_checkout_cannot_substitute_the_approved_repository`; `test_unapproved_batch_stops_before_pip_preflight`; `test_force_does_not_authorize_dirty_code_at_a_reviewed_pin` |
| VC `tests/test_node_recipe_install.py` | `test_restore_recipe_clone_checkout_requirements_then_ordered_no_deps`; `test_protected_change_fails_recipe_before_pip_mutation`; `test_recipe_pip_failure_keeps_incomplete_state`; `test_restore_rechecks_head_after_recipe_install`; `test_protected_version_checked_after_each_recipe_install`; `test_install_script_never_executed` |

Keep existing route-specific path semantics: the attached-model consumer permits read-only verification of a matching existing symlink; the public producer/new-write boundary has stricter destination rules. This draft neither weakens the public refusal nor rewrites the older model-resume assertion into a universal symlink ban.

## 9. Open decisions and landing gate

| Decision / owner | Recommended bounded disposition |
| --- | --- |
| **Final RS1.4 pair — producer/WS-9 owners, manager, orchestrator** | Recheck actual callable, schemas, refusal codes, complete target/source/authority bindings and paired normal/error/consent-retry proof. This draft follows API post 7319054202; it is not final paired acceptance. If final RS1.4 changes any assumption, amend this task branch before landing. Unsupported public modes remain refused. |
| **Trusted attempt custody, exact journal schema/storage and lookup — WS-3 with manager** | Use an existing Agent-owned operation-state authority, separate from authored sources and selected immutable entry revisions; no new per-user trust list. Specify single-writer locking, size bounds, crash-safe encoding and exact operation lookup before implementation claims. Until established, persistent resume refuses. |
| **Effect projection and failed-node recovery — WS-3 with installer owner** | Enumerate allowed field transitions with positive/negative proof; no broad ignored subtrees. Initially support verified model retry and independently verifiable completed effects. Unknown/incomplete pip effects stay manual; a broader verifier is a named later change, not a relaxation of D12. |
| **Selection serialization and receipt members — orchestrator with Agent/VC entry owners** | Reserve a short entry-selection lock or expected-revision commit seam; preserve `before_publish` and actual staged validation. Agree existing lock placement, final receipt schema and durability checks. Report adjacent entry-writer changes before editing them; they are not granted by this report. |
| **Current grant transport and revocation boundary — P35/TR-1 with P90** | Bind exact actor/subject/scope/ID/generation and re-read current authority. The [TR-1 card 7319068590](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7319068590) requires revoked reusable identity to fail closed. Do not treat missing transport as `not required`, infer grants from generic app state, or revive a revoked grant with a saved receipt. Precise precedence for a separately, independently approved per-entry record and the check-to-write revocation boundary still need the owning seam; refuse that ambiguous route meanwhile. |
| **F4 common action interface and restart witness — P32/P90 owners** | Use existing selected writer/lock/readiness primitives for any authorized bounded WS-3 path. Name a real same-target process/schema witness before restart completion. Do not claim common align/fetch/engine orchestration until F4/WS-16 proof exists. |

No decision here reopens accepted P56 consent policy, invents human authentication, expands a grant, authorizes a remote target, changes release pins, or waives required product proof. The report can be ready while these implementation/landing obligations remain explicit.

**Pre-handoff RS1.4 recheck, 1 December 2026 17:33 UTC:** the producer's pushed [head `1ccf42586e97d55385adffda5cb22549fc9ffd41`](https://github.com/banodoco/VibeComfy/commit/1ccf42586e97d55385adffda5cb22549fc9ffd41) and [READY-PROOF 7319334986](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7319334986) implement the named API/schema/domain/refusal surface. I read its exports, `_public.py` and unchanged `plan_digest` body. The observed Agent draft [head `6ee4b9164a8427b06df2289ef6fb6b2e35767889`](https://github.com/banodoco/astrid-agent/commit/6ee4b9164a8427b06df2289ef6fb6b2e35767889) imports that public callable and uses it on both initial and consent-retry reads; I read the actual consumer source. This confirms the draft's named seams, not full behavior or final paired acceptance. The producer's receipt still carries joined RS1.2/RS1.3, Agent transport and hosted proof as claims left. **Final RS1.4 is therefore still a landing gate: the orchestrator must repeat this compatibility check against the accepted pair before landing RS1.5 or WS-3.**

## 10. Verification and handoff limits

Author checks for this report are documentation integrity, changed-path/whitespace inspection, strict JSON parsing and internal consistency of the symbolic fixture (five original intents, exact partial counts, remaining-only IDs, restart gating, refusal oracles and complete receipt sets). They check the draft and its oracle data; they do not execute the product or establish the proposed behavior.

Run the repository's documented `python3 scripts/astrid_dev.py check` with its pinned Otto installed, and parse the dedicated JSON fixture with `python3 -m json.tool plans/90-workflow-setup-exact-plan/evidence/fixtures/rs1-5-contract-cases.json`. The final board receipt records exact commands, outcomes and pushed head. No synthetic fixture digest is represented as a real apply token; `P0`, `D0`, `Dt`, R0 and R1 are explanatory symbols.

**Claims left:** final RS1.4 compatibility and joined proof; trusted admission/journal implementation; real producer-to-apply transition verification; current grant/restore seam where required; selected-target restart evidence; entry serialization and atomic member publication on the actual product path; focused hosted Linux proof and release gates. No product tests, real installs/downloads/restarts, machine/GPU/paid activity, full transitive lock, automatic pip rollback, whole-system transaction, pin change, PR or merge is claimed by this report.

Signed: **r16-p90-rs1-5-author**
