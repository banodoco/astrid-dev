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

**Normative language below describes the proposed contract.** It does not assert that the current implementation meets it. Field labels for the new admission, journal and publication objects are logical fields for the receiving author; they are not a second production requirements schema. The [dedicated fixture](rs1-5-contract-cases.json) is a symbolic, data-only oracle, not an accepted producer plan or execution authority.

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

Run the repository's documented `python3 scripts/astrid_dev.py check` with its pinned Otto installed, and parse the dedicated JSON fixture with `python3 -m json.tool plans/90-workflow-setup-exact-plan/evidence/rs1-5-contract-cases.json`. The final board receipt records exact commands, outcomes and pushed head. No synthetic fixture digest is represented as a real apply token; `P0`, `D0`, `Dt`, R0 and R1 are explanatory symbols.

**Claims left:** final RS1.4 compatibility and joined proof; trusted admission/journal implementation; real producer-to-apply transition verification; current grant/restore seam where required; selected-target restart evidence; entry serialization and atomic member publication on the actual product path; focused hosted Linux proof and release gates. No product tests, real installs/downloads/restarts, machine/GPU/paid activity, full transitive lock, automatic pip rollback, whole-system transaction, pin change, PR or merge is claimed by this report.

Signed: **r16-p90-rs1-5-author**

## 11. Typed custody and loss/recovery addendum — paper contract

