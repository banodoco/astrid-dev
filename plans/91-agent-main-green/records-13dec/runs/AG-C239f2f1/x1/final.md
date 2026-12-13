**Not green, and it cannot go green inside the allowed scope.** The test's central assertions describe an engine endpoint-binding bridge that has no product code in this repo line. I stopped there, and committed the in-scope progress as `3ddf9e449` on `task/91/AG-C239f2f1`.

## Cause

- **The `SeedImage` failure** is a second stale-test cause, unrelated to the paid-controls change in `889312e1f`.
  - The readiness check was introduced by `81bf6c83f` (24 Nov 2026, "P56 WS-0g: block deferred placement on unresolved imported node packs").
  - `9bbbf9c90` (same day) tightened it to its current form.
  - A raw workflow on a deferred runpod placement now refuses any active node that is not a core class, a shipped VibeComfy node, a lockfile pin, or a declared pinned git ref.
  - `SeedImage` is a synthetic node with `"pack": "test"` (`tests/packs/vibecomfy/test_local_server_run.py:59`), so it has no provider.
  - The worktree is shallow (3 commits), so `git log -S` there finds nothing. I ran it in `/home/user/astrid-agent` (2836 commits, also shallow further back).
- **How the siblings provide their nodes:** they use only core classes.
  - `tests/integrations/test_remote_machine_cpu.py:663-664` builds the graph with `SaveImage` alone.
  - `tests/integrations/test_runpod_cpu_path.py:310` generates from that same entry (`cpu-image`).
  - Neither sibling declares a custom node for a raw workflow on runpod.
- **Why the test cannot pass:** `grep` for `endpoint_binding`, `enable_engine_proxy` and `relay_engine` across `astrid/` returns 0 hits, at HEAD and at every commit in the main clone.
  - The only file in the repo that references them is this test.
  - The product now runs the generation job on the pod, not through a controller-side bridge.

## Change (`tests/integrations/test_runpod_host_endpoint_r5.py` only; no assertion touched)

1. **Graph source node:** the fixture's `SeedImage` becomes the core `EmptyImage`.
   - Pattern: `tests/integrations/test_managed_host_preparation.py:26-30`.
   - Schema: same file, `:44`.
   - `SeedImage` is removed from the fake engine schema and from `node_index.json`.
2. **Mount observation:** a new `graphql.get_pod_mounts` fake answers the job-time claim's volume pin.
   - Shape: `tests/integrations/test_remote_machine_cpu.py:184-189`.
   - Volume id and mount path: the retained fixture's own values (`tests/packs/runpod/test_generation_preparation.py:274-278`).

## Proof

All commands used the lanes filter with `-v -rA`.

| Step | First failure |
|---|---|
| Before (HEAD `6f025df09`) | `GenerationReadinessError: no known providing pack for workflow node 'SeedImage'` |
| After step 1 | `MachineError: volume mount mapping refused before install: Typed provider mount observation failed` |
| After step 2 (final) | `CapabilityRuntimeError: generation.publish_v1 reject policy is missing declared selectors`, raised at `test_runpod_host_endpoint_r5.py:394` |

- **Single id:** 1 failed in 41.58s.
- **Whole file:** 1 failed in 40.58s. The file contains only this test.
- **Network check:** I reran the id with a throwaway plugin that blocks any non-loopback connect or DNS lookup. It reported 0 external attempts.

Why the final failure is out of scope:

- **Harvest:** the retained fake pod's generate stub returns a canned `cpu.png` and an empty manifest, so the host refuses to publish.
- **Assertions that need missing product code:** these are the `enable == 1` and single-loopback checks, `lease.endpoint_binding` being `ready`, and `target_binding` equal to the binding.
- **Delivery check:** the check against the local ComfyUI fake also fails, because the local fake received 0 prompts in an instrumented run.

## Open questions

- **Ruling needed:** retire the endpoint-binding assertions, or re-introduce the bridge in the product. Either way this needs an owner decision, and the bridge would be a product change.
- **Real RunPod call, possibly made twice:** my first two runs after step 1, before step 2 existed, reached the real RunPod SDK.
  - The call was `requests.post("https://api.runpod.io/graphql")` with the literal placeholder key `fake-only`, not a real credential.
  - I had no network guard on those runs, so I cannot say whether the request left the machine.
  - Without a `get_pod_mounts` fake, any run that gets past the `SeedImage` gate will do the same; step 2 closes that.
- **Committer identity:** none is configured, and the `commit` tool failed on it. I committed with `git commit`, with the identity set for that one command (`omp glm worker <omp-glm@localhost>`). Only the one in-scope file is in the commit.