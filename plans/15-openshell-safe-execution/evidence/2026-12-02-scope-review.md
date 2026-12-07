# Plan 15 (OpenShell) for Release 17: sense check against today's code

Advisor: a fresh Claude Opus session with Codex Luna helpers, read-only, requested by the Release 17 Lead on 2 Dec 2026. Read at Agent `7561b36422`, Runtime `1c90c743`, App `c53ebecb6` (all `origin/release/16/main`) and astrid-dev `5414a45d`. The OpenShell GitHub API was blocked for this session; pidfd and GPU details are left to the spike.

## Summary

1. Most of Plan 15 is already built: the OpenShell scripts from astrid-agent PR #109, the installer's `--sandbox` flag and the Runtime's no-pidfd process control are on `release/16/main`; the App's hosted mode already reaches a local box. Plan 15's inputs still describe a closed PR to "reconcile".
2. Realistic first version: Linux only, preview, no GPU inside the box. OpenShell's microVM gets a GPU only by whole-card VFIO; macOS has no GPU path into the box; Windows is experimental upstream.
3. The engineering left is small but awkward: Linux custody needs pidfd, which OpenShell blocks (Plan 38 D7 handed that fallback to Plan 15); updates inside the box have no systemd; the OpenShell pin is out of its support window.
4. Must work about 10–14 engineer-days, plus 3–5 if the custody fallback is needed; start with a 2–3 day spike on the Release 16 candidate.
5. Verdict: Release 17 as its own small lane after Release 16 is announced, gated by the spike; not in the hardening lane; Release 18 if the custody fallback is large.

## 1. The promise (sign-up wording)

"Keep Astrid in a sealed box (Linux, preview). Astrid, its agents and your projects run in their own virtual machine. They can't see your files, passwords, other apps or local network. Your API keys stay outside the box, and only the services you switch on can be reached. You still edit in Chrome as normal, add clips by dragging them in, and generate through cloud providers, or through your own ComfyUI if you choose to allow it."

"Everything else just works" must include: the hosted editor connecting; media import (a copy goes into the box); agents with a sign-in or key; at least one cloud generation route; an opt-in host ComfyUI route; render and download; stop and resume without losing projects; an update that keeps projects.

## 2. What exists today

