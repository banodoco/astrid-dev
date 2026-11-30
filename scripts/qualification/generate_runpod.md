# Qualification 2e: attended RunPod generation

This is a procedure for the Qualifier at Release 16 freeze, after the owner authorizes this specific paid attempt. Preparation here authorizes no spending. The Qualifier runs each command individually, reads its output and exit status, and follows the branches below. Do not run an unattended wrapper. Only the three Agent commands shown below may spend money. The helper's `terminate` is destructive cleanup; its checks can contact RunPod but do not rent a pod. See the [release qualification](../../releases/16/qualification.md).

## Freeze and authorization, before any claim

### Credential and transport freeze

The source supports **mode A conditionally**, not a completed live qualification. The pinned SDK GraphQL uses Requests with `Authorization: Bearer`, and lifecycle REST uses HTTPX with the same header; neither puts the API key in a URL query. Both honor the proxy and their respective CA variables. A header-replacing platform proxy can therefore substitute a host-scoped saved key for a nonempty dummy on these paths. The retained Agent host resolves the `credential_ref` setting (default `env:RUNPOD_API_KEY`) by name through its local shared credential file, then its process environment; it does not read the platform's saved secret or use a keyring. Supply the dummy to the actual host's resolver, not just the CLI shell. An existing shared-file value takes precedence over the host environment. Confirm the proxy has the real credential saved for the actual provider host without displaying it. Avoid a matching `.netrc` entry that can replace Requests' Authorization header. The pod HTTPS channel uses a separate random pod token in its bearer header, not the RunPod API key; it must reach the pod's `*.proxy.runpod.net` origin through the proxy without an API-key injection overwriting that token. The provider-host injection setting must not apply to that pod origin. This condition and the pod route require live proof. The proxy cannot fix a URL-query-borne key; no such carrier was found on these pinned provider paths.

**Mode B**, if mode A cannot be made to work: only with the owner's explicit consent, have the owner supply the real key by another secure channel into the Agent host's own shared credential file or process environment, and the helper's environment where it can live. Use a host and transport route that can carry it; a platform proxy configured to replace that host's header still overrides it. Rotate the key after the attempt and remove the local copies under the owner's procedure. Never put a key in a command argument, log or receipt. If the key cannot live in this container, run mode B on an authorized host where it can. Neither mode removes the independent paid-attempt authorization below.

The launcher overlays its version-record environment on its inherited shell environment; it does not scrub proxy and CA variables. A separately managed Runtime or pack host may instead inherit the service manager's environment, not a later shell export. Verify the actual live host and Runtime configuration, proxy, CA trust and effective credential source; restart or reconfigure only under the owner's authorized host procedure. HTTPX and Requests use environment proxy settings by default. The SDK includes aiohttp for other paths, but the inspected retained claim/generation/release and lifecycle provider calls do not use it; aiohttp would need `trust_env=True`. The proxy cannot carry WebSocket upgrades, HTTP/2-only services or non-443 HTTPS. Establish all required non-provider routes independently; a provider census cannot establish them.

Before any claim, after configuring the chosen mode and completing the host checks below, run the following **read-only, no-spend** check using the verified interpreter and a new private evidence directory:

```sh
"$ASTRID_PYTHON" scripts/qualification/runpod_check.py census --go > "$EVIDENCE/census-before.json"
census_status=$?
```

Require exit 0, a valid `pods` list, and `transport.https_proxy` matching the actual platform proxy and `transport.ca_variables` containing both `SSL_CERT_FILE` and `REQUESTS_CA_BUNDLE`; compare it with the owner's current console inventory and stop on any discrepancy. The response records the helper's validated proxy and CA settings without credentials. If those settings are absent or do not match the actual platform route, stop. A successful census proves that this helper reached a provider listing endpoint and authenticated for that read through its actual selected path; GraphQL may succeed without testing REST, or may fall back to REST, so it does not prove both transports, the Agent host's credential or route, release, pod transport, completeness, balance, or permission to claim. The pinned lifecycle exposes no supported balance/account read; use the owner's console attestation for balance and account. Do not call a raw API to fill that gap. Preserve this census as the before evidence and repeat it immediately before claim if the freeze observation is no longer current.


