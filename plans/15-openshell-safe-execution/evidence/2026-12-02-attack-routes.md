# Attack routes from the OpenShell box (recorded, not scheduled)

Recorded by the Release 17 Lead on 2 Dec 2026 at the owner's request ("please just record this, but you don't have to actually act on it"). Read at Runtime `1c90c743`, App `c53ebecb6` (`origin/release/16/main`). Not yet checked in depth, sized or scheduled.

## The box itself

- Plan 15's microVM: escape needs a hypervisor bug; rare and expensive. Not a realistic preview risk.
- Plan 123's GPU route (Docker/Podman driver) shares the host kernel: one kernel bug escapes. Disclose it as a weaker boundary.

## The browser (the main route)

- The editor on astrid.haus reaches the Runtime through the door on `127.0.0.1:17340`, forwarded from the box. The door answers only the hosted origin and authenticates with the product credential (`runtime_protocol/door.py:1-20`).
- Admitted rendering-element code from packs is compiled and run inside the editor page itself, not in a sandboxed frame or worker (`src/tools/video-editor/runtime-components/compileWithGlobals.ts:50`, `new Function`; `src/tools/video-editor/runtime/admittedElementLoader.ts`). A malicious pack or agent in the box can therefore run JavaScript as astrid.haus in the creator's browser: read what the page holds (sign-in, other data), use the site's granted browser permissions, start downloads and probe local services. Chrome's own sandbox still keeps it from the creator's files and operating system.
- Candidate fix: run pack element code in a sandboxed frame or worker on a separate origin without credentials, at least in box mode. Effect on preview performance and the renderer not yet known.

## Doors opened on purpose

- Opt-in host ComfyUI: workflows with custom nodes can run arbitrary Python on the host, so enabling it lets the box run code outside it. Disclose plainly, or limit to vetted nodes.
- Updates driven from outside the box: the host-side updater must execute nothing the box supplies.
- Folder shares (Plan 123): read-only; a writable share lets the box drop files the host runs.
- Keys held outside: the box cannot read them but can use them on allowed hosts, so it can spend and send box data there. Advise spend caps.
- Rendered and downloaded files: a crafted file could exploit the app that opens it. Lower risk.

## The other direction

Anything already on the host (other apps, browser extensions) that can send the hosted Origin to the loopback door acts as the product towards the box. This is the door's existing trust model, not an escape.

## If taken up later

A threat-model card (about 1 day) to verify each route; sandbox element code in box mode; ComfyUI disclosure or node limits; an updater that trusts nothing from the box; read-only shares; and a hostile-pack test in Plan 15's proof showing each route blocked or disclosed.
