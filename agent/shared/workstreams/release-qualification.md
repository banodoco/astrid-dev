---
description: Qualify a release against its served baseline and installed user journeys with an evidence-backed verdict.
---

# Release qualification

## When to use

Every release, from the day its scope is agreed. The Lead opens the release's [qualification plan](../glossary.md) with the release ([release](release.md#procedure), step 1).

## Outcome

By the freeze, a one-page verdict on whether the candidate meets the release's bar, with evidence.

## Inputs

The release page and its lane briefs, the served release's runs and heads, each plan's proof, and the qualification plan: its `plan.md`, `inputs.md`, `tasks.md` and `checks.md` board ([template](../../../templates/project/qualification/template.toml)).

## Procedure

Own the independent verdict for each claim. While awaiting freeze or hardware, compare current results by test ID, preserve applicable signed evidence and identify missing proof. Recheck affected claims after each landing. Route product failures to their owners and verify repairs. Reserve final judgment for the frozen candidate with the required evidence.

## Completion

Every row of the plan's `checks.md` is closed by evidence and the Lead holds the verdict.

## Who

The **Qualifier** is the manager of the release's qualification plan, a project of the `qualification` template. It reports to the release [Lead](../../roles/leader.md) and runs the plan as any [manager](../../roles/manager/whole-project.md) does, with these places:

- **Start:** the Lead starts it by [start a session](start-session.md#procedure), in the launch table's Qualifier row.
- **Board:** the plan's board, `board: release <N> qualification`, opened before the launch line names it ([boards](../run-contract.md#coordination-boards-and-check-ins)). Its hourly STATUS goes there, where the Lead reads it. Its rolling ChatGPT queue is the [rolling queue](../../roles/leader/lane-orchestrators.md#rolling-queue).
- **Owner decisions:** the plan's `inputs.md`, under Run start, with the owner's words and dates. Its host (where it runs, and the workstream that sets it up) is named there and in its launch message.
- **Progress:** `checks.md` holds each row's state and `tasks.md` the units that build the `new` rows, plus one standing task for running the checklist. Closing a unit follows [close a task](close-task.md); records follow the [run contract](../run-contract.md#coordination-boards-and-check-ins); proof follows [who proves what](../pipeline.md#who-proves-what). Who decides what is the run contract's [table](../run-contract.md#who-answers-for-a-run).

The Qualifier finds, measures, records and reports. It never decides that a failure is acceptable: that is the Lead's recommendation and the owner's call.

**What it reads.** At each check-in it lists the open and merged pull requests into `release/<N>/main` itself; GitHub is the record of what is landing, so nobody relays it. A plan PR opening is its cue to write that plan's row. It reports to the Lead on the Lead's board (one line per landing: pass, fail, or the new failure ids), and sends a failure in a plan's code to that plan's manager's board (a lane that keeps one board for all its plans names it in its brief). The Lead answers on the qualification board.

## The bar

Each release records its bar in its qualification plan's `checks.md` ([Release 16's](../../../plans/115-release-16-qualification/checks.md) is the model).

