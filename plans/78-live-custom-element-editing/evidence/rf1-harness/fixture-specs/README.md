# RF.1 fixtures

The proof ran on synthetic timelines (no owner media). The RF.1 generator was
machine-local (`/root/codex/le4/fixture/`, `/root/codex/le4/run4/fixture/`;
[live-proof.md §"Sources and fixture"](../../../live-proof.md)) and is not in
the repo — but a **repo-resident SDK generator of the same shape** is, in Plan
77's head-busy repro:
[`generate.py`](../../../../77-saving-holds-on-a-heavy-timeline/evidence/2026-11-23-head-busy/generate.py)
(`Timeline.open(PROJECT, TIMELINE)` → `add_text` on four title tracks → one
`tl.commit`, driven by `LE4_PROJECT`/`LE4_TIMELINE`/`LE4_PANELS`). The JSON files
here are the recorded parameters a generator is pinned from at freeze; adapt Plan
77's generator to them rather than starting from nothing. Neither file is a
runnable RF.1 generator as committed, and neither has run on the pinned R19 tuple.

| Fixture | Clips | Shots | Duration | Used for |
| --- | --- | --- | --- | --- |
| seed ([`moderate.json`](moderate.json) `.seed`) | 4 | 1 | 0.768 s | commit seed `RF1_SEED_TXN` |
| moderate ([`moderate.json`](moderate.json)) | 40 | 3 | ≈149.8 s | A.1/A.2/A.4/A.5 chat proof |
| heavy ([`heavy.json`](heavy.json)) | 136 | 8 | ≈479.8 s | A.3 heavy run ("heavy fixture first", `R1.8`) |

`PIN AT FREEZE`: the generator command for each fixture — adapt
[`generate.py`](../../../../77-saving-holds-on-a-heavy-timeline/evidence/2026-11-23-head-busy/generate.py).
