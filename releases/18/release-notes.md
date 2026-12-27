# Release 18 (`0.1.2`) Release Notes

**Release:** 18 (`0.1.2`, patch)
**Required update floor:** Release 15 (`0.0.15`)

## Highlights

- **Portable generation and explicit cost/refusal preview:** Creators can inspect where a generation will run — engine (`ComfyUI` or native `Wan2GP`), destination, and cost boundary — and get a verified clip or an explicit refusal before anything is spent. Paid rented execution remains disabled by policy.
- **Timeline fit and finish:** Shot timing and sound edits keep neighboring clips and score alignment predictable; timeline archives preview exact publications/transcripts and preserve extension fields on reopen; local graphic producers integrate into the Stage with edit/render/transfer support.
- **Reliability, custody and friction fixes:** Release 18 friction-sweep fixes, Linux R9 installer handoff hardening, macOS foreground-custody handshake hardening (`admit_scope`/`report_wait`/seal), and `ProposalPanel` auto-clear lifecycle fix (`useEffect` keyed on `actionStatus`).
- **Standalone open timeline format:** Independent open timeline format tooling built and proven alongside Release 18 for Release 19 product adoption.

## Explicit Known Limits and Unqualified Surfaces

1. **macOS and Windows served R17→R18 rollback:** Installed lifecycle install, update, forced rollback to Release 17, and re-update to Release 18 are qualified on **Ubuntu 24.04** only. Served R17→R18 rollback journeys on real macOS and Windows machines are unqualified in Release 18 (hosted macOS `darwin native`, Windows runtime retention, and paired Windows install-guard checks passed on the exact candidate tuple).
2. **Non-Ubuntu-24.04 older-Linux systemd:** Linux update support is qualified on **Ubuntu 24.04** only; older-Linux systemd setups (such as Ubuntu 22.04 and Debian 12, Plan 30 UR-15) remain unqualified and are carried to Release 19.
3. **Installed-App binary boundary ("Agent writes open in App" / Q5–Q6 sub-rows):** End-to-end verification on the installed App binary boundary is unqualified in Release 18 (hosted App E2E has zero new regressions and direct journeys pass 5/5). Remotion clip-copy (`TF-4` and the Remotion portion of `TF-3`) is unsupported in Release 18 and carried to Release 19 under Plan 138 Option (b).
4. **Disabled / non-gating routes:** Paid RunPod rental, live Modal `--placement modal` (fail-closed in Release 18; `modal_worker.py` packaging follow-up tracked in `#6120`), local/attached GPU matrix, and managed fal.ai/WaveSpeed paid trials remain disabled or unrun in Release 18.
5. **Post-deploy owner check:** Plan 29's real long-lived install update verification runs post-deploy.

## Shipped Tuple (Option A)

| Component | Exact SHA |
| --- | --- |
| `banodoco/astrid-runtime` | `319f9492eb8ce8237cd335e706cad25509489fe3` (`schema_digest`: `sha256:d21fd2df12ae5dfee1c53095c22f882e51594ed2dc8720aac6b2df55d8c5f520`) |
| `banodoco/astrid-agent` | `3e5ee204d16b82057cf71b2476a3193448f96b43` |
| `banodoco/astrid-app` | `787d6f0ca109762384a478ea66fac0c8ac219dfb` (+1 Final generated `public/install-manifest.json` commit) |
| `banodoco/VibeComfy` | `d9cdf4dd753df61619ce420feb77793715e5018b` (installed pin; promoted to `main` under V1) |
| `banodoco/runpod-lifecycle` | `f96b87bf6f685acba8b2874c79c24f6f80afb066` (`0.3.1.dev0`) |
| `banodoco/astrid-pinokio` | `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` |

## Served Release 17 Rollback Reference (`https://astrid.haus/`)

- `build.json`: `{"app":"c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c","release":17}`
- `index.html`: `sha256:9c4348cb3f916bc6ddc802a07849aca1672660fbeb946b20710ffc2c1d20722e`
- `install-manifest.json`: `sha256:36c94a41850dd2ea30823f4881b31a11aff0bca5b0553f99ebe6ecac900bae19`