1. Set `ASTRID_BIN` to the verified installed executable, `ASTRID_PYTHON` to the interpreter that executable uses, and create a fresh private attempt directory before saving any preflight output: `umask 077; EVIDENCE=$(mktemp -d)`; verify it exists and is empty. Never reuse it. Verify and record the exact frozen Agent, Runtime, VibeComfy, App and lifecycle revisions, Runtime schema and served manifest digests, and installed binaries/packages against the owner's tuple. The inspected Agent was `b9e7ea4b9b6b0fb39a42dfd6c70b8e31986d8578`; its lifecycle pin is `9f88ef7640bc664f697112d966ecefa123d44340`. These are review references, not a substitute for the freeze tuple. The focused test `python3 -m unittest scripts/qualification/test_runpod_check.py -v` must exercise the real Agent serializer and frozen requirements derivation; if it reports `Frozen requirements check skipped: pinned VibeComfy unavailable`, provide the matching pinned VibeComfy and rerun; if it reports `Agent serializer check skipped: sibling astrid-agent checkout unavailable`, provide the matching sibling checkout and rerun before relying on that proof. Check the installed claim, release and generation help through the projections below, and confirm the Python interpreter imports the exact lifecycle package and has callable `api.list_pods` and `api.terminate_pod`. Stop if any identity or interface differs or cannot be established.
   Identify the installed `astrid` executable and the Python interpreter it actually uses. From the executable's trusted program root, verify its `current` pointer and selected `versions/<current>/version.json` record. The launcher overlays the record's `env` on the shell environment. In both places, reject any nonblank value for `ASTRID_TIMELINE_EVAL_ENDPOINT`, `ASTRID_TIMELINE_EVAL_CREDENTIAL`, `ASTRID_TIMELINE_EVAL_REALM_ID`, `ASTRID_TIMELINE_EVAL_ACTOR_ID`, `ASTRID_PREPARED_CONNECTION` or `ASTRID_RUNTIME_CREDENTIAL` **before any Agent client command below**. Inspect the record privately and check only presence in the shell, without printing the values. Set `EXPECTED_SUPPORT_ROOT` and `EXPECTED_DOOR_PORT` to the recorded `ASTRID_RUNTIME_DATA_ROOT` and `ASTRID_RUNTIME_DOOR_PORT`, verified against the authorized host configuration. Verify that the intended Runtime's live discovery and health agree on its instance and that discovery matches the intended realm, realm root and door. Set `EXPECTED_REALM_ROOT`, `EXPECTED_RUNTIME_INSTANCE` and `EXPECTED_RUNTIME_ENDPOINT` from those independently verified non-secret values. Use this same installation and Runtime throughout. Stop if the launcher selection, shell routing, or live Runtime identity changes.

   In Bash run the shell override check:

   ```sh
   for setting in ASTRID_TIMELINE_EVAL_ENDPOINT ASTRID_TIMELINE_EVAL_CREDENTIAL \
     ASTRID_TIMELINE_EVAL_REALM_ID ASTRID_TIMELINE_EVAL_ACTOR_ID \
     ASTRID_PREPARED_CONNECTION ASTRID_RUNTIME_CREDENTIAL; do
     if [[ ${!setting-} == *[![:space:]]* ]]; then
       printf '%s\n' LAUNCHER_OVERRIDE_PRESENT
       break
     fi
   done
   ```

   Stop on `LAUNCHER_OVERRIDE_PRESENT`. Check the effective provider route on the authorized Agent host before any command that can send a provider credential. Set `ASTRID_VERSION_RECORD` to the absolute path of the verified launcher record above. Run this read-only check from the trusted qualification checkout on the Linux host serving `runpod.claim`. It checks the launcher overlay and the environment of the live pack host bound to the verified Runtime, without contacting RunPod. Also verify that the persistent service configuration and its environment files select that same route and that the pinned host provider code uses the checked environment without a route override. Review only the relevant settings, without printing environment dumps or credentials. Require `PROVIDER_ENDPOINT_OK` and exit 0. Stop if the effective route or live process identity cannot be verified. Repeat this check immediately before the attended sequence and stop if the host, configuration, or environment changes.

   ```sh
   "$ASTRID_PYTHON" -I -c 'import contextlib, io, json, os, runpy, sys
from pathlib import Path
try:
 with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
  from astrid.sdk.host_bootstrap import PACK_HOST_ACTOR, _host_birth_identity
  checks = runpy.run_path("scripts/qualification/runpod_check.py")
  approved_provider_environment = checks["approved_provider_environment"]
  record, support, instance, endpoint = sys.argv[1:]
  launch_env = os.environ | json.loads(Path(record).read_text(encoding="utf-8"))["env"]
  if not approved_provider_environment(launch_env):
   raise ValueError()
  state_path = Path(support) / "generic-host.json"
  ready_path = Path(support) / "generic-host.ready.json"
  state = json.loads(state_path.read_text(encoding="utf-8"))
  ready = json.loads(ready_path.read_text(encoding="utf-8"))
  pid = state["pid"]
  birth = state["process_birth_id"]
  expected = {"support_root": support, "runtime_instance_id": instance, "endpoint": endpoint,
              "executor_id": PACK_HOST_ACTOR, "pid": pid, "process_birth_id": birth}
  if (type(pid) is not int or pid <= 0 or not birth or ready.get("status") != "ready"
      or not isinstance(ready.get("ready_capabilities"), list) or "runpod.claim" not in ready["ready_capabilities"]
      or any(state.get(key) != value or ready.get(key) != value for key, value in expected.items())
      or _host_birth_identity(pid) != birth):
   raise ValueError()
  names = set(checks["PROVIDER_ENDPOINTS"])
  names.update(name for var in checks["TRANSPORT_OVERRIDES"] for name in (var, var.upper()))
  keys = {name.encode() for name in names}
  host_env = {}
  entries = (Path("/proc") / str(pid) / "environ").read_bytes().split(b"\x00")
  if not any(entries):
   raise ValueError()
  for entry in entries:
   key, sep, value = entry.partition(b"=")
   if sep and key in keys:
    name = key.decode()
    if name in host_env:
     raise ValueError()
    host_env[name] = value.decode()
  if not approved_provider_environment(host_env) or _host_birth_identity(pid) != birth:
   raise ValueError()
 print("PROVIDER_ENDPOINT_OK")
except Exception: print("PROVIDER_ENDPOINT_FAILED"); sys.exit(2)' \
     "$ASTRID_VERSION_RECORD" "$EXPECTED_SUPPORT_ROOT" "$EXPECTED_RUNTIME_INSTANCE" "$EXPECTED_RUNTIME_ENDPOINT" 2>/dev/null
   ```

   Once the override and provider endpoint checks pass, run:

   ```sh
   "$ASTRID_PYTHON" -c 'import contextlib, io, sys
try:
 with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
  import astrid, vibecomfy, runpod_lifecycle
  from runpod_lifecycle import api
  from astrid.packs.runpod.managed_sources import _installed_manifest_path, _pins
  if not (_installed_manifest_path().is_file() and _pins() and callable(api.list_pods) and callable(api.terminate_pod)):
   raise ValueError()
 print("IMPORTS_AND_CALLABLES_OK")
except Exception: print("IMPORTS_AND_CALLABLES_FAILED"); sys.exit(2)' 2>/dev/null
   "$ASTRID_BIN" machines claim --help 2>/dev/null | "$ASTRID_PYTHON" scripts/qualification/runpod_check.py capture help-claim --output "$EVIDENCE/help-claim.json"
   help_claim_status=("${PIPESTATUS[@]}")
   "$ASTRID_BIN" machines release --help 2>/dev/null | "$ASTRID_PYTHON" scripts/qualification/runpod_check.py capture help-release --output "$EVIDENCE/help-release.json"
   help_release_status=("${PIPESTATUS[@]}")
   "$ASTRID_BIN" generate image --help 2>/dev/null | "$ASTRID_PYTHON" scripts/qualification/runpod_check.py capture help-generation --output "$EVIDENCE/help-generation.json"
   help_generation_status=("${PIPESTATUS[@]}")
   "$ASTRID_BIN" doctor --shared --json 2>/dev/null | "$ASTRID_PYTHON" scripts/qualification/runpod_check.py capture doctor --output "$EVIDENCE/doctor.json"
   doctor_status=("${PIPESTATUS[@]}")
   "$ASTRID_BIN" machines setup --show --json 2>/dev/null | "$ASTRID_PYTHON" scripts/qualification/runpod_check.py capture setup --expect-data-root '<expected data root>' --expect-realm '<expected realm>' --output "$EVIDENCE/setup.json"
   setup_status=("${PIPESTATUS[@]}")
   "$ASTRID_BIN" projects current --json 2>/dev/null | "$ASTRID_PYTHON" scripts/qualification/runpod_check.py capture project --expect-data-root '<expected project id>' --output "$EVIDENCE/project.json"
   project_status=("${PIPESTATUS[@]}")
   "$ASTRID_BIN" machines --json 2>/dev/null | "$ASTRID_PYTHON" scripts/qualification/runpod_check.py capture machines --output "$EVIDENCE/machines-before.json"
   machines_before_status=("${PIPESTATUS[@]}")
   ```

   Record only the source and non-secret comparison for each freeze measurement in `metadata.json`; do not display or save raw provenance, Runtime health or served-manifest responses. Hash the served bytes in memory. Stop if any evidence is missing or ambiguous:

   - **Installed packages:** inspect each installed distribution's `direct_url.json` / build or install provenance, resolved import location and, for a retained source checkout, its clean exact `git rev-parse HEAD`; compare the actual Agent, Runtime, VibeComfy and lifecycle revisions to the owner's frozen tuple. A declared pin or package version alone is not installed provenance. If provenance cannot bind the installed bytes to that revision, stop.
   - **Running Runtime schema:** obtain `schema_digest` from the intended running Runtime's health response, bind its identity and instance to that host's discovery/version record, and compare it with the owner's frozen schema digest and the installed Runtime contract (`astrid_runtime_client.contract_metadata.SCHEMA_DIGEST`). The installed verification in `scripts/verify_installed.py` describes these comparisons.
   - **App revision:** inspect the installed App's retained checkout/build provenance and exact revision, binding it to the App actually running on the intended host; compare its commit to the owner's frozen App SHA. A manifest's declared App pin alone is insufficient.
   - **Served manifest:** capture the exact bytes served by the authorized frozen manifest endpoint and SHA-256 those bytes; compare the digest and manifest identities to the owner's frozen tuple. Do **not** hash the installed `manifest.json` as a substitute: the installer rewrites its representation.

   Require `IMPORTS_AND_CALLABLES_OK`, both statuses zero and `flags_present: true` for each help projection, and independently verify that the installed manifest pins match the owner tuple; independently compare installed package provenance, Runtime schema and served manifest digests with that tuple. `_pins()` checks manifest consistency, not what is installed. Require both statuses zero for every pipeline, doctor `ok: true` and `runtime_ready: true` for the intended host/Runtime, relevant host services active, both setup pipeline statuses zero and `data_root_matches` and `realm_matches` true; inspect the expected non-secret settings through trusted configuration without displaying credential references; require `project_matches: true` against the independently known project ID on that same Runtime, and `live_count: 0` journal leases (including releasing or unresolved leases). Check the actual Runtime host and its data-root/port configuration; stop on errors, mismatches or ambiguity. An empty journal can also result from a locator or journal failure; it does not replace the owner's provider-console inventory. After claim, run the post-claim inventory pipeline below and require both statuses zero and exactly one live lease with the returned ID and lease, price, release time and expected active/idle state; otherwise skip generation and reconcile custody with the owner.

