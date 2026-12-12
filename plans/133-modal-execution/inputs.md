# Inputs — Run a generation job on Modal

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — on 12 Dec 2026 the owner opened all seven offline [lane](../../releases/18/briefs/portable-generation.md) builds and Release 18 product branches in Codex session `01a266c5-867b-7000-b3de-8089d51846ab` ([board #4080](https://github.com/banodoco/astrid-dev/issues/4080)). Build and test the Modal pack offline through M5. No GPU, paid use, deployment, external transfer or publication.

**Prior art:** [RunPod transport](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/packs/runpod/remote_placement.py#L127-L166) couples a pod claim to file transfer. [Modal jobs](https://modal.com/docs/guide/job-queue) return a call ID. [FunctionCall](https://modal.com/docs/reference/modal.FunctionCall) supports cancellation. [Model volumes](https://modal.com/docs/guide/model-weights) let the worker reuse pinned weights. Recheck SDK semantics and pin the supported version at R18-0.

**Approach:** Use a separate `cloud_tools` pack contributing `modal` to `generation.machine`. This intentionally tests that contribution keys can differ from pack names. Keep the optional SDK import inside the admitted entry. Reuse the standard credential references and [Plan 132 transfer findings](../132-faster-cloud-takes/plan.md). Never import RunPod transport or assume a retained lease.

**Challenge:** Reviewed — [Independent Astra planning review](evidence/sense-check.md) accepted the corrected plan at [`9d3b708d`](https://github.com/banodoco/astrid-dev/blob/9d3b708d/plans/133-modal-execution/tasks.md). Recheck on the joined base.

**Proof and limits:** Offline provider doubles and a generated clip exercise the normal task boundary. Simulated responses cannot prove remote capacity, price, cancellation timing, output quality or warm performance. Preserve all [H3 build checks](https://github.com/banodoco/astrid-dev/issues/3819#issuecomment-7560455150).

**Review rounds:** Owner accepted the proposed limit on 12 Dec 2026. R (at most 1 round) by a fresh independent Astra Extra High reviewer after M5 covers lifecycle and cost controls. Planning critiques consume none.

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

**Readiness:** 2026-12-12 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:0fd254af456257f41105872fe92f2ebc9189dc0955b0aebf9e122455e76c38a3
## Owner decisions

The orchestrator adopted the following proposed bounds under the owner’s offline authorization. Live limits require separate approval.

- D1 — Require explicit selection of an operator-deployed, pinned worker. If the selected deployment or approved model cache is absent, give setup instructions before submission. No implicit deployment or provider substitution.
- D2 — Allow one job at a time for the first proof. Require a conservative cost ceiling including setup, storage and transfer or refuse to submit. Plan 34 records separate live consent. The former Plan 132 authorization does not transfer.

## Source identities

Planning references only. [Agent](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234) at `fc7f52217183ef595262af63df6bab43e8863234`, [Dev](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866) at `373d248fbb6457a37170905d624946ec2943c866`. Agent `release/18/main` and `release/18/plan-133` were cut and verified on 12 Dec at `fc7f52217183ef595262af63df6bab43e8863234`. Recheck both before admission. Audit available sources on Dev main under R18-0 and reconcile again on the actual Agent base before M1 or M2. Record astrid-agent `release/18/main` and `release/18/plan-133` SHAs, retained upstream commits, fixture identities and proof commands before affected work. Land through that plan branch into the release branch.

## References

[Lane integration decisions](../../releases/18/briefs/portable-generation.md#plans-and-order) · [Closure route](../../vision/gaps/F-008-portable-generation.md#route-to-closure) · [Planning review](evidence/sense-check.md)
