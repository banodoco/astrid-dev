# Sealed box speccing: findings, agreements and the open question (12 Dec 2026)

**Status:** cancelled for Release 18. The owner first put the openshell lane on hold before its go ("let's just leave that for now", relayed by `release-18-lead`). In the orchestrator's session the owner then confirmed: "we're going to cancel this, please" (12 Dec 2026). No work was dispatched and nothing was spent. These findings are kept so that a later release can start from them.

**Who and how:** `openshell-orchestrator` (Claude Code session `session_011EzfW3vsqmxfG1XJwZnRcY`) specced the lane with the owner. It ran four independent read-only Claude Opus reviews:

| Area | Source read |
| --- | --- |
| Agent | `fc7f5221` |
| Runtime | `6887d5ff` |
| App | `bf30631f` |
| OpenShell upstream | docs and releases as of 12 Dec 2026 |

The review transcripts hold the line references. The points below are those reviews' findings, taken from reading code and docs only. Nothing was run. Items marked unverified need a spike on a KVM machine.

## 1. Findings

1. **The Runtime can't start in the box.** OpenShell's seccomp blocks `pidfd_open` unconditionally, and no user setting changes that.
   - The `--sandbox` mode already covers child processes: pack tasks, workers and generation (`runtime_protocol/process_control.py`, `platform.py`, Agent `custody_broker.py` `_CheckedPidTarget`).
   - It does not cover owner custody of the Runtime itself:
     - `NativeProcessCustody.publish` raises after the door is up (`custody_broker.py` ~2756, via `runtime_boundary.py` ~1580), so `run` stops itself.
     - `_spawn_runtime` (`runtime_boundary.py` ~479) and `down`/`restart` (~1381) also need pidfd.
   - The fix is a sandbox branch that reuses the existing `/proc` start-time checks. It is about 30–50 lines plus tests. In a single-user VM the risk of PID reuse is negligible.
   - This is task 15-2. It is needed but small. It must still serialize with Plan 38 row 38-15 on core's board #2686, not on host board #2427.
2. **Nothing restarts the Runtime or the gateway after a crash or reboot.**
   - Inside the box there is no systemd, and the VM's entry process is `sleep infinity`. The Runtime and the ComfyUI relay are started detached, and nothing restarts them after a crash.
   - On the host, the gateway does not start at login. After a stop or reboot, the port forward and the VM need a manual `resume`, `start` and `door`.
   - Fix:
     - inside the box, a restart loop as the entry command, or OpenShell's `--restart-policy on-failure`;
     - on the host, a user service for the gateway and the forward, with `loginctl enable-linger`.
3. **In-App update can't work in the box.**
   - The update job needs user systemd 254 or later (`update_job.py`), and `check` asserts that astrid.haus can't be reached from inside the box.
   - The App treats an unknown `managed_by` value as `installer`, so it would offer host `curl … | sh` updates.
   - Fix: update from outside only (`install DIR --update`, or a wrapper). The Runtime reports `managed_by: openshell`, and the App maps that the way it maps Pinokio.
4. **The default box can't generate anything.**
   - `catalog.json` lists only chatgpt, codex, huggingface, openai, anthropic, openrouter and comfyui. These are missing:
     - fal (`queue.fal.run`, `rest.alpha.fal.ai`, `v3.fal.media`);
     - Wavespeed, RunPod and Modal;
     - the managed endpoints;
     - the hivemind Supabase host;
     - remotion.media, which is fetched on the first render and allowed only in dev mode.
   - The box has no GPU, so with the default network rules it cannot generate.
   - OpenShell 0.1.8 requires an explicit placement for keys sent in non-Authorization headers, such as Anthropic's `x-api-key`.
5. **Rebuild deletes projects.**
   - `rebuild` deletes and recreates the sandbox. It warns about sign-ins but not about projects.
   - Turning on host ComfyUI requires a rebuild.
   - There is no backup or export.
   - Upstream warns that stopping a microVM can lose recent writes.

## 2. Other findings worth keeping

- **The box doesn't change how the door is protected.**
  - The door trusts any request from loopback with the right Origin; it has no pairing token (`door.py` 595–597).
  - The forward must be `127.0.0.1:17340` exactly. A `0.0.0.0` bind would expose the product credential to the local network, so `check` should verify the bind.
  - A normal install on port 17340 collides with the box.
- **The App's OpenRouter key form sends keys into the box** (`AstridOpenRouterKeyForm.tsx` posts to `/acp/astrid/api-key`). That breaks "keys stay outside". Other App problems:
  - the log, doctor and `~/.claude` paths point at the host;
  - every box restart forces a Reload screen;
  - the App can't tell "box down" from "port not forwarded";
  - managed exports go to the VM's `~/Downloads`, where the user can't see them.