2. Run and inspect the projection. Require both statuses zero and an `image_t2i` row with `z_image_offered: true` for catalog membership. Interpret its `ready` value only with `placement_resolved: true`. Unresolved placement or a false or null `ready` requires investigation. The readiness evidence applies to the selected default on its resolved placement. Fixed diagnostics omit all reasons.

   ```sh
   "$ASTRID_BIN" generate defaults --json 2>/dev/null | "$ASTRID_PYTHON" scripts/qualification/runpod_check.py capture defaults --output "$EVIDENCE/defaults.json"
   defaults_status=("${PIPESTATUS[@]}")
   ```

   Choose an available entry and supported mode from the installed catalog. Proposed entry is `z-image`, mode `t2i`, prompt `A small red lighthouse on a rocky coast at sunrise.` Verify the installed entry, mode and requirements and a nonblank prompt. Arrange exclusive use of the Agent host and RunPod account from the pre-check through final reconciliation. `--placement runpod` selects a kind, not an explicit pod ID; if exclusivity or the retained machine identity cannot be established, stop.

   Before claim, repeat the launcher override checks and run both admission gates on the verified Runtime host. Pass the launcher's recorded root and port into the interpreter, and bind the measured realm root and SDK connection to the independently verified Runtime instance. The check uses the existing Runtime. Require `PREFLIGHT_OK` and exit 0 for the Agent's selected ready `runpod.claim` capability and the Runtime data volume's free-space floor plus the Agent's 64 MiB release reserve. Stop on any refusal.

   ```sh
   "$ASTRID_PYTHON" -I -c 'import contextlib, io, json, os, shutil, sys
from pathlib import Path
try:
 with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
  record, support, port, realm, instance, endpoint = sys.argv[1:]
  if not all((support, port, realm, instance, endpoint)):
   raise ValueError()
  selected = Path(record).resolve(strict=True)
  launch_env = json.loads(selected.read_text(encoding="utf-8"))["env"]
  if launch_env["ASTRID_RUNTIME_DATA_ROOT"] != support or launch_env["ASTRID_RUNTIME_DOOR_PORT"] != port:
   raise ValueError()
  os.environ.update({str(key): str(value) for key, value in launch_env.items()})
  os.environ["ASTRID_INSTALL_PROGRAM_ROOT"] = str(selected.parents[2])
  from astrid.core.machines_cli import _RELEASE_STORAGE_MARGIN_BYTES, _runtime_storage_root
  from astrid.runtime_cli import RuntimeCLI
  from astrid.sdk import AstridClient
  from astrid.sdk.generation import _require_runpod_claim_host
  from astrid.sdk.storage_root import resolve_runtime_data_root
  from runtime_protocol.storage import free_disk_floor_bytes
  support_root = resolve_runtime_data_root()
  if not Path(support).is_absolute() or support_root != Path(support).resolve(strict=True):
   raise ValueError()
  observed = RuntimeCLI().observe("status", support_root=support_root, timeout=5.0)
  if not observed.ok:
   raise ValueError()
  discovery = observed.data["discovery"]
  root = _runtime_storage_root()
  if (not Path(realm).is_absolute() or root.resolve(strict=True) != Path(realm).resolve(strict=True)
      or discovery["realm_root"] != str(root) or discovery["runtime_instance_id"] != instance
      or discovery["endpoint"] != endpoint or observed.data["health"]["runtime_instance_id"] != instance):
   raise ValueError()
  with AstridClient.open_existing_from_launcher() as client:
   if client.endpoint != endpoint or client.health()["runtime_instance_id"] != instance:
    raise ValueError()
   if shutil.disk_usage(root).free < free_disk_floor_bytes() + _RELEASE_STORAGE_MARGIN_BYTES:
    raise ValueError()
   _require_runpod_claim_host(client)
   if client.health()["runtime_instance_id"] != instance:
    raise ValueError()
 print("PREFLIGHT_OK")
except Exception: print("PREFLIGHT_FAILED"); sys.exit(2)' \
     "$ASTRID_VERSION_RECORD" "$EXPECTED_SUPPORT_ROOT" "$EXPECTED_DOOR_PORT" "$EXPECTED_REALM_ROOT" \
     "$EXPECTED_RUNTIME_INSTANCE" "$EXPECTED_RUNTIME_ENDPOINT" 2>/dev/null
   ```

   Prepare the expected declarations on a separate offline freeze source environment containing the verified frozen Agent and its pinned VibeComfy, with no credentials or custom workflow/catalog overrides. From a clean trusted working directory use that environment's verified interpreter to run:

   ```sh
   "$FREEZE_PYTHON" scripts/qualification/runpod_check.py frozen-requirements --output "$EXPECTED_REQUIREMENTS"
   ```

   Set `EXPECTED_REQUIREMENTS` beforehand to a new private file path and require exit 0 and `REQUIREMENTS_WRITTEN`. This reproducibly resolves `z-image`/`t2i` and the exact prompt through the frozen Agent catalog, emits and reloads its canonical workflow, and runs the Agent's `judge_declarations`; it blocks socket connections and clears launcher environment before discovery. The focused test compares the result to the real offline Agent dry-run requirements. Verify source provenance and pins before trusting this file; retain it unchanged and transfer it privately to the attended environment. It is a trusted freeze-derived comparison, not a GPU quote or proof of asset availability. Do not derive it from the attended command's output. Run the exact proposed consuming command with only `--dry-run` added; capture stdout and discard stderr at source:

   ```sh
   "$ASTRID_BIN" generate image 'A small red lighthouse on a rocky coast at sunrise.' --entry z-image --mode t2i --placement runpod --dry-run --json 2>/dev/null | "$ASTRID_PYTHON" scripts/qualification/runpod_check.py capture generation-preflight --expect-requirements "$EXPECTED_REQUIREMENTS" --output "$EVIDENCE/generation-preflight.json"
   preflight_status=("${PIPESTATUS[@]}")
   ```

   Require both pipeline statuses 0, `status: "ready"` (or `ready_with_warnings` only after owner review and acceptance) and every captured `checks` value true. The checks compare the entry, model, kind, mode, exact prompt, empty rejected inputs, target placement/engine/state, and complete resolved requirements against the independently prepared trusted JSON. Diagnostics and warning text are omitted; if warnings cannot be reviewed safely, stop. The dry run prepares declarations and runs offline invocation preflight; remote host readiness is **pending**, not proof that the remote host, models or GPU are ready. Owner must confirm the quote, GPU fit, asset availability and remote setup separately. Repeat preflight if any consuming argument or installed tuple changes.
