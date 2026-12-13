# Tasks — OpenShell everywhere

[Plan](plan.md) · [Inputs](inputs.md)

Release 18 scope locked 12 Dec 2026, Plan 123 cut down: the [openshell lane brief](../../releases/18/briefs/openshell.md) holds the order, the cut order, machine limits and gates. As its first unit, R18-0, the lane orchestrator rewrites these cards to the locked Release 18 scope and this brief. That replaces the old R17-0 framing, the R17 managers and core's machine booking. It gives each item its own spike card first and records which items the cut-down keeps under the brief's cut order and machine grant. Check paths, exact focused commands, test inventory and identities against the [review](../15-openshell-safe-execution/evidence/2026-12-02-scope-review.md) before dispatch. **Critical path:** Plan 15's 15-1 → eligible item → 15-P → that item's proof. Size each item in engineer-days after its own spike. Each item ships when proven, or moves on to a later release.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| R18-0 Rewrite cards to the locked Release 18 scope | X | lane launch | plan records | Match the locked scope and lane brief, pin sources and exact commands | [ ] |
| OS-1 Linux GPU via Docker/Podman and CDI; TBD | S | 15-1 | Docker GPU probe, OpenShell Linux driver and disclosure | On NVIDIA Linux, run GPU generation; verify shared-kernel boundary disclosure and denied ungranted access | [ ] |
| OS-2 In-box local engines and ComfyUI; TBD | X | 15-1; Plan 94 pieces | engine installation and box integration | Install and run a supported engine and ComfyUI in the box; prove failure without prerequisites | [ ] |
| OS-3 macOS first spike; TBD | X | 15-1 | Docker Desktop on Apple Silicon | Record up, connection and cloud or host-ComfyUI generation and platform limitations | [ ] |
| OS-4 macOS support; TBD | X | OS-3 | macOS box setup | Fresh start, cloud or opt-in host-ComfyUI generation, persistence and denied host access on Apple Silicon | [ ] |
| OS-5 Windows first spike; TBD | X | 15-1 | WSL 2 | Record upstream experimental behavior, start and connection limitations | [ ] |
| OS-6 Windows preview; TBD | X | OS-5 | WSL 2 setup and preview wording | Fresh start, generation, persistence and denial checks; show experimental preview label | [ ] |
| OS-7 Opt-in folder shares; TBD | S | 15-1; Plan 80 interface | media sharing policy and disclosure | Grant only selected folder, use in-place media, revoke and show risk | [ ] |
| OS-8 App status and permissions; TBD | X | 15-1 | App box status and permissions view | Show actual box state and grants, including disconnected and denied states | [ ] |
| OS-9 Gateway restart after reboot; TBD | X | 15-1 | host gateway startup | Reboot, reconnect and retain project; verify stopped/failed state is reported | [ ] |

Every shipped item's proof runs against the integrated candidate after 15-P; record its own evidence and limitations. The manager establishes exact selectors before dispatch; enter Apple Silicon and Windows proofs as openshell rows in [core’s machine booking table](../../releases/17/briefs/core.md#machine-booking).

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| R Review rounds (at most 1: one integrated review of the items that ship) | S | proofs of items that ship | read-only | Review the integrated candidate; findings become R rows | [ ] rounds used: 0 of 1 |
