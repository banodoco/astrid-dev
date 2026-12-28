# R18-TAGS — fill-by-tag verification (read-only, $0 CPU)

Verification run by `timeline-integration-orchestrator` under the Release 19 Lead DECISION
`R19-TI-PLAN126-RECEIVING-CUT-AND-ORDER` (`#4076/8131811708`).

- **Code base under test:** `banodoco/astrid-agent:release/19/plan-126` @ `0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64`
  (carries TS-22 fill-by-tag: `astrid/core/generation/templates.py`, `_TAG` selector + `fill(document, assignments, shot)`).
- **Loader:** `astrid.core.generation.templates.fill`.
- **Donor data:** `banodoco/astrid-marketing@05977c50e5e1b52f98688f04c5cd28ae77934778`
  `projects/into-the-minkhole/shots/` (26 files).

## Result

| Case | Filled | Refused |
| --- | --- | --- |
| Tagged donor (all built-in `use` tags present) | **21 / 21** | 0 |
| Untagged donor (`inputs: []`) | 1 (`h3:source-free`) | **20 / 21**, each naming the tag + hole |
| Real Minkhole donor `@05977c5` (old `inputs` dict shape, 0 tags) | 0 | every tagged recipe: `missing tagged input (convert the shot plan first)` |

- **Positive path proven:** every installed H3 recipe fills when its tagged inputs exist.
- **Refusal path proven:** an untagged/missing input stops and names the tag and the hole.
- **Gap is data, not code:** the owner's Minkhole plans are still the old `inputs` dict shape with
  **0 `use` tags**, so the plan.md Completion line "Every installed H3 recipe fills from a Minkhole plan
  by tag" stays unmet until the owner's data write converts the plans to the new `inputs` list and tags them.

Reproduce: `python3 fill-by-tag-verification.py` from an astrid-agent checkout at `0c00e8ff`.

## Conversion rehearsal (the missing half)

[`REHEARSAL.md`](REHEARSAL.md) rehearses the owner-gated data write itself, on **disposable copies**
(`conversion-rehearsal.json`, `conversion-rehearsal.py`). It converts the 24 real Minkhole shot plans to
the TS-20 input list, fills every recipe each shot names by tag, and lists the entries whose tag is a
semantic choice for the owner. Result: 45 fill calls — **25 filled / 20 refused** (each naming tag + hole);
**44 of 48 entries are ambiguous** and need the owner's editorial decision; **24** files carry `plan.inputs`.
No git remote was written and the source tree is byte-identical. See the
[orchestrator's handoff](https://github.com/banodoco/astrid-dev/issues/4076) for the Motion response and the
outstanding owner approval.