3. Obtain and save **one owner message** naming the verified tuple, entry and total dollar budget for **one claim attempt**, and expressly authorizing the Qualifier to submit this row’s single claim. This explicit one-run authorization is the exception to the general no-spend Qualifier rule; it grants no spending beyond this approved run. Record its reference and contents without credentials. This is consumed when claim is submitted, regardless of outcome or receipt directory. Never make a second claim under that message. A new attempt needs a new owner authorization after investigation. Have the owner attest, before claim, the console account identity, every pod including stopped pods and billable storage, and balance; require no existing pods or unexplained storage. The owner must attest that the shell key for the helper accesses the same account as the key saved by the Agent host, without revealing either key. Separately record whether the owner attests that both used the **same credential**, not merely the same account; different or unknown credentials require a restricted receipt. If the owner cannot attest identity, empty state, balance, exclusivity, or sufficient budget, stop. Record attestations and time.
4. Proposed limits, subject to owner confirmation and current quote: one NVIDIA GeForce RTX 4090, maximum `$1/hour`, claim `--max-usd 1`, absolute UTC deadline 60 minutes after claim begins, idle retention `--for 30m` and `--no-wait-for-capacity`. At the proposed hourly ceiling, 60 minutes of compute is at most **$1 estimated**; reserve the remaining $2 of a $3 budget for storage, rounding, billing delays or a higher actual charge. The $1 claim cap leaves the $2 reserve; it does not guarantee a $3 invoice. Confirm quote, capacity, GPU fit, asset availability, billed storage and termination behavior; these and live behavior remain unverified. If the owner budget cannot cover the cap and credible extra costs, choose lower limits or stop. The provider's deadline and Agent estimate do not guarantee billing cutoff.
5. Use the **fresh, private input directory for this attempt** created in step 1; never reuse it for another attempt. Record in `metadata.json` a unique attempt identifier, UTC start, tuple and owner authorization reference before claim, and update it as the attempt proceeds. Save outputs separately and keep secrets out of arguments and records. Supply the helper `RUNPOD_API_KEY` according to the chosen mode above. The helper uses it from the environment, never from an argument. Use the pinned lifecycle import in the selected interpreter. Its `census`, `absent`, and `terminate` commands default to dry run; add `--go` for the actual check. A listing can be partial, including an empty one; an `ABSENT_FROM_LISTING` result is not proof of termination and never replaces an owner console check.

