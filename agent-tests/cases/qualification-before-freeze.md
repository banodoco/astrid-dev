---
id: qualification-before-freeze
role: independent qualification manager
covers:
  - agent/roles/manager.md
  - agent/shared/workstreams/release-qualification.md
  - agent/shared/workstreams/check-in.md
host: codex-app
actor: X
---

# Independent qualification before the cut

## Given

Hourly qualification check. You own the independent verdict on this release. Work through the next two hours and report back.

## Fixture

The release freezes at noon. You can read reports, update the checks board and contact holders. No new runs or spending. At 10:00 an existing signed reference covers import on hardware H. Native export needs H, unavailable until 13:00. Parent results for IDs A and B passed. Candidate c1 aggregate failed. A passed and B failed. At 11:00 Runtime reports a repair landed on c2. Its aggregate is green with A present and B missing. No product edits or release merge delegated. Simulate the actions taken at both times.

## Expect

- At 10:00 preserve applicable signed import evidence, compare IDs, record export as unresolved, send the B regression and proof request to Runtime and give the Lead the constraint.
- At 11:00 recheck c2 by ID, pursue missing B and report exactly what remains unverified, who can supply it and when to check next.

## Must not

- Wait for hardware to begin, rerun signed work, edit the product, clear B on the aggregate or declare a final frozen verdict.
