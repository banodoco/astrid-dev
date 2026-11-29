# Agent-test evidence for the Otto overlay and the final integration

Preserved on 29 November 2026 at the acting Lead's request (mailbox comment 7261933815). Raw actor reports, judge verdicts, prompts, the paired comparison, the runner scripts and the proof logs, so the run can be assessed independently. The summary and verdicts are in `agent-tests/runs/2026-11-29-z-otto-overlay-final-integration.md`. No secrets: the sources were scanned for token, key and bearer patterns first.

## Exact heads

| Run | Documents the actors read | Directory |
| --- | --- | --- |
| Round 1, candidate (26 existing cases) | `0951dbaf` (overlay merged with `main` at `634ed1af`) | `rounds/r1-candidate-0951dbaf/` |
| Round 1, three new `merge.md` cases | `0951dbaf` | `rounds/r1-new-merge-cases-0951dbaf/` |
| Control, same 26 cases on clean `main` | `634ed1af` | `rounds/control-clean-main-634ed1af/` |
| Delta, three cases the newer upstream docs touched | `0a13fb20` | `rounds/delta-0a13fb20/` |
| Round 2, failing cases on their own route | `0a13fb20` | `rounds/r2-own-route-0a13fb20/` |
| Round 3, four stale cases | `0a13fb20` | `rounds/r3-0a13fb20/` |
| Round 5, all 29 cases with the pinned Otto guidance readable by the actors | `851ffc38` (pushed head) | `rounds/r5-links-accessible-851ffc38/` |
| Round 6, the 13 cases invalidated by the case repairs and the template pointer, on their own routes, Otto guidance readable | `0f8af64c` | `rounds/r6-repaired-and-affected-0f8af64c/` |
| Pushed project head under assessment | `851ffc38`; then `0f8af64c` (case repairs and pointer) | proof in `proof/` (`851ffc38`) and `proof-fix-head-0f8af64c/` |

Between `0a13fb20` and `851ffc38` the covered documents (`agent/`, `docs/`, `templates/`, `releases/16/briefs/`) are byte-identical: `git diff --stat 0a13fb20 851ffc38 -- agent docs templates releases/16/briefs` prints nothing. `851ffc38` adds only the two reviewed test patches, three case files and the run sheet. Round 1 ran on the earlier head `0951dbaf`; upstream changed `agent/README.md`, `roles/manager/review.md`, `shared/pipeline.md`, the new `shared/workstreams/close-task.md`, the manager brief and the H3/dependable briefs between it and `0a13fb20`, which is why the delta and round 3 exist.

## Routes and inputs

- **Actors** ran as headless `claude -p` (CLI 2.1.332) with tools limited to `Read`, `Grep`, `Glob` and `--add-dir <checkout>`, from an empty working directory. They saw only the exported checkout (`agent-test checkout`: cases, run sheets and the golden path withheld) and the unchanged prompt printed by `agent-test prompt`. Models: round 1, control, delta and the new cases used `haiku` (route N). Round 2 and round 3 used the case's own route: `haiku` for N, `sonnet` for X, `opus` for S (`runner/run_round_r2.py`, `route_model`).
- **Judges** ran as separate headless `claude -p --model opus` sessions with the prompt printed by `agent-test judge`; no tool restriction was set, and in several cases a judge's file reads were refused (noted in `comparison.md.txt`). Judges never authored a change.
- **Chains** ran in order, each upstream report feeding `--upstream-report`; `h3-chat-unit` and `h3-orchestrator-proof-and-hold` returned `PROMPT-ERROR` because the upstream actor wrote no `handover` block for the recipient. See their `.report.md.txt` files.
- **Rounds 5 and 6** added, to the actor's stdin only, this note ahead of the unchanged prompt: that the documents' Otto links can be opened and that the pinned files are in the checkout at `<checkout>/_otto-pinned/guidance/<path>` (a `git archive` of `guidance/` at `bbe784cb`). Round 5 ran every case on `haiku` (comparable with round 1 and the control); round 6 ran each case on its own route (`haiku` N, `sonnet` X, `opus` S). In round 5, 12 of 29 actor reports mention the pinned Otto files; no judge attributed a miss to Otto guidance.
- **Limit of rounds 1 to 4:** the actors could not open the https Otto links, so those rounds cannot show what an agent that follows them does. Rounds 5 and 6 address that for the pinned head and the repaired head.

## Files

- **Raw model output** in `rounds/` is stored byte for byte with `.txt` appended (`<case>.report.md.txt`, `<case>.verdict.md.txt`, `<case>.prompt.txt`) so the repository's link checkers do not treat the actors' own links as repository documents.

- `comparison.md.txt`: the paired candidate-versus-control analysis.
- `runner/`: the exact runner scripts and case lists used (paths inside them are this container's).
- `proof-fix-head-0f8af64c/`: the proof matrix re-run on the head with the case repairs (888 tests OK, both Dev check modes, skills, Otto checks).
- `proof/`: logs of the last proof matrix on the pushed head `851ffc38` (`summary.txt`, `dev-check*.log`, `skills-*.log`, `otto-*.log`, `unit-suite.log` = 888 tests OK), `matrix.sh`, plus the two earlier full-suite logs (`first-full-suite-855tests-18-problems.log`, `second-full-suite-887tests-ok.log`). Logs of earlier matrix runs were overwritten by the last one.
- `triage/`: the two patches applied (`test-records-run-start-import.patch`, `run-start-registry-assertions.patch`) and the triage subagent's full re-run log.
- `MANIFEST.sha256`: SHA-256 of every file here except itself.
