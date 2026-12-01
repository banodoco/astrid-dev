# OT-22 final parity and side-by-side install evidence

Measured 2026-11-29 for Plan 95. All values below are copied from command output; nothing is inferred.

## Heads

| Tree | Path | Revision |
| --- | --- | --- |
| PROJECT (integrated candidate) | `/home/user/final-fix` | `6ab7c706a74f37073d503d1001669bbbec50cd41` (`git rev-parse HEAD`) |
| CONTROL (clean current main) | `/home/user/ot22-main` (detached worktree of `origin/main`) | `80dc0601d8d577218c9866a2b8feb86c928de54f` (`git rev-parse origin/main` after `git fetch -q origin main`) |

**Reproduction on the pushed head.** The independent review reproduced oracles 1 to 6 and the skill-package difference on the later head `3a1e2a12` against `main` `dea9ea91` with the same results (888 tests OK), after `main` moved from the control above and after the pin moved to Otto `0f908d14`; the container paths in this file are from the machine that ran it.

Both trees had empty `git status --short` before and after the runs. The Python environment was `/home/user/venv-final` with `GIT_CONFIG_COUNT=0`.

## Part 1: parity oracles

Each command ran with the tree as the working directory, in the listed order, on PROJECT and then CONTROL. Hashes are SHA-256 of stdout (oracle 5: also of the output file).

| # | Command | Exit PROJECT / CONTROL | SHA-256 PROJECT | SHA-256 CONTROL | Result |
| --- | --- | --- | --- | --- | --- |
| 1 | `python3 scripts/astrid_dev.py check` | 0 / 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (empty stdout) | same | equal |
| 2 | `python3 scripts/project_delivery.py check` | 0 / 0 | `1f9ba52f11473571d6faee1d5daca7e4ce63c5169c36e43c5ccd6ab11798271b` (50 bytes: `Validated 262 records and 342 typed relationships`) | same | equal |
| 3 | `python3 scripts/project_delivery.py goal pillar:artistic-ambition/finished-artistic-work` | 0 / 0 | `bc61d59870cb26b202009bf09471dfbb76df9b2b24ed59e0f7b7f633de63690c` (1993 bytes) | same | equal |
| 4 | `python3 scripts/project_delivery.py issue 1002` | 0 / 0 | `57b02d2ccf5e067481ab686205463b894dec01a373afd9c0806ffce2486adda8` (25 bytes: `issue:1002 -> release:14`) | same | equal |
| 5 | `python3 scripts/export_public_vision.py --revision 0000000000000000000000000000000000000000 --output <tmpfile>` | 0 / 0 | output file `7a3d2b70ec02a5e47a0e046c1161bb11599cf5ac0aa3305530a8929c4734cb8f`; stdout `e559f0d0fd9780b1739f4e47bdba2672b348904d9a66922dac5673e5c1b5ba4e` (`Public vision content OK: 4 pillars, 4 principles, 23 gaps, 107 projects`) | same | equal |
| 6 | `python3 scripts/golden.py` | 0 / 0 | `1bb06050b32c2b515fd11298edb2822dc10bc4dda6416044ac55c91bef6a2fbf` (4043 bytes) | same | equal |
| 7 | `python3 scripts/astrid_dev.py skills build` twice, then `find .generated/skills -type f \| LC_ALL=C sort \| xargs sha256sum` | 0, 0 / 0, 0 | file-list SHA-256 `715db32df2b70bf970b6e6b0fbdf4963f3e40a64cb402c1218aeb81b3116b54c`, 30 files | `54a4ca529321c5ed656ceadb3656af70306babc69d210f98397ce0b948be54a9`, 30 files | different (expected, see below) |

Notes on oracle 7:

- The second build on each tree printed `Skill packages are current` (stdout SHA-256 `a09ac8ed039da0aa351e32558ef073fa765e5a6c6eeaf0a6152f42405511c53f` on both trees), and the file list after the second build equals the list after the first on each tree. The build is stable.
- The first build's stdout differs between trees only because of pre-existing `.generated` state. CONTROL had no `.generated`, so every package printed `created`/`updated`. PROJECT's pre-existing, git-ignored `.generated` was stale for `astrid-dev-manager`, `astrid-dev-orchestrator` and `astrid-dev-start-session`, which printed `updated`. This is not a parity signal.
- 15 packages, 2 files each (`SKILL.md` and `.astrid-dev-generated`); the `repo` entry in each package is a symlink and is not listed by `find -type f`.
- The only files whose hashes differ between the trees are the `SKILL.md` files of the 7 packages in the next table. All `.astrid-dev-generated` files are identical.

