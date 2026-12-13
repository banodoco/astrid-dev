# Plan 127 sense check

Reviewer: Astra, read-only. Reshaped plan sense-checked at `641978e2`; the HOLD's fixes were re-checked at `625dbe5b`, `fece957d` and `ba2c1386d4a0afa4288207d6718b691df0a08c31` (ACCEPT WITH CHANGES). Earlier passes on the superseded deployer-script draft are not carried.

## Verdict on 641978e2

At `641978e2`, actor authority and scope are substantially answered. DP-1 names who can act, the orchestrator owns failed checks and repeat chat deaths, and the plan uses general task commands. Eligibility and proof coverage need small corrections. Four blocking cases remain in claims, capacity and recovery. References to `tasks.md` and `plan.md` below are under `plans/127-task-deployer/`.

1. **Blocking — two authorized actors can claim one card.** DP-1 permits both deployer and orchestrator to claim. DP-3 reads unpublished reservations in `ready`, but ordinary `claim` checks the checkout’s Progress cell and posts a marker specific to the holder. Two checkouts can therefore reserve the same card for different holders before either progress PR merges. Serialize claims per card or designate one claimant with an explicit takeover. Prove that two overlapping claims produce one winner. (`tasks.md:11`, `tasks.md:13`, `scripts/otto_dev.py:1937`, `scripts/otto_dev.py:2069`)

2. **Blocking — a full lane can strand every reply.** A BLOCKED writer already counts toward six. DP-3 applies `cap − open writers` to all waiting resumes. With six blocked writers and six orchestrator replies, it admits zero deliveries. Deliver replies to counted holders even at capacity. Charge a slot when restarting a proof-stopped holder, and reconcile a browser delivery interrupted before its ACK before admitting another writer. (`tasks.md:13`, `agent/roles/dispatcher.md:31`, `agent/roles/dispatcher/chatgpt.md:31–35`)

3. **Blocking — release has no matching recovery record in `ready`.** DP-3 treats an unpublished RESERVATION as current. DP-4 clears Progress and posts a reason and head, but DP-3 specifies no release event that cancels that reservation. A claim and failed-start release before the same progress PR can leave `main` showing an open card and the board still charging a slot. Link the release to its reservation and test reconstruction from a fresh checkout. (`tasks.md:13–14`, `tasks.md:16`)

4. **Blocking — approval can free a live writer’s slot.** After reassignment, `--approved` can bypass the holder check on the former holder’s proof. If the branch tip is unchanged, acceptance can close the card while its replacement chat is working. Bind approval to the current reservation and require the current writer to stop before closing against an earlier proof. (`tasks.md:12–14`)

5. **Non-blocking — eligibility.** Explicitly exclude `READY (check by hand)` and two-repository cards from `--free`. The pilot already routes both to the orchestrator. (`tasks.md:13`, `scripts/otto_dev.py:2019`, `agent/roles/dispatcher/chatgpt.md:52`)

6. **Non-blocking — proofs.** Add the promised review-stop refusal to DP-2’s CLI proof and assert that the plan ref stays unchanged. (`plan.md:63`, `tasks.md:12`)

7. **Non-blocking — health.** Count the authorized deployer’s MERGED as an answer to its linked proof. DP-5 currently excludes the signer DP-1 introduces. (`tasks.md:11–12`, `tasks.md:15`)

**HOLD**
## Re-checks

### 625dbe5b

At `625dbe5b`, three fourth-pass blockers are settled in the plan. DP‑1 names one claimant and requires overlapping claims from fresh checkouts to produce one winner. DP‑4 links RELEASE to its RESERVATION, and DP‑3 tests recovery before the progress PR merges. DP‑2 limits `--approved` to the claims-left check and tests refusal of a former holder’s proof. (`plans/127-task-deployer/tasks.md:11–14`)

1. **Blocking — interrupted resume delivery.** DP‑3 correctly delivers all six blocked writers’ replies at capacity. For a proof-stopped writer, it says a pasted resume counts as open, but a crash between paste and ACK leaves the same board record as an undelivered resume. A fresh `task ready` cannot reconstruct the count. Require the deployer to reconcile outstanding deliveries against chat history before using `--free`, and test a restart with five other open writers and the sixth writer resumed but unacknowledged. The expected result is zero openings. (`plans/127-task-deployer/tasks.md:13`, `agent/roles/dispatcher/chatgpt.md:33–35`)

2. **Blocking — MERGED lacks the reservation link DP‑3 expects.** DP‑1 and DP‑3 look for a MERGED reply to the RESERVATION. Today’s close command posts MERGED with a READY-PROOF reference, and DP‑2 specifies no new reservation link. A fresh checkout can therefore retain a closed card’s reservation and charge its slot. Require acceptance to identify the reservation it closes, and test that `--held` drops it before the progress PR merges. (`scripts/otto_dev.py:2470–2476`, `plans/127-task-deployer/tasks.md:11–13`)

**HOLD**
### fece957d

1. **Settled — interrupted delivery.** DP‑3 requires the deployer to check chat history before `--free` and ACK an already-pasted RESUME. Its restart test requires zero openings with five other writers open and the sixth resume unacknowledged. (`plans/127-task-deployer/tasks.md:13`)

2. **Settled — reservation closure.** DP‑2 requires both `task accept` and `task close` to post MERGED as a reply to the reservation and name the READY-PROOF in the body. DP‑3 requires `--held` to drop an accepted card before its progress PR merges. (`plans/127-task-deployer/tasks.md:12–13`)

3. **New blocker — reconciliation bypasses the cap.** With six writers open and a seventh stopped at proof, a fresh RESUME for the seventh triggers “else paste and ACK” before `--free` runs. That starts a seventh writer. ACK deliveries confirmed in chat, leave confirmed-undelivered resumes queued, and paste only those `--free` admits. Test that the seventh resume stays queued at capacity and is delivered once a slot opens. (`plans/127-task-deployer/tasks.md:13`)

**HOLD**
### ba2c1386

1. **Item 3 settled.** DP‑3 requires an `admitted:` ACK before paste. Restart reconciliation handles only admitted resumes, so a seventh holder’s RESUME stays queued while six writers are open. The test explicitly checks that it remains unpasted until a slot opens. (`plans/127-task-deployer/tasks.md:13`)

2. **Non-blocking test gap.** The test’s final assertion stops at admission. Extend it through one paste and a `delivered:` ACK, then verify that `--free` still reports zero openings while the resumed writer is active. This checks the handoff from a reserved slot to an active writer. (`plans/127-task-deployer/tasks.md:13`)

No new blocking case found in the diff.

**ACCEPT WITH CHANGES**
## Outcomes

Every blocking finding was adopted into DP-1 to DP-3 (tasks.md). Non-blocking 5 to 7 of the first verdict and the last re-check's test gap were adopted.