**Author:** r16-p90-rs15-recheck · **Date:** 2 December 2026 (Europe/Berlin). This append-only addendum acts on [follow-up 7327352178](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7327352178), [orchestrator disposition 7327212095](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7327212095), the [source investigation](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7325926608), and the [Lead's grant boundary](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7327237765). Sections 1–10 and the original fixture remain unchanged. The new [custody/loss fixture](rs1-5-custody-loss-cases.json) is a symbolic specification; neither it nor its consistency checks execute the product or supply an admission capability.

### 11.1 Current boundary and concrete receiving facts

The public-contract recheck [7324492747](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7324492747) found no public representation/digest/consent correction necessary. Its original P0/D0 and P56/refusal bindings remain mandatory. Subsequent [entry selection landing](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7328512124) at VibeComfy `eb08a3fa6be26530c7bf68888d6411daf6f3844f` adds compare-and-swap under a persistent per-entry lock for participating `import_as_entry` publishers. [Its disposition](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7327336449) covers atomic selection visibility; it does not establish trusted operation storage, full receipt recovery, nonparticipating-writer exclusion or power-loss durability. The exact root manifest bytes/absence token is a comparison condition, not consent or evidence that old bundle contents are valid.

[F4's landed selected-write capability](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7328511727) likewise supplies no new admission or grant authority. The [stopped WS-3 draft](https://github.com/banodoco/astrid-agent/blob/2218b3da6a4e14e3f9673cc9446ac03b1e67e15a/astrid/core/generation/requirements_apply.py) still has injected storage and authority interfaces; `load_progress` treating `None` as a fresh in-memory journal must not become the real store's missing-record policy.

The Lead has ruled the grant-dependent path **fail-closed until revocation-aware action and publication are proven, including concurrent revoke versus an external write**. A current-looking status response, a second GET, an authenticated journal or entry CAS does not meet that boundary. Independently approved entries retain only their existing explicitly admitted scope. This paper defines no Runtime endpoint, schema migration, deployment, lock move, grant expansion or enabled apply route.

### 11.2 Issuer, home and authenticated context

The proposed **issuer** is the named generation-admission component that actually verifies the original public plan, required existing consent, selected target and entry, and the applicable authority policy. Issuer identity and policy/implementation version must be enrolled by the receiving owner and verified through the designated custody authority. A caller's `issuer_id` string, an authenticated actor alone, or a successful generic JSON write does not prove that component admitted the operation.

The proposed **operation home** is one issuer-controlled, actor/realm-bound typed store, outside authored source trees and selected immutable entry revisions. It must own the operation index, immutable admission, event history and an independently retained current-state witness. Its `home_id` and `home_epoch` come from trusted bootstrap/configuration checked against the authenticated connection; the request cannot select a different home to obtain an empty index. No physical directory or new Runtime API is selected by this addendum. A typed store reusing Runtime transaction/CAS machinery is a receiving proposal, not permission to promote generic app-state into authority or silently shard larger records across its keys.

The existing [Agent client handshake](https://github.com/banodoco/astrid-agent/blob/14e6eee068c5b4762c9be4a8c1644a141ebaf882/astrid/sdk/client.py) verifies the expected session, realm, actor, scopes and capabilities. Bind each invocation to that verified context; a new authenticated session may resume only with the same bound realm/actor and sufficient existing scope. Do not copy identity from workflow JSON. [Agent `user_state.Document`](https://github.com/banodoco/astrid-agent/blob/14e6eee068c5b4762c9be4a8c1644a141ebaf882/astrid/core/user_state.py) exposes content/version, not a custody proof. Runtime's actor-scoped app-state CAS and 16 KiB content bound do not establish immutable admission, append-only history, operation uniqueness or rollback resistance.

Home verification must reject foreign ownership, untrusted redirects/symlinks, replaced home/key identity and unavailable custody before effectful access. References are opaque identifiers resolved only by the enrolled home; they are not arbitrary caller URLs or source-relative paths to follow. Stored hashes detect altered bytes; authenticated custody must independently establish who issued them and whether they are current. Choosing the actual protected store, authenticator/key custody and restore domain requires orchestrator disposition before implementation.

### 11.3 Immutable admission and separate current custody view

The following are proposed closed logical records, not an installed API. Every required field is present; unknown versions/fields refuse. P0 retains its complete original producer JSON, with no rewritten observations, approval inputs or actions. Its own digest is verified with the unchanged producer function before the new record is considered.

```text
AdmissionHeader (schema = astrid.requirements-admission.draft1) {
  operation_id, request_id,
  issuer_id, issuer_policy_version, producer_adapter_identity,
  home_id, home_epoch, realm_id, actor_id,
  original_plan: P0, original_digest: D0,
  source_capture, selected_target_binding, expected_entry_binding,
  authority_basis, required_grant_bindings,
  action_mapping, lookup_binding
}
AdmissionEnvelope {
  header, header_sha256, custody_receipt_ref
}
CustodyView (schema = astrid.requirements-custody.draft1) {
  home_id, home_epoch, realm_id, actor_id, lookup_binding,
  issuance_state, operation_id | null, header_sha256 | null,
  committed_sequence | null, committed_event_sha256 | null,
  committed_phase | null, publication_ref | null, retained_witness_ref
}
```

The header and its authenticated issuance receipt are immutable. The custody view is obtained freshly from the enrolled home and verified against independently retained state; supplying a JSON copy is insufficient. Event progress never changes the header. Each binding has the following minimum contents:

| Binding | Required meaning |
| --- | --- |
| Source | Exact original member hashes/sizes and public semantic binding, trustworthy immutable capture locator, effective resolved full commits, ordered recipes and model declarations. Missing captures cannot be reconstructed from a changed live source. |
| Selected target | Actual selected installation/host identity, placement/owner, roots and destinations, selected interpreter path and executable bytes, environment recipe/receipt/lock identities. Same endpoint with another installation is a mismatch. |
| Expected entry | Logical entry and namespace, exact destination, selected revision/manifest/bundle identity or explicit original absence. Retain the publisher's expected manifest bytes/absence token without treating it as authority or substituting it for complete bundle verification. |
| Authority | Proven origin and exact scope of existing consent/entry/shipped-review evidence, separate `user_env`, and every required grant's realm/actor/kind/subject/digest/ID/generation. The issuer derives which grants are required; a caller cannot choose an empty list. No source-authored or historical receipt manufactures an independent origin. |
| Actions | A one-to-one mapping to every original executable intent: original index, full requirement identity, kind and complete descriptor in P0, plus frozen dependency order. No dropped/extra/duplicate action or changed arguments. |
| Lookup | Full canonical tuple of enrolled home/epoch, authenticated realm/actor, original D0, exact source capture, selected target and expected entry binding. Compare the full tuple even if a digest indexes it. Invocation IDs and progress are not substitutes for those bindings. |

Header scalar identities are bounded nonempty strings; `home_epoch` is a bounded integer, P0 and the named bindings are objects, and action/grant mappings are bounded arrays of closed records. `issuance_state` is one of `never_issued`, `reserved_incomplete`, `active`, `terminal` or `lost_or_corrupt`. Only authenticated `never_issued` has all operation/history fields null; `reserved_incomplete` may lack its not-yet-committed header/history but retains its allocated operation ID and reservation. Active/terminal views require every committed-history field; `publication_ref` is null until a publication is actually observed. A lost/corrupt view reports only trusted retained values, with unknown fields null; it never enables a write. Missing/unavailable verification is a refusal, not another permissive state. The new fixture lists the exact record fields and event vocabulary for this proposed profile.

`operation_id` is an issuer-allocated 128-bit identifier, with collisions rejected by the home. `request_id` supplies idempotent initial-request identity within that authenticated context; replay must resolve the same full request and operation, never create another. An operation ID, request ID, lookup hash, header hash, P56 code or the older attached-model wanted-set digest grants no permission.

The header integrity reference is SHA-256 over domain `astrid.requirements-admission.draft1` followed by NUL and canonical header JSON. Canonical encoding uses sorted keys, compact separators, ASCII escaping and no non-finite numbers, retaining all array order and exact JSON values. This new integrity reference does not replace, reinterpret or exclude any field from D0. A changed P0/D0 pair with a recomputed header/hash chain still fails the immutable authenticated issuance binding. Do not put keys, bearer credentials or raw refused values in these records or public errors.

Any fact needed to distinguish authorized writes must already be bound by the approved public result and accepted authority path. A private header may record its verified provenance; it cannot add an undisplayed target, destination, selection or grant generation to an old confirmation. Missing required public binding refuses pending the authorized producer/consumer join.

### 11.4 Explicit draft encoding and resource limits

These are finite proposed custody-profile limits. They do not narrow the existing read-only public preview or silently change its schema. Before implementing a larger profile or a different storage contract, obtain the owning disposition; never truncate, omit a bound field, split into unbounded generic keys or silently upgrade a record to fit.

| Bound | Maximum, inclusive |
| --- | ---: |
| Complete admission envelope, raw and canonical bytes | 2,097,152 |
| Canonical original P0 bytes | 1,048,576 |
| One event record, excluding its LF terminator | 65,536 |
| Complete serialized journal, including terminators | 8,388,608 |
| Events, including sequence-zero admission | 8,192 |
| Original actions | 256 |
| Attempts per action | 16 |
| Container nesting depth; outer object is depth 1 | 32 |
| Members of any one array or object | 4,096 |
| Any decoded string's UTF-8 bytes | 4,096 |
| Opaque identifier's decoded UTF-8 bytes | 256 |

All limits apply together, before authority is acted on. Apply a raw-byte cap before decoding and depth/container caps during parsing. Reject invalid UTF-8, BOM, duplicate keys at any depth, non-finite numbers, trailing content, malformed lengths, unknown record version/field and wrong field types. New control counters are exact nonnegative JSON-safe integers at most `2**53-1`, excluding booleans; required attempts start at 1. Embedded P0 keeps its producer-validated finite JSON types without coercion. Operation/request IDs encode 16 bytes as 32 lowercase hex characters; SHA-256 references are 64 lowercase hex characters; other nonempty opaque IDs obey the smaller bound above.

The proposed journal framing is one canonical JSON event followed by LF. The complete admission is one bounded JSON envelope. A missing event terminator is a torn record even if a JSON prefix parses. No salvage/truncate-last-line path admits resume. External source/model bytes are not embedded in events: bounded references must resolve exact independently verifiable evidence. If history or evidence reaches a limit, stop before the next effect or publication; no compaction or rollover that loses history is approved by this draft.

### 11.5 Initial versus resume lookup and uniqueness

`initial`, `resume` and `inspect` below are authenticated internal intents; this paper adds no CLI flag. The receiving CLI/API owner must preserve their distinction. Bare `--apply D0`, a caller's fresh flag, a missing app-state key or `load_journal() is None` cannot decide that no previous effects exist.

| Trusted lookup result | Required disposition |
| --- | --- |
| Initial request; enrolled current home proves never-issued lookup/request binding | Revalidate exact fresh P0/D0 and all existing authority; conditionally issue one operation. All admission prerequisites still apply. |
| Replay of the same initial request and exact complete binding | Resolve the already-issued operation and report its state; no second admission or automatic action replay. |
| Initial request conflicts with an active, incomplete, terminal or uncertain matching operation | Refuse fresh creation; require exact existing-operation inspection/resume or a separately authorized recovery decision. A new request ID is not a reset. |
| Resume; exactly one operation, index/header/current witness all agree | Candidate for complete revalidation and remaining-only execution under the existing rules. Lookup success is not action authority. |
| Resume with zero records, missing index or missing header/history | Refuse lost/unknown custody; never fall back to initial. |
| Duplicate matches, index/header mismatch, foreign context or unsupported version | Refuse without selecting newest/first or exposing a foreign record. |
| Home/epoch/current witness missing or restored state cannot prove currentness | Refuse both initial and resume; an empty directory/database is not verified never-issued state. |
| Completed operation with exact selected receipt and valid custody | Read-only historical recognition; no second target action, restart or publication. Current readiness is separate. |

Issuance must conditionally reserve the complete lookup/request binding under the home serializer. Before any target effect, immutable A0, its trusted receipt, the unique index, admitted event and retained current-state witness must all be durably consistent. Interrupted issuance remains a reserved/incomplete claim; it is not erased to manufacture absence. Concurrent claimants cannot both issue or execute the same operation. After acquiring serialization, reload the index, header, journal and witness rather than using a pre-lock cached result.

A newly proposed operation after loss or uncertain effects requires explicit recovery disposition, a fresh applicable plan and its real authority. Preserve the old claim/history and disclose known and uncertain effects. Changing D0, home, actor, epoch or operation ID must not route around unresolved custody. This draft authorizes neither a reset command nor deletion of a terminal or damaged record.

### 11.6 Append-only transitions, receipts and rollback refusal

An event uses schema `astrid.requirements-event.draft1` and binds operation/home/epoch/realm/actor, immutable header reference and D0, sequence, predecessor hash, event kind, original action reference or null, attempt, input/target/writer references, bounded evidence references, known effects, fixed error code and retry disposition. Sequence zero is `admitted` with null predecessor; subsequent sequences are contiguous. Each event's SHA-256 covers domain `astrid.requirements-event.draft1` plus NUL and its canonical content except its own hash. The allowed kinds are `admitted`, `action_started`, `action_verified`, `action_failed`, `action_indeterminate`, `restart_required`, `restart_observed`, `recovery_observed`, `publication_prepared` and `publication_observed`. Unknown kinds refuse. Recovery observations are limited to independently verified completion, independently established safe retry, or historic publication; they preserve prior events and supply no new action/authority. Admission/publication events have null action and attempt zero; action events identify the exact original action and a positive attempt. Restart/recovery events bind the original action/attempt when they concern an action, otherwise the exact operation/publication reference.

| Transition | Required evidence / refusal |
| --- | --- |
| Admitted → action started | Exact original action/dependencies, current applicability/authority, selected target lock and durable intent/current witness before the first effect. |
| Started → verified | That attempt's complete independently observed postcondition and durable receipt; expected hashes, listings and a `done` flag are insufficient. |
| Started → failed/indeterminate | Retain actual known effects. No generic retry permission; a node/pip uncertainty stays manual. |
| Failed → later attempt | Explicit writer recovery proof for the original intent and a new monotone attempt, within its bound; retain failure history. |
| Verified → restart required → restart observed | Same bound installation and explicit new live process/schema/readiness witness; no automatic restart or target switch. |
| All effects verified → publication prepared → publication observed | Exact complete staged bundle/receipts and expected selection, then independent observation of the matching selected revision. Final receipt is frozen before selection and never rewritten to acknowledge itself. |

Reject missing starts, unmatched attempts, out-of-order/duplicate sequences, a changed predecessor/header/operation, extra actions, evidence for another destination, completion without full verification, or new target/publication work after terminal completion. Receipts and effect rules must independently derive the complete structural difference from P0 to Pt as in §3.3, retaining truthful D0 and Dt. A matching chain does not explain an external change or allow broad ignored subtrees.

**A valid older history is still a rollback.** A separate authenticated current-state witness must bind the issued operation/header and at least its latest committed sequence, event hash and phase/publication reference. It must survive the restore/loss domain of the ordinary operation records and index. Journal, index and witness must agree exactly; any side ahead/behind or unavailable freezes ordinary execution. Do not choose the longest copy, repair a checksum, silently discard a tail, lower the witness, or treat a rolled-back terminal operation as pending. The owner must prove the concrete update/durability protocol before live use; this paper does not assume a cross-file atomic transaction.

Runtime's protected [revocation journal](https://github.com/banodoco/astrid-runtime/blob/b1ba26e86ba284193dfd3461110aefc30192cfe3/runtime_protocol/revocation_journal.py) is a narrower analogy, not a WS-3 store or borrowed lock/key. Ordinary checksums or a MAC on an old checkpoint do not establish freshness. If every independently trusted issuance/current-state witness is lost or rolled back, automated recovery cannot prove absence or reconstruct authority. Refuse further effects and report the last verifiable facts; an explicit owner-routed recovery decision is required. No absolute rollback protection is claimed without that surviving authority.

### 11.7 Locks and effect boundaries

Read-only identity, authority and format checks precede any effectful lock acquisition. The existing target lock can create/write lock metadata; it must not be used to initialize an unauthorized target. When locks coexist, use **existing selected target lock → distinct operation/journal serialization → short common entry-selection lock**. Release any home transaction used only for a preliminary lookup before acquiring an earlier lock, then reload under the required order. Never nest the non-reentrant target lock by calling unchanged `align(apply=True)` from inside it; that path also persists approval before its own lock. The already-locked selected writer remains an explicitly coordinated receiving seam.

The existing entry publisher stages and calls its hook outside the final selection lock. The new operation adapter must respect that order, preserve actual staged P56 validation, and verify exact selection plus complete receipt identities at publication. Do not hold Runtime's private revocation lock across an API call or use it as operation serialization. No one of these locks is an enforceable grant-revoke fence for external target writes. Release all target/operation/entry locks while waiting for an operator restart; reacquire and revalidate everything before continuing.

### 11.8 Loss, crash and post-publication recovery

Recovery starts with authenticated read-only inspection of the exact operation, its surviving current-state witness and relevant target/entry evidence. It does not initialize missing state. A refusal preserves trusted records and selected entry; after prior effects it reports those effects and uncertainty rather than claiming zero historical writes. The table specifies paper behavior, not an available live recovery implementation.

| Crash/loss point | Required result |
| --- | --- |
| Before complete durable admission | No target effects are permitted. An incomplete issuance stays reserved and blocks fresh fallback; absence can be used only when independently proved by the home. |
| After durable action intent, before terminal receipt | Treat the attempt as indeterminate. Only that writer's exact recovery verifier may establish the complete postcondition or proven safe retry; never infer no effect from no receipt. |
| Effect completed, receipt/checkpoint lost | With intact admission/intent/custody, independently reverify all effects and append a recovery observation under the approved storage protocol before skipping work. Unknown pip effects remain manual. |
| Admission, intent or current-state witness lost after possible effects | Refuse action/republication. Target bytes, P56 or a copied final receipt cannot recreate A0. Report known/uncertain effects for explicit recovery. |
| Valid older journal/index restored | Refuse against the retained current witness, including an old pre-start or pre-publication state; no automatic replay or new epoch. |
| Waiting for restart, including journal loss or wrong/new unrelated process | No action or publication. A changed PID/schema alone does not recreate custody or prove the required same-target restart. |
| Staged members complete, selection not changed | R0 remains selected. Do not treat the stage as published; any later attempt needs full current admission/effect/stage/selection revalidation. |
| R1 selected, publication acknowledgement missing | With intact custody and complete matching frozen admission/action/P56/lock/bundle receipts, recognize the historic commit read-only; no target replay or second selection. Any later bookkeeping append requires independently admitted storage permission and cannot authorize new effects. |
| R1 selected, any required receipt absent/mismatched, or custody missing | Refuse automatic completion/republication and report inconsistent or untrusted publication. Do not inherit root/older sidecars or rewrite selected receipts. |
| R-other selected by a concurrent publisher | Preserve R-other exactly. Report the operation's verified history and selection conflict; never restore R0 over it or force R1. |

Complete old-or-new visibility among participating publishers does not prove file/directory power-loss durability. Before claiming recoverable committed publication, the receiving owners must qualify the complete member flush/order and retained witness behavior. Failure at a resource bound, persistence step or authority boundary stops new effects; it does not undo prior target changes or certify that the previous environment still runs.

### 11.9 Grant linearization remains a separate blocked dependency

The required cross-plan contract must name and prove the authorization linearization point for **each external effect and final selection commit**, including a slow transfer, revoke after a status read, revoke after the last pre-publication check, actor/realm changes, restore, and loss of the enforcing authority. [Runtime candidate `grant_status`](https://github.com/banodoco/astrid-runtime/blob/b1ba26e86ba284193dfd3461110aefc30192cfe3/runtime_protocol/service.py) releases its mutex before returning; it supplies no lease, action reservation or external-write fence. Historical approve/reapprove replay is not current status. An operation lock, extra GET, local boolean, event hash, F4 capability or entry CAS cannot close the race.

Until the orchestrator-owned P35/TR-1/P90 boundary is implemented and proved, a grant-dependent route performs no new target effect, staging/approval publication or selection commit. It also cannot bypass that gate by reclassifying the operation as an independently approved entry. The original authority origin and required grants stay bound; ambiguous or mixed-origin substitution refuses. Existing independently approved entries retain only their already-admitted scope; this paper creates no broader precedence rule. Read-only inspection may truthfully report earlier effects without reviving or extending permission.

No endpoint, token/lease type, new scope, Runtime schema, backup expansion or lock move is approved here. The concrete custody store/authenticator/current-state witness and any revocation-aware action/publication mechanism must be separately scoped and dispositioned by the orchestrator before product implementation. Successful receipt visibility alone must not enable the blocked path.

### 11.10 Preservation, fixtures and receiving claims

The new fixture separates positive **paper traces**, refusal scenarios and maximum/maximum-plus-one format boundaries. It preserves the original five-action partial/resume/restart outcomes and every original refusal oracle; the original JSON file remains byte-identical. All cases retain the exact original P0/D0/header, original action identities and P56 rules, and forbid fresh fallback or invented authority after loss. A positive shape or trace is conditional on the specified verified evidence; no fixture field is a live verifier or a collected product test.

The concrete `FixturePack` source remains unidentified: the original fixture contains no repository/full commit/source capture/model hash-size declaration. Neither an existing ignore rule nor its absence has been established. A future real producer-backed witness must show both ordinary untracked nested A5 refusal and an already-pinned compatible source plus independent full A5 byte verification for the positive case. No apply-created `.gitignore`/local exclude, suppressed dirty observation, moved bound destination or unproved custom-node writer is authorized.

**Receiving claims:** issuer enrollment and typed home/restore ownership; authenticated context and operation lookup wiring; retained issuance/current-state witness and bounded durable encoding; actual effect reconciliation and already-locked selected writers; same-target restart evidence; complete staged receipt/durability/recovery integration; the separately proven grant linearization boundary; concrete pinned A5 source/writer; actual joined Linux product proof. The newly landed entry-selection and F4 seams retain their published limits. This addendum is ready for contract consideration without claiming those implementations or another RS1 review round.

**Validation for this append:** Dev documentation check with the repository-pinned Otto, strict JSON parsing, cross-reference/limit/state consistency of the new paper fixture, and exact preservation of the old document prefix and original fixture. The handoff records commands, counts and the sole-parent successor. Product tests and live operations are not run for this paper task.

Signed: **r16-p90-rs15-recheck**

## 12. Current-head installer clarification — R16-P90-01

**3 December 2026; source inspection only.** The [current-head delta report](rs1-5-current-head-delta.md) maps the ten focused-proof obligations, inherited refusals and open owner decisions against the packet's exact Agent, VibeComfy and Runtime commits. It preserves the accepted RS1.4 prerequisite and the limits of the later bounded F4/entry-selection work. This appendix changes no approved assertion, hash, consent rule, public mode or fixture oracle.

In §8.1, the installer summary “incomplete sentinel refuses unverified retry” must not be read as a guarantee supplied by the current installer itself. At VibeComfy [`ab250dfa9adaa45a446a9a9b57196b5b8326cede`](https://github.com/banodoco/VibeComfy/commit/ab250dfa9adaa45a446a9a9b57196b5b8326cede), [`restore_pack`:728–806](https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/node_packs/_install.py#L728-L806) validates approvals and obtains `_install_sentinel` before testing incomplete state. [The helper:1745–1807](https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/node_packs/_install.py#L1745-L1807) can quarantine corrupt/unreadable/legacy-ownerless sentinels, clear a dead same-host owner or stale foreign-host lease, and proceed; live owners or fresh foreign-host leases refuse. That recovery does not establish that prior package effects are known or safe to replay. The existing recovery/refusal test definitions ([894–1028](https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/tests/test_nodes_install.py#L894-L1028), [1311–1363](https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/tests/test_nodes_install.py#L1311-L1363)) remain unchanged and were not run for this packet.

The read-only producer remains conservative: [`requirements/_observe.py`:200–212](https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/requirements/_observe.py#L200-L212) reports any present sentinel as incomplete and unknown sentinel state as unknown, without repair. Therefore the stricter RS1.5 failed-pip/manual-recovery requirement belongs to the **future WS-3 outer admission/reconciliation boundary before calling a recovering installer helper**. It must refuse unknown/incomplete effects without clearing a sentinel, automatically reinstalling or asserting Python-package rollback. Approval, owner death or lease expiry alone cannot discharge effect verification. The existing legacy recovery behavior and the stricter receiving oracle are separate obligations; neither is relaxed.

The original contract prefix, `rs1-5-contract-cases.json`, `rs1-5-custody-loss-cases.json` and receiving design are preserved. A5 remains symbolic without an established concrete source pin, ignore policy, compatible selected writer or verified model bytes. Grant-dependent writes and loss/restore uncertainty remain fail-closed. Author checks and claims left are in the delta report; the manager owns the Dev documentation check and independent diff inspection. No product tests or CI were run for this packet.

Signed: **r16-p90-rs1-5-packet**