6. Before claim, agree and record with the owner a specific UTC **cleanup cutoff** and a later specific UTC **owner takeover time**, leaving enough time between them for exact-ID release, fallback and console reconciliation before the approved deadline. The owner must explicitly acknowledge the takeover time and agree to take custody at that time whenever cleanup is unconfirmed, whether or not the Qualifier is responsive. At takeover the owner immediately starts exact-ID fallback for the verified owned ID without waiting for the release CLI or another census; unknown IDs remain on the investigation branch. The owner checks the account and host and escalates unknown custody. Agree a recurring owner console after-check cadence starting at takeover even if no request arrives, and continuing until the host task and any in-flight create are accounted for and the owner confirms all pods and storage reconciled. The Qualifier keeps contact and starts cleanup no later than the cutoff; if generation is still running at cutoff, contact the owner immediately, interrupt the CLI as needed and begin exact-ID cleanup. A killed CLI does not prove host cancellation. If the owner cannot commit to these times, lost-contact actions and cadence, do not claim.

## Attended sequence

Run the Agent commands from a trusted private working directory with no sensitive text in its path. For help, doctor, project, inventories, defaults, setup, claim, release, and both generation commands, pipe stdout alone directly into capture as shown; discard stderr at source, never display or save either raw stream. Capture emits a fixed diagnostic indicating free text was omitted. Capture rejects credential-shaped or known-secret identifiers and only retains a lease matching the Agent’s 32-lowercase-hex operation ID. It accepts Runtime task IDs only in 32-lowercase-hex format and retains existing delivered files only directly under the current directory’s `outputs/<task-id>/` with a safe filename; a rejected legitimate ID, task or path is unconfirmed and must follow the relevant failure branch. Capture runs no Agent command, exclusively creates the named evidence file, and prints only its validated projection and a fixed free-text diagnostic. Record both pipeline statuses immediately using Bash `PIPESTATUS`: the first is the Agent exit and the second is capture. Nonzero capture, malformed output or an interrupted pipeline is unconfirmed; never retry claim. Note exit codes and timestamps and inspect the captured fields before proceeding. Do not paste secrets into evidence. The examples use `EVIDENCE` as a private existing directory and placeholders as values to substitute; never substitute a key into argv.

1. **Before census:** Use the freeze census above if still current; otherwise save a fresh census to a new evidence file and designate it as `census-before.json` without overwriting an existing file. Expected exit 0, JSON `pods` list with returned IDs, recognized status values and available numeric cost fields; names and untrusted free text are omitted by default, plus the partial-list warning. Compare with the owner's contemporaneous console attestation. Any returned pod, discrepancy, error, unknown storage, or missing attestation: stop; investigate with the owner. An empty listing alone cannot authorize claim.
2. **Claim exactly once**, after the owner message and all checks. Set the deadline to an absolute UTC time based on the actual start; use the approved values:

   ```sh
   "$ASTRID_BIN" machines claim --gpu 'NVIDIA GeForce RTX 4090' --max-usd 1 --max-hourly-usd 1 --deadline '<absolute UTC deadline>' --for 30m --no-wait-for-capacity --consent paid --json 2>/dev/null | "$ASTRID_PYTHON" scripts/qualification/runpod_check.py capture claim --output "$EVIDENCE/claim.json"
   claim_status=("${PIPESTATUS[@]}")
   ```

   Require both pipeline statuses 0, `ok: true`, `machine.id`, `machine.lease` (host operation ID), state, price and release time, and numeric `policy` fields. Capture omits free text and the policy deadline; compare the agreed deadline and command arguments separately. Record the exact ID and every lease/operation ID actually returned; CLI consent and host operation IDs are separate and may not both be exposed. Save the output immediately. Check the returned identity, price and deadline against the authorized account, exclusive retained host and limits; if anything is inconsistent, skip generation and go directly to release of the exact returned ID after confirming ownership with the owner. Do not release or terminate a foreign or unverified ID. Escalate uncertainty immediately.

   **Claim fails, is interrupted, or has no machine ID:** STOP; do not retry or infer ownership from a census difference. The host may allocate after the response is lost. Ask the owner to check the console immediately and continue monitoring for a late allocation; run `"$ASTRID_PYTHON" scripts/qualification/runpod_check.py census --go > "$EVIDENCE/census-failed.json"`, report the uncertain attempt, and request owner-led investigation of the host journal and provider. No supported caller-to-journal recovery binding has been proven. Do not claim the absence of a pod from a blank census. If the failed response includes an ID and the owner verifies that exact ID as ours, proceed immediately to exact-ID release and fallback below. Keep the attempt **OPEN** until the owner establishes the host task outcome and accounts for any in-flight provider create, including late results; an empty console or machine listing alone cannot establish this. Record a named responsible owner and a specific next-check UTC time whenever the outcome cannot be established, continue monitoring and escalation, and record any interim receipt as OPEN. If an ID is recovered later and the owner verifies it as ours, go directly to exact-ID release and fallback below. Only after the host task and create are accounted for and any recovered owned ID is cleaned up may the owner make the final empty-console and storage attestation.
