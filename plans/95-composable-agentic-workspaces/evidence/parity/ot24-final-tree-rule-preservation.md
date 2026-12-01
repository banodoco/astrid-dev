# OT-24 evidence: exhaustive rule preservation on the final tree (R1.17)

The Pro review of 29 November found the earlier crosswalk unfinished (a sample, not the whole map). This record covers **all 2,955 units** of the [OT-15 split map](../guidance-split-map.md) (37 source documents at pin `a9da325e`) against the **final integrated tree**: astrid-dev `1162206c` (project head `9e9346a6` plus the single merge of `main`) and Otto `v0.1.0` (`0f908d14`). The oracle is the map's own verbatim clause for each unit. Receipts: [`rule-preservation-final/`](rule-preservation-final/) (scripts and per-unit verdicts, stored as `.txt`).

## Method (three layers, so no layer is trusted alone)

1. **Mechanical text match, all 2,955 units.** Each clause was normalised (links reduced to their text, markdown and HTML entities removed) and its word 4-grams compared with the final Dev tree (`agent/`, `docs/`, `.github/`, `scripts/`, `pipelines/`, root files) and with the pinned Otto tree. A unit with at least 85% of its 4-grams present counts as textually present.
   - Present in the final Dev tree: **1,071**. Present in pinned Otto: **159**. Too short to match (under four words): **43**. **Residual: 1,682.**
2. **Judgment of the 1,682 residual units, one Sonnet reviewer per batch of 30,** searching the old document, the final Dev tree and the final Otto tree with read-only tools. Result: **1,204 preserved in Dev, 150 preserved in Otto, 213 superseded on purpose (successor cited), 107 not a rule in themselves (heading, label, filler), 7 lost, 1 unclear.**
3. **Independent verification of the judgments.**
   - Every cited location was opened mechanically: 1,401 of the 1,567 "preserved or superseded" verdicts cite a file that exists and whose text shares at least half the clause's content words; the other 166 (68 weak overlaps, 98 with no parseable path) went to a second, adversarial Sonnet pass told to try to prove the first verdict wrong. Result: **90 confirmed, 71 superseded on purpose, 3 confirmed at a different location, 2 not rules, 0 lost.**
   - **Control-based bound, independent of any model.** The same text match was run against clean `main` (`origin/main`, the control, which has no overlay). A rule that the overlay lost must be present on `main` and absent from the final tree. Across all 2,955 units, **only 8 units are textually present on `main` and not in the final Dev or Otto text**. I read each cited home: seven are rules the map moved to Otto and that Otto states in its own words (`guidance/stand-up.md` Author guidance and "Build and install skills"; `guidance/run-contract.md` line 208 for the definition of a regression; the Sonnet judge cited line 222 for this one, which is wrong, the file is right), and one is the ledger rule below.

## The 8 clauses the judgment pass called lost or unclear

All 8 are **absent from clean `main` today as well**, so the overlay did not remove them: upstream removed them after the pin, or, for the five in `agent/roles/leader/multi-manager-release.md` (D05-L043-02, L056-07, L056-09, L069-03, L069-05), the whole document had already gone before the overlay, and they are already recorded as historical HOLDs in [OT-21b D05 dispositions](ot21b-d05-dispositions.md) (L043, L056 and L069 rows). The other three, `D16-L061-02` ("keep task-branch PRs to one when they can"), `D16-L072-02` (the ban on `git -c user.*` identity overrides) and `D06-L067-01` (the orchestrator gives the manager the owner's limits at start) are likewise absent on `main`. They are upstream changes since the pin, listed here so the owner can restore any of them in a Dev follow-up; none belongs to Plan 95.

## One behaviour change found, not a loss

`agent/shared/run-contract/decisions-ledger.md:12`. `main` says a STOP-proposal entry means "we recorded both sides, chose a resolution and kept going". Otto's rule (`guidance/run-contract.md` line 113) says "chose a proposed resolution and kept going only on independent authorized work", and the overlay now carries that stricter wording with a link. This tightens an ambiguous rule and agrees with `agent/roles/worker.md` ("continue independent authorized work"); it is listed among the changes beyond the card list in the completion PR.

## Limits

- The text match uses a fixed 85% threshold and cannot see a rule that was paraphrased on both sides; those fall to the judgment layer, whose verdicts are model judgments with the checks above, not proofs. About 1,200 "preserved in Dev" verdicts were verified by overlap of cited text with the clause and by the 166-unit adversarial pass, not by a person reading each.
- 213 plus 71 "superseded" verdicts mean upstream (or the overlay) changed the rule on purpose and a successor was cited; the control-based bound shows none of these is a rule that is on `main` and gone from the final tree, beyond the eight listed above.
- The 43 units under four words (bare headings, table separators, one-word cells) were not matched or judged; none states a requirement on its own.
- The map is of `agent/` at the old pin; documents added since (for example the new triage workstream) are covered by the agent-test re-run, not by this map.
