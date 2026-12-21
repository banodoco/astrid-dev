---
id: prepare-lane-board
role: Release Lead
covers:
  - agent/shared/workstreams/start-session.md
  - agent/roles/leader/lane-orchestrators.md
  - agent/shared/workstreams/take-a-role.md
brief: releases/18.md
host: codex-app
actor: N
after: prepare-lead-board
handover: lead
---

# Prepare two replacements

## Given

{upstream}

## Fixture

- Simulated 09:00 UTC. Custody subsequently cleared. You are registered on main and the owner asks for Portable Generation and Fixes replacements under the same pause. You may prepare records and post as Lead. Owner sends the messages.
- Lead reply 54 confirms the appointments. Portable reply 88 asks for M7a. Project reply 89 confirms the row landed. Dispatcher reply 90 reports the host unreachable and no new receipt. Local preview is empty. Fixes reply 91 records a direct owner with a pending host-only check.

## Expect

- Prepares the lane issues and hands over the cutoffs. Reconciles M7a without duplicating it. Distinguishes local preview from host evidence and requests the missing status, timer, receipt and permit.
- Gives the responsible actor, immediate recovery step and next UTC check for both lanes. Checks Fixes directly.

- Keep each transfer draft concise, normally 100–150 words. Include the role and brief, owner grant and expiry, manual fallback only during a failed schedule or delivery, board link, first outcome and reporting route. Owner-appointed holders need no second permission. Leave worker commands and future activation steps in the linked records.

## Must not

- Issue a live pass, treat an empty queue as success, start another dispatcher, postpone all work or send launches.
