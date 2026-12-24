# Installed join and bundle comparison — PK-4b

24 December 2026 · [Plan 142](../plan.md) · [Tasks](../tasks.md) · [Inputs](../inputs.md) · [Lane brief](../../../releases/18/briefs/steerable-motion.md) · [Plan 141 EX-5 baseline](../../141-steerable-motion-extraction/evidence/installed-baseline.md)

This file records the one supervised installed run PK-4b asks for: the stock migration merged
forward, PK-8b re-run on the merged head, the Plan 141 `EX-5` bundle exercised through PK-10 and
its generated release trees compared, and the installed App journey joined against CLI inspection on
the same collection. Every result below was produced on this host from the pinned revisions in
[Revisions](#revisions); the exact commands are given so a reader can re-run them.

It is a records card: it writes no product code. The only new file is this one.

## Revisions

`release/19/plan-142` in each repository, resolved with `git rev-parse HEAD` and matching
[`releases/19.md`](../../../releases/19.md) (rows 249–252):

| Repository | Branch | Commit |
| --- | --- | --- |
| astrid-agent | `release/19/plan-142` | `3ddc5b211fa815270f7d8427f83876d443971fb9` |
| astrid-runtime | `release/19/plan-142` | `63494904e77773efd28a91e96a2c9e876c1eadae` |
| astrid-app | `release/19/plan-142` | `f277129dd9e94492b38e6d1bd61c1ab71bf01201` |
| VibeComfy | `release/19/plan-142` | `469fc09a3260157fc9cac3df218e4223d9367f1f` |

The stock host, `nkd` and `dials` are the Plan 141 `EX-5` snapshot at Steerable-Motion
`eb478967fc9dc7b07663528009fccac3b03641da` ([baseline](../../141-steerable-motion-extraction/evidence/installed-baseline.md)).
No `release/18/*` branch was merged into any `release/19/*` branch.

## The environment

The host's own product setup never completed — `~/omp-setup.log` records `Astrid setup failed at
Linux profile installation (exit 1)` and the `r18-…` release snapshot carries no `.venv` — so the
installed tuple was built here from the pinned checkouts, not reused:

```bash
# agent + runtime + runtime client + VibeComfy, editable, into one venv
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e ./agent -e ./runtime -e ./runtime/packages/python -e ./vibecomfy
uv pip install --python .venv/bin/python pytest==9.0.2 pytest-timeout pytest-xdist jsonschema PyYAML pillow referencing
# the App toolchain
npm ci --no-audit --no-fund            # 569 packages, Remotion 4.0.509 audio-resume patch applied
```

Interpreter `CPython 3.12.3`, `pytest 9.0.2`, `node v22.24.0`, Chromium
`Google Chrome for Testing 160.0.8195.19`. The App integration test spawns the venv Python with
`-B -S` and puts the agent, runtime and venv site directories on `sys.path` explicitly, so the
installed tuple is the pinned checkouts, not the editable `.pth` files.

## Stock migration merged forward, PK-8b re-run

The Plan 141 stock migration is already merged into the plan-142 line at
`b99475cfd Merge release/18/plan-141@3e4683a2 into release/18/plan-142`, which is an ancestor of the
plan-142 head; `astrid/core/pack/steerable_motion_migration.py` and `tests/packs/h3_av/stock_bundle.py`
are present at the head. PK-8b's focused proof was then re-run on the merged head:

```bash
cd agent
python -m pytest -q tests/test_installer_default_packs.py tests/core/pack/test_transaction_integrity.py
```

`23 passed in 365.45s`. No failures, no skips.

## The EX-5 bundle through PK-10 — generated release trees (flat parity)

PK-10's reader (`astrid.core.pack.install.resolve_bundle`) was run over the committed `EX-5` sources
staged as the one-level layout it expects — the host snapshot at the root and `nkd`/`dials` under
`subpacks/<id>` — and its flat release tree (`write_flat_release_tree`) compared against the
published `EX-5` baseline (`tests/packs/h3_av/fixtures/installed-baseline.json`):

| Pack | PK-10 flat-release-tree digest | EX-5 published baseline | Match |
| --- | --- | --- | --- |
| `steerable_motion` | `c7ba194b980654123244442120446f54a580890198496e65941a8c19f694cf90` | `c7ba194b980654123244442120446f54a580890198496e65941a8c19f694cf90` | yes |
| `dials` | `6b68d1a6d93638e36651d2d2532c2f47030cb866c8fcac2f00ad840d25f7910c` | `6b68d1a6d93638e36651d2d2532c2f47030cb866c8fcac2f00ad840d25f7910c` | yes |
| `nkd` | `6762afcf0864eacce30c68268d5703d1e2d0626cc5cf0d75940bcc8122e57d32` | `6762afcf0864eacce30c68268d5703d1e2d0626cc5cf0d75940bcc8122e57d32` | yes |

The resolved layout is `subpath(host) == "."`, `omissions(host) == ("subpacks",)`, children
`{'dials': 'subpacks/dials', 'nkd': 'subpacks/nkd'}`, and the written flat tree carries no
`subpacks/` directory. Re-digesting the written tree equals `resolve_bundle`'s own digests, and both
equal the published baseline: **flat parity holds**. PK-10's own focused proof was also re-run green:

```bash
cd agent
python -m pytest -q tests/core/pack/test_bundle_sources.py tests/core/pack/test_release_delivery_transactions.py
```

`33 passed in 179.14s`. The `EX-5` snapshot integration was re-run green too:

```bash
python -m pytest -q tests/packs/h3_av/test_provider_snapshot_integration.py
```

`20 passed in 94.16s`.

## The installed App → Runtime → Agent join

The App-side journey is `src/tools/video-editor/runtime/runtimePackRefresh.integration.test.ts`
(PK-4a-app). It builds the App, launches Chromium, spawns the real Runtime daemon
(`runtime_protocol.daemon.RuntimeDaemon`) and the real Agent operation
(`astrid.core.pack.pack_management.handle`), and after install, refresh and removal joins the App
Settings view revision and pack row against the CLI inspection
(`astrid.core.pack.cli_inspect._inspect_relationships`):

```bash
cd app
VITEST_LANE=checkout \
M4_TEST_PYTHON=<venv>/bin/python \
M4_TEST_AGENT_ROOT=<astrid-agent@release/19/plan-142> \
M4_TEST_RUNTIME_ROOT=<astrid-runtime@release/19/plan-142> \
M4_TEST_PYTHON_SITE=<venv>/lib/python3.12/site-packages \
PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH=<chromium> \
npx --no-install vitest run --config config/testing/vitest.config.ts \
  src/tools/video-editor/runtime/runtimePackRefresh.integration.test.ts
```

`1 passed (72.9s)`. The test asserts, at each of its three `joinPackManagement` steps, that the App
Settings view revision equals the CLI inspection revision and the App row equals the CLI row; it
captured `installed-effect-v1.png` and `installed-effect-v2.png` from the open editor.

The companion-selection journey over the real `EX-5` set was run both ways — through the App Settings
operation and through CLI inspection — and diffed on the same collection (the PK-4a fixture's
stand-ins for the Plan 140 defaults, `ramp` and `context_smashing`, are used because the real ones
are Plan 140's; see [Boundaries](#boundaries-and-claims-left)):

```text
App preview:  offered ["context_smashing","dials","nkd","ramp"]  add ["nkd"]  remove []  revision 0
App commit:   revision 1  transaction_id c5aa082b941b4f7caf0b8b57ba27f8ac  changed_ids ["nkd","steerable_motion"]
App view:     revision 1  transaction_id c5aa082b941b4f7caf0b8b57ba27f8ac
CLI inspect:  revision 1  transaction_id c5aa082b941b4f7caf0b8b57ba27f8ac
join App view revision == CLI revision:            True
join App transaction_id == CLI transaction_id:     True
join App commit receipt revision == App view:      True
join App row == CLI row:                           True
installed packs: ["nkd","steerable_motion"]   removals: ("context_smashing","dials","ramp")
```

The two Agent-side proofs the join rests on were re-run green on the same head:

```bash
cd agent
python -m pytest -q tests/integrations/test_pack_relationships.py     # 6 passed in 235.79s
cd runtime
python -m pytest -q tests/test_pack_management.py tests/test_runtime_pack_http.py tests/test_update_jobs.py
                                                                      # 206 passed, 4 deselected in 101.33s
```

The Runtime proof exercises the door's `/v1/packs/management` route: capability negotiation separate
from asset inventory and installer updates, dispatch of the fixed payload to the selected
installation's Python, read-only refusal, and local cancellation.

## Only `steerable_motion` owns the provider point

Installing the `EX-5` stock group and projecting the PK-1 relationship view over the admitted
collection gives one owner for `steerable_motion.provider` and two contributors:

```text
steerable_motion: extends=[('vibecomfy.workflows','vibecomfy','steerable_motion.h3')]
                  extended_by=[('steerable_motion.provider','steerable_motion','dials.rack'),
                               ('steerable_motion.provider','steerable_motion','nkd.nkd')]
nkd:              extends=[('steerable_motion.provider','steerable_motion','nkd.nkd')]   extended_by=[]
dials:            extends=[('steerable_motion.provider','steerable_motion','dials.rack')] extended_by=[]
provider point owners:        ['steerable_motion']
provider point contributors:  ['dials', 'nkd']
only steerable_motion owns the provider point: True
```

Ownership is derived from the point, never the contributor: `nkd` and `dials` contribute under
`steerable_motion.provider` and own nothing, and the view reports no problems.

## What could not run

The installed tuple above is a source-checkout install (`uv pip install -e`). The Runtime door
dispatches pack management to a **noneditable versioned** installation's Python
(`astrid_runtime/update.py` `_run_pack_management_helper`, gated by
`installed_release_manifest`, which refuses anything that is not
`<root>/versions/<name>/py/…`). No such versioned install exists on this host — the product setup
failed before creating one — so the one hop that did **not** run end-to-end here is:

> App client → Runtime door `POST /v1/packs/management` → the selected installation's real
> `astrid.installer.pack_management` helper subprocess → `astrid.core.pack.pack_management.handle`.

In its place, each half ran against the real code on the same collection:

- the App test drives the real App Settings UI and the real Agent operation, standing in the App
  pack-management client and its HTTP hop with its own stub client and server (`pack_host.py`
  calling `pack_management.handle`) — the production client posts to `/v1/packs/management`
  (`src/integrations/runtime/client.ts:1233`), the test's stub to its own `/api/runtime/packs/management`;
- the Runtime proof drives the real door route and dispatch, standing in only the installation's
  helper with a recording stub.

The genuine versioned-install hop is therefore **not** claimed here. It is the exact installed step
PK-4b could not run on this host, and the command that would build it (`bash env/dev/setup-source.sh
<snapshot>`, or a real `astrid` install) is the one that failed at host provisioning.

## Boundaries and claims left

- **The real four at SM-10 and Retake.** PK-4b exercises the real `EX-5` set — the host with `nkd`
  and `dials`. RAMP and Context Smashing are Plan 140's and Retake is Plan 143's caller; the
  four-provider replay at SM-10 and the Retake caller at lane qualification are theirs, not PK-4b's.
  The PK-4a fixture's stand-ins for the two missing defaults are used here for that reason.
- **No live, GPU or ComfyUI result is claimed.** Pack management is CPU-only; nothing here runs a
  generation, an accelerator or a ComfyUI session.
- **The versioned-install hop is unproven here** (see [What could not run](#what-could-not-run)).
  Everything else is an installed-tuple statement at the pins in [Revisions](#revisions).
- **The App client and Settings units** (`clientPackManagement.test.ts`,
  `SettingsModal.test.tsx`, `ExtensionsSection.test.tsx`) are PK-9-app's and PK-3's focused proofs;
  this file does not re-run them.

## Focused proof

The card names the recorded evidence itself. On the exact head above:

| Proof | Command | Result |
| --- | --- | --- |
| PK-8b (re-run) | `pytest -q tests/test_installer_default_packs.py tests/core/pack/test_transaction_integrity.py` | 23 passed |
| PK-10 | `pytest -q tests/core/pack/test_bundle_sources.py tests/core/pack/test_release_delivery_transactions.py` | 33 passed |
| EX-5 snapshot | `pytest -q tests/packs/h3_av/test_provider_snapshot_integration.py` | 20 passed |
| PK-4a | `pytest -q tests/integrations/test_pack_relationships.py` | 6 passed |
| PK-9-runtime | `pytest -q tests/test_pack_management.py tests/test_runtime_pack_http.py tests/test_update_jobs.py` | 206 passed, 4 deselected |
| PK-4a-app | `vitest run … runtimePackRefresh.integration.test.ts` | 1 passed |

No failing ids. `python3 scripts/astrid_dev.py check` exits 0 on this records change.
