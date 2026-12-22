# How to compare the workers fairly

Use the [run guide](worker-replay.md) for execution. The [pilot](worker-replay-pilot.md) identified failure modes under unequal conditions. Run **both** Kimi K3.1 Pro and GPT-6.3 Astra afresh. Use the same controller for both.

## Freeze the comparison before launch

Record the batch ID, date, case list, [briefs](../scripts/worker_replay/briefs), input hashes, model and provider versions, OMP version, test environment, visible selectors, private checks and decision rules. Commit the protocol and hash any private materials before inspecting submissions. Check each test on the untouched base and historical solution. Document known failures, skips and missing dependencies.

The primary outcome is **accepted by the deadline** on five completed implementation tasks and one integration. Report integration separately too. Keep R1.3 separate because only its offline repair was approved. Score design and reviews independently. Tasks within plans share context, and two reviews examine related implementation work. Never count test assertions or those reviews as independent coding wins.

Shuffle pairs with a recorded seed. Within the six primary pairs, start each model first three times. Split the other four starts equally. Pair runs closely with equal concurrency. Give each arm a fresh copy of the same snapshot, identical brief, OMP at high effort, file tools only and no helpers, shared memory, fallback, live services or operator hints. Verify the actual model on every turn.

## Keep feedback symmetrical

Allow 45 minutes per arm, including repairs. Preserve the first submission. Return only visible check results under the same selection and truncation rules. Stop on success, the third occurrence of the same failure or the deadline. Define recurrence before launch using stable failing case IDs or normalized collection errors. Give read-only reviews one round. Keep historical solutions, later tests, private probes and reviewer findings hidden throughout. Score the first and final submissions separately. Never select the best intermediate patch.

## Judge blind

Randomize anonymous submission IDs independently of run order. Remove provider names, timestamps and cost information from review copies. Two reviewers independently compare each submission with its brief, permitted files and the following requirements. Record evidence for each pass, failure or unknown. Resolve disagreements through a third blind reviewer before revealing identities. These are human judgments supported by tests.

| Case | What reviewers must establish |
| --- | --- |
| R18-1 | Load both versions in either order without cache bleed. Preserve six v1 operations. Reject invalid v2 capabilities before effects and keep per-call providers lease-free. |
| R18-6 | A valid bounded call succeeds. Refuse changed, fabricated, expired or incomplete approvals before transfer. Recheck at host and prevent a second charge. |
| ID-2 | Reject invalid output before writes for known, measured and frozen geometry. Preserve omission, valid prefixes and request identity. |
| MAN-1 | Both unchanged failures pass without a build. Match selected graph, assets and node recipes deterministically. Refuse missing metadata and preserve attached-build precedence. |
| 38-L7 | Witness two fresh Linux launches, distinct single-use evidence and bracketed identity checks. Reject lost custody, stale or injected evidence. Avoid claims about later retirement. |
| CS-16.1 | Resolve only runner and documentation. Verify all four declared file and node routes, ordinary routing, complex selectors, deselections, separate reports and zero-run refusal. |
| R1.3 | After accepted submission or ID persistence ambiguity, recover or preserve uncertainty through expiry without resubmission. Distinguish definite refusals. |
| OCD-4 | Trace all three producer examples. Distinguish placement, source and local time. Specify discovery and refusal without execution. |
| 32-RS1 | Ground verdict and material findings in reproducible contract defects. Check compatibility, trust, retries and settlement. Separate future implementation obligations. |
| 38-RS1a | Compare both Linux reports and assess the corrected producer alone. Both arms use baseline consumer c4f054dc. Flag the unavailable historical consumer and limits of integration evidence. |

Require all material obligations, scope compliance and any requested regression coverage. For reviews record missed blockers and unsupported blockers separately. A private helper rename alone cannot establish a defect. Reproduce the behavior through the specified interface on both arms. Never relax an explicitly required public contract.

## Decide and record

Count a worker timeout or broken submission as failure. Mark outages, invalid controls or missing evidence inconclusive. Preserve the reason, rerun affected pairs together and disclose exclusions. Publish paired outcomes, first-pass results, repairs, elapsed time, cost and serious regressions before recommending any routing change.

Use this small batch to select risks for a fresh holdout. For example, to bound the probability of a Kimi-only loss below 5% with 95% one-sided confidence after zero losses, plan at least 59 independent representative pairs. Freeze the margin, sample size and stop rule first. Count related tasks as a cluster and reserve unseen plans. A material safety regression warrants investigation before expansion.