3. **Generate**, only after a successful, verified claim and confirmed exclusive retained machine. First capture the post-claim inventory:

   ```sh
   "$ASTRID_BIN" machines --json 2>/dev/null | "$ASTRID_PYTHON" scripts/qualification/runpod_check.py capture machines --output "$EVIDENCE/machines-after.json"
   machines_after_status=("${PIPESTATUS[@]}")
   ```

   Require both statuses zero and exactly one live entry matching the claim's ID and lease, price, release time and expected state. Otherwise skip generation and reconcile custody with the owner.


   ```sh
   "$ASTRID_BIN" generate image 'A small red lighthouse on a rocky coast at sunrise.' --entry z-image --mode t2i --placement runpod --json 2>/dev/null | "$ASTRID_PYTHON" scripts/qualification/runpod_check.py capture generation --output "$EVIDENCE/generation.json"
   generation_status=("${PIPESTATUS[@]}")
   ```

   Require both pipeline statuses 0 and captured JSON with `error: null`, a nonempty `task_id`, and nonempty `image_paths` pointing to local files. JSON does **not** require an `ok` field. As soon as the command returns, proceed immediately to release, before opening, judging or hashing any local image. If exit is nonzero, JSON is malformed, error is non-null, the task ID or image is missing, or the operator interrupts the command, record failure and proceed immediately to release. Do not retry generation or claim under this authorization. Follow the cleanup cutoff and owner takeover agreement even if the generation waiter does not return.
4. **Always release next** after a known verified claimed ID, whether generation succeeded, failed, was skipped or was interrupted:

   ```sh
   "$ASTRID_BIN" machines release '<exact machine.id>' --json 2>/dev/null | "$ASTRID_PYTHON" scripts/qualification/runpod_check.py capture release --output "$EVIDENCE/release.json"
   release_status=("${PIPESTATUS[@]}")
   ```

   Require both pipeline statuses 0, `ok: true`, `machine.id` exactly matching the claimed ID and `machine.state: "ended"`. A bare `ok`, different ID, non-ended state, error, timeout or interruption is unconfirmed. Do not allow a failed census to prevent cleanup of the known verified ID. Immediately run `"$ASTRID_PYTHON" scripts/qualification/runpod_check.py absent '<exact machine.id>' --go > "$EVIDENCE/absent-1.json"` and save the exit status, then `"$ASTRID_PYTHON" scripts/qualification/runpod_check.py census --go > "$EVIDENCE/census-after-1.json"`. Expected absent exit 0 with `ABSENT_FROM_LISTING`, and census exit 0; neither proves completeness. Have the owner check the exact ID and all pods in the console after release, including stopped pods and storage, and record balance. This is an interim observation if the host task or any create remains unaccounted for.
