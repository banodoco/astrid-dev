# Inputs — Run a generation job on Modal

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — the owner requested a populated Release 18 lane and independent Astra reviews on 11 Dec 2026. Confirm the bounded scope, sequencing and review limit before activation. Next: owner records the selected slice and any exceptions before dispatch.

**Prior art:** [RunPod transport](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/packs/runpod/remote_placement.py#L127-L166) couples a pod claim to file transfer. [Modal jobs](https://modal.com/docs/guide/job-queue) return a call ID. [FunctionCall](https://modal.com/docs/reference/modal.FunctionCall) supports cancellation. [Model volumes](https://modal.com/docs/guide/model-weights) let the worker reuse pinned weights. Recheck SDK semantics and pin the supported version at R18-0.

**Approach:** Use a separate `cloud_tools` pack contributing `modal` to `generation.machine`. This intentionally tests that contribution keys can differ from pack names. Keep the optional SDK import inside the admitted entry. Reuse the standard credential references and [Plan 132 transfer findings](../132-faster-cloud-takes/plan.md). Never import RunPod transport or assume a retained lease.

**Challenge:** Independent Astra planning review in [evidence](evidence/sense-check.md). Resolve any blocking findings before readiness.

**Proof and limits:** Offline provider doubles and a generated clip exercise the normal task boundary. Simulated responses cannot prove remote capacity, price, cancellation timing, output quality or warm performance. Preserve all [H3 build checks](https://github.com/banodoco/astrid-dev/issues/3819#issuecomment-7560455150).

**Review rounds:** Pending — propose R (at most 1) after M5 for lifecycle and cost controls. Planning critiques do not consume execution rounds.

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

## Owner decisions

- D1 — Pending. Recommend explicit selection of an operator-deployed, pinned worker only. If the selected deployment or approved model cache is absent, give setup instructions before submission. No implicit deployment or provider substitution.
- D2 — Pending. Recommend one job at a time for the first proof. Require a conservative cost ceiling including setup, storage and transfer or refuse to submit. Plan 34 records separate live consent. The former Plan 132 authorization does not transfer.

## Source identities

Planning references only. [Agent](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234) at `fc7f52217183ef595262af63df6bab43e8863234`, [Dev](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866) at `373d248fbb6457a37170905d624946ec2943c866`. Reconcile on the actual Release 18 base under R18-0. Record astrid-agent `release/18/main` and `release/18/plan-133` SHAs, retained upstream commits, fixture identities and proof commands before affected work. Land through that plan branch into the release branch. None cut by this proposal.

## References

[Lane integration decisions](../../releases/18/briefs/portable-generation.md#plans-and-order) · [Closure route](../../vision/gaps/F-008-portable-generation.md#route-to-closure) · [Planning review](evidence/sense-check.md)
