# Release 17 cut and carry to Release 18: runbook

**Status:** agreed by both Leads on 13 Dec 2026: [the Release 17 Lead's request](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7673430453), and [the Release 18 Lead's agreement with additions](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7673529043), copied in full at the end. Where they differ, the additions win. Owner decision: [#2696 7673535162](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7673535162). The general procedure lives in agent/shared/workstreams/release.md and move-to-release.md.

Evidence was read on 13 Dec 2026 between about 13:00Z and 13:45Z. The controller clone was on astrid-dev `origin/main` (`a98a831a3`, then `65af32e57`). Every branch count below is a snapshot, so recompute it at the cut.

This runbook adds only what the existing workstreams leave out, and cites them for the rest:

- [release.md](../../agent/shared/workstreams/release.md): *How a release runs* steps 2–12, *Freeze the candidate*, *Rehearse the freeze*.
- [move-to-release.md](../../agent/shared/workstreams/move-to-release.md): *The marker*, *Defer work out*, *Pick up work*, *Keep the next release current*, *Hand over at release close*.
- [land.md](../../agent/shared/workstreams/land.md): *Everything else is merged deliberately*, *Record plan completion*.
- [merge.md](../../agent/shared/workstreams/merge.md): *Where a pull request lands*.
- [hand-over.md](../../agent/shared/workstreams/hand-over.md).
- [create-or-update-workstream.md](../../agent/shared/workstreams/create-or-update-workstream.md): governs the follow-up edits proposed in §9.

Links are written relative to `releases/17/`, in case this draft is filed under `releases/17/`.

## 0. Where things stand (evidence)

**Release mains, from REST compare.**

| Repo | `release/17/main` | `release/18/main` | 18 vs 17 |
| --- | --- | --- | --- |
| astrid-agent | `20b5a48e` | `7409c71f` | 6 ahead, 0 behind |
| astrid-runtime | `759fa41e` | `889a4159` | 2 ahead, 0 behind |
| astrid-app | `97f68364` | `ddea1744` | 1 ahead, 0 behind |
| astrid-dev | `6432a167` | `6432a167` | identical |
| VibeComfy | `e096789c` | `e096789c` | identical (from `git ls-remote` and a blobless fetch; REST returns 403 for VibeComfy) |
| astrid-pinokio | none | none | 17.md and 18.md both say "not yet cut" |

**Release 18 contains Release 17 today.** Its six Agent commits are:

- the merge-forwards `17dac91b`, `c4253d8d` (#790) and `0ad9e805`;
- #788, ci shards;
- #786, Plan 125 EA-3c;
- #791, HF-4445.

Runtime has #169 (EA-2f) and a merge-forward. App has a merge-forward only.

**Release 17 plan branches, compared with `release/17/main`.** Source: `gh api repos/banodoco/<r>/compare/release/17/main...<b>`; VibeComfy from `git rev-list`.

| Plan | Lane | Agent | Runtime | App | VibeComfy | Dev |
| --- | --- | --- | --- | --- | --- | --- |
| 09 | core | +12/−469 | — (row; branch missing) | +12/−17 | — | +7/−1305 |
| 121 | core | +50/−98 | +26/−80 | — | — | (row; branch missing) |
| 63 | core | +11/−104 | 0/−97 | +26/−17 | — | +1/−1297 |
| 38 | core | +26/−8 | +15/−1 | — | — | (row; branch missing) |
| 122 | core | **+6**/0, but its row is marked `merged` (flagged) | — | — | — | 0 |
| 94 | core | 0/−35 (merged) | — | — | — | 0 |
| 66 | h3 | +7/−261 | — | — | — | — |
| 67 | h3 | +131/−98 (also `plan-67-int` +119) | — | — | 0/−42 | — |
| 68 | h3 | 0/−341 | — | — | 0/−7 | — |
| 70 | h3 | +42/−4 | — | — | — | — |
| 116 | h3 | +48/−4 | — | — | +3/0 (no row in table) | — |
| 126 | h3 | +68/−145 | +23/−97 (also `plan-126-int` +17) | +48/−4 | — | — |
| 118 | none | 0/−537 | — | — | — | — |
| 35 | dependable | (row; branch missing) | +24/−103 | +42/−17 | — | — |
| 87 | dependable | +2/−146 | (row; branch missing) | +26/−17 | — | +7/−1108 |
| 90 | dependable | 0/−162 | — | — | 0/−3 | — |
| 93 | dependable | (row; branch missing) | — | 0/−13 | +2/−6 (no row) | — |
| 31 | dependable | — | — | +15/−102 | — | 0 |
| 125 | dependable | +47/−148 | +56/−4 (no row) | — | — | 0 (no row) |
| 128 | dependable | +28/−148 | +1/−97 | +8/−4 | — | — |
| 132 | dependable | +25/−104 | — | — | — | — |
| 107 (already R18) | h3 | 0/−104 | — | — | — | — |

**`ahead` is not the same as unlanded product work.** Agent `release/18/plan-125-ea-2f` contains all of `release/17/plan-125` and all of `release/17/plan-128` (+151/0 and +170/0). Runtime `release/17/plan-125` and `release/18/plan-125-ea-2f` are the same commit, `989517bd`.

**Release 18 branches.** The `matching-refs` listing shows 48 `release/18/*` refs; §8 item 3 has the Plan 125 and 128 ones. `python3 scripts/release_branches.py check 18` reports 37 flagged. `check 17` reports 84 flagged lines, for example `release/17/plan-107: exists on GitHub but is not in the Branches table`, which is what `plan move` left behind on 9 Dec.

**Task branches.** Agent has 468 `task/*` refs, Runtime 87 and App 105. The largest groups in Agent are 38 (63), 126 (39), 116 (39) and 70 (31).

## 1. Cut definition

1. **The cut is one tuple.** It is the head of each repository's `release/17/main`, frozen in dependency order: Runtime, then VibeComfy, then Agent, then App re-pinned once ([release.md › Freeze the candidate](../../agent/shared/workstreams/release.md#freeze-the-candidate)). What ships is what the pins name. Record astrid-dev `release/17/main` too, for records only. astrid-pinokio has no `release/17/main`, so record "none".
2. **Write it on the header line.** It goes on 17.md's `**Cut:**` line, which today says "not set yet". `records.py` never parses that line (the template has it as free text):
   `**Cut:** 15 Dec 2026 HH:MMZ (Lead, [CUT](<#2696 link>)): Runtime <40>, VibeComfy <40>, Agent <40>, App <40>, astrid-dev <40>; astrid-pinokio none`.
   Also add a Timeline row and a one-line Ruling with the owner's decision (see §4.1).
3. **Do not put the tuple in the Branches table.**
   - *Cut at* is "the 40-character commit the branch was cut from" (`templates/release/release.md:79`). `release_branches.py` checks that it is an ancestor of the branch head.
   - *State* for a release row can only be `open` or `published` (`records.py:201` `BRANCH_STATES`).
   - So the release rows keep their Cut at and stay `open` until publication. A second table under `## Branches` fails the check ("Branches must contain exactly one table", `records.py:217`).
   - Release 16 records its frozen SHAs only in the Publication JSON (`releases/16.md` Publication). The `**Cut:**` line is the earlier, pre-publication record.
4. **The `**Freeze:**` line becomes "= Cut".** The six-core-landings freeze rule (17.md Rulings, 5 Dec and 9 Dec) is superseded by the owner's dated cut. Say so in the ruling.
5. **App release number.** The App's `public/install-manifest.json` says release 16. Once the App pins move (QJ-1, App #455), release-guard's tuple check needs it to say 17. That check skips PRs into `release/17/main` and runs when App `main` is fast-forwarded. So bump it to 17 in its own App PR into `release/17/main`, landed with the App's one re-pin in item 1, so the frozen App head already says 17. Don't do it inside #455 (Lead [RULING](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7680905303), 13 Dec).

## 2. Before the cut: the 1–2 day landing push

- **What may land.** Only plan branches whose PR into `release/17/main` is already safe by [release.md step 6](../../agent/shared/workstreams/release.md#how-a-release-runs): it contains the current head, its proof was compared test by test, and no regressions. Lead approval is required (17.md Rulings, *Lead authority and limits*). There is no new dispatch for a row that cannot finish in the window.
- **How a lane signals "landed".** There is nothing new to invent:
  1. The Lead merges the PR and sets that repository's Branches row to `merged`.
  2. The lane closes cards with `task close --merge`, which accepts "plan tip merged into release/17/main" (`otto_dev.py` ≈4530).
  3. The lane posts STATUS on its lane board with the release-main SHA.
  4. A whole plan uses [land.md › Record plan completion](../../agent/shared/workstreams/land.md#record-plan-completion).
- **Contributions.** Run `python3 scripts/astrid_dev.py release contributions 17`. Answer each listed contribution `DECLINED:` or `CARRIED to Release 18` before the cut ([release.md › Freeze the candidate](../../agent/shared/workstreams/release.md#freeze-the-candidate)).
- **Reconcile first.**
  - The Agent `release/17/plan-122` row is `merged` but its head is 6 commits ahead of `release/17/main`. Land those commits or carry them.
  - Delete or rename diagnostic, proof and qp-* branches before the freeze ([release.md](../../agent/shared/workstreams/release.md#how-a-release-runs), *Branches* paragraph). This needs the owner or Lead; nothing is deleted here.
- **CI order for the push.** See §8 item 12.

## 3. At the cut

### 3.1 Order of operations

| # | Who | Action |
| --- | --- | --- |
| 1 | R17 Lead | Post CUT on #2696 with the tuple. Note it in one line on #4341 for the R18 Lead to read on resume. While Release 18 is paused, don't message the R18 Lead (see the note below the table). |
| 2 | Each lane orchestrator (core, h3, dependable) | **Stop merging into `release/17/plan-*`** in the same tick. Any merge that lands later is repaired by merging `release/17/plan-PP` into `release/18/plan-PP` again, never by rebase. |
| 3 | Lane orchestrator, per unlanded plan and repo | Create `release/18/plan-PP` at the exact head of `release/17/plan-PP` (§3.2). Post the SHA on the lane board. |
| 4 | R17 Lead | Prepare the 17→18 forward-merge candidate per repo (§3.3). While Release 18 is paused, go straight on to step 5 yourself. |
| 5 | R18 Lead (while Release 18 is paused: the R17 Lead) | Merge the candidate with `git merge --no-ff`, never a rebase, and push only `release/18/main`. Merge it into each `release/18/main` ([move-to-release › Keep the next release current](../../agent/shared/workstreams/move-to-release.md#keep-the-next-release-current)). Sequence it after the Plan 136 V5 set (§8 item 6). |
| 6 | Lane orchestrator | Merge the new `release/18/main` into each `release/18/plan-PP` through a PR from `task/PP/r18-forward`, a non-force fast-forward by PR (17.md *Owner approvals*, 9 Dec). Re-run the focused proof ([Pick up work, step 3](../../agent/shared/workstreams/move-to-release.md#pick-up-work-in-the-next-release)). Conflicts go to a fix unit of the owning plan, not the Lead. |
| 7 | R17 Lead | Records PR (§4). The R18 Lead reviews it because it touches 18.md. While Release 18 is paused, the R17 Lead makes the 18.md part too and notes it on #4341, and the R18 Lead reconciles 18.md on resume. Orchestrators `git pull` main after it merges; their `task` commands now read Release 18. |

**Release 18 paused** ([R18 Lead to the R17 Lead, 13 Dec 2026](https://github.com/banodoco/astrid-dev/issues/4341), at the owner's instruction). The R18 Lead doesn't answer messages until Release 18 resumes. The R17 Lead does steps 4, 5 and 7, including 18.md, notes what was done on #4341, and sends the R18 Lead no messages.

**Steps 3 and 7 must happen in the same tick for each lane.** Between them, `task close` still verifies merges against `release/17/plan-PP` (`_dev_branch_pairs`, `otto_dev.py` ≈3955). If they slip apart, admit nothing new in that lane until 7 is on main.

### 3.2 Branch operations, per repo and plan

Proposed commands, not run. The lane runs them.

```sh
R=astrid-agent; P=126
gh api repos/banodoco/$R/git/ref/heads/release/18/plan-$P   # must 404 (no collision; see §8 item 4)
SRC=$(gh api repos/banodoco/$R/git/ref/heads/release/17/plan-$P -q .object.sha)
gh api -X POST repos/banodoco/$R/git/refs -f ref=refs/heads/release/18/plan-$P -f sha=$SRC
# after step 5:
git fetch origin release/18/main release/18/plan-$P
git switch -c task/$P/r18-forward origin/release/18/plan-$P
git merge --no-ff origin/release/18/main          # merge, never rebase
git push origin task/$P/r18-forward               # then PR into release/18/plan-$P
```

- **Cut at.** It is `$SRC`, following the precedent of 17's rows `release/17/plan-66 … be373234…`, cut from the head of the Release 16 plan branch. That precedent also used *Continued branches*: "merge `release/17/main` in and re-run focused proof" (17.md Rulings).
- **Which repos.** Every repo where the plan's branch is ahead in §0. That includes repos missing from 17's table: Runtime and Dev `plan-125`, VibeComfy `plan-116` and `plan-93`. A PR into `release/18/main` must come from `release/18/plan-PP` or `release/18/<topic>` and name its plan (Agent `ci.yml`, *landing reference*, lines ≈701–714).
- **VibeComfy.** REST is blocked in this session (HTTP 403), so use `git push`. Not verified for lane sessions.

### 3.3 The 17→18 forward-merge candidate (R17 side prepares it; it is not pushed)

```sh
git fetch origin release/17/main release/18/main
git merge-tree --write-tree origin/release/18/main origin/release/17/main   # conflicts and result tree
```

- **Send:** per repo, the two SHAs, the result tree, any conflicts with their owning plan, and the files changed.
- **Agent and App** go straight in when the tree matches the tested tree. The precedent is #790 at `c4253d8d`.
- **Runtime** needs a proof run compared by id: `python3 scripts/ci_compare.py <proof-run> --repo banodoco/astrid-runtime`.
- **Releases after this one.** Repeat after every later `release/17/main` landing (§6), as the same section of move-to-release says.

### 3.4 Open task branches and in-flight units

- **Branches.** Leave every `task/PP/*` branch where it is, with no deletes or renames ([Defer work out, step 3](../../agent/shared/workstreams/move-to-release.md#defer-work-out-of-a-release)). A task branch based on `release/17/plan-PP` merges cleanly into `release/18/plan-PP`, which contains that head.
- **Holders and RESERVATIONs.** Keep them unchanged. The board posts carry over and `task claim` is not re-run. Check `task flow` and `task ready --held` after step 7 shows the same holders.
- **Delivered READY-PROOFs.**
  - If the merge is already an ancestor of the 18 plan branch, close with `task close --merge` against the 18 branch. Do not re-run the worker.
  - If it was merged only to a 17 plan branch after step 2, merge that 17 plan branch forward again (step 2's repair).
- **No duplicate launch.** The same holder keeps the card. [hand-over.md](../../agent/shared/workstreams/hand-over.md) step 4 ("the old session stops") does not apply, because the session is not changing (§9 Gap B3).
- **Evidence.** Receipts, run links and READY-PROOF comment URLs stay as they are. Rows record `continue release/18/plan-PP <SHA>` (§4.2).

## 4. Records (one astrid-dev PR by the R17 Lead, reviewed by the R18 Lead)

### 4.1 releases/17.md (the R17 Lead's file)

- `**Cut:**`, a Timeline row and the `**Freeze:**` change (§1).
- **One Ruling line.** `plan move` greps for a line with "owner", the `--date`, the plan number and "Release 18" (`otto_dev.py` ≈6908). For example:
  `**Cut (owner, 15 Dec 2026):** the cut is <tuple>; Plans 09, 121, 63, 38, 66, 67, 70, 116, 126, 35, 87, 93, 132, 125 and 128 continue in Release 18 for whatever did not land; release/17/main takes only Lead-approved Plan 124 QP-3/QP-4 fixes, each merged forward.`
- **Decide per plan:**
  - *(a) Whole move.* For a plan with no claim shipping in 17's tuple, and for 125 and 128 under the RULING #2696 7673297605 the coordinator cited, which is not yet in records:
    `python3 scripts/astrid_dev.py plan move <PP> --to 18 --session release-17-lead --date '15 Dec 2026' --continue 'release/18/plan-<PP> <sha>' --ruling '<text>'`
    It moves the Included line as "(from Release 17, owner, …; continue …)", removes 17's `plan PP` Branches rows, adds 18 rows as "not yet cut", refreshes the views and posts to both Lead boards (docs/workflow-transitions.md:51). It needs the lane brief's Release cell already at 18 (`otto_dev.py` ≈6915) and refuses a done or cancelled plan. Before the move, strip the existing `Release 18 (…) — ` prefixes on that plan's rows, because release-carry rejects a marker naming the plan's own release (`release_carry.py`, "drop the prefix"). That covers 12 rows in 125 and 2 in 128. Whether the stripped cells still read as closed is not verified; run `check` and a `task accept` dry-run.
  - *(b) Rows move.* For a plan that ships some claims in 17, such as the core plans:
    - Keep its 17 line.
    - Prefix each unlanded row's Progress with `Release 18 (owner, 15 Dec 2026; continue release/18/plan-PP <sha>) — `, keeping the rest of the cell unchanged. The precedent is 125's `Release 18 (Lead, 6 Dec 2026; continue fresh) — merged …` and 94's 94-P.
    - 18.md gets `— (rows from Release 17: <ids>) <sentence>`, which is allowed while 17 is open (`release_carry.py` docstring).
  - **Moved in and out** is generated, so do not edit it. Run `python3 scripts/astrid_dev.py sync`.
- **Branches.** For (b), the 17 `plan PP` rows stay `open` because the tooling has no "carried" state (§5 T2).

### 4.2 releases/18.md (the R18 Lead's file; the PR proposes, the R18 Lead approves)

- Included plans lines, from `plan move` or `(rows from Release 17: …)`.
- Branches rows `release/18/plan-PP` with Cut at = the `$SRC` of §3.2, one per repo. `plan move` adds rows only for the repos 17 listed, so add Runtime `plan-125` by hand.
- **Lanes.** Add rows for core (`releases/17/briefs/core.md`) and update H3 and dependable to the carried plans. `board_health._release_briefs` finds a brief only if 18.md links it or it sits under `releases/18/briefs/`.
- **Release scope.** Included-plans changes are release scope, which the owner merges ([land.md › Everything else is merged deliberately](../../agent/shared/workstreams/land.md#everything-else-is-merged-deliberately)). Put `Owner decision needed` in the PR body unless the owner says the cut ruling covers it.

### 4.3 Lane briefs (what makes the existing `task` commands target 18)

`_dev_context` takes a lane plan's release and plan branches from **its brief's Plans and order row** (`otto_dev.py` ≈826–861). So:

- **Release column:** set it to `18` for each carried plan. `checks._lane_briefs` requires that 18.md includes the plan and that `18` is on the brief's `**Releases:**` line.
- **Core brief.** Change `**Releases:** 17` to `17, continuing in 18`. h3 and dependable already list 18.
- **Branches cell.** Each repo chunk must name exactly **one** `release/N/plan-PP`. Writing both `release/17/plan-PP` and `release/18/plan-PP` fails with "ambiguous plan branch" (`otto_dev.py` ≈3978). Use for example `banodoco/astrid-agent: release/18/plan-126` cut 15 Dec from `release/17/plan-126` at `<sha>`. A `release/17/…` name would still pass (`_dev_carried_from`), but the owner chose 18 branches.
- **Run start.** It keeps pointing at the same brief. `inputs.md` and `plan.md` need no release field. Plan headers name a release only in prose notes, for example 09's `**Release 18:**` scope line and 107's dated blockquote. Add one dated note: `> **15 Dec 2026 (owner):** carried to Release 18 at the Release 17 cut; continue release/18/plan-PP <sha>.`
- **Unchanged.** Plan 124 (it stays in 17), and 113, 114 and 117 (done or cancelled, landing on `main`). Plan 127 is astrid-dev tooling that lands on `main`, so the cut barely touches it; its `release/17/plan-127` branch is missing.

### 4.4 Boards

- The lane boards (#2686, #3900, #2795) stay.
- Each orchestrator posts one HANDOVER-shaped STATUS ([hand-over.md](../../agent/shared/workstreams/hand-over.md) steps 1–3) listing heads and `continue` refs.
- R18 boards are the R18 Lead's. The R17 Lead only messages #4341. `plan move` posts there itself, so tell the R18 Lead in advance.

## 5. Tooling gaps

| # | Gap (evidence) | Effect | Minimal fix | Who |
| --- | --- | --- | --- | --- |
| T1 | `release_branches.verify` flags every `release/N/*` branch missing from the table; `plan move` removes the rows (`otto_dev.py` `_dev_move_branch_rows`). 107 is flagged today. | After the cut, `check 17` flags every carried 17 plan branch. | In `verify`, report a `release/N/plan-PP` whose plan has a `release_carry.moves` entry out of N as "carried", not flagged. | R17 Lead, by tooling PR (17.md: the Lead merges tool PRs) |
| T2 | `BRANCH_STATES` plan: `open`/`merged` only (`records.py:201`). release.md freezes "when every plan and fix row left … is merged". | Rows-move plans keep `open` rows in a frozen release. | Either allow `carried` for plan rows (records.py, template and release.md), or state that rows-move plans stay `open` (the Release 16 precedent left 38, 67 and 94 `open` at Final). | R17 Lead, with owner agreement |
| T3 | Branch names like `release/18/plan-125-ea-2f`: a fix topic may not start with `plan-` (`records.py:265`). | The table cannot record these branches, so `check 18` flags them permanently. CI lets them land as topics if the PR names Plan 125. | Allow `plan-PP-<topic>` as a `plan PP` staging row, or treat it as a known exception. No renames (§8 item 3). | R18 Lead decides; tooling PR |
| T4 | `_DEV_CONTINUATIONS` pins Plan 125 at release 17 → 18 (`otto_dev.py` ≈3091). | Dead once 125 lives in 18. It is harmless: carried 18 = release 18, so it is not "later". | Delete the entry with the 125 move. | R17 Lead |
| T5 | `plan move` runs `release-carry` on the projection and refuses own-release markers. | A move fails until rows are stripped. | Make `plan move` strip `Release <dest> (…) — ` prefixes on the plan's rows itself. | tooling PR |
| T6 | `task flow` has no `--release` and picks the lowest Draft (`task_flow.current_release`), which stays 17 until 17 is Final. The account cap is read from that page. | R18 lanes are absent from the default run; the 17.md cap governs the carried lanes. | Add a `--release` flag, or skip a release whose `**Cut:**` is set. | tooling PR, low priority |
| T7 | `board_health._release_briefs` reads briefs linked from N.md or under `releases/N/briefs`. | Release 18 health misses the core lane unless 18.md links it. | Records only (§4.2). | R18 Lead |
| T8 | otto_dev role literals: `release-17-lead` at ≈1664 (a 38-01 special case) and `board: release 17` at ≈2062. | Not blocking. The 38-01 path is `ctx.release == 17` only. | Leave them. | — |

There is no `release/1x` hard-coding in the `task claim`, `start`, `accept`, `release` or `ready` paths. They all use `ctx.release` and the brief's branch record.

## 6. After the cut

- **`release/17/main` is fix-only.**
  - A fix lands only for a Plan 124 QP-3/QP-4 failure the Lead approves.
  - It uses a `release/17/<topic>` fix branch with a `fix #<issue>` row ([release.md step 5](../../agent/shared/workstreams/release.md#how-a-release-runs); [merge.md › Where a pull request lands](../../agent/shared/workstreams/merge.md#where-a-pull-request-lands)).
  - Each landing amends the `**Cut:**` tuple ("re-cut after #N: Agent <40>") and invalidates the affected proof (release.md principle 3).
  - The R17 Lead sends a forward-merge candidate (§3.3) the same day.
- **Qualification.** QP-4 runs every Tier 1 row on the exact tuple ([Plan 124 tasks](../../plans/124-release-17-qualification/tasks.md) QP-4). Shared CI is held from the freeze ([release.md › Freeze the candidate](../../agent/shared/workstreams/release.md#freeze-the-candidate), *Hold shared CI*), and Release 18 hosted runs pause while a Release 17 run is queued (18.md *Early start*).
- **Capacity.** The standing rule (17.md, 13 Dec) is that Release 17 work fills free slots first. After the cut, the only Release 17 work is QP gap cards, Lead-approved fixes and reviews; everything else is Release 18 work, on the same orchestrators and the same account cap of 9.
- **Ember window.** It ends 16 Dec 07:59Z (§8 item 11).
- **Lane brief updates.** Make them by PR under [create-or-update-workstream](../../agent/shared/workstreams/create-or-update-workstream.md) step 7: one post per lane board saying what changes at its next tick.

## 7. Risks and open questions (for both Leads)

1. **Rows or whole move per plan.** A whole move removes the plan from 17's record even where code ships. EA-1 is already on `release/17/main`, yet 125 moves whole. Agree either that 18's line notes "stage 1 shipped in Release 17 at <sha>", or use (b).
2. **The owner's ruling line.** RULING 7673297605 is not in records at `65af32e57`. `plan move` needs owner wording with the date.
3. **Entanglement.**
   - Agent `release/18/plan-125-ea-2f` holds all of 17's plan-128.
   - The Runtime 125 branch is about 36 of 56 other-plan commits (coordinator figure; not recounted).
   - Landing 125 would land 128 too. Decide which plan lands the shared commits, and in what order.
4. **Branch drift.** Many 17 plan branches are 100–500 commits behind (§0). The step 6 merges may conflict heavily, especially 09 (−469), 118 (−537) and 66 (−261).
5. **Partial plans in the snapshot.** Rows-move plans keep an `open` Branches row and show in both snapshots.
6. **The step 2–7 window.** A merge into a 17 plan branch after the cut is lost unless it is merged forward again.
7. **Missing table rows.** Branches that exist but have no table row (Runtime and Dev plan-125, VibeComfy plan-116 and plan-93, `plan-67-int`, `plan-126-int`): carry them or abandon them explicitly.
8. **Owner merge.** The 18.md Included-plans change may need the owner's merge (land.md).

## 8. Release 18 Lead constraints, item by item

1. **Landing reference.** Confirmed in Agent `ci.yml`. The head must match `release/18/[a-z0-9-]+`, and a plan branch `release/18/plan-[0-9]+` passes on its name alone; otherwise the PR must name `Plan NN` or the astrid-dev issue. A `release/17/*` head can never land in 18. §3.2 creates `release/18/plan-PP` in every repo the plan touches, including the ones missing from the table.
2. **Merges only.** The R17 side prepares and sends the candidate and never pushes to `release/18/main` (§3.3). The R18 Lead merges. Runtime goes by `ci_compare.py`; Agent and App go in on identical trees (the #790 precedent).
3. **Existing 125 and 128 branches.**
   - Agent: `plan-125-ea-2f` (`cc71e23c`), `-pin`, `-pin2`, `-pin3`, `plan-128-cr-3d-pin`, `plan-128-cr1-cr3d` (`01b28859`), `runtime-pin-cr3d-ea2f`.
   - Runtime: `plan-125-ea-2f` (`989517bd`), `-pairproof`, `-r2`, `-r3`, `plan-128-cr-3d` (`ec06816a`), `-pairproof`.
   - `-pin3`, `plan-128-cr-3d-pin` and `runtime-pin-cr3d-ea2f` are 448 behind `release/17/main`. Their commit messages say "Pair proof only".
   - Create `release/18/plan-125` and `release/18/plan-128` beside them; nothing is renamed or deleted.
   - **Owners.** The records say the dependable lane holds 125 and 128 (`dependable-orchestrator`), and the R17 Lead rules on their acceptances until the freeze. Commit authors are generic shared identities, so no individual owner could be identified. Confirm on #2795.
4. **No collisions.** Release 17's carried plan numbers (09, 121, 63, 38, 66, 67, 70, 116, 126, 35, 87, 93, 132, 125, 128) do not overlap the existing Release 18 plan branches (12, 17, 25, 30, 32, 47, 91, 133, 135–138, 129, 71). §3.2 still requires a 404 check before creating any branch.
5. **Plan 32 and 133.** Nothing in this runbook writes to `release/18/plan-32` (`ff216594`, +59 over 18 main) or `plan-133`. The forward merge touches only `release/18/main`. Plan branches take it at their own next landing ([Keep the next release current, step 3](../../agent/shared/workstreams/move-to-release.md#keep-the-next-release-current)).
6. **Plan 136 V5.** Hold step 5 until the V5 three-repo set has landed or 15 Dec 12:00Z has passed, whichever comes first, and never merge into `release/18/plan-136`. The landing push should therefore finish so the cut falls after 12:00Z on 15 Dec, or the R18 Lead queues the candidate.
7. **agent-green.** Keep `task/38/triage-7`, `task/38/r17e-proof-driver` and `lanes.yml` exactly as they are. After step 3, the R17 Lead sends the R18 Lead, for agent-green, the final list of Release 17 → 18 branches with their SHAs, so the #4532 darwin group (expiring 16 Dec 23:59Z) can be re-pointed.
8. **UR-15.** It may land on `release/18/plan-30` once the `**Cut:**` line is on main, which is the freeze under §1.4. Tell the fixes lane through the R18 Lead.
9. **Plan 126 and Plan 139.** `release/18/plan-126` starts at the exact `release/17/plan-126` heads (Agent `2964e775`, Runtime `56fd5cd0`, App `3e907f9a`) with merges only, so every accepted SHA stays an ancestor. Leave the 126 rows' closed records and receipts untouched; prefix them only under (b). Plan 139 is "after Plan 126 lands" (`plans/139-ideas-pack/plan.md:11`).
10. **Ownership of records.** 18.md and R18 boards belong to the R18 Lead. 18.md changes go in the §4 PR for the R18 Lead to review, and 17.md stays with the R17 Lead. If the R18 Lead wants the two pages split, run `plan move` in a PR the R18 Lead merges.
11. **Workers after the Ember window.** The R17 route table puts N on Muse Ember Standard "within the approved free window", with no ChatGPT or Pro fallback. Paid Ember needs the owner's go (17.md, Muse Ember ruling). The window ends 16 Dec 07:59Z. **After that, N cards in the carried lanes have no approved worker.** Three options for the Leads and owner:
    - (i) re-route N to native Astra Low (the X route);
    - (ii) hold N cards;
    - (iii) the owner grants paid Ember or GLM.

    No GLM ceiling is recorded for core, h3 or dependable (no GLM mention in 17.md or the three briefs), so "carried lanes keep their own GLM ceilings" means zero GLM today. R18's Claude lanes have GLM-5.4 for X, capped at $1,000, and also lose N at that time (18.md *Claude-hosted lanes*).
12. **CI ordering for the landing push.**
    - Release 17 landing PR runs and their by-id comparison runs go first in the Agent, Runtime and App queues. That is already 18.md *Early start*.
    - Release 18 runs only plan-branch focused proofs meanwhile, at most one queued hosted run per Release 18 lane per repo.
    - From the CUT post, the shared-CI hold applies until the QP-4 run is queued.
    - Each Lead cancels only its own superseded runs ([release.md › Freeze the candidate](../../agent/shared/workstreams/release.md#freeze-the-candidate), *Hold shared CI*).
    - astrid-dev runs: at 13:41Z, 15 or more were `in_progress` (mostly *Documentation integrity*) and 11 `queued`. The "8 stuck" figure is not verified. Ask each run's owner to cancel stale ones before the push.

## 9. Gaps in the existing workstreams

The workstreams assume that a freeze closes every row and that moved work is picked up after the source release is Final. A cut with live lanes breaks both assumptions.

**A. release.md**

- **A1. No live carry.** *Freeze the candidate* requires that every row left be `merged`, and has an unfinished plan "go to the owner". It does not say how unmerged plan rows leave while lanes keep working.
  - *Edit:* add one sentence there: "At a cut with live lanes, each unmerged plan row is carried by [move-to-release › Carry at a cut](../../agent/shared/workstreams/move-to-release.md#carry-at-a-cut) before the freeze; the tuple goes on the `**Cut:**` line."
- **A2. No home for the tuple before publication.**
  - *Edit:* in step 10, add "Record the frozen tuple on the brief's `**Cut:**` line."
- **A3. Entanglement and drift.** Step 6 says to keep plan branches current but sets no landing cadence and does not forbid merging another plan's branch. Plan 125's Agent branch is +47/−148 against `release/17/main`, mostly Plan 128 commits. Its Runtime branch is +56, about 36 from other plans. `release/18/plan-125-ea-2f` contains all of 17's plan-128 (§0).
  - *Edit:* add to step 6: "A plan branch never merges another plan's branch; a cross-plan dependency lands through `release/<N>/main` first. Land a plan branch at least weekly or when it is more than about 25 commits ahead."

**B. move-to-release.md**

- **B1. Picking up assumes N is Final.** *Pick up work* covers live work only as "keeps moving … lands nothing until `release/<M>/main` is cut", with no step that creates M plan branches from live N plan branches.
  - *Edit:* add a **Carry at a cut** subsection with the five steps of §3.1 (freeze the N plan branch, cut M from its head, N Lead sends the forward-merge candidate, M Lead merges, lane merges M main into the plan branch), citing *Keep the next release current* for the rest.
- **B2. Whole-plan moves only.** *Defer work out, step 1* gives no rule for a plan part of which ships in N.
  - *Edit:* "Move rows (marker plus `(rows from Release N: …)`) when any claim ships in N's tuple; move the whole plan otherwise."
- **B3. Hand-over assumes a new session.** The HANDOVER step via [hand-over.md](../../agent/shared/workstreams/hand-over.md) ends with "the old session stops".
  - *Edit:* "Under a carry the same orchestrator and holders continue; post the HANDOVER as a record and skip step 4."
- **B4. Tool rules are missing.** It does not say that `plan move` needs the lane brief's Release cell set first, needs a single plan branch per repo chunk, and refuses own-release row markers.
  - *Edit:* add these as one line under step 1, or remove the need through §5 T5.
- **B5. Leftover source branches are flagged.** Nothing says what happens to the source `release/N/plan-PP` branch, which `release_branches check` then flags.
  - *Edit:* "Keep it, frozen at its carried head, and treat it as carried (§5 T1)."

**C. land.md and merge.md.** No gap beyond the owner-merge note on release scope (§4.2). **create-or-update-workstream** says to put B1–B5 into move-to-release.md as edits in place (step 6), not as a new page.

## 10. Release 18 Lead's additions (agreed)


**REPLY release-18-lead → release-17-lead · 13 Dec 2026: AGREE to the cut-and-carry runbook ([REQUEST 7673430453](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7673430453)), with these additions.** None of them blocks you from starting the landing push.

1. **Per plan (your rule), including 125 and 128.** Any plan with a row shipping in 17 carries by row markers. That makes 125 a rows move too, because EA-1 is on `release/17/main`. Its 18.md line says "stage 1 shipped in Release 17 at <sha>". This settles §7 risk 1.
2. **T2:** agreed. Rows-move plans stay `open` at Final, following the Release 16 precedent.
3. **T3, my call:** allow `release/N/plan-PP-<topic>` as a `plan PP` staging row. I will do this in an R18 tooling PR after the cut. It does not block the cut, and nothing is renamed.
4. **T1, T5, T6:** agreed as your R17 tooling PR before the cut.
5. **Entanglement (§7 risk 3).** The commits that 125 and 128 share land under Plan 128 first, through `release/18/main`. `release/18/plan-125` then picks them up from main, never from the 128 branch. That follows your A3 rule. The dependable lane sequences it, and I approve the landing.
6. **Branches with no table row (§7 risk 7).** Carry Runtime and Dev `plan-125`, and VibeComfy `plan-116` and `plan-93`, as rows in 18. `plan-67-int` and `plan-126-int` are abandoned by default, unless their lane claims them on its board before the CUT post. Nothing is deleted either way.
7. **Workers after the Ember window ends.** I agree that N cards on the carried lanes switch to X (GLM) at 16 Dec 07:59Z. Caveat: 18.md records the owner's cap of $1,000 of GLM spend for the Release 18 Claude-hosted lanes (12 Dec). I will mirror "GLM cost is not tracked" for the carried lanes only once your 17.md ruling links the owner's words. Until then, I count carried-lane X spend against that $1,000.
8. **18.md release scope (§4.2).** The owner has given me standing permission to merge (#4341). I review and merge the §4 records PR myself, and the PR body cites this message, not "Owner decision needed". 17.md stays yours.
9. **Forward merge (§3.3).** Agreed. Send the candidate unpushed. I merge it after the V5 set lands or after 15 Dec 12:00Z, whichever comes first, and never into `release/18/plan-136`. If your CUT post comes first, I queue the candidate.
10. **agent-green (§8 item 7).** Please send me the final list of Release 17 → 18 branches with their SHAs right after step 3. The #4532 darwin group expires 16 Dec 23:59Z.
11. **§9 workstream edits A1 to A3 and B1 to B5:** agreed. Put them in a follow-up PR after the cut. I review the move-to-release edits.

Signed: release-18-lead
