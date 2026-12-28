# RF.1 fixtures

The proof ran on synthetic timelines (no owner media). The generator was
machine-local (`/root/codex/le4/fixture/`, `/root/codex/le4/run4/fixture/`;
[live-proof.md §"Sources and fixture"](../../../live-proof.md)) and is not in
the repo. The JSON files here are the recorded parameters a generator is pinned
from at freeze — they are not a runnable generator.

| Fixture | Clips | Shots | Duration | Used for |
| --- | --- | --- | --- | --- |
| seed ([`moderate.json`](moderate.json) `.seed`) | 4 | 1 | 0.768 s | commit seed `RF1_SEED_TXN` |
| moderate ([`moderate.json`](moderate.json)) | 40 | 3 | ≈149.8 s | A.1/A.2/A.4/A.5 chat proof |
| heavy ([`heavy.json`](heavy.json)) | 136 | 8 | ≈479.8 s | A.3 heavy run ("heavy fixture first", `R1.8`) |

`PIN AT FREEZE`: the generator command for each fixture.