- **Tier 1 blocks shipping:**
  - no new failures against the published previous release, by id, whole run to whole run, in every repository, **on every OS the release claims** ([the OS-coverage table](#os-coverage-of-the-tier-1-bar) names them; a platform with no row is unqualified, not assumed);
  - each promise of the release works on a real installed build of the frozen candidate;
  - Agent writes open in the App;
  - update from the previous release, plus rollback;
  - nothing harmful;
  - the owner's go on exact SHAs.
- **Tier 2** should pass, or ship as a known issue with the owner's OK.
- **Tier 3** is not this release.

### OS coverage of the Tier-1 bar

The bar is per platform, and each row names the exact hosted job that proves it. A row that does not run, is skipped or is cancelled is unqualified for that platform; the platform's release notes then say so explicitly, and the owner decides whether to ship it unqualified. No platform is silently covered by another.

| Platform | Repository | Hosted job (workflow) | What it proves |
| --- | --- | --- | --- |
| Linux | astrid-runtime, astrid-agent, astrid-app, VibeComfy | the `unit`, `portability`, `sandbox-process-control` and `boundary` jobs on `ubuntu-latest` | The baseline: install, update, rollback, generation and the whole run-to-run comparison run here first. |
| Windows | astrid-agent | `ci.yml` `windows-native-and-installer`; `chat.yml` `windows-launchers`; `journey.yml` `windows-2022` rows; `windows-journey.yml` `windows-journey`; `windows-install-guard.yml` `windows-install-guard`; `windows-runtime-retention.yml` `windows-runtime-retention` | Native build and installer, launchers, the install/update journey, the install guard, and runtime retention on Windows. |
| Windows | astrid-app | `test.yml` `windows-native-and-installer`; `direct-journey.yml` `windows-journey` | The App's native install and direct journey on Windows. |
| Windows | VibeComfy | `ci.yml` `workflow-bundle-imports` and `workflow-loading-compatibility` (`windows-latest`) | Workflow bundle import and loading compatibility on Windows. |
| macOS | astrid-agent | `ci.yml` `darwin-native` | The Darwin peer-identity and custody paths, on a real macOS runner. |

**Hosted-runner congestion and the EC2 offload.** Hosted Windows and macOS runners are the freeze's scarcest venue. When a Windows or macOS job cannot be scheduled on the hosted runner the release needs — the queue shows `in_progress==0 && queued>0` — the Qualifier does not wait it out: it records the stall and offloads that row's proof to AWS EC2, running Windows Server on an owner-authorized instance with the same job definition and the same candidate bytes, and binds the result to the row exactly as a hosted run would. Offloaded proof is proof only when it runs the frozen candidate and its job as written; a different tuple, an interim copy or a smaller suite does not stand in.

**Tier-3 owner billing escalation on a 15-minute stall.** A hosted job that stays `in_progress==0 && queued>0` for **15 minutes** is a billing or capacity problem, not a queue to sit behind: the Qualifier posts it to the owner (Tier-3, owner-only) with the job, run id and the waiting time, and **immediately offloads the row's proof to AWS EC2** rather than leaving the freeze blocked. Waiting longer, or silently dropping the row, both fail the bar. Rehearse this path (a deliberate 15-minute hold is not needed; confirm the EC2 route and instance are ready before the freeze) so the escalation is a runbook step, not a discovery.

**Rolled back** means the product's own rollback, not a reinstall, restores the previous release's exact App, Agent and Runtime versions. Its Runtime starts and opens a project saved under the new release, timeline identical wherever it can represent it; one edit saves; updating again works.

## The coverage map is the backlog

Each row of the `checks.md` checklist has **Covered by** (plan, task, evidence), **Gap**, a **State** and a kind:
- **re-run:** the plan's own tool, wrapped, on the candidate, so numbers stay comparable (same method);
- **new:** a gap nobody covers; only these are built;
- **N/A:** with the reason.

**Every plan's claims left join the map** when its PR into the release branch opens: each `claims left:` in its rows ([who proves what](../pipeline.md#who-proves-what)) becomes a checklist row, or is added to an existing row's Covered by, or is named as a limit in the verdict. At the same moment the Qualifier checks the plan's Progress claims against the run ids they cite.

Each row runs as written, with its exact command and inputs, on the candidate's own bytes: the frozen SHAs, manifest and artifacts, never an interim tuple, rebuilt copy or sibling commit standing in. A row that cannot run as written is a gap, not a pass.

Order rows by user harm, then freeze risk. Name the row before writing any script; a re-run row needs no new code. A new row's building is a unit in the plan's `tasks.md`: a no-network packet, or it stays with the Qualifier (installed runs, hosted CI, harm).

## Phases

Each part starts when what it depends on stops moving:

- **With the scope:** the bar. It depends only on the release's promises, so writing it first lets each plan aim at it; a scope change edits it.
- **Phase 0**, any time after: each repository's previous-release reference set (it never changes), and the journeys whose inputs are stable, such as update and rollback from the previous release. Dry-run them on each landing.
- **When a plan's PR into the release branch opens:** that plan's row, written against its completion list, and run when it lands. A check written against code still moving is rewritten later.
- **The freeze** is the cut minus the time for a full Phase 1, one fix and a re-run; the Lead sets it from that, not from the calendar.
- **Phase 1**, on the frozen candidate: everything, timing-sensitive journeys twice, then the one-page verdict. Run the [install and update harness](#install-and-update-harness) twice.


## Install and update harness

The Agent [installed update journey](https://github.com/banodoco/astrid-agent/blob/release/16/main/docs/qualification/update-rollback-leg.md) starts with a fresh install of the served release, saves a project, and uses Update now to reach the candidate. While the candidate is live it saves the project, then forces a worker-scoped health failure. The update worker's own records must show that its candidate health check failed and the product's rollback ran. The restored App, Agent and Runtime identities must match the served installation; the restored App must reopen the candidate-saved project with its comparable projection intact. An old-Runtime edit and a distinct successful re-update complete the journey. Each stage is gated by receipts; missing evidence, cleanup or the final lifecycle gate fails closed. This Linux installed journey does not prove other platforms or a different tuple, and offline tests or partial stages do not prove a hosted pass.

In Phase 0, dry-run the workflow on an interim aligned tuple to catch wiring and venue problems; that result is diagnostic. In Phase 1 the previous release is the served release and the frozen candidate is the candidate; run the row twice for timing. The Qualifier dispatches one run at a time in a free CI slot. A later release re-runs this same row with new inputs; the Qualifier adds nothing new for it.

Use full, fetchable commit SHAs and hashes from the release records, not inferred pins. The served manifest supplies the old Agent and Runtime pins; independently capture the served App build identity. The old launcher and stopped-path inputs are shared journey provenance: this direct leg exercises neither Pinokio launch nor the separate stopped path.

| Input | Where the value comes from |
| --- | --- |
| `served_release` | The published previous release number in its served manifest and observed Runtime identity. |
| `served_app_sha` | The independently observed served App build commit, checked against the built App and exported manifest. |
| `old_launcher_ref` | The previous release's recorded launcher commit. |
| `stopped_path_agent_ref` | The recorded Agent commit selected for the separate stopped path in the shared journey inputs. |
| `candidate` | The frozen release record: full `agent`, `app`, `runtime`, `pinokio` SHAs; `manifest_sha256` from the candidate manifest bytes; `artifacts` SHA-256 hashes from its `public/install`, `public/install.sh`, and `public/install.ps1` bootstrap artifacts. For Phase 0 use the corresponding interim tuple and rendered artifacts. |

Select the single job in [journey.yml](https://github.com/banodoco/astrid-agent/blob/release/16/main/.github/workflows/journey.yml), using the reviewed, fetchable workflow ref. Its hosted driver is [journey_hosted_update.py](https://github.com/banodoco/astrid-agent/blob/release/16/main/scripts/journey_hosted_update.py):

```sh
candidate='{"agent":"<AGENT_SHA>","app":"<APP_SHA>","runtime":"<RUNTIME_SHA>","pinokio":"<PINOKIO_SHA>","manifest_sha256":"<MANIFEST_SHA256>","artifacts":{"public/install":"<INSTALL_SHA256>","public/install.sh":"<INSTALL_SH_SHA256>","public/install.ps1":"<INSTALL_PS1_SHA256>"}}'
gh workflow run journey.yml -R banodoco/astrid-agent --ref '<FETCHABLE_WORKFLOW_REF>' -f update_rollback_only=true -f served_release='<SERVED_RELEASE>' -f served_app_sha='<SERVED_APP_SHA>' -f candidate="$candidate" -f old_launcher_ref='<OLD_LAUNCHER_SHA>' -f stopped_path_agent_ref='<STOPPED_PATH_AGENT_SHA>'
```

Read `update-attempt/report.json` in the `update-rollback-receipts` artifact for status, cleanup, receipt validation and failed or skipped stages. Its stages are `admission`, `fixture`, `before_projection`, `baseline`, `update`, `candidate_save`, `candidate_projection`, `failure`, `rollback`, `rollback_projection`, `old_edit`, `reupdate` and `final_projection`. Inspect `complete-receipt.json` and `receipt-validation.json` (`errors` must be empty), the stage evidence and the workflow's final lifecycle gate. In `failure/`, check the linked request, job and transaction, `journal-phases/`, worker verification traceback and restored identity; `fault/reject.log` is the native refusal witness. The required observed phase order is `switched`, `rollback_selected`, `rolled_back`. Compare the reopened candidate-saved revision and projection, subject to recorded exclusions, then check the old edit, distinct re-update and final projection. The `update` and `failure` stages describe the same forced operation. See [forced receipt order](https://github.com/banodoco/astrid-agent/blob/release/16/main/docs/qualification/update-forced-order.md) and [failure injection](https://github.com/banodoco/astrid-agent/blob/release/16/main/docs/qualification/update-hosted-failure-injection.md).

Triage the first failed gate as harness, product, or venue. The workflow prepares fixture media before installation and removes host ffmpeg to preserve tool provenance; its `always()` step cleans up the worker fault and hosted intercept. Check cleanup and delete interim-tuple branches after diagnostic use.

The [PR's hosted evidence](https://github.com/banodoco/astrid-agent/pull/708) uses an interim tuple, not the frozen candidate, and exercises only served release 15, the required floor; older served releases remain untested. The Lead accepted the replacement of `last-run.json` with linked worker, transaction, traceback, refusal and printed-outcome evidence as a claim left. The legacy `post_update_identity` field in `report.json` remains `not-run`; receipt validation covers identity.

## Autonomy

The Qualifier orders its own backlog, cuts its own issue cards, and takes free CI slots, landing gates first. It escalates only landing into the release branch, a failure it judges harmful, freeze risk, and disagreement with a plan's numbers (post both numbers). It never fixes plan code; findings go to the owning plan's manager's board.

## Lessons from Release 15

- Check which version is actually installed before trusting a measurement: the App's pins can install another plan's Runtime.
- Rebuild fixtures from a recipe in a repository; never hold one only in a session's container.
- Forward the previous release's harness fixes, or its journey workflows cannot pass.