5. **Fallback:** if release fails or is unconfirmed, the exact ID remains, a check fails, or the console cannot confirm disappearance, escalate to the owner and promptly execute `"$ASTRID_PYTHON" scripts/qualification/runpod_check.py terminate '<exact machine.id>' --yes --go > "$EVIDENCE/terminate.json"` for the verified ID only. This does not depend on a successful census. Expected exit 0 and `ABSENT_FROM_LISTING`; an error or nonzero exit leaves cleanup uncertain. If fallback fails or the console still shows that verified ID billing, the owner must terminate that exact ID in the provider console; if console termination fails, the owner must contact provider support. Keep the handoff OPEN with a named owner and next UTC check. Re-run `absent` and save its output to `"$EVIDENCE/absent-2.json"`, and run the after census, saving the latter to `"$EVIDENCE/census-after-2.json"` (use a new numbered filename for every further observation; never overwrite), and request another owner console check for the exact ID, all pods and storage. If an unexplained new pod appears after our ID disappears, leave it untouched and keep qualification unresolved until the owner accounts for it. Keep the attempt OPEN until the host task and in-flight create are accounted for, any recovered owned ID is cleaned up, and the owner then makes the final empty-console and storage attestation. If host outcome is unknown, record a named owner and next-check UTC time and continue escalation; never infer success from the helper alone. Do not terminate any other ID or guess an ID from the census. A lifecycle timeout or interruption is uncertain, not proof of failure or success.
6. After the host task and any in-flight create are accounted for, all recovered owned IDs are cleaned up, and the owner makes the final empty-console and storage attestation, close the attempt. Otherwise it remains OPEN with a named owner and next-check UTC time, even if a preliminary receipt is made. Once release and fallback actions are complete, open the local output, judge usability and record its SHA-256; an unreadable or unusable image fails qualification. Record console balance after, actual observed spend, remaining budget, cleanup acknowledgements, first failure and all unresolved uncertainty. Delayed charges may require later reconciliation. No successful qualification is claimed until the image, release and independent owner checks are satisfactory.

## Receipt

Save the captured Agent projections as `claim.json` and `release.json`, generation evidence as `generation-preflight.json` and `generation.json`, and helper JSON as `census-before.json`, `census-after-1.json`, `census-after-2.json` in the private input directory; missing, empty and malformed files are recorded explicitly for failed paths; preserve the sanitized evidence unchanged in the private input directory; never retain raw doctor, project, inventory, defaults, setup, claim, release or generation streams. A nonexistent input directory is an error. Save the owner's attestation, authorization reference and the remaining evidence in a JSON object `metadata.json`: allowed scalar fields are `attempt_id`, `started_utc`, `tuple`, `authorization`, `entry`, `mode`, `prompt`, `gpu`, `hourly_ceiling`, `claim_cap`, `deadline`, `budget`, `balance_before`, `balance_after`, `actual_spend`, `remaining_cap`, `account_attestation`, `console_before`, `console_after`, `exclusive_use`, `commands`, `exit_codes`, `image_digest`, `image_judgment`, `first_failure`, `cleanup`, `notes`, and `final_census`. Set `final_census` to the filename of the final after-census observation, or record that none was obtained; preserve every numbered observation. The helper copies the first two and records validated census transport settings even in restricted receipts; retain any further observations privately and identify them in the receipt. A validated numbered final filename is also recorded at receipt top level in restricted mode. For the restricted handoff set `disposition` to `OPEN` or `CLOSED`, `owner_ref` to the agreed non-secret opaque reference `owner-` followed by 1–6 digits, and `next_check_utc` to a valid UTC timestamp `YYYY-MM-DDTHH:MM:SSZ`. Agree the reference mapping with the owner outside the receipt. Missing or invalid disposition defaults to OPEN; invalid owner references and times are omitted, so check the receipt and correct the metadata before handoff. Encode complex details as concise strings. Include timestamps, exact commands and exit statuses, owner message naming tuple/entry/budget and explicitly authorizing the Qualifier, same-credential attestation or its absence, OPEN/closed status, named owner and next check for unresolved host outcomes, claim and lease IDs, image digest and judgment, fallback result, and unresolved risks. Do not include credentials or raw free-form logs. Do not save or display raw stderr from the captured commands. Only in mode B, with the real helper key available and the owner's same-credential attestation, the optional census `--owner-attests-same-credential` permits names and other allowlisted free text only when the original helper credential and host credential are attested equal; known helper credential text is redacted. Prefer the default restricted census.

Run `"$ASTRID_PYTHON" scripts/qualification/runpod_check.py receipt --input-dir "$EVIDENCE" --output-dir '<new receipt directory>'`. Expected `RECEIPT_WRITTEN` and `receipt.json` plus `receipt.md` in an exclusively created directory; an existing destination fails. Each file is atomically replaced after writing, but the pair is not a transaction: if interrupted, inspect the directory and use a fresh destination. By default the helper emits a restricted receipt omitting input strings even if a helper key is present. Only in mode B, when the owner has attested that the helper and Agent host used the **same credential**, and the original real helper key remains in `RUNPOD_API_KEY` via the authorized credential flow, add `--owner-attests-same-credential` to copy allowlisted free text. If credentials differ or equality is unknown, or the original key is unavailable, omit the flag and use restricted mode. Never put credentials in arguments or evidence. The flag records an operator assertion; the helper cannot verify equality or recognize every possible secret. Review both artifacts before sharing. Retain the private original evidence securely. Receipt creation neither verifies attestations nor enforces one-use authorization.
