# RS1.5 current-head evidence delta — R16-P90-01

**Author:** r16-p90-rs1-5-packet  
**Session:** r16-p90-rs1-5-packet-1  
**Inspection date:** 3 December 2026  
**Disposition:** bounded source/evidence refresh; no product execution or implementation acceptance.

## 1. Authority, exact heads and evidence levels

This report implements only [R16-P90-01][packet] on the existing `task/90/rs1-5-contract-r2` branch. The [dependable brief on main at the inspected snapshot][brief], [Plan 90 task record][tasks] and [inputs][inputs] retain authority. The [Lead's packet approval](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7365122368) and [orchestrator confirmation](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7368691138) authorize this evidence route without opening the guarded task reservation, grant-dependent writes or train CI.

| Inspected repository | Exact commit | Role |
| --- | --- | --- |
| astrid-agent | [`ed3f5a5c6b8301b9c0694a2533d9295fe912e045`](https://github.com/banodoco/astrid-agent/commit/ed3f5a5c6b8301b9c0694a2533d9295fe912e045) | Packet's Agent source head |
| VibeComfy | [`ab250dfa9adaa45a446a9a9b57196b5b8326cede`](https://github.com/banodoco/VibeComfy/commit/ab250dfa9adaa45a446a9a9b57196b5b8326cede) | Packet's producer/installer/publisher source head |
| astrid-runtime | [`1c90c7436363725af57eb9434d6e681e4b6fd3e7`](https://github.com/banodoco/astrid-runtime/commit/1c90c7436363725af57eb9434d6e681e4b6fd3e7) | Packet's Runtime source head |
| astrid-dev | [`c74ade7e6dca46e87f71e239397ae6f2ec23832b`](https://github.com/banodoco/astrid-dev/commit/c74ade7e6dca46e87f71e239397ae6f2ec23832b), parent [`fd67bac8e11bbd86c956c76037a4fd33067edbc5`](https://github.com/banodoco/astrid-dev/commit/fd67bac8e11bbd86c956c76037a4fd33067edbc5) | Existing task branch packet and unchanged evidence baseline |
| astrid-dev main | [`2af32d779395229a96e7b06ebcfb2f3eb5ddff0f`](https://github.com/banodoco/astrid-dev/commit/2af32d779395229a96e7b06ebcfb2f3eb5ddff0f) | Dependable brief rechecked before handoff |

All three product heads were readable. These are inspection pins, not a newly installed dependency combination or release qualification. Every current-code link below fixes the full commit and line range.

**Accepted history:** [RS1.4 paired closure](https://github.com/banodoco/astrid-dev/issues/2449#issuecomment-7323779495) records VibeComfy [`9f47b7e1111adb1d3798b99f574b833bffb6fd22`](https://github.com/banodoco/VibeComfy/commit/9f47b7e1111adb1d3798b99f574b833bffb6fd22) / Agent [`14e6eee068c5b4762c9be4a8c1644a141ebaf882`](https://github.com/banodoco/astrid-agent/commit/14e6eee068c5b4762c9be4a8c1644a141ebaf882): 824 producer passes and 415 Agent passes, with four shared Agent failures and zero new failures at that historical pair. The packet accepts that closure as its prerequisite; this report neither reopens it nor carries those results forward as tests of today's inspected heads. The [task record][tasks] and [contract's later receiving addendum][contract-current] also record bounded F4 and selection progress. Older contract/reconciliation statements that those seams or final paired acceptance were still pending are dated history, not fresh blockers requiring another RS1 round.

**Source present:** the current requirements command remains a read-only preview; its parser has no requirements apply flag ([cli.py:342–355][A-cli], [requirements.py:342–425][A-preview]). Current model-transfer and entry-selection primitives supply narrower reusable seams. Their existence does not establish the five-action product path.

**Draft and paper:** the stopped WS-3 draft at [`2218b3da6a4e14e3f9673cc9446ac03b1e67e15a`](https://github.com/banodoco/astrid-agent/commit/2218b3da6a4e14e3f9673cc9446ac03b1e67e15a) explicitly calls its captured snapshot non-capability data ([requirements_apply.py:93–101][W-snapshot]) and leaves custody, authorization, reconciliation, restart and publication behind injected [ApplyIO seams:220–271][W-seams]. Its `load_progress` treats an absent injected journal as a fresh in-memory journal ([473–491][W-empty]); that is not the receiving contract's authenticated never-issued/restore decision. The task record's historical 64 fake-I/O tests are not current implementation or custody proof. The two RS1.5 JSON files remain symbolic, non-executable oracle data ([original cases:23–106][f-actions], [custody status:2–28][c-status]).

## 2. Focused-proof obligation map

The ten names below are the complete [contract §8.2 proposed proof list][contract-proof], also retained in [fixture lines 325–337][f-proposed]. They remain proposed names, not collected or passing product tests. “No correction” means the existing requirement/oracle remains correct; it does not mean its implementation is complete.

| Focused obligation | Exact current source evidence | Existing symbolic coverage | Missing implementation/proof and evidence disposition |
| --- | --- | --- | --- |
| `test_five_actions_partial_failure_and_exact_resume` | Agent's model-only wanted-set hash includes present and missing declarations ([asset_gaps.py:388–462][A-wanted]); private partial staging, truthful stopped result and current-byte revalidation exist ([598–673][A-staging], [676–708][A-verify]); apply repeats checks after compute and fetches missing files ([789–851][A-apply]). This hash is not v1 D0. | A1/A2 done, A3 failed, A4/A5 pending; original D0 retained, fresh Dt truthful; reverify A1/A2 then only A3/A4/A5, old R0 until complete publication ([partial][f-partial], [resume][f-resume], [seven-event prefix][f-prefix]); custody P02 ([257–387][c-positive]). | No source-established durable five-action admission/journal or full P0→Pt effect reconciler in the preview path. Actual producer→apply→writer round trip and every claimed complete receipt still need product proof. **No correction.** |
| `test_initial_digest_and_consent_retry_remain_exact` | VibeComfy hashes every top-level member except `digest` with unchanged v1 domain/canonical JSON ([requirements/_plan.py:21–39][V-digest]). Agent validates that digest and full public shape, refuses redactor mutation, uses exact P56 records, compares only permitted transient approval changes and reruns the same public producer/options ([requirements.py:191–249][A-public], [252–303][A-consent], [342–425][A-preview]). | Original invariants and required oracle ([contract:24–61][contract-invariants]); changed bindings; H01–H10 prohibit substituted immutable admission/D0 ([bindings][f-bindings], [H cases][c-header]). | Initial write admission must bind exactly the approved original P0/D0 and all disclosed source/target/authority facts. Consent retry's newly returned digest must never be treated as authority to apply an old digest. No masking, progress exclusion, redaction-and-rehash or P56/model-hash substitution. **No correction.** |
| `test_restart_stops_then_revalidates` | Selected installation and readiness checks bind the current installation receipt and endpoint ([asset_alignment.py:101–145][A-readiness]); selected actions recheck receipt identity ([selected_model_actions.py:151–166][A-selected-receipt]). These are not a persisted same-target new-process barrier. | A4 verified; A5 blocked; no automatic restart or R1. Wrong/absent restart refuses. Correct new instance plus full revalidation permits only A5 ([185–228][f-restart]); P04 and C05–C06 ([positive][c-positive], [C cases][c-crash]). | Persist restart intent and old instance identity; prove same concrete target, new live process/schema and all source/effect/authority checks before A5. Readiness or repeated URL alone cannot clear the barrier. **No correction.** |
| `test_changed_binding_refuses_before_remaining_writes` | Public target descriptor retains unknown remote/root authority rather than inventing it ([requirements.py:95–188][A-target]); selected actions compare exact source/destination and current receipt ([selected_model_actions.py:61–166][A-selected]); attached apply rechecks after slow compute ([asset_gaps.py:789–851][A-apply]); node observation checks source/Git state read-only ([requirements/_observe.py:232–329][V-observe]). | All 26 named binding changes ([229–256][f-bindings]); immutable header/context and grant refusals ([H][c-header], [I][c-identity], [G][c-grant]). | Unified admission and per-effect rechecks must compare every bound field and explain only independently verified own effects, including slow-probe races. Existing checks cover their own routes, not every RS1.5 binding. **No correction.** |
| `test_completed_effects_are_reverified_before_resume` | Existing attached models are fully hashed/sized again; missing or changed bytes refuse ([asset_gaps.py:676–708][A-verify]). Node observation refuses dirty, redirected, filtered, replaced, flagged or submodule Git views ([requirements/_observe.py:232–329][V-observe]); P56 identity is consistency, not byte or human-authentication proof ([node_approvals.py:41–106][V-p56]). | Corrupt/missing completed models and changed/unverified completed node state ([binding rows][f-bindings]); P02/P06 require independently verified effects ([257–387][c-positive]). | Prove complete A4 recipe/environment effects and A5 bytes on the real selected target. A matching HEAD, saved “done”, receipt or chain alone cannot skip an action. Preserve the existing matching-symlink read-only model case; do not extend it to new writes. **No correction.** |
| `test_untrusted_or_damaged_journal_never_authorizes_resume` | Runtime app state is bounded mutable actor-scoped state, absent as None/version zero ([service.py:5034–5152][R-state]); Agent's generic state helper is mutable too ([user_state.py:109–188][A-state]). Neither supplies the proposed immutable RS1.5 issuer/home/witness protocol. | All 12 original journal refusals ([257–270][f-journals]); custody I/H/L/J/R/F families and limits (§4 below). | Implement separately authorized typed issuer, immutable A0, authenticated context, index/uniqueness, durable complete history, current retained witness and strict bounded parser. Missing/ambiguous state must never become fresh admission. **No correction to the explicitly proposed design.** |
| `test_failed_pip_effects_require_verified_recovery` | Restore validates approvals before its sentinel helper ([node_packs/_install.py:728–806][V-restore]); recipe checks and finalize/lock/sentinel steps exist ([1600–1742][V-pip]). The helper recovers dead/stale/corrupt/legacy sentinels ([1745–1807][V-sentinel]), while read-only observation reports any present sentinel incomplete ([requirements/_observe.py:200–212][V-sentinel-observe]). | Failed-pip control demands manual/indeterminate state and no sentinel clearing or automatic reinstall ([271–282][f-pip]); C04 retains it ([648–707][c-crash]). | **Clarify contract §8.1's existing-code description in new §12.** Unknown pip effects must be refused by the future outer WS-3 admission/reconciliation boundary before it calls a helper that can recover sentinels. Do not remove the legacy installer recovery assertions or weaken the RS1.5 oracle. |
| `test_receipts_and_selection_publish_together` | VibeComfy supplies exact-selection comparison under a shared short entry lock, after the staged hook ([entries.py:176–265][V-selection], [327–354][V-publish]). Agent's current hook checks actual staged nodes and writes their revision-local P56 sidecar ([cli.py:578–626][A-hook]); standalone sidecar writes are individually atomic ([node_approvals.py:69–169][A-approval]). | Six staged/final failures preserve old selected receipt set; successful resume requires full staged bundle, approval, lock, action receipt and expected prior selection ([resume][f-resume], [publication][f-publication]); C07–C10 ([C cases][c-crash]). | CAS is now present; §11.1 already acknowledges it. No current hook shown here validates/publishes the complete RS1.5 receipt set. The API explicitly excludes uncooperative writers and file/directory fsync or power-loss durability. Integrate exact members and durable recovery; **no additional correction.** |
| `test_selection_race_and_crash_windows_are_idempotent` | The publisher compares current root bytes to expected selection while holding its lock and preserves the winning selection on mismatch ([entries.py:327–354][V-publish]). Separate-process race test source exists ([test_entry_publication_transaction.py:150–219][V-race-tests]); it is unrun here and does not authenticate placeholder action receipts. | Preserve R-other; four crash windows require no new admission after loss, effect verification/manual recovery, exact staged recovery or read-only recognition of already-selected complete R1 ([selection race][f-publication], [crash windows][f-crash]); P03/P05/P06, C01–C10 and Q02 ([positive][c-positive], [C][c-crash], [Q][c-limits-q]). | Durable intent/outcome and publication recognition must join the actual product path; no effect replay after post-selection/pre-ack crash, no republishing over a concurrent winner, no claim of cross-store atomicity. **No correction.** |
| `test_apply_transport_preserves_public_snapshot` | Agent retains the exact public plan through normal/blocked preview envelopes and refuses mutations ([requirements.py:191–249][A-public]); CLI preserves requirements error handling and excludes preview from RunPod launch ([cli.py:1120–1164][A-errors]). Producer exposes only JSON FILE and fixed public refusals ([requirements/_public.py:39–160][V-modes], [163–202][V-public]). | Original P0/D0 and transport oracle ([proposed list][f-proposed], [preservation rules][contract-invariants]); partial/restart response shapes remain symbolic. | The actual apply transport is still absent from the pinned requirements command. Prove normal/error/partial/restart delivery without redaction, hidden input-mode expansion, side effects or false readiness when that route is implemented. **No correction.** |

### D0 and P56 remain different identities

The exact D0 algorithm remains SHA-256 of UTF-8 bytes of `"vibecomfy.requirements-plan.v1" + "\0" + canonical_json(P0 without only its top-level digest)`; JSON uses sorted keys, compact separators, ASCII escaping and rejects nonfinite numbers ([requirements/_plan.py:21–39][V-digest]). Approval, observation and progress-dependent public fields are not erased to preserve D0. Resume preserves the original P0/D0 and derives a separately truthful Pt/Dt through the closed effect rules; it cannot regenerate approval from a convenient fresh snapshot.

P56 still binds canonical repository, full commit, exact recipe and placement class, with its own approval hash and short confirmation code ([node_approvals.py:41–106][V-p56]). Recipe order and multiplicity remain semantic ([node_recipes.py:22–50][V-recipe]). Agent's preview confirmation is transient; `user_env` is separate, and retry freezes a shown full commit without collapsing ambiguous declarations ([requirements.py:252–303][A-consent], [306–339][A-pins]). Revision-local saved approval remains distinct from source-authored material, current reusable-grant authority and proof of target bytes ([node_approvals.py:69–169][A-approval], [210–258][A-auth]). No consent, identity, public mode or refusal rule changes in this packet.

## 3. Inherited refusal and preservation inventory

All refusal outcomes below remain requirements. Current read-only producer, model writer, installer and publisher checks are partial implementation evidence for their own paths; they do not discharge the integrated RS1.5 or custody oracle.

### 3.1 Original contract fixture — all named refusals retained

The complete [26 binding rows][f-bindings] still require zero remaining target writes and no publication on mismatch. Their exact mutation names are retained here to make the scope auditable:

| Binding group | Unchanged mutation names | Receiving boundary |
| --- | --- | --- |
| Source and code | `source_member_bytes`; `omitted_source_semantics`; `pinned_node_commit`; `node_tree_or_dependency_file` | Immutable source capture, full public semantic binding and exact inspected node tree/recipe must still match. |
| Selected target | `same_endpoint_different_root`; `selected_host_identity`; `placement_class_or_owner`; `interpreter_path`; `interpreter_executable_bytes`; `environment_recipe` | Endpoint text, a placement class or copied receipt alone cannot establish the same concrete target. |
| Recipe/model/path | `requirements_file_choice`; `pip_no_deps_order_or_multiplicity`; `model_source_url_or_expected_digest`; `model_destination`; `destination_escape_or_replaced_write_parent` | No alternate requirements file, sorted/deduplicated recipe, source remap, destination move or changed parent authority. |
| Authority | `grant_id_or_subject_or_scope`; `grant_generation`; `grant_revoked`; `grant_status_unavailable`; `actor` | Required authority must remain exact and current. No `not required` fallback or origin reclassification after loss. |
| Completed effects | `completed_model_bytes_corrupted`; `completed_model_missing`; `completed_node_bytes_or_git_view_unverified` | “Done” never replaces independent byte/effect verification; no automatic repair while validating resume. |
| Races | `source_changes_during_slow_probe`; `target_changes_during_slow_probe`; `grant_revoked_before_next_write` | Repeat applicability at the effect boundary; status checks alone do not close concurrent revocation. |

The complete [12 journal refusals][f-journals] remain: `missing_snapshot`, `missing_journal`, `multiple_matches`, `source_authored_record`, `other_operation`, `foreign_target`, `unknown_version`, `torn_checkpoint`, `truncated_history`, `reordered_events`, `duplicate_sequence`, and `forged_done_without_verified_receipt`. None authorizes a fresh operation or a skipped action.

The [failed-pip control][f-pip] remains indeterminate/manual with R0 selected: no automatic retry, clearing an incomplete marker or invented package rollback. The six [publication failure points][f-publication] remain `staged_bundle_validation`, `staged_p56_approval_write`, `staged_lock_write`, `staged_action_receipt_write`, `final_target_or_authority_recheck`, and `selected_manifest_replace`. Earlier target effects may already exist; the oracle is preservation of the prior selected receipt set, not “nothing was written.” The selection race preserves R-other and forbids overwriting it or restoring stale R0.

All four [crash windows][f-crash] remain explicit: before durable admission refuses; after effect/before durable receipt requires independent verification or manual recovery; after staging/before selection requires full stage revalidation; after selection/before journal acknowledgement recognizes only the exact complete R1 without target replay or republishing. The [restart refusal][f-restart] also remains independent of completion counts and authority.

### 3.2 Public boundary and inherited route assertions

The producer's fixed refusal vocabulary remains `public_plan_unsupported_mode`, `public_plan_invalid_count`, `public_plan_credentials`, `public_plan_nonpublic_data` and `public_plan_invalid_data`. ENTRY/bundle, Python and in-memory input remain outside public admission; count inputs require exact nonnegative JSON-safe integers (not bool), duplicate keys and nonfinite values refuse, and recognized inline credentials cannot be stripped to make an otherwise different plan admissible ([requirements/_public.py:39–160][V-modes]). Agent only selects the public callable and retains its source-mode boundary ([requirements.py:20–63][A-front]); its full-result/redactor checks remain unchanged ([191–249][A-public]).

The [51 existing preservation anchors in contract §8.3][contract-preserve] were located by parsing source definitions at the exact packet heads. This was an AST/name-presence check across ten files, with no module imports, pytest collection or execution. Every named assertion remains untouched:

| Current source file and anchor-containing range | Located anchors | Preserved concern |
| --- | ---: | --- |
| VC [tests/test_requirements_plan.py:99–693][T-v-plan] | 5 | Exact digest, source/target binding and P56 recipe identity |
| Agent [test_attached_model_download.py:250–793][T-a-download] | 9 | Truthful partials, exact remaining transfer, safe Range resume, changed source/bytes, completed no-write control and no restart |
| Agent [test_code_consent.py:46–154][T-a-consent] | 5 | Exact informed code consent, pinned retry, no dry-run persistence, source-authored refusal and actual target lock |
| Agent [test_node_approval_contract.py:14–96][T-a-approval] | 4 | P56 record/hash/code stability, stale/bare refusal and source/authority separation |
| Agent [test_generate_align.py:186–592][T-a-align] | 6 | Consent before selection, same target, corruption/source integrity, existing lock and managed admission |
| Agent [test_download_compute_gate.py:93–146][T-a-compute] | 4 | Compute admission before writes, unknown/failure refusal, correct evidence and no legacy managed bypass |
| Agent [test_entry_publication_transaction.py:51–232][T-a-entry] | 5 | Retained-node approval, staged sidecar failure, revision-local approval and damaged/stale revision refusal |
| VC [test_entry_publication_transaction.py:19–109][T-v-entry] | 3 | Refused stage, attachments with selected bundle and no inherited approval |
| VC [test_node_restore_approval.py:28–221][T-v-restore] | 4 | Approved repository, batch admission before pip and dirty-source refusal even with force |
| VC [test_node_recipe_install.py:61–219][T-v-recipe] | 6 | Exact ordered recipe, protected packages, failed-pip state, HEAD recheck and never executing install.py |

The attached-model path's existing matching-symlink case is read-only verification of the confirmed bytes ([asset_gaps.py:676–708][A-verify]); it does not admit a symlinked new-write destination or relax the public producer. The current installer also has distinct legacy/dead/corrupt sentinel recovery and live-owner refusal assertions ([test_nodes_install.py:894–1028][V-sentinel-tests], [1311–1363][V-restore-tests]). The clarification below preserves those route-specific assertions while retaining the stricter RS1.5 outer gate.

## 4. Custody/loss fixture coverage and implementation gap

The custody fixture declares no live issuer, storage implementation, concrete A5 source, grant fence or product proof ([lines 2–28][c-status]). Its six [positive paper traces P01–P06][c-positive] assume the necessary trusted evidence: authenticated never-issued initial admission, verified same-operation partial resume, exact request replay, intact restart, read-only post-selection recognition, and verification after lost outcome receipt with intact intent. None establishes that an issuer or witness currently exists.

All 73 refusal IDs remain covered by the unchanged [common refusal oracle][c-oracle]:

| Exact family | Scope retained | Current-source limit / missing receiving proof |
| --- | --- | --- |
| [I01–I08: identity][c-identity] | Untrusted issuer/home, foreign home/realm/actor/target/entry and generic app-state substitution | [Runtime mutable app state:5034–5152][R-state] and [Agent generic state:109–188][A-state] do not supply a separately authenticated admission issuer. |
| [H01–H10: immutable admission][c-header] | Changed original P0/D0, forged/recomputed chains, altered header/authority/source capture/action order or scope, Dt/P56/model hash substitution, hidden binding and authority-origin reclassification | Exact [public digest:21–39][V-digest] is consistency, not an authenticated immutable A0. The proposed issuer/home binding is still [design:57–69][design-home]. |
| [L01–L09: lookup/uniqueness][c-lookup] | Zero resume match, lost/mismatched index, multiple match, fresh reset, terminal replay, concurrent duplication, restored absence or unavailable currentness | Require authenticated never-issued versus missing/lost and retained conflict claims. Generic absence and stopped draft's [empty→journal branch:473–491][W-empty] cannot discharge this distinction. |
| [J01–J08: append-only history][c-history] | Sequence/predecessor/context changes, missing starts, unverified done, bad attempts, post-terminal work, copied/ignored structural differences | No complete receiving journal/effect adapter is established by [ApplyIO's historical declarations:220–271][W-seams]. Real transitions need full original binding and byte/effect verification. |
| [R01–R08: rollback/loss][c-rollback] | Old journal/index, lost/ahead/behind witness, reinitialization after total loss, whole-domain loss and epoch/digest reset | [Backup validation:576–625][R-backup] authenticates snapshot/database consistency, not current RS1.5 issuance or append position. Dedicated retained witness/currentness and recovery remain proposed. |
| [C01–C10: crash/restart/publication][c-crash] | Incomplete issuance, uncertain effects, lost A0, failed-pip retry, restart reset/wrong witness, missing receipts, custody loss, concurrent selection and mistaking CAS/stage for authority | [Selection CAS:176–265][V-selection] and [installer finalize:1600–1742][V-pip] are narrower seams. Durable action intent, complete authenticated receipts and same-target restart recovery are still required. |
| [G01–G08: grant boundary][c-grant] | Revoke after status/during transfer/before selection, two GETs or local lock, historical approval, old backup/generation/actor, unavailable authority and F4/CAS/reclassification bypass | [grant_status:5163–5180][R-status] ends its mutex-protected read before returning. It does not fence later external writes/publication. Required grant-dependent routes stay closed. |
| [F01–F12: strict format][c-format] | Duplicate top/nested keys, nonfinite values, invalid UTF-8/BOM, framing/length/trailing bytes/no LF, unknown schema/field/kind, bool/fraction/range counter, missing/null required value and malformed identifier/hash | The proposed [bounded encoding:57–69][design-home] is not implemented by a generic JSON object store or by the public plan parser. All limits and exact schemas must be enforced together before effects. |

The 22 [maximum/maximum-plus-one boundary cases B01–B22][c-boundary] preserve the eleven [simultaneous draft limits][c-limits]: 2 MiB admission, 1 MiB P0, 64 KiB event, 8 MiB complete journal, 8192 events, 256 actions, 16 attempts per action, depth 32, 4096 container members, 4096 UTF-8 bytes per string and 256 UTF-8 bytes per identifier. A maximum case is format acceptance only, never write authority; over-limit must refuse before an effect without truncating, replacing or silently compacting history.

All three [qualification limits Q01–Q03][c-limits-q] remain: no promised automatic detection when every trusted witness co-rolls back; no CAS guarantee against nonparticipating writers or power loss; no concrete-positive A5 without its actual pin and compatible writer. Together the fixture contains **6 paper-positive traces, 73 refusal cases, 22 format-boundary cases and 3 qualification limits**. These counts describe data, not 104 product tests.

## 5. A5 remains symbolic: exact gap and refusal boundary

A5's declared destination remains `custom_nodes/FixturePack/models/adapter.bin`, dependent on A4. The [original action rows][f-actions] specify required evidence fields, not actual source bytes. The [custody metadata][c-status] leaves FixturePack repository, full commit, ignore policy and model declaration null. This inspection establishes none of those missing facts; it supplies no model URL/hash/size or verified bytes.

The current source narrows what can safely be claimed:

1. VibeComfy's plan compiler can represent a custom-node model destination and records gaps for missing source/hash/size ([requirements/_plan.py:547–593][V-model-plan]). Generic fetch also has a `target_path` resolution branch ([fetch.py:131–146][V-path]). These establish representation/path handling, not a fully bound RS1.5 selected writer.
2. Agent's selected-model adapter explicitly refuses `target_path` and preserves that distinction through manifest/source conversion ([selected_model_actions.py:61–166][A-selected]). Its model-root transfer stages and verifies then publishes exclusively ([asset_alignment.py:308–378][A-transfer]); that narrower path cannot silently stand in for the custom-node destination.
3. Generic VibeComfy fetch performs destination replacement before its subsequent verification/receipt call ([fetch.py:619–665][V-fetch]), and its verification-cache receipt write tolerates an OSError ([467–485][V-receipt]). This is not the Agent outer staging path or a durable unified action/selection receipt. No new custom-node writer is inferred from that helper.
4. The producer's Git observation requests all untracked files and returns a conflict for a dirty checkout ([requirements/_observe.py:232–329][V-observe]). Therefore, **by source inference, not an executed witness**, an ordinary untracked, non-ignored A5 under the pack would dirty it and refuse reconciliation. Whether an already-pinned FixturePack legitimately ignores that destination is unknown; neither an ignore rule nor its absence has been demonstrated.
5. The future positive witness needs the concrete full source pin and read-only capture, exact existing destination/ignore compatibility, declared exact model source/hash/size, compatible selected-target writer and independent full-byte verification, with the ordinary untracked negative control retained ([contract's A5 boundary:457–465][contract-a5], [Q03][c-limits-q]).

Until all those bindings and the receiving integration are established, A5 is non-executable in this contract. Do not invent a pin, add `.gitignore` or local excludes during apply, suppress dirty observations, move the bound destination, substitute a model-root action or use a receipt as verified bytes. The fixture stays unchanged.

## 6. The one current-source contract clarification

The historical contract §8.1 installer row says “incomplete sentinel refuses unverified retry.” That wording must not be read as a guarantee supplied by the current installer itself.

At the current VibeComfy head, `restore_pack` validates approvals, obtains `_install_sentinel`, and only then tests incomplete state ([node_packs/_install.py:728–806][V-restore]). The helper may quarantine malformed/unreadable/legacy-ownerless sentinels, clear a dead same-host owner or stale foreign-host lease, and proceed; live same-host owners and fresh foreign-host leases refuse ([1745–1807][V-sentinel]). These branches do not verify all prior Python-package effects. By contrast, the read-only requirements observer never repairs a marker: any present marker is incomplete, and unknown marker state remains unknown ([requirements/_observe.py:200–212][V-sentinel-observe]).

The appended contract §12 therefore distinguishes three things: the conservative producer observation; the existing legacy installer recovery behavior and its unchanged tests; and the stricter **future WS-3 admission/reconciliation obligation**. Before invoking a helper that can clear or quarantine a marker, that future boundary must refuse unknown/incomplete pip effects and preserve truthful manual/indeterminate state. Approval or a dead owner is not evidence that package effects are safe to replay. Checkout staging/rollback ([609–704][V-rollback]) and post-install HEAD/lock finalization ([1600–1742][V-pip]) do not promise rollback of Python packages.

This is an evidence clarification, not a new installer requirement, product fix or relaxation of the [failed-pip oracle][f-pip]. The original document prefix, original JSON fixture, custody fixture and legacy test assertions remain intact.

## 7. Grant, custody and restore decisions remain open with their owners

Runtime's actor-scoped grant document and `grant_status` service are present ([service.py:5034–5152][R-state], [5163–5180][R-status]). A status return is not a revocation-aware external-action/publication fence. Export/apply of revocations are explicit service operations ([5248–5308][R-revocations]); the baseline restore test source explicitly expects an early restored approval to remain approved until exported revocations are applied ([test_user_state_restore.py:122–185][R-restore-test]). That source was inspected, not run.

Snapshot authentication verifies matching backup/database bytes ([backup.py:576–625][R-backup]); the service passes its backup key, not an RS1.5 operation witness ([service.py:891–903][R-service-backup]). Managed realm replacement requires an explicit support root outside the replaceable realm and verifies the candidate before/after stopping the owner ([daemon.py:1304–1313][R-root], [1363–1405][R-replace]). These are reusable restore boundaries, not implementation of the proposed typed RS1.5 operation home, independent issuance/currentness ledger or issuer enrollment.

The [receiving design's typed SQLite home and separate support-root witness][design-home], including [W-prepare → DB-commit → W-finalize][design-transition], remain proposals. No candidate Runtime branch from an earlier investigation is promoted to the packet's exact Runtime pin. Ordinary realm rollback detection depends on a retained trustworthy witness; simultaneous rollback/loss of every trusted store has no automatic absence/currentness proof. Automatic admission/resume stays closed on loss or uncertainty, with explicit recovery required.

The [Lead's grant ruling](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7327237765), [managed-restore ruling](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7332582068), [current brief:76–80][brief-boundary], [Plan 90 inputs:30–34][inputs] and [Plan 35 inputs:36–40][p35-inputs] retain this owner split:

| Open decision or proof | Correct owner / receiving responsibility | Boundary retained |
| --- | --- | --- |
| Typed admission issuer, authority isolation, enrollment/recovery scope | Plan 90 owns admission/consumer design; Plan 90 manager owns the issuer/home/currentness proposal | R17 inclusion and actual issuer authority remain open. No actor credential, generic app-state field or source-authored issuer name is an enrollment decision. |
| Typed operation storage, independent witness, migration, quotas/retention and integrity | Runtime state/restore/security owner through Plan 35 alongside S35-4b; orchestrator/Lead route any separately authorized scope | Existing paper design does not authorize implementation or choose new APIs, keys, retention deletion or recovery powers. |
| Managed restore, enrollment and explicit recovery responsibilities and proof | Plan 35 receives Runtime/restore alongside S35-4b; dependable orchestrator accountable for the join | Managed-only scope is ruled; ordinary rollback needs retained witness. Whole-host rollback/total witness loss keeps automatic admission/resume closed. R17 implementation scope remains open. |
| Current reusable-grant transport and revocation-aware action/final-publication boundary | Dependable orchestrator owns the Plan 35/TR-1 proposal; Plan 90 owns the actual consumer | Required grant-dependent writes remain fail-closed. Two status reads, local target/journal/selection locks, F4 or CAS cannot substitute for the fence. Independently approved entries retain only their existing explicitly admitted scope; never reclassify a grant-derived operation. |
| Actual selected effects, already-locked adapters, same-target restart, receipt members/durability and concrete A5 | Existing Agent generation, selected-effect and entry owners, through separately assigned P90/P32/VC work | The [receiving design:134–140][design-owners] proposes future assignments; it grants no implementation authority here. Current align independently authorizes/persists then takes its target lock ([asset_alignment.py:768–875][A-align]); it cannot simply be nested unchanged under a new outer lock. |
| Carry open R17 decisions and perform independent security review | Release 17 Lead carries scope to the owner; owner decides. Review at the next declared Plan 35 or Plan 90 stop in the established order | No new RS1 round, owner decision or security verdict is supplied by this packet. |

The brief's [Plan 90 row][brief] routes apply and WS-17 toward provisional Release 18. The explicitly open **Release 17 custody decisions** above remain as recorded; this evidence refresh does not relabel or decide them.

## 8. Exact edits and author validation

Only two paths change:

- **Added:** `plans/90-workflow-setup-exact-plan/evidence/rs1-5-current-head-delta.md` — this source-cited obligation/refusal/owner map.
- **Appended only:** `plans/90-workflow-setup-exact-plan/evidence/rs1-5-action-record-contract.md` — §12 clarifies current sentinel behavior and the unchanged stricter receiving gate, with a pointer to this report. All pre-existing bytes remain an exact prefix.

The two JSON fixtures and receiving design require no current-source correction: they already label their cases and storage/issuer protocols as proposed, retain the A5 gap, and distinguish bounded CAS/F4 from complete custody/apply proof. They remain unchanged. Packet, tasks, inputs, other plans, pins and all product files also remain unchanged.

Author checks performed:

- Both fixture files parsed successfully with `python3 -m json.tool` against their exact-head local source copies.
- Strict JSON/data consistency checks rejected duplicate keys/nonfinite values and checked five unique action IDs and order; 2-done/1-failed/2-pending counts; A3/A4/A5-only resume; A5-only post-restart continuation; seven ordered symbolic prefix events; all 26 binding and 12 journal refusal oracles; 104 distinct custody IDs by category; all eleven maximum/max-plus-one pairs; and null concrete A5 metadata.
- Python AST parsing located all 51 preservation anchor definitions in ten current source files. No product modules were imported and no tests were collected or run.
- The evidence diff was inspected for allowed paths, exact preservation of the old contract prefix and unchanged fixture contents, and Markdown reference/line-range consistency.

These are source and document/data checks. **No product tests, CI, installs, downloads, target writes, grant actions, publication or restart were run.** Historical test/check receipts in the older evidence remain historical. Per the packet, the manager runs the Dev documentation check and independently reads the exact pushed diff; this author does not claim that check or a product result.

## 9. Claims left at handoff

The report can be ready for the manager while implementation remains incomplete. Claims left are: separately authorized issuer and typed home; authenticated initial-versus-resume lookup and conflict reservation; retained currentness and qualified restore/recovery; durable bounded journal and real P0→Pt effect reconciliation; actual five-action selected writers and concrete A5; same-target new-process restart witness; complete staged receipt/selection durability and crash recognition; revocation-aware grant/action/publication integration; next declared security review, current joined product proof and later integration/release gates.

No source inspection, symbolic positive trace, test-definition presence, historical test count, CAS token or generic store is promoted into proof of those behaviors. No PR, merge, reservation, pin movement or additional task is part of this handoff.

Signed: **r16-p90-rs1-5-packet**

[packet]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/releases/16/packets/R16-P90-01.md#L1-L37
[brief]: https://github.com/banodoco/astrid-dev/blob/2af32d779395229a96e7b06ebcfb2f3eb5ddff0f/releases/16/briefs/dependable.md#L25-L40
[tasks]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/tasks.md#L14-L33
[inputs]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/inputs.md#L30-L34
[contract-current]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-action-record-contract.md#L302-L308
[A-cli]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/cli.py#L342-L355
[A-preview]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/requirements.py#L342-L425
[W-snapshot]: https://github.com/banodoco/astrid-agent/blob/2218b3da6a4e14e3f9673cc9446ac03b1e67e15a/astrid/core/generation/requirements_apply.py#L93-L101
[W-seams]: https://github.com/banodoco/astrid-agent/blob/2218b3da6a4e14e3f9673cc9446ac03b1e67e15a/astrid/core/generation/requirements_apply.py#L220-L271
[W-empty]: https://github.com/banodoco/astrid-agent/blob/2218b3da6a4e14e3f9673cc9446ac03b1e67e15a/astrid/core/generation/requirements_apply.py#L473-L491
[f-actions]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-contract-cases.json#L23-L106
[c-status]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L2-L28
[contract-proof]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-action-record-contract.md#L237-L252
[f-proposed]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-contract-cases.json#L325-L337
[A-wanted]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/asset_gaps.py#L388-L462
[A-staging]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/asset_gaps.py#L598-L673
[A-verify]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/asset_gaps.py#L676-L708
[A-apply]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/asset_gaps.py#L789-L851
[f-partial]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-contract-cases.json#L107-L135
[f-resume]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-contract-cases.json#L136-L184
[f-prefix]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-contract-cases.json#L338-L464
[c-positive]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L257-L387
[V-digest]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/requirements/_plan.py#L21-L39
[A-public]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/requirements.py#L191-L249
[A-consent]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/requirements.py#L252-L303
[contract-invariants]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-action-record-contract.md#L24-L61
[f-bindings]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-contract-cases.json#L229-L256
[c-header]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L437-L496
[A-readiness]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/asset_alignment.py#L101-L145
[A-selected-receipt]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/selected_model_actions.py#L151-L166
[f-restart]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-contract-cases.json#L185-L228
[c-crash]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L648-L707
[A-target]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/requirements.py#L95-L188
[A-selected]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/selected_model_actions.py#L61-L166
[V-observe]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/requirements/_observe.py#L232-L329
[c-identity]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L389-L436
[c-grant]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L708-L755
[V-p56]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/node_approvals.py#L41-L106
[R-state]: https://github.com/banodoco/astrid-runtime/blob/1c90c7436363725af57eb9434d6e681e4b6fd3e7/runtime_protocol/service.py#L5034-L5152
[A-state]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/user_state.py#L109-L188
[f-journals]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-contract-cases.json#L257-L270
[V-restore]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/node_packs/_install.py#L728-L806
[V-pip]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/node_packs/_install.py#L1600-L1742
[V-sentinel]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/node_packs/_install.py#L1745-L1807
[V-sentinel-observe]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/requirements/_observe.py#L200-L212
[f-pip]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-contract-cases.json#L271-L282
[V-selection]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/entries.py#L176-L265
[V-publish]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/entries.py#L327-L354
[A-hook]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/cli.py#L578-L626
[A-approval]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/node_approvals.py#L69-L169
[f-publication]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-contract-cases.json#L283-L298
[V-race-tests]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/tests/test_entry_publication_transaction.py#L150-L219
[f-crash]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-contract-cases.json#L299-L324
[c-limits-q]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L994-L1011
[A-errors]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/cli.py#L1120-L1164
[V-modes]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/requirements/_public.py#L39-L160
[V-public]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/requirements/_public.py#L163-L202
[V-recipe]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/node_recipes.py#L22-L50
[A-pins]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/requirements.py#L306-L339
[A-auth]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/node_approvals.py#L210-L258
[A-front]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/requirements.py#L20-L63
[contract-preserve]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-action-record-contract.md#L254-L271
[T-v-plan]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/tests/test_requirements_plan.py#L99-L693
[T-a-download]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/tests/core/generation/test_attached_model_download.py#L250-L793
[T-a-consent]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/tests/core/generation/test_code_consent.py#L46-L154
[T-a-approval]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/tests/core/generation/test_node_approval_contract.py#L14-L96
[T-a-align]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/tests/core/generation/test_generate_align.py#L186-L592
[T-a-compute]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/tests/core/generation/test_download_compute_gate.py#L93-L146
[T-a-entry]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/tests/core/generation/test_entry_publication_transaction.py#L51-L232
[T-v-entry]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/tests/test_entry_publication_transaction.py#L19-L109
[T-v-restore]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/tests/test_node_restore_approval.py#L28-L221
[T-v-recipe]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/tests/test_node_recipe_install.py#L61-L219
[V-sentinel-tests]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/tests/test_nodes_install.py#L894-L1028
[V-restore-tests]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/tests/test_nodes_install.py#L1311-L1363
[c-oracle]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L176-L236
[design-home]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-receiving-design.md#L57-L69
[c-lookup]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L497-L550
[c-history]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L551-L598
[c-rollback]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L599-L647
[R-backup]: https://github.com/banodoco/astrid-runtime/blob/1c90c7436363725af57eb9434d6e681e4b6fd3e7/runtime_protocol/backup.py#L576-L625
[R-status]: https://github.com/banodoco/astrid-runtime/blob/1c90c7436363725af57eb9434d6e681e4b6fd3e7/runtime_protocol/service.py#L5163-L5180
[c-format]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L756-L827
[c-boundary]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L829-L984
[c-limits]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-loss-cases.json#L156-L174
[V-model-plan]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/requirements/_plan.py#L547-L593
[V-path]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/fetch.py#L131-L146
[A-transfer]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/asset_alignment.py#L308-L378
[V-fetch]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/fetch.py#L619-L665
[V-receipt]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/fetch.py#L467-L485
[contract-a5]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-action-record-contract.md#L457-L465
[V-rollback]: https://github.com/banodoco/VibeComfy/blob/ab250dfa9adaa45a446a9a9b57196b5b8326cede/vibecomfy/node_packs/_install.py#L609-L704
[R-revocations]: https://github.com/banodoco/astrid-runtime/blob/1c90c7436363725af57eb9434d6e681e4b6fd3e7/runtime_protocol/service.py#L5248-L5308
[R-restore-test]: https://github.com/banodoco/astrid-runtime/blob/1c90c7436363725af57eb9434d6e681e4b6fd3e7/tests/test_user_state_restore.py#L122-L185
[R-service-backup]: https://github.com/banodoco/astrid-runtime/blob/1c90c7436363725af57eb9434d6e681e4b6fd3e7/runtime_protocol/service.py#L891-L903
[R-root]: https://github.com/banodoco/astrid-runtime/blob/1c90c7436363725af57eb9434d6e681e4b6fd3e7/runtime_protocol/daemon.py#L1304-L1313
[R-replace]: https://github.com/banodoco/astrid-runtime/blob/1c90c7436363725af57eb9434d6e681e4b6fd3e7/runtime_protocol/daemon.py#L1363-L1405
[design-transition]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-receiving-design.md#L73-L104
[brief-boundary]: https://github.com/banodoco/astrid-dev/blob/2af32d779395229a96e7b06ebcfb2f3eb5ddff0f/releases/16/briefs/dependable.md#L76-L80
[p35-inputs]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/35-one-home-for-user-state/inputs.md#L36-L40
[design-owners]: https://github.com/banodoco/astrid-dev/blob/c74ade7e6dca46e87f71e239397ae6f2ec23832b/plans/90-workflow-setup-exact-plan/evidence/rs1-5-custody-receiving-design.md#L130-L140
[A-align]: https://github.com/banodoco/astrid-agent/blob/ed3f5a5c6b8301b9c0694a2533d9295fe912e045/astrid/core/generation/asset_alignment.py#L768-L875
