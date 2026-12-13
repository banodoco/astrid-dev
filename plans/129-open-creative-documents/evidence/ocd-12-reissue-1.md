# OCD-12 reissue 1: handoff of the merged Plan 129 package

This record supersedes the identity, hashes and terms of [ocd-12.md](ocd-12.md) (handoff 1, candidate `dadde2024d3c8cc424b31628f237456895d75a9c`). Everything else in ocd-12.md (the operations, the capability and loss matrix, the commands and their results, the known limitations (a)-(o) and UF-6, the independent reader) still holds, because the only file that changed between the two candidates is `GOVERNANCE.md`. The machine-readable form is [ocd-12-reissue-1-manifest.json](ocd-12-reissue-1-manifest.json).

## Why it was reissued

The Release 18 Lead ruled on Plan 129 decisions A to H under the owner's delegation ([ruling](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7674480878)). Ruling B required the permanent steward and backup release contact to be recorded in `GOVERNANCE.md` by role before the merge to `main`. `GOVERNANCE.md` is in the release archive, so its hashes changed and the manifest was reissued, as the ruling required.

## Identity

| Item | Value |
| --- | --- |
| Repository | `banodoco/teimlein` (public) |
| Candidate revision | `771cdf80dbcda29e18d2cda9bd1fbb2dca73332e` on `release/18/plan-129`. Compared with `dadde2024d3c8cc424b31628f237456895d75a9c`, the only change is `GOVERNANCE.md` (Teimlein PR #28, hosted run [49124471392](https://github.com/banodoco/teimlein/actions/runs/49124471392)). |
| Merge into `main` | Teimlein PR #29, merge commit `69596fb7058cf59a10dd287aae5ac3275f00e556`, parents `27a32cede1bb2da1ca5d5bcd91aca6e71935d995` and `771cdf80dbcda29e18d2cda9bd1fbb2dca73332e`. A merge commit, not a squash. The merge commit adds no file change over `771cdf80` (verified with the GitHub compare). The release candidate commit named in the manifest stays `771cdf80`. |
| Tag | `open-timeline-0.0.0.dev0` on `69596fb7`: **pending, not created.** The session git proxy refuses tag pushes and tag API writes; the owner will create it. Check with `gh api repos/banodoco/teimlein/git/refs/tags/open-timeline-0.0.0.dev0`. No registry upload. |
| Archive | `open-timeline-0.0.0.dev0.tar.gz`, SHA-256 `2fbdd8011067c6ac6240cd021fc04af5e14c4c08668559688c2d45dcde805db0`, 124 files |
| `MANIFEST.json` | SHA-256 `d1df5fd47715ee9c0b46df8f0c107745aa4cf3a2fdd57941198f904632a3bc05` |
| Previous (superseded) | archive `876f5e2f4956c4c8e6065a6dabbb23ab68f318c77ce3724e1658c582b46a8860`, manifest `c859075ef1c12f34b30fc23433b34a3b886d4d287db9703b21e79534b0e9a97d` at `dadde2024` |

## Verification run for this reissue

- Two builds from clean clones with `python3 tools/build_release.py --commit 771cdf80dbcda29e18d2cda9bd1fbb2dca73332e --out-dir <abs dir>` gave identical archive and manifest hashes (the values above).
- `python3 tools/replay_release.py` with absolute paths and a work directory outside any repository returned `ok: true`, `hash_status: pass`: 15 of 17 commands passed and 2 were recorded skips (`git rev-parse HEAD`, the stock OpenTimelineIO probe), the same as handoff 1.
- Teimlein tests on the branch: 675 passed, 4 skipped (local), hosted run 49124471392 passed on every test file.
- The replay ran on the orchestrator container, not a hosted runner. An independent check was not repeated for this reissue because the only file that differs from the independently checked candidate is `GOVERNANCE.md`.

## Terms in force (Lead ruling, 13 Dec 2026)

- **Distribution (A):** source-visible only. The public repository is the only channel. Plans 130 and 102 obtain the package by pinned revision or tag plus archive hash. Use is under Apache-2.0 for code, CC-BY-4.0 for prose and CC0-1.0 for synthetic fixtures and media. No package registry.
- **Stewardship (B), by role:** permanent steward is the Astrid owner, who owns the banodoco organization. Backup release contact is the sitting Release Lead of the current Astrid release, then whoever the owner names as each later Lead. Contact goes through the `banodoco/teimlein` issue tracker.
- **Publication (D):** a git tag only, no registry upload and no release notes beyond the existing docs. The package stays provisional (schema_version 0, profile `provisional.open-timeline/otio-profile@0`, version 0.0.0.dev0); provisional surfaces are not frozen wire.
- **E to H accepted as written:** deprecation notice of at least 90 days and one published release (frozen v0 is never deprecated in place); platform commitments as in `docs/RELEASE-CHECKLIST.md` (Python 3.12 hosted CI, Python 3.13 local only, Node 22, nothing claimed without a measured run); interim maintainer limited to `release/18/plan-129`, with only the one recorded merge and tag on `main`; the CC0 row confirmed as "synthetic fixtures and synthetic sample media".

## For Plans 130 and 102

Pin `69596fb7058cf59a10dd287aae5ac3275f00e556` (or the tag `open-timeline-0.0.0.dev0` once it exists) and verify the archive hash above, rebuilding it from the candidate revision `771cdf80`. Redistribution is as source under the three licences; there is no registry package. A changed hash, an absent dependency or a failed required case reopens the handoff; reissue the manifest and rerun the affected comparisons after any change.

## Not done

- The tag does not exist yet (owner).
- Stale wording remains in the candidate docs: `docs/RELEASE-CHECKLIST.md`, `docs/VERSIONING.md`, `docs/COMPATIBILITY.md` and `docs/RELEASE-CANDIDATE.md` still describe the steward as "pending owner decision". The ruling allowed only the `GOVERNANCE.md` change, so these were not edited; `GOVERNANCE.md` is the authority. Any wording fix needs a new change and a new reissue.
- No publication to a package registry, no stock-OpenTimelineIO run on the replay host, and no hosted run of the replay itself.
