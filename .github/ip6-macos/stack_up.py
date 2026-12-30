"""Stand up one live astrid-runtime on a realm, for the Plan 80 IP-6 proof.

Runs in the foreground. Writes ``<scratch>/connection.json`` with the endpoint,
door endpoint, realm id, actor and credential path, then serves until SIGTERM/SIGINT.

It is the Linux ext4 half's ``scripts/stack_up.py`` with only its supervision changed:
the Mac run has to say *why* the Runtime stops, so this version logs the signal it is
stopped by, keeps a fault handler on, and watches the process table. Nothing in the
serving path changed.
"""
from __future__ import annotations

import atexit
import faulthandler
import json
import os
import signal
import subprocess
import sys
import threading
import time
import traceback
from pathlib import Path

RUNTIME = Path(os.environ["IP6_RUNTIME"])
AGENT = Path(os.environ["IP6_AGENT"])
SCRATCH = Path(os.environ["IP6_SCRATCH"])

sys.path.insert(0, str(RUNTIME))

from runtime_protocol.daemon import RuntimeDaemon  # noqa: E402
from runtime_protocol.door import PRODUCT_SCOPES, DoorConfig  # noqa: E402
from runtime_protocol.store import RealmStore  # noqa: E402

realm = SCRATCH / "realm"
support = SCRATCH / "support"
support.mkdir(parents=True, exist_ok=True)
os.chmod(support, 0o700)
if not realm.exists():
    RealmStore.initialize(realm).close()

door_credential = support / "door-product.json"

daemon = RuntimeDaemon(
    realm,
    support_root=support,
    host="127.0.0.1",
    runtime_checkout=str(RUNTIME),
    agent_checkout=str(AGENT),
    authoring_profile="astrid",
    door=DoorConfig(origin="https://astrid.haus", credential_file=door_credential, port=0),
)
daemon.start()

# The door holds the scoped product credential: a static token the door reads from an
# owner-only JSON file (O_NOFOLLOW, so a real file, not a symlink), registered in the
# CredentialStore with exactly the product scopes and an actor that is not owner/worker.
import secrets  # noqa: E402

door_actor = "astrid-local"
door_token = secrets.token_hex(32)
daemon.credentials.provision_static(door_actor, door_token, list(PRODUCT_SCOPES))
if door_credential.is_symlink() or door_credential.exists():
    door_credential.unlink()
door_credential.write_text(
    json.dumps({"version": 1, "scope": "astrid", "actor_id": door_actor, "token": door_token})
)
os.chmod(door_credential, 0o600)
os.chmod(support, 0o700)

connection = {
    "endpoint": daemon.endpoint,
    "door_endpoint": daemon.door_endpoint,
    "realm_id": daemon.service.realm["id"],
    "actor_id": "owner",
    "credential_file": str(daemon.credential_path),
    "runtime_instance_id": daemon.startup_identity_instance_id,
    "schema_digest": daemon.service.health()["schema_digest"],
    "runtime_checkout": str(RUNTIME),
    "agent_checkout": str(AGENT),
}
(SCRATCH / "connection.json").write_text(json.dumps(connection, indent=2) + "\n")
print("UP " + json.dumps(connection), flush=True)


def _process_table(needles=("python", "astrid", "runtime", "ffmpeg")) -> str:
    listing = subprocess.run(["ps", "-axo", "pid=,ppid=,pgid=,stat=,command="],
                             capture_output=True, text=True)
    return "\n".join(line for line in listing.stdout.splitlines()
                     if any(needle in line.lower() for needle in needles))


def _watchdog() -> None:
    """Say what is running, so a stop can be read against the process table."""
    while True:
        time.sleep(15)
        print("PS " + _process_table().replace("\n", "\nPS "), flush=True)


def _stop(signum, frame):
    print(f"STOP-SIGNAL signum={signum} pid={os.getpid()} ppid={os.getppid()} "
          f"pgrp={os.getpgrp()}", flush=True)
    traceback.print_stack(frame)
    print("STOP-SIGNAL process table:\n" + _process_table(), flush=True)
    try:
        daemon.stop()
    finally:
        print("STOP-SIGNAL daemon stopped", flush=True)
        raise SystemExit(0)


faulthandler.enable(open(SCRATCH / "stack-faults.log", "w"))
atexit.register(lambda: print("ATEXIT", flush=True))
threading.Thread(target=_watchdog, name="ip6-process-watch", daemon=True).start()

signal.signal(signal.SIGTERM, _stop)
signal.signal(signal.SIGINT, _stop)
print("SERVING", flush=True)
while True:
    signal.pause()
    print("PAUSE-RETURNED", flush=True)
