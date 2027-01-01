# RF.1 fixtures

The proof ran on synthetic timelines (no owner media). The recorded RF.1 generator was
machine-local (`/root/codex/le4/fixture/`, `/root/codex/le4/run4/fixture/`;
[live-proof.md §"Sources and fixture"](../../../live-proof.md)) and is not in the repo. This
directory holds the repo-resident replacement, [`generate-fixtures.py`](generate-fixtures.py),
adapted from Plan 77's head-busy generator
([`generate.py`](../../../../77-saving-holds-on-a-heavy-timeline/evidence/2026-11-23-head-busy/generate.py)
— the same `Timeline.open(PROJECT, TIMELINE)` → `add_text` on four title tracks → one
`tl.commit` shape) and driven by the JSON specs here, which stay the single source of the
recorded counts.

| Fixture | Clips | Shots | Duration | Used for |
| --- | --- | --- | --- | --- |
| seed ([`moderate.json`](moderate.json) `.seed`) | 4 | 1 | 0.768 s | commit seed `RF1_SEED_TXN` |
| moderate ([`moderate.json`](moderate.json)) | 40 | 3 | ≈149.8 s | A.1/A.2/A.4/A.5 chat proof |
| heavy ([`heavy.json`](heavy.json)) | 136 | 8 | ≈479.8 s | A.3 heavy run ("heavy fixture first", `R1.8`) |

## Running it

- **Offline (`$0`, no Astrid install):** `python3 generate-fixtures.py --fixture seed|moderate|heavy --plan`
  reads the spec, prints the commit plan and fails loudly on any inconsistency (clip count, shot
  count, duration, track round-robin, monotonic starts). Proven on this host 31 Dec 2026:
  `seed` 4/1/0.768 s, `moderate` 40/3/149.8 s, `heavy` 136/8/479.8 s, all `spec check: OK`.
- **Offline self-test (`$0`, no Astrid install):** `python3 generate-fixtures.py --selftest` drives
  every finding in `check()` with a mutant plan and the CLI with a mutant spec, and requires the
  named finding each time — so a check that cannot fire, or one that raises instead of reporting
  (the empty-plan path used to be an `IndexError`, and a spec naming zero clips or shots died in
  `build_plan`), fails the self-test. `preflight.sh` runs it and counts its assertions.
- **On the pinned tuple**, after the A.0a install:
  `python3 generate-fixtures.py --fixture moderate --apply --project le4-small1 --timeline small1`
  makes one `tl.commit(...)` that creates the fixture's titles (`LE4_PROJECT`/`LE4_TIMELINE` are
  honoured; `--apply` stops with exit 2 when no project/timeline or no Astrid SDK is present).

## Recorded vs derived

The specs fix the clip count, shot count, total duration, motion-clip count and the title window.
Per-clip placement (even spacing across the run's duration) and ids are **derived here**, not the
recorded run's individual values — `PIN AT FREEZE` for any value the freeze-day evidence fixes.
The seven motion clips (moderate) come from the freeze-day pack step A.0b, not from this
generator. Neither the generator nor the specs have run on the pinned R19 tuple: this is prep,
not a result.