### Skill-package differences

Overlay-changed agent documents: `git -C /home/user/final-fix diff --name-only origin/main HEAD -- agent` lists 16 files: `agent/README.md`, `agent/roles/leader.md`, `agent/roles/manager.md`, `agent/roles/manager/whole-project.md`, `agent/roles/orchestrator.md`, `agent/roles/orchestrator/codex-cloud-sessions.md`, `agent/roles/orchestrator/lane-orchestrator.md`, `agent/shared/glossary.md`, `agent/shared/run-contract.md`, `agent/shared/run-contract/decisions-ledger.md`, `agent/shared/workstreams/codex-in-claude-cloud.md`, `agent/shared/workstreams/codex-in-claude-cloud/manager-brief.md`, `agent/shared/workstreams/improve.md`, `agent/shared/workstreams/iterate.md`, `agent/shared/workstreams/merge.md`, `agent/start.md`.

The source of each package is read from the header comment in its generated `SKILL.md` (`GENERATED from <source> by ...`). The package hash is the first 16 hex characters of the SHA-256 of that package's sorted file-hash list.

| Package | Source (from header) | Source in overlay-changed set | Package hash PROJECT | Package hash CONTROL | Differs |
| --- | --- | --- | --- | --- | --- |
| astrid-dev-bugfix | `agent/shared/workstreams/bugfix.md` | no | `9dca0ee94b2d3540` | `9dca0ee94b2d3540` | no |
| astrid-dev-gap | `agent/shared/workstreams/gap.md` | no | `259332aa3d5fc171` | `259332aa3d5fc171` | no |
| astrid-dev-gpu-validate | `agent/shared/workstreams/gpu-validate.md` | no | `c61175e003b17328` | `c61175e003b17328` | no |
| astrid-dev-green | `agent/shared/workstreams/green.md` | no | `e140007ab69640d4` | `e140007ab69640d4` | no |
| astrid-dev-improve | `agent/shared/workstreams/improve.md` | yes | `ad1d44f6c62374e1` | `0f8ca69c8df497c4` | yes |
| astrid-dev-iterate | `agent/shared/workstreams/iterate.md` | yes | `90d1a4dcad58a1a6` | `ec7ead822946c3dd` | yes |
| astrid-dev-leader | `agent/roles/leader.md` | yes | `76d2979a97546e17` | `73c26b66fad4e9f9` | yes |
| astrid-dev-manager | `agent/roles/manager.md` | yes | `a7fee62a3b050b80` | `16488ce6eb0e2672` | yes |
| astrid-dev-merge | `agent/shared/workstreams/merge.md` | yes | `1192b3ca0d88d00d` | `441aef1fa7c32286` | yes |
| astrid-dev-orchestrator | `agent/roles/orchestrator.md` | yes | `0199d78585e54f19` | `ee351351c1c0eb72` | yes |
| astrid-dev-plan | `agent/shared/workstreams/plan.md` | no | `3f3a44c76aed8823` | `3f3a44c76aed8823` | no |
| astrid-dev-release | `agent/shared/workstreams/release.md` | no | `47b6c20f2ccd08e4` | `47b6c20f2ccd08e4` | no |
| astrid-dev-start | `agent/start.md` | yes | `fadc3345058477ff` | `fda5bb20dfa5e1dc` | yes |
| astrid-dev-start-session | `agent/shared/workstreams/start-session.md` | no | `6bea931b0b7aa167` | `6bea931b0b7aa167` | no |
| astrid-dev-worker | `agent/roles/worker.md` | no | `68906e869ba862ba` | `68906e869ba862ba` | no |

Findings:

- 7 packages differ and all 7 have their source document in the overlay-changed set: improve, iterate, leader, manager, merge, orchestrator, start.
- 0 packages differ although their source did not change (no defect found).
- 0 packages are identical although their source changed (nothing surprising).
- 8 packages are identical and none of their sources is in the overlay-changed set.
- As an extra check, the number of differing lines (`diff | grep -c '^[<>]'`) in each differing package's `SKILL.md` equals that in its source document: improve 6/6, iterate 4/4, leader 8/8, manager 8/8, merge 6/6, orchestrator 12/12, start 14/14 (generated vs source). The build adds the same header to both trees, so a source change maps one-to-one onto a generated change.
- Overlay-changed documents with no package of their own (`agent/README.md`, `agent/shared/glossary.md`, `agent/shared/run-contract.md`, `agent/shared/run-contract/decisions-ledger.md`, `agent/roles/manager/whole-project.md`, `agent/roles/orchestrator/codex-cloud-sessions.md`, `agent/roles/orchestrator/lane-orchestrator.md`, `agent/shared/workstreams/codex-in-claude-cloud.md` and its `manager-brief.md`) did not change any package. No package of a changed-but-not-skill document differs, because those documents are not inlined into any SKILL.md (they are reached through `repo/` links).

