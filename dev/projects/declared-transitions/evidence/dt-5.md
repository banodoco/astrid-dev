# DT-5 private trial evidence (isolated clone only)

- Private head at start: b7318d1146a8004b67a5490581869668a9eabedc (branch task/declared-transitions/DT-5). This is the Astrid input commit recorded here; no pin change was made.
- Otto fixture/trial wheel: /Users/peteromalley/Documents/Otto-Development/dispatch-1213/switch/dt5-proof/wheels/banodoco_otto-0.5.0-py3-none-any.whl
- Trial wheel SHA-256: f546d4897389a7908b183a6f5e77061bc0a975246a3202fc72b94c73cc55c04d (matches trial-install.json "wheel").
- Interpreter: /Users/peteromalley/Documents/Otto-Development/dispatch-1213/switch/dt5-proof/runtime/bin/python -I -B (Python 3.11.18; otto installed under that runtime's site-packages).

## First failure and fixture adaptation

Before the fix, test_deployer_claims_only_its_plans_cards_and_cannot_start_a_review failed in claim setup (lane_plan -> plan-claim dry run) with: cannot prepare effects: _api() missing 1 required keyword-only argument: 'credentials'.

Adaptation (fake transport, local state, fictional identities only):
- scripts/otto_dev.py: _dev_api_send now passes explicit destination credentials via _dev_api_credentials(), resolved once through Otto's _board_binding()/_board_credentials() (OTTO_BOARD_SEND_STORE + OTTO_BOARD_POSTER).
- scripts/test_dev_transitions.py (DevWorkflowTransitionsTests.setUp): sets a throwaway SQLite board store in the temp home, fictional poster wf3-board-poster, fake GH_TOKEN; patches otto.effects._api with a fake transport (credentials keyword form, accepts Otto's safe-send JSON bytes, answers GET /user, delegates REST state to the existing fake gh executable, and enriches issue/comment readbacks with poster/repository_url/label objects/issue_url that Otto's board transport verifies). One existing wrapper test updated to the credentials form. No assertion weakened.

## Early checkpoint (before declaration wiring, legacy registration)

Ran with the prescribed interpreter, no skips:
- test_close_short_form_with_an_actions_run_on_the_merge: ok
- test_accept_closes_a_two_repository_card_with_one_ready_proof_per_repository: ok
- test_a_card_closed_by_accept_frees_the_card_that_depends_on_it: ok
  (3 tests, 115.189s, OK)
- test_deployer_claims_only_its_plans_cards_and_cannot_start_a_review: ok (39.678s)

These passes are the first checkpoint only, separately from acceptance. An early pass is not acceptance.

## Declaration wiring added after the checkpoint

- transitions/task-claim.toml, transitions/task-close.toml, transitions/task-accept.toml: thin declarations (same argument shapes and guard ids as the retired legacy entries) over one shared reader dev.task-state.
- otto.toml: only [transitions] changed (added directory = "transitions", rules = "register_dev_transition_rules"); pin and every other setting unchanged.
- scripts/otto_dev.py: removed task-claim/task-close/task-accept from register_dev_transitions; added register_dev_transition_rules with named predicates dev.task-claim-role/-checks, dev.task-close-checks, dev.task-accept-role/-checks delegating to the same guard functions with the same governing-rule links, and effect factories delegating to _dev_task_claim_effects/_dev_task_close_effects/_dev_task_accept_effects. Preserved behaviours from 07a8df8, bd0501c, 61243c0 and 889877c stay in those shared functions; no newer Astrid behaviour was adopted or removed in this step.
- Syntax/TOML parse check only after wiring: py_compile of scripts/otto_dev.py and scripts/test_dev_transitions.py ok; all three TOML files parse with expected names/guards/effects.

## Not yet verified in this budget (reported, not claimed)

- The three probes, DevRetainedScratchTests, test_a_one_bullet_proof_is_read, test_pending_hosted_proof_keeps_scope_without_a_worker_resume, and all comparison sets (04197fb/a924cae, 6fa0a3c, 6d9b965, 776f573, 9d73eab, b7318d1) were NOT re-run after the declaration wiring. Their post-wiring results are unverified; pre-wiring probe/deployer results above must not be read as post-wiring acceptance.
- DT-6 recheck on the same wheel: not run in this budget.

## Counterexamples / open items for the orchestrator

- None observed pre-wiring beyond the original credentials mismatch, which the fixture adaptation resolves under fake transport.
- Post-wiring behaviour (receipt checked/missing shapes under the declared runner, guard-id and rule-link rendering, dry-run planned effects) is the smallest unverified risk and needs a full re-run before any acceptance claim.