- Agent `release/16/main`: `scripts/openshell/{install-openshell.sh, astrid-openshell.sh, compose_policy.py, catalog.json, sandbox/comfyui-relay.py}` and `docs/setup/openshell-sandbox.md` (first `0604109270`, 24 Oct; last `bc8f888bef`): `up`, `services` (locked/dev), `check` (policy prover plus denied probes), `lockdown`, stop/resume, `install DIR --update`, keys held by OpenShell with a placeholder inside. Installer `--sandbox` (`astrid/installer/cli.py:551,628`, `backend.py:580-591,1803-1811`); `astrid/mcp_server.py`. The installer is not wired to it: the box is a manual Linux path.
- Runtime: `runtime_protocol/process_control.py` has a `strict`/`sandbox` mode for kernels without pidfd (`f1612d52`, Runtime #8); the Agent uses it at `custody_broker.py:2918-3005`.
- App: `src/app/onboarding/WelcomeRunMode.tsx` offers "Use the hosted version" and "Run Astrid on your computer"; hosted mode reaches the Runtime door at `127.0.0.1:17340`, which the box forwards, so the editor needs no change. Media import streams bytes from the browser (`useAssetManagement.ts`, Plan 79), so no folder share is needed.
- Stale or moot in Plan 15: "reconcile PR #109" (landed); "App inside the sandbox" (the App stays in the browser); "specify platforms" (Linux x86_64 with `/dev/kvm`); #746's general fixes are not Plan 15's; coordination with Plans 16, 12, 20 is not a gate; target milestone 0.3.
- Live: Plan 38 D7 (`plans/38-one-process-identity/inputs.md:134`, `plan.md:48`) makes Linux custody without pidfd Plan 15's job. The Runtime's `NativeProcessCustody.publish` refuses with "Linux custody gate: pidfd unavailable" (38-08); #1846 F5 lists it open. The box may not run a Runtime-managed pack task on Release 16; nobody has run it since late October.
- OpenShell: NVIDIA, Apache-2.0, CNCF / `ai-openshell`, version 0.1.x with weekly stable releases, fixes for the latest two minors (support matrix). Landlock (Linux 6.2+), seccomp, a policy-checking network proxy, credential placeholders. Drivers: Docker, Podman, Kubernetes, microVM (libkrun on KVM or Hypervisor.framework). Linux supported; macOS through Docker Desktop on Apple Silicon; Windows through WSL 2, experimental. GPU: NVIDIA via CDI on Docker/Podman; microVM whole-card VFIO only. Astrid pins 0.1.5 (`install-openshell.sh:27`); latest documented 0.1.11.

## 3. What is left

- Must: (a) bump the pin and re-prove the scripts on the Release 16 candidate; (b) a pack task runs in the box (custody without pidfd, unless current OpenShell allows pidfd); (c) the sign-up choice and promise text; (d) a box update command that keeps projects, with truthful update cards; (e) catalog entries for the generation providers Astrid ships (fal, RunPod, Wavespeed missing); (f) the proof script.
- Should: a GPU-in-box probe with the Docker driver on Linux NVIDIA (shared kernel, a weaker boundary to disclose); backup/export of a box's projects before `destroy` or `rebuild`.
- Later (as the advisor saw it): in-box engine install (needs Plan 94); macOS through Docker Desktop; Windows/WSL; Pinokio; folder shares for Plan 80's in-place media ("unsafe operator override" in OpenShell); a permissions UI in the App.
- Cut: the full F-002 permission model; hiding the box behind the normal installer.
- Hard parts: no GPU in the box in v1; media copied in, not used in place; no systemd in the box, so updates are driven from outside; custody without pidfd; about 4.5 GB disk; the gateway doesn't restart after a reboot.

## 4. First cards and collisions

- 15-0 records: rewrite plan, inputs, tasks and F-007's state. No collisions.
- 15-1 spike (2–3 days): bump the pin; `up`, `check`, connect astrid.haus, drop a clip, an agent task, a pack/generation task, render, stop and resume, `install --update`; check whether 0.1.11 still blocks `pidfd_open`; probe the Docker driver with `--gpu`. File: `scripts/openshell/install-openshell.sh`.
- 15-2 custody without pidfd (only if the spike fails): Runtime `astrid_runtime/custody_broker.py` (`NativeProcessCustody.publish`), `runtime_protocol/{process_binding,linux_process_binding,platform}.py`; Agent `astrid/core/execution/custody_broker.py`. Collides with Plan 38 (reserved functions; rows 38-10 to 38-14 carry into hardening) and the host lane's reservations on `custody_broker.py` (Plans 13, 83, 11): post the function list on host board #2427 first.
- 15-3 sign-up choice: Linux-only "sealed box" option inside "Run on your computer", App `src/app/onboarding/WelcomeLocalSetup.tsx`, `src/shared/components/RuntimeConnection/copy.ts`. Collides with Plan 30 B on `copy.ts` (different strings, one writer).
- 15-4 providers: `scripts/openshell/catalog.json`, `compose_policy.py`. No collisions.
- 15-5 updates in the box: an `astrid-openshell.sh update` wrapper and box-mode wording in the update outcome. Collides with Plan 30 B (`AstridUpdatesSection.tsx`, `copy.ts`) and Plan 09 (`outcome.py`, `core.py`); keep the installer core untouched.

## 5. Dependencies and order

Release 16 announced (no hosted runs before); Plan 38's Linux provider and Agent adoption landed in Release 16 before 15-2; Plan 79's streaming import (Release 16). Then 15-0 and 15-1 → 15-2 if needed → 15-3, 15-4, 15-5 in parallel → proof. GPU-in-box with in-box engines follows Plan 94.

## 6. The proof

One script on Linux x86_64 with KVM against the frozen candidate: a fresh `up` from the published installer; `check` passes and denies home files, `~/.ssh`, host loopback, the LAN, cloud metadata and uploads; Chrome on astrid.haus connects; a 2 GB clip dropped in imports; an agent task with a spend-capped key; one cloud generation and one through the host-ComfyUI exception; render and download; stop, resume, project intact; update to the next candidate, project intact; `lockdown` cuts network; `destroy` asks first. GitHub's Linux runners may expose `/dev/kvm` (verify). Owner's machine: one attended run on the owner's Linux NVIDIA box with real media and their own ComfyUI; a Mac run only if macOS is chosen.

## 7. Size and decisions

Must 10–14 engineer-days (about three calendar weeks), plus 3–5 for the custody fallback; should 5–8 days. Advisor's recommendations: Linux-only preview first; no GPU in the box in v1; media copied in through the browser; keys held outside, advise spend caps; the App stays outside the box; its own small lane after Release 16 is announced, behind the spike.

**Owner decision (2 Dec 2026), which differs:** bring the full OpenShell work into Release 17, split into two projects; ship what is done by the cut and move the rest on ("we can obviously ship some of it, not ship some of it if ... we don't get it done on time").

Sources: astrid-agent PR #109 (head `20530b07`); astrid-dev #746, #1846; NVIDIA/OpenShell on GitHub; docs.nvidia.com/openshell (overview, support matrix).