## Part 2: side-by-side install

### How `otto-*` was built

- The venv's `otto` (`/home/user/venv-final/bin/otto`, `banodoco-otto 0.0.0`) has the same code as `/home/user/otto-w` (HEAD `13f35cf9883a20f2dd542b455a5f93470b3ca3e3`): `diff -rq` over `otto/` differs only in `__init__.py` (`__version__ = "0.1.0"` in the checkout, `"0.0.0"` installed) and the installed package's extra `_assets/` directory. The installed `_assets/guidance` and `_assets/docs` are byte-identical to the checkout's `guidance/` and `docs/`.
- `otto skills --help`, `otto skills build --help` and `otto skills install --help` show: `build` takes no options, `install` takes `--destination` and `--dry-run`, and `--root` is a top-level option. Otto has no built-in "build my own guidance" command; `docs/contract.md` section 3 and RS1.6 say a workspace whose skill source root is `guidance` is classified as roles and workstreams without extra TOML. The tests (`tests/test_packaging.py`) use `SkillConfig("otto-", Path("guidance"), Path(".generated/skills"))`.
- So a copy was made (`cp -r /home/user/otto-w /home/user/ot22-otto-copy`) with this added `otto.toml`: `[workspace] name = "otto"`, `skill_namespace = "otto-"`, `[paths] agent = "guidance"`, default `skills_output`, `pipelines`, `templates`. `otto --root /home/user/ot22-otto-copy skills build` created 9 packages (otto-improve, -iterate, -leader, -manager, -merge, -orchestrator, -plan, -stand-up, -worker); `otto skills check` exited 0. Otto's checkout was not written to. This `otto.toml` is a stand-in made for this evidence, not a file Otto ships.

### Steps i to iii: both namespaces into one destination

Destination `DEST1` was a fresh `mktemp -d` directory.

1. `python3 scripts/astrid_dev.py skills install --destination $DEST1 --dry-run` (in PROJECT): exit 0, 15 lines `would-link .../astrid-dev-<name>`, destination still empty.
2. `python3 scripts/astrid_dev.py skills install --destination $DEST1`: exit 0, 15 lines `linked .../astrid-dev-<name>`.
3. `otto --root /home/user/ot22-otto-copy skills install --destination $DEST1 --dry-run`: exit 0, 9 lines `would-link .../otto-<name>`. Then the same without `--dry-run`: exit 0, 9 lines `linked .../otto-<name>`.
4. `ls -la $DEST1`: 24 symlinks, 15 named `astrid-dev-*` pointing into `/home/user/final-fix/.generated/skills/` and 9 named `otto-*` pointing into `/home/user/ot22-otto-copy/.generated/skills/`. The two namespaces share no name (the prefixes differ even for equal suffixes such as `improve`, `iterate`, `leader`, `manager`, `merge`, `orchestrator`, `plan`, `worker`).
5. Re-running each installer on `DEST1`: 15 `already-linked` from the Dev installer and 9 `already-linked` from Otto's; neither touched the other's links (24 entries remain).

### Steps iv and v: removing one namespace

The installers have no remove command. Their documented retirement is: an installer retires a namespace-prefixed link that it owns when the package is no longer in its generated set (`otto/skills/installer.py`, `install_packages`; `docs/contract.md` line 425 and 429). So retirement was done by making the source set empty (removing `skill: true` from every document), running `skills build` (which itself prints `retired <package>` for the generated packages), and then running the installer. No `rm` was used on any destination.

