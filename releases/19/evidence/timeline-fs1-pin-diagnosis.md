# Plan 75 `FS-1` — why the plan-75 pin pair cannot boot, and the exact fix

**Lane:** [timeline-integration](../briefs/timeline-integration.md) · **Raised by:** `timeline-integration-orchestrator` on host `i-0696339a7844f2720`, 22 Dec 2026
**Status:** read-only diagnosis; no product write, no pin change, no spend. The pin change itself is a Release decision (see §4).

## 1. Symptom

Throwaway proof PR **`astrid-app#520`** (branch `proof/75/fs1-capture-pins`, opened as ruled) re-pinned `public/install-manifest.json` to the plan-75 pair and ran hosted `direct-journey`. It died at Runtime boot, before any capture:

```text
astrid.sdk.exceptions.ServiceUnavailableError: runtime health response does not match this
Astrid client contract (runtime health schema digest
sha256:86801699731fb0f308b0bf575cfa09a94cec400205c77ef67beb9210cd4bbade
does not match this Astrid client's expected
sha256:b34b4e1b7efeab23c7c85508a5b5249a0da496863babe7dd982bacd96b4abd22)
```

Job `157576935384` (run `51037493298`): outcome counts `{"total":47,"unexpected":3,"skipped":44}`, **0 `fs1-baseline` rows**.

## 2. Root cause — the proof branch moved the SHAs but not the contract digest

`#520` changed exactly two things (`gh api repos/banodoco/astrid-app/pulls/520/files` → `public/install-manifest.json +2/-2`, `tests/e2e/local/save-latency-capture.spec.ts +1/-0`):

| Field | `release/19/plan-75` (`a0428d6d`) | `#520` head | Correct value |
| --- | --- | --- | --- |
| `agent.sha` | `4bb39aa88ff51e25ed661cd4f963d134e6874b79` (R17) | `845f816099858595fa4f0287548649393102c5fc` | — |
| `runtime.sha` | `759fa41ed83e8004abd610966379a6e942902c29` (R17) | `aa58e6ef290b8d182283fd5648be206aa6a88657` | must equal the agent's `runtime.lock.json` `source_commit` |
| `runtime.schema_digest` | `sha256:b34b4e1b…` (R17) | **`sha256:b34b4e1b…` (unchanged — R17)** | must equal `runtimeSchemaDigest(runtime.sha)` |

The digest `b34b4e1b…` is the **Release 17** runtime's contract digest: it is what every manifest on `main`, `release/18/main` and `release/19/main` carries (`release: 17`, `runtime.sha 759fa41e`). Pinning the R19 runtime while leaving the R17 digest is what the client refuses. **The pair `runtime=aa58e6ef + agent=845f8160` was never tested as pinned — the manifest was internally inconsistent, not the products.**

## 3. The lock is the real gap

`astrid-agent@845f8160` (`release/19/plan-75`) `runtime.lock.json`:

```json
{ "producer": "astrid-runtime",
  "producer_version": "sha256:7ecaafc397b8c86026df9f1e8d6f6adfcee4dbb5978cd750e3385d07f0091f74",
  "source_commit": "759fa41ed83e8004abd610966379a6e942902c29",
  "files": { … 16 entries … } }
```

`source_commit` is still **`759fa41e` (R17)**, not the FS-0 runtime `aa58e6ef`. This is the cross-repo pin bump that `75 FS-0`'s own Progress cell records as *"left to integration"* (`plans/75-fast-saving/tasks.md:17`). So the plan-75 branch pair is genuinely un-re-pinned, independently of `#520`'s manifest mistake.

`pin.mjs` enforces the chain (`astrid-app/scripts/installer/pin.mjs`):

- `checkManifest` requires `manifest.runtime.sha === readAgentRuntime(agent.sha)` (the agent lock's `source_commit`) and `manifest.runtime.schema_digest === runtimeSchemaDigest(runtime.sha)`.
- `pin.mjs <agentSha>` writes `agent.sha`, `runtime.sha`, `runtime.schema_digest`, `vibecomfy` and `lifecycle` — and **never writes `release`**; a change to the install tuple must raise `release` by exactly 1 in the same change (`release-guard`).

## 4. The exact fix (three steps, in order)

1. **`banodoco/astrid-agent` `release/19/plan-75`** — regenerate `runtime.lock.json` against the FS-0 runtime `aa58e6ef` (new `source_commit`, `producer_version` and all 16 file digests). *This is the `FS-0` "left to integration" bump.*
2. **`banodoco/astrid-app`** — `node scripts/installer/pin.mjs <new agent sha>`, which sets `manifest.runtime.sha` + `runtime.schema_digest` from the lock; and raise `install-manifest.json` `release` `17 → 18` in the same change (release-guard).
3. Re-run the `FS-1` capture on the corrected pair and record the 3/300/import rows.

Steps 1–2 change the R19 install tuple and its release number. Under the run contract ("a dependency or pin between plans" is the Lead's; a live/default change is the owner's) this is a **Release/owner decision**, not an orchestrator one — hence the escalation on `astrid-dev#4076` rather than a silent branch.

## 5. What is already true

- `astrid-app#518` (`task/75/FS-1-capture`) is **merged** onto `release/19/plan-75` at `a0428d6d0`; its harness fix is correct and its 3/300 rows were captured on the R17 tuple that branch carries.
- The `R17`-pinned capture (`direct-journey.json` of run `51035448228`) remains the only executable `FS-1` baseline in existence; the import-run case is still unmeasured.
- `#520` should be closed (it is an unmergeable draft and its premise — the manifest edit — is superseded by §4). One Lead action: `gh pr close 520 --repo banodoco/astrid-app` or delete `proof/75/fs1-capture-pins`.