- **OpenShell is young and changing fast.**
  - The latest stable release is 0.1.12 (8 Dec). Releases come weekly, and only the latest two minor versions get fixes, so Astrid's 0.1.5 pin is out of support.
  - The repository has moved to `ai-openshell/openshell`.
  - In 0.1.12 the VM, Docker and Podman driver code is frozen and moving to `ai-openshell/desktop`, which has no releases yet. A 0.2.0 with breaking changes is planned.
  - The microVM driver must be turned on explicitly; it is never detected automatically.
  - Open issues that would affect users: #6263, #6354, #6515, #6268 and #6280.
- **Where it can be proven.**
  - GitHub's standard Linux runners expose KVM once a udev rule is added. They have 4 CPUs, 16 GB of RAM and a 14 GB SSD, which is tight for a box with 8 GiB of RAM and about 4.5 GB of disk.
  - Hosted macOS runners have no nested virtualization, and hosted Windows runners can't run WSL 2 reliably, so neither can prove the box.

## 3. What the owner agreed in the session

- No host ComfyUI in the preview or in what it promises. Generation is cloud-only.
- Agent sign-ins (Codex and ChatGPT OAuth) live inside the box, and the promise says so. API keys stay outside.
- MicroVM only. A container driver would need a changed promise.
- Existing installs are not converted. Users start a fresh box and use export and import.
- One install command is preferred, but a few steps are acceptable.
- Plan 123 is cut down to OS-8 (box status in the App) and OS-9 (restart after reboot), which fold into Plan 15. The rest leaves Release 18:
  - OS-7 needs Plan 80, which has moved to Release 19;
  - OS-1 and OS-2 need a GPU, and none has been granted;
  - OS-3 to OS-6 can't be proven on hosted runners.
- Still open: a provider key with a spending cap, stored as a GitHub Actions secret, for the proof's generation and agent cases.

## 4. The open question

Should Astrid build a box that only works on Linux, or design containment that works on every platform?

The risk is that agents and third-party pack code run with the user's full permissions. There are three ways to address it:

1. **Put all of Astrid in a box** (Plan 15). This gives the strongest isolation. It is heavy, Linux-first in practice and tied to a fast-moving upstream.
2. **Contain only agents and pack code, on every platform.** Use each operating system's own sandbox:
   - Seatbelt on macOS;
   - Landlock or bubblewrap on Linux;
   - AppContainer on Windows.

   Network access goes through an allowlist, and keys stay outside. This overlaps F-002.
3. **Run Astrid in the cloud.** This needs cloud hosting for agents, which is deferred.

Mac and Windows are left out of the box because there is no way to prove it on them (no hosted runners that can, and no machines granted) and because upstream support isn't mature. The idea itself doesn't exclude them.

## 5. Recommendation

Set the goal as "agents and packs can't touch your stuff, on every platform", with option 2 as the long-term direction.

If the box comes back in a later release, run it as a small experiment that can be cut:

- pin OpenShell 0.1.12 and boot it on a KVM runner;
- the owner-custody sandbox branch;
- supervision;
- the provider catalog;
- the proof.

Do not build a polished consumer feature that only works on Linux.

The alternative is a short design pass for option 2 instead of the box. The question for the owner is who the box is for.

## 6. Must-haves, if the box goes ahead

| # | Outcome |
| --- | --- |
| B1 | Pin 0.1.12. A KVM workflow boots the box on a GitHub Actions runner. The spike records `up`, the door, the effects of `memfd` and `pidfd` on Node, Bun and Python, and whether stop/resume flushes writes. |
| B2 | The Runtime starts and stops in the box, using the owner-custody sandbox branch, serialized with 38-15. |
| B3 | Supervision: an in-box restart loop, a host user service for the gateway and the forward, and a check that the forward listens on loopback only. |
| B4 | The catalog covers every shipped provider and agent API. Remotion is cached at install time. Header-key placement is set. |
| B5 | Box identity: `managed_by: openshell`. The App shows a box card and box wording; hides the key form, in-App update and autostart; and offers downloads instead of VM exports. |
| B6 | One command installs the box, with `status`, `update`, `stop`, `start`, `export` and `destroy`. Update keeps projects. Destroy exports first. No rebuild without a guard. |
| B7 | Proof on a GitHub Actions KVM runner:<br>• probes for home, `~/.ssh`, loopback, the local network and cloud metadata are all denied<br>• the App connects<br>• a 2 GB import<br>• an agent task and one cloud generation (these need the key)<br>• render and download<br>• stop/resume and reboot with the project intact<br>• update with the project intact<br>• lockdown<br>• destroy exports first |