Because path-based ownership (`path_based_link_ownership = true` in PROJECT's `otto.toml`) ties ownership to the checkout root that the links point into, the installed links can only be retired from the same root that made them. PROJECT itself must not be edited, so steps iv and v used a copy of PROJECT at `/home/user/ot22-proj-copy` (made with `tar` excluding `.git`; rebuilt `.generated`). Its generated tree has a file-list hash identical to PROJECT's (`715db32d...b54c`, `diff` against the saved PROJECT list was empty). All installs in iv and v came from the copies, into fresh destinations `DEST2` and `DEST3`.

Step iv (`DEST2`, remove only `astrid-dev-`):

1. Installed Dev (15 links) and Otto (9 links) from the copies into `DEST2`: 24 entries (15 `astrid-dev-*`, 9 `otto-*`).
2. Removed the `skill: true` line from the 16 Dev agent documents that carry it in the copy (0 left), ran `python3 scripts/astrid_dev.py skills build`: 15 lines `retired astrid-dev-<name>`, `.generated/skills` empty.
3. `python3 scripts/astrid_dev.py skills install --destination $DEST2 --dry-run`: exit 0, 15 lines `would-retire .../astrid-dev-<name>`. The real run: exit 0, 15 lines `retired .../astrid-dev-<name>`.
4. `ls $DEST2` afterwards: exactly `otto-improve otto-iterate otto-leader otto-manager otto-merge otto-orchestrator otto-plan otto-stand-up otto-worker`, and `otto-plan` still resolves (`SKILL.md`, `repo`).

Step v (`DEST3`, remove only `otto-`):

1. Restored the copy's `agent/` from a backup, rebuilt (15 packages), and installed Dev (15 links) and Otto (9 links) from the copies into `DEST3`.
2. In the Otto copy, removed `skill: true` from the 9 guidance documents that carry it, ran `otto --root /home/user/ot22-otto-copy skills build`: 9 lines `retired otto-<name>`.
3. `otto skills install --destination $DEST3 --dry-run`: exit 0, 9 lines `would-retire .../otto-<name>`. The real run: exit 0, 9 lines `retired .../otto-<name>`.
4. `ls $DEST3` afterwards: the 15 `astrid-dev-*` entries only (bugfix, gap, gpu-validate, green, improve, iterate, leader, manager, merge, orchestrator, plan, release, start, start-session, worker); `astrid-dev-plan` still resolves.

### Foreign entries

Each case used a fresh `mktemp -d` destination; installers exit nonzero and, in each case, left every pre-existing entry unchanged (listing checked afterwards).

| Case | Dev installer | Otto installer |
| --- | --- | --- |
| Real directory named `astrid-dev-gap` and a symlink `otto-plan` to a foreign directory | exit 1: `ERROR skills install: foreign installation entry, leaving untouched: .../astrid-dev-gap` | exit 1: `foreign symlink, leaving untouched: .../otto-plan` |
| `astrid-dev-gap` is a symlink to Otto's `otto-plan` package; `otto-plan` is a symlink to Dev's `astrid-dev-plan` package | exit 1: `ERROR skills install: foreign symlink, leaving untouched: .../astrid-dev-gap` | exit 1: `foreign symlink, leaving untouched: .../otto-plan` |

Also, a stale-looking `otto-gone` symlink (to an Otto output path that does not exist) in a fresh destination survived a full Dev install (15 links added, `otto-gone` still present), which shows the Dev installer does not retire entries outside its own prefix.

## Limits

- The 7 per-oracle comparisons are between two trees at the two heads above; they do not show parity with any earlier or later head.
- Oracle 1 prints nothing on success, so equal stdout hashes show only that both are empty with exit 0.
- Oracles 2 to 6 show identical outputs, not that the outputs are correct.
- Generated skill trees were compared by bytes. This does not show that the overlay's document changes are right, only that they reach exactly the packages built from the changed sources.
- `otto-*` packages were built from a copy of Otto with a stand-in `otto.toml`; Otto ships no `otto.toml` of its own, so the real `otto-*` build configuration is not shown. The installed Otto package version is `0.0.0` (the checkout says `0.1.0`); the code was shown identical apart from the version string and the bundled `_assets`.
- Steps i to iii installed from PROJECT itself. Steps iv and v retired from byte-identical copies at different paths, not from PROJECT, because retirement through path-based ownership needs the installing root to equal the links' root and PROJECT could not be edited to empty its skill set. The retirement of links made by PROJECT's own root was therefore not shown.
- Retirement was shown by emptying the source set (all or none), not for a single package, and not for the `legacy_retire_names` (`astrid-dev`, `shared`) or `legacy_owned_dirs` (`skills`) paths.
- Only symlinked installs into temporary directories were tested; no real destination (`~/.claude`, `~/.agents`) was read or written, and no install into several destinations at once was run.
- Nothing about how an agent runtime loads the two namespaces side by side was tested; only the filesystem state of the destination.
