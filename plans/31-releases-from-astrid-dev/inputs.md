# Inputs — Releases defined and published from astrid-dev

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Release-led strategy direction (10 Nov 2026):** The owner asked that each release be planned in advance as a living strategy document, showing a one-line highlight, fuller outcome, included plans with one-line reasons, and intended approach. The top-level strategy should mostly summarize those releases. This amends the earlier JSON-only record design: `releases/<N>.md` is the human-readable draft and the permanent final ledger entry, with a machine-readable pin block added only for final publication. The draft/strategy consistency check can land as an ordinary documentation improvement now; the publish gate, final-record migration and product integrations remain Plan 31's separately authorized work. A draft must never imply a go to ship, and old records must be imported from actual receipts only. No separate Markdown log or duplicate release plan.


**Scope decision:** Accepted — Accepted for Release 16 on 28 November 2026 by the owner, in the [planning session](https://claude.ai/code/session_011EzfW1gtAhRQwk8pgJMzhG): "Lets just do the first 4 in this release", as the dependable lane's rolling queue, CPU and Linux scope, sliced to the cut in tasks.md's `Release 16 slice`. Earlier: on 8 Nov 2026 the owner asked for releases to be defined and published from astrid-dev, with CI and protection, as a new project that starts after Plan 29 ([planning session](https://claude.ai/code/session_011EzfVzreGCJJQnTuXpbib9)). Next: the owner answers the open decisions below and confirms the scope.

**Run start:** Lane [dependable](../../releases/16/briefs/dependable.md): the brief records the owner's go, authority and limits. Queued on 28 November 2026 (owner, in the [planning session](https://claude.ai/code/session_011EzfW1gtAhRQwk8pgJMzhG)); that run used the `Release 16 slice` in [tasks.md](tasks.md). Release 17 uses the carried review rows and the separate `R17-31-RL-1a` card under the [Lead’s ruling](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7424064982).

**Prior art:** read-only maps of the release number in the App, Agent, Runtime and Pinokio at App `915bfa84d87268038f396dc999dc2095683e5d8a`, plus two independent design reviews ([planning session](https://claude.ai/code/session_011EzfVzreGCJJQnTuXpbib9)). Key findings:
- The integer `release` is checked as an integer in every repository and persisted on users' disks, so switching the wire format would cost 8–12 days.
- On App `main`, `pin.mjs` added 1 on every pin run, which is how release went from 1 to 9 on 7 Nov.
- At least six consumers read the manifest from an App checkout or image, not from astrid.haus.
- The vision feed already publishes from astrid-dev to a generated-only branch, after testing with the App's parser.
- astrid-dev `main` and App `main` are unprotected, and every product repository is public. *(Since 11 Nov 2026, astrid-dev `main` requires a pull request and two status checks, but no approval or code-owner review.)*

**Approach:** astrid-dev release records, checked by CI with the App's existing manifest check, published like the vision feed. The App syncs one generated copy, so nothing in the Agent, Runtime or Pinokio changes. This replaces Plan 29's UR-8b (version helper, App PR #208), UR-8c (markdown log, astrid-dev PR #82) and UR-8d, and UR-8's tuple guard.

**Challenge:** Reviewed — two independent high-judgment reviews ([planning session](https://claude.ai/code/session_011EzfVzreGCJJQnTuXpbib9)). The first kept the App manifest as the source. The owner then asked for astrid-dev as the source, and the second review, briefed for the simplest reliable design, chose syncing a generated App copy over having astrid.haus serve the manifest at runtime. Proxying would add server code to the install path, make installs depend on GitHub at install time, and change five consumers. It also cut signatures, a separate go-check bot, version arithmetic and the markdown log.

A third high-judgment review on 8 Nov 2026, after Plan 29's lessons ([planning session](https://claude.ai/code/session_011EzfVzreGCJJQnTuXpbib9)), split the four tasks into twelve plus an owner row and resized the plan from 6–7 to about 12.5 days. All of its findings were accepted:
- Work lands on `int/31` with a go-live task (RL-G), instead of PRs on `main`.
- The fail-closed gate is its own S task, not inside an N task.
- Each commit must be an ancestor of its repository's `main`. Fetchable isn't enough, because GitHub serves fork and PR commits through the parent.
- `CODEOWNERS` covers the publishing code as well as `releases/`.
- A typed shared manifest schema (RL-2a) replaces the hand-written parsers.
- `release-contract` checks against the App branch the PR targets, so it can be proven before Release.
- The deletion list is updated for what Plan 29's UR-8 already removed. Deleting `release-guard` needs an owner row (O-2), since Plan 29 makes it required.
- The sync stays off behind an owner-set variable, runs the App's checks itself before pushing, and is a named Release-skill step.
- RL-3 adds `QuietUpdateNotice.tsx` and the local launcher, and shows "an earlier version" for a release with no version.
- A worker setup script for the App (RL-0) lets workers run the proofs. Proofs that need other repositories are labelled hosted.
- The plan is phased, because it is over ten days.

**Review rounds:** The Release 16 slice has at most one closing round, R16-31-R, after its frozen rehearsal. The historical whole-plan recommendation was at most three rounds. [Release 16 review card](tasks.md#release-16-slice).

**Ambiguity pass:** Pending. The tasks include X and S, and other agents will run them, so N helpers run one per task group before the plan starts, resolving choices from code and listing only real owner decisions. It waits for the start because Release 10 and the Green mains rule change the files it reads. Next: run it when the owner gives the go.

**Proof and limits:** see [plan.md](plan.md#completion). astrid-dev `main` protection is a prerequisite for the first publish. A release goes live within one sync interval plus a deploy.

## Owner decisions

Already decided (8 Nov 2026, recorded in [Plan 29's inputs](../29-update-and-release/inputs.md#owner-decisions), decisions 7–8):
- **Versions:** `major.minor.patch`, patch by default, minor or major only when the owner declares it. Release 10 is `0.0.10`.
- **Wire ordering:** the integer `release` stays the ordering key.
- **Required:** its own per-release decision with a reason, never implied by kind. Kind changes no behaviour for now.
- **History:** it starts at a legacy record for the release *actually live when the work starts*. The 8 Nov prediction that this would be Release 10 is no longer reliable; check the served manifest and publication receipts at implementation time.
- **Hosted App deploys** are not releases.
- **Source:** astrid-dev defines and publishes each release. This replaces Plan 29 decision 9's "App manifest stays the source".

**Owner direction, 25 November 2026:** contributors and their agents must independently prepare a coherent tentative manifest and matching installers from the active release branches, without waiting for a Release Lead or a pre-created artifact. Fresh sessions resolve the latest coherent snapshot; replay uses its receipt. Update the existing tester documents now for Release 15 and make them the reusable Windows/Linux testing workflow in RL-1e. The trigger was a Release 15 tester finding only Release 13 manifests on the old tester branches. Keep production publication authority, release ordering and safety intact; same-release updates require focused proof.

Open, each with a recommendation:
1. **Sync trigger and push identity:** a scheduled pull plus a manual run, or an instant push from astrid-dev. Recommend the scheduled pull. Either way, the sync pushes to App `main`, which will be protected. The workflow token probably can't be put on a ruleset bypass list (unconfirmed; confirm at start). If so, the sync needs a GitHub App or deploy key that can write only to the App. That is a new credential, the owner sets it up, and RL-2c becomes S.
2. **Who can approve a release:** only the owner in `CODEOWNERS`, or any maintainer. Recommend only the owner.
3. **Protection timing:** protect astrid-dev `main` now, since it's required before the first publish. App `main` follows (owner row O-2). Recommend now.
4. **Versions for past releases:** the legacy record maps releases 1 to N as `0.0.<n>`, so every existing install has a version to show. Recommend yes.
5. **Phasing:** phase 1 is publishing from astrid-dev; phase 2 is versions on screen (RL-3, about a day). Recommend these phases. RL-3 could instead join phase 1 for one go-live, at the cost of a longer first review.

**Decided for Release 16 (owner, 28 November 2026, in the [planning session](https://claude.ai/code/session_011EzfW1gtAhRQwk8pgJMzhG): "Agree with all your recommendations"):**
- **D1 Route:** Release 16 publishes by hand from its owner-approved Final record (render, the App's generated copy, the existing release guard, an App `main` fast-forward). Automatic publication and branch protection (O-1, O-2) are Release 17. This replaces open decision 3's "protect now" for Release 16.
- **D2 Versions:** Releases 1–15 show as `0.0.1`–`0.0.15` and Release 16 as `0.1.0`; "an earlier version" stays the fallback. This answers open decision 4 (yes).
- **D3 Required floor:** carry the published floor, Release 15, with Release 15's reason.
- **D4 Approver:** the owner only. This answers open decision 2. The login is `peteromallet` (29 Nov, the Lead, from the repositories' history: the owner's account, which publishes App `main`). Limit: the dependable orchestrator on the owner's computer also posts as `peteromallet`, so the check proves the account approved, not that a person did. Only the owner approves the Final PR; no agent using her account may.
- **Before publication:** Release 15 updates to Release 16 through Update now on Linux, then rolls back. This is row 3 of the [Release 16 qualification bar](../115-release-16-qualification/checks.md), not a Plan 31 unit.
- **Early start:** R16-31-1 and R16-31-2, which change astrid-dev only, start now in a chat of their own, outside the four-plan limit.

## Source identities

Record exact base SHAs when each task starts. Land all work on `int/31-releases-from-astrid-dev`, in astrid-dev and the App, cut from each `main` when the run starts. Only the Release skill moves either branch to `main` (RL-G).


## Proposed Release 16 scope reconciliation (25 November 2026)

This is a proposed scoping amendment from [SYN-01](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md); scope, execution and publication remain subject to the existing independent reviews and owner decisions. Existing task progress, accepted decisions and historical evidence remain unchanged. Where historical sequencing differs, the following describes the proposed R16 task-level sequencing; it does not change existing delivery authority.

**D-SYN-1 — proposed, not accepted:**

Adopt a bounded R16 gate: every **effective required status on the exact candidate** must pass; every retained positive/negative release journey must pass; no known harm, supported-path failure, new/lost failure, or unclassified failure may be accepted. Build a complete executed inventory against the actually served predecessor, with repository, job family, OS/architecture, selector/configuration and full test identity. Combine shards within each job family; shard is provenance, not identity. Preserve duplicate/subtest accounting explicitly. Missing/skipped/cancelled/not-collected cases, newly quarantined cases and absent proof are not passes. Formerly-red disappearing cases need a documented removal/equivalence decision, just as formerly-green missing cases do.

An **actually executed, nonrequired inherited red** may remain only with a named, evidence-backed nonharm classification, owner acceptance, and a later owner/task. Candidate-equal or old does not mean harmless. In particular, the latest #2002 descriptor and occurrence-precondition groups remain unclassified until investigated. No change to assertions, required names, gates, bypass rules or job selection merely to produce this result. P91's full green cleanup remains R17. If the actual protection or owner policy instead demands all jobs green, that is binding: fund the minimum required repairs or hold R16. Record this choice in P31 inputs and remove contradictory literal all-green wording only through the approved canonical amendment.

P31 stays in R16. RL-3 visible 0.1.0 and final review precede the first authorized Final transition. Keep the legacy integer for order and required floor; semantic display is a validated mapping. Carry forward the **actual published floor** (15 if the present R15 candidate publishes, otherwise the then-served floor); minor does not mean required. Floor 16 needs an explicit reason and mixed-version/migration proof. Preserve RL-3's primary-UI fallback **“an earlier version”** for unmapped legacy releases, with exact legacy integer in diagnostics/records; do not invent public semantic versions. P58's existing record reader/generator is the only strategy/publication record home.

Proposed D-SYN-1 requires an exact legacy anchor and display policy, actual published floor, generated-only sync, protected owner transition, safe deployment interval and approval invalidation. Retain any stricter owner rule until explicitly amended. Effective protection is a required fact, not an assumption from checked-in YAML.
