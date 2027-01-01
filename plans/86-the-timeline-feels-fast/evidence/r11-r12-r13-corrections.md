# The `R` review's three corrections (round 1)

Source: the `R` review verdict on this plan's board, [`#5279` comment `8279053117`](https://github.com/banodoco/astrid-dev/issues/5279#issuecomment-8279053117)
(`plan86-R-verdict-20270101T1033Z`, reviewer `plan-86-reviewer`, `type: HOLD`; findings `R1.1`-`R1.3`,
whose rows sit directly below `R` in `tasks.md`).

## `R1.1` - TF-5 closed without the preview-click and zoom/scroll before/after it was assigned (blocking)

**The gap.** `TF-4.3` and `TF-4.7` both ended their `claims left:` by handing the D1 before/after
comparison to `TF-5`, and `TF-5`'s gate (`scripts/perf/tf5-fixtures.test.mjs`) measures only open,
quiet, seek, history-walk, edit and rig on its three fixtures - so the D1 `met?` table reported 3 of
the owner's 10 scenario lines, and Completion bullet 3 ("each shown by the same scenario before and
after") was unmet for the two costs those cards fixed.

**The correction.** Both scenarios were re-run on the landed astrid-app head
`cf0ca6aa9a4574084ee9c68c3d5a49e1c8d4a173` (`release/19/plan-86`), five runs each, on the TF-3/TF-5
venue (`focused-proof.yml`, GitHub-hosted `ubuntu-24.04`), and their manifests were written into
`measure/results.md`'s TF-5 section and its D1 table.

Raw evidence, merged on astrid-dev `main` in #6976 (merge `c669e1914fdcadb571fe41b0e7ec91c2931c23bf`,
1 Jan 2027 12:13 UTC):

| File | What it holds |
| --- | --- |
| `measure/raw/r11/r11-preview-click.out` | `node --test scripts/perf/tf22-preview-click.test.mjs`, 1 Jan 2027 11:27:27 -> 11:31:11 UTC: TAP 4 pass / 0 fail, `EXIT=0`, seeks at five kinds of point FIRST then REPEATED, and both falsifiability controls green ("a deliberately slowed seek reads slower", "two unchanged runs read the same") |
| `measure/raw/r11/r11-tf22-preview-click.json` | that run's per-kind manifest |
| `measure/raw/r11/r11-zoom-scroll.out` | the zoom/scroll run log |
| `measure/raw/r11/r11-tf2-zoom-scroll.json` | the zoom/scroll manifest: 5 runs, 10 React commits per zoom in/out, 1522 renders total, before 32 / mid 44.8 / after 32 |

## `R1.2` - name the seek instrument beside TF-5's "D1 met" verdict (non-blocking)

**The gap.** TF-5's seek figure is read from the App's own `data-current-time`, while D1 defines the
seek target against the probe's 100 ms poll, and neither the D1 `met?` column nor the `TF-5` cell
named the instrument - so the record carried a D1 pass read by a different instrument.

**The correction.** The instrument is now stated beside the figure, in `measure/results.md`'s TF-5
section and its shortfall paragraph, and in the `TF-5` row's `claims left:`. The finding's alternative
route (`N`: re-read the scene fixtures with the reference-picture probe) was not taken.

## `R1.3` - reconcile the run counts the record states for the heavy fixtures (non-blocking)

**The gap.** `measure/results.md` stated both "the six heavy fixtures were driven **once each**" and
"**five** of the six heavy fixtures were driven **once**, not the card's five" for the same gate, so a
reader could not tell how many heavy fixtures hold a single run.

**The correction.** The count is reconciled to what the gate command and `raw/tf5/heavy-1run.json`
already settle: all six heavy fixtures were driven **once** each, under the Lead's honest-close ruling
`R19-TI-86-TF5-HONEST-CLOSE-AND-R-PROCEED`, and only the two scene fixtures carry a five-run median.
The deviation is now also recorded where the promise is written - `plan.md`'s Completion bullet 1
carries its "**Deviation recorded:**" clause.

## What this pull request is

The record-correction pull request for `R1.1`-`R1.3`: plan-directory files only (`tasks.md`, `plan.md`
and this file). The measurements, their raw manifests and the `measure/results.md` rows they were
corrected into landed on `main` in #6976.
