# Post-19d parity rebaseline

The acting Lead compared astrid-dev `main` at `e1d9febfd1ebaa9b5bc0c357ba8743eb39505325` with `project/95-otto` at `8d8caf3a13a2b15e26d058164965b71fdb92209f`, which contains that main commit. This records the owner-delegated rebaseline; the [OT-1 summary](https://github.com/banodoco/astrid-dev/blob/8d8caf3a13a2b15e26d058164965b71fdb92209f/plans/95-composable-agentic-workspaces/evidence/baseline/summary.md) remains history. The exact integrated project tree passed 767 unit tests; exact main passed 766. Both ran `python -m unittest discover -s scripts -p "test_*.py"` with `TMPDIR=/private/tmp` and exited 0.

| Oracle, identical inputs on each tree | Result on both |
| --- | --- |
| `python scripts/astrid_dev.py check` | exit 0; empty stdout |
| `python scripts/project_delivery.py check` | exit 0; 261 records, 341 typed relationships; stdout SHA-256 `9ce7cd252757d9e09cf941976c4cff6df4277ca8edbee1fc9f798efb97216d8e` |
| `python scripts/project_delivery.py goal pillar:artistic-ambition/finished-artistic-work` | stdout SHA-256 `bc61d59870cb26b202009bf09471dfbb76df9b2b24ed59e0f7b7f633de63690c` |
| `python scripts/project_delivery.py issue 1002` | stdout SHA-256 `57b02d2ccf5e067481ab686205463b894dec01a373afd9c0806ffce2486adda8` |
| `python scripts/export_public_vision.py --revision 0000000000000000000000000000000000000000 --output <file>` | output SHA-256 `51148d81b6c42db0cb8799574bfd1c4b655c52222389f62310f1c1bad17d0d19` |
| `python scripts/golden.py` | stdout SHA-256 `42ffd1ff63aa41430a30bf5aeb43196738359093b5f3f607dc14467ed2a72a68` |
| `python scripts/astrid_dev.py skills build` twice | 30 generated regular files, identical on repeat and across trees; OT-1-format sorted per-file hash list SHA-256 `be3fd42ad445a18b2d84be0a925682a87e40fa61a2c403452e6c3aba581a86f9` |

The skill hash includes the `.generated/skills/` prefix, matching OT-1; a relative-path-only manifest has a different digest. Repository checks, golden output and the new paired oracles match exactly across the two trees. The real goal and frozen issue were not captured at OT-1, so these establish their first recorded controls; they do not assert historical equality.

Compared with OT-1 at `7cf00a5ed5ded3f4ca1b34b97214d693ab584fdd`, the golden output remains equal. The delivery graph grew from 249 records and 307 relationships to 261 and 341. The vision export changed as the source evolved: one gap and eleven projects were added, and existing vision and project fields changed. Generated skills changed along with 26 authored agent paths, including a new start-session skill. Those differences are carried to R for review; this rebaseline does not claim the older hashes still match.
