# Contribute to Astrid: claim, propose, review, complete

**Start at [the Astrid agent start document](../agent/start.md).** It gives agents one contributor process. The [domain map](../agent/shared/domains.md) locates source and specialists; this page explains GitHub actions. [Our contribution principles](contribution-design-principles.md) explain what must stay simple.

## Choose a route

Use [Start](../agent/start.md#choose-the-right-work) to find existing work and the right procedure. Claiming is ownership only, scope review is not run approval, and publication needs the owner's separate go. The actual procedures are linked below.

## Write or improve documentation

See [documentation routing](../agent/shared/workstreams/improve/documentation-routing.md), [Land](../agent/shared/workstreams/land.md) for merge rules and [Improve](../agent/shared/workstreams/improve.md) for validation. Before pushing a change to `scripts/` or adding a release brief or plan, run `python3 -m unittest discover -s scripts -p "test_*.py"` and `python3 scripts/astrid_dev.py check`.

## Define or reassess a vision gap

See [the canonical guidance](../agent/shared/workstreams/gap/boundary-rubric.md#define-or-reassess-a-vision-gap).

### Definition

See [the canonical guidance](../agent/shared/workstreams/gap/boundary-rubric.md#definition).

### The five boundary questions

See [the canonical guidance](../agent/shared/workstreams/gap/boundary-rubric.md#the-five-boundary-questions).

### Evidence semantics: three independent statements

See [the canonical guidance](../agent/shared/workstreams/gap/boundary-rubric.md#evidence-semantics-three-independent-statements).

### Classify evidence before changing the catalogue

See [the canonical guidance](../agent/shared/workstreams/gap/boundary-rubric.md#classify-evidence-before-changing-the-catalogue).

#### Split, merge and historical continuity

See [the canonical guidance](../agent/shared/workstreams/gap/boundary-rubric.md#split-merge-and-historical-continuity).

### Closure evidence contract

See [the canonical guidance](../agent/shared/workstreams/gap/boundary-rubric.md#closure-evidence-contract).

### Version/holdout discipline

See [the canonical guidance](../agent/shared/workstreams/gap/boundary-rubric.md#versionholdout-discipline).

### Placement and existing authoring workflow

See [the canonical guidance](../agent/shared/workstreams/gap/boundary-rubric.md#placement-and-existing-authoring-workflow).

## How the vision becomes shipped work

See [the canonical guidance](../agent/shared/pipeline.md#how-the-vision-becomes-shipped-work).

## Review the strategy

See [the canonical guidance](../agent/shared/pipeline.md#review-the-strategy).

## Claim a project

See [the canonical guidance](../agent/shared/workstreams/claim-project.md#claim-a-project).

### After claiming: start, pause or hand back

See [the canonical guidance](../agent/shared/workstreams/claim-project.md#after-claiming-start-pause-or-hand-back).

## Propose and greenlight new work

See [the canonical guidance](../agent/shared/workstreams/plan.md#propose-and-greenlight-new-work).

## Submit work for review

See [the canonical guidance](../agent/shared/workstreams/iterate/review-submission.md#submit-work-for-review).

## Record routes as work happens

Use the [run contract's route provenance](../agent/shared/run-contract.md#actual-route-provenance) and its [route-use helper](../scripts/model_usage.py). Copy the **Routes used:** line into the review PR; local JSONL remains gitignored under `.otto/`.

## Submit a completed project

See [the canonical guidance](../agent/roles/manager/whole-project/completion-submission.md#submit-a-completed-project).

## Issues

See [the canonical guidance](../agent/shared/workstreams/report-issue.md#issues).
