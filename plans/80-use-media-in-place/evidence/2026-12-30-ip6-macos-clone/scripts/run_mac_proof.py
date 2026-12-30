#!/usr/bin/env python3
"""Plan 80 IP-6 — macOS clone half (case 8, and case 7's Mac row): one ordered pass.

Runs on a GitHub-hosted ``macos-latest`` runner against a live in-process Runtime on
an APFS scratch root. Reuses the Linux ext4 half's harness:
``stack_up.py`` (verbatim), ``clone_probe.py`` and ``catalog_counts.py`` (path-only
edits). Every artifact is written to ``<scratch>/raw/<name>`` and printed to stdout
between ``===== BEGIN raw/<name> =====`` / ``===== END raw/<name> =====`` markers, so
the Actions job log is itself the raw record.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

RUNTIME = Path(os.environ["IP6_RUNTIME"]).resolve()
AGENT = Path(os.environ["IP6_AGENT"]).resolve()
SCRATCH = Path(os.environ["IP6_SCRATCH"]).resolve()
HARNESS = Path(os.environ.get("IP6_HARNESS", Path(__file__).resolve().parent))
PY = os.environ.get("IP6_PY", sys.executable)
MEDIA = SCRATCH / "media"
FINDER = SCRATCH / "finder"
REALM = SCRATCH / "realm"
CAS = REALM / "cas"
STAGING = REALM / "staging"
RAW = SCRATCH / "raw"
RAW.mkdir(parents=True, exist_ok=True)

RUNTIME_SHA = "cd577e90d7c0d0ae37469015839bcdb5fedd46b1"
AGENT_SHA = "9dccfcd5184a5608a4f02bc785c8b8cfb8e7f73b"
CONTRACT_DIGEST = "sha256:e8aa4991de8f2102f9e66dc64f23fa4a22ba8107122c6cb5b8849a1cda8dd42e"


def emit(name: str, text: str) -> None:
    body = str(text).rstrip("\n")
    (RAW / name).write_text(body + "\n", encoding="utf-8")
    print(f"===== BEGIN raw/{name} =====", flush=True)
    print(body, flush=True)
    print(f"===== END raw/{name} =====", flush=True)


def run(cmd, **kwargs):
    env = dict(os.environ)
    env.update(kwargs.pop("env", None) or {})
    return subprocess.run(cmd, capture_output=True, text=True, env=env, **kwargs)


def alloc_bytes(path) -> int:
    path = Path(path)
    if not path.exists():
        return 0
    out = run(["du", "-sk", str(path)]).stdout.split()
    return int(out[0]) * 1024 if out else 0


def snapshot(root) -> str:
    root = Path(root)
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file() or p.is_symlink()):
        rel = path.relative_to(root)
        if path.is_symlink():
            rows.append(f"symlink -> {os.readlink(path)}  {rel}")
            continue
        st = path.lstat()
        rows.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  size={st.st_size} "
                    f"mtime_ns={st.st_mtime_ns}  {rel}")
    return "\n".join(rows)


def file_listing(root) -> str:
    root = Path(root)
    if not root.exists():
        return ""
    return "\n".join(sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()))


def object_rows() -> str:
    rows = ["# CAS objects: apparent and allocated (st_blocks*512) bytes"]
    total = 0
    for path in sorted(p for p in CAS.rglob("*") if p.is_file()):
        st = path.lstat()
        urgent = st.st_blocks * 512
        total += urgent
        rows.append(f"{path.name} apparent={st.st_size} allocated={urgent}")
    rows.append(f"total_allocated_bytes={total}")
    return "\n".join(rows)


def connection() -> dict:
    return json.loads((SCRATCH / "connection.json").read_text())


def cli_env() -> dict:
    conn = connection()
    return {
        "ASTRID_TIMELINE_EVAL_ENDPOINT": conn["endpoint"],
        "ASTRID_TIMELINE_EVAL_CREDENTIAL": conn["credential_file"],
        "ASTRID_TIMELINE_EVAL_REALM_ID": conn["realm_id"],
        "ASTRID_TIMELINE_EVAL_ACTOR_ID": "owner",
        "PYTHONPATH": f"{RUNTIME}:{AGENT}",
    }


def cli(*args):
    started = time.time()
    proc = run([PY, "-m", "astrid", *args], cwd=str(SCRATCH), env=cli_env())
    return proc, time.time() - started


def harness(script: str, extra_env: dict | None = None) -> str:
    env = cli_env()
    env.update(extra_env or {})
    env["IP6_RUNTIME"] = str(RUNTIME)
    env["IP6_AGENT"] = str(AGENT)
    env["IP6_SCRATCH"] = str(SCRATCH)
    proc = run([PY, str(HARNESS / script)], cwd=str(SCRATCH), env=env)
    if proc.returncode != 0:
        return f"rc={proc.returncode}\n--- stdout ---\n{proc.stdout}\n--- stderr ---\n{proc.stderr}"
    return proc.stdout.strip()


def make_fixtures() -> str:
    for sub in ("a", "b", "big", "sub"):
        (MEDIA / sub).mkdir(parents=True, exist_ok=True)
    lines = ["$ ffmpeg -nostdin -loglevel error -y -f lavfi -i testsrc2 ... (see workflow)"]
    jobs = [
        ("testsrc2=size=320x240:rate=24", "2", "media/a/clip.mp4"),
        ("testsrc2=size=320x240:rate=24,hue=h=140", "2", "media/b/clip.mp4"),
        ("testsrc2=size=640x480:rate=30", "12", "media/big/clip.mp4"),
        ("testsrc2=size=320x240:rate=24,hue=h=260", "2", "media/sub/clip.mp4"),
    ]
    for source, seconds, target in jobs:
        proc = run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "lavfi", "-i", source,
                    "-t", seconds, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", target],
                   cwd=str(SCRATCH))
        lines.append(f"$ ffmpeg ... -i '{source}' -t {seconds} ... {target}  rc={proc.returncode}")
        if proc.returncode != 0:
            lines.append(proc.stderr)
    (MEDIA / "notes.txt").write_text("not media at all\n")
    (MEDIA / "corrupt.mp4").write_bytes(os.urandom(4096))
    (MEDIA / ".hidden.mp4").write_bytes((MEDIA / "a" / "clip.mp4").read_bytes())
    (MEDIA / ".DS_Store").write_text("dsstore")
    lines.append("$ printf 'not media at all\\n' > media/notes.txt")
    lines.append("$ head -c 4096 /dev/urandom > media/corrupt.mp4")
    lines.append("$ cp media/a/clip.mp4 media/.hidden.mp4")
    lines.append("$ printf 'dsstore' > media/.DS_Store")
    lines.append("")
    lines.append("$ find media -type f  (size bytes)")
    for path in sorted(p for p in MEDIA.rglob("*") if p.is_file()):
        lines.append(f"{path.stat().st_size} {path.relative_to(SCRATCH)}")
    return "\n".join(lines)


def make_finder_fixture() -> str:
    """A Finder-shaped folder: a fresh clip, an AppleDouble resource fork and .DS_Store.

    The clip is generated (not copied from ``media/``) so it is a distinct object,
    never a replay of case 1's import.
    """
    FINDER.mkdir(parents=True, exist_ok=True)
    proc = run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "lavfi",
                "-i", "testsrc2=size=320x240:rate=24,hue=h=200", "-t", "2", "-c:v", "libx264",
                "-pix_fmt", "yuv420p", "-an", str(FINDER / "Clip 1.mp4")], cwd=str(SCRATCH))
    (FINDER / "._Clip 1.mp4").write_bytes(b"\x00\x05\x16\x07apple double resource fork")
    (FINDER / ".DS_Store").write_bytes(b"\x00\x00\x00\x01Bud1")
    return f"rc={proc.returncode}\n{proc.stderr}".rstrip()


def revisions() -> str:
    lines = [
        f"$ git -C {RUNTIME} rev-parse HEAD",
        run(["git", "-C", str(RUNTIME), "rev-parse", "HEAD"]).stdout.strip(),
        f"$ git -C {AGENT} rev-parse HEAD",
        run(["git", "-C", str(AGENT), "rev-parse", "HEAD"]).stdout.strip(),
        "",
        "# RUNTIME_MAX_OBJECT_BYTES=200000 (lowered for this proof)",
        f"# expected runtime sha {RUNTIME_SHA} / agent sha {AGENT_SHA}",
        "",
        "$ sw_vers",
        run(["sw_vers"]).stdout.strip(),
        "$ uname -a",
        run(["uname", "-a"]).stdout.strip(),
        "$ sysctl -n machdep.cpu.brand_string",
        run(["sysctl", "-n", "machdep.cpu.brand_string"]).stdout.strip(),
        "$ df -h /",
        run(["df", "-h", "/"]).stdout.strip(),
        "$ mount | head -5",
        "\n".join(run(["mount"]).stdout.splitlines()[:5]),
        "$ stat -f 'fstype=%T' /",
        run(["stat", "-f", "fstype=%T", "/"]).stdout.strip(),
        "$ python -V",
        run([PY, "-V"]).stdout.strip() + run([PY, "-V"]).stderr.strip(),
        "",
        "$ connection.json",
        json.dumps(connection(), indent=2),
    ]
    return "\n".join(lines)


def clone_support_probe() -> str:
    code = (
        "import sys; sys.path.insert(0, %r)\n"
        "from runtime_protocol import fsclone\n"
        "print('descriptor_clone_supported=%r' % fsclone.descriptor_clone_supported())\n"
        "print('has_fclonefileat=%r' % (getattr(fsclone._descriptor_clone(), '__name__', None)))\n"
        "print('platform=%s' % sys.platform)\n"
    ) % str(RUNTIME)
    proc = run([PY, "-c", code])
    return proc.stdout.strip() + proc.stderr.strip()


def door_refusal() -> str:
    conn = connection()
    proj = os.environ["PROJ"]
    base = conn["door_endpoint"]
    lines = []
    for method, url, note in (
        ("POST", f"{base}/api/runtime/v1/projects/{proj}/media-imports/clones",
         "clone route (deliberately off the door allowlist)"),
        ("GET", f"{base}/api/runtime/v1/realm", "allow-listed route, for contrast"),
    ):
        request = urllib.request.Request(url, method=method, headers={"Origin": "https://astrid.haus"})
        if method == "POST":
            request.data = b"{}"
            request.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                lines += [f"$ curl -X {method} {url} -H 'Origin: https://astrid.haus'  # {note}",
                          f"HTTP {response.status}", response.read().decode("utf-8", "replace")]
        except urllib.error.HTTPError as exc:
            lines += [f"$ curl -X {method} {url} -H 'Origin: https://astrid.haus'  # {note}",
                      f"HTTP {exc.code}", exc.read().decode("utf-8", "replace")]
        lines.append("")
    return "\n".join(lines).rstrip()


def runtime_tests() -> None:
    for name, args in (
        ("43-runtime-fsclone-darwin-native.txt",
         ["-q", "-m", "darwin_native", "tests/test_fsclone.py"]),
        ("44-runtime-clone-import-tests.txt",
         ["-q", "tests/test_media_clone_import.py"]),
    ):
        proc = run([PY, "-m", "pytest", *args], cwd=str(RUNTIME))
        emit(name, f"$ cd {RUNTIME} && pytest {' '.join(args)}\nrc={proc.returncode}\n\n"
                   f"{proc.stdout}\n{proc.stderr}".rstrip())


def main() -> int:
    emit("00-revisions.txt", revisions())
    emit("01-clone-support.txt", clone_support_probe())
    emit("02-fixtures.txt", make_fixtures())
    emit("03-fixtures-before.txt", snapshot(MEDIA))

    proc, _ = cli("projects", "create", "ip6-macos", "--name", "IP-6 macOS clone proof",
                  "--select", "--json")
    emit("04-project-create.json", proc.stdout or proc.stderr)
    project = json.loads(proc.stdout)["data"]["project"]["project_id"]
    os.environ["PROJ"] = project
    emit("05-project-id.txt", f"project_id={project}")

    store_before = alloc_bytes(CAS)
    started = time.time()
    proc, elapsed = cli("media", "import", "media", "--project", project, "--json")
    emit("06-import-folder.json", proc.stdout or proc.stderr)
    emit("06-import-folder.err", proc.stderr)
    emit("07-import-store.txt",
         f"store_allocated_before_bytes={store_before}\nrc={proc.returncode}\n"
         f"elapsed_seconds={elapsed:.6f}\nstore_allocated_after_bytes={alloc_bytes(CAS)}")
    emit("08-store-objects.txt", object_rows())
    emit("09-fixtures-after-import.txt", snapshot(MEDIA))
    emit("10-clone-accepted.json", harness("clone_probe.py", {"IP6_SOURCE": str(MEDIA / "a" / "clip.mp4")}))
    emit("11-catalog-after-import.json", harness("catalog_counts.py"))
    emit("12-staging-after-import.txt", "staging files after the folder import:\n" + file_listing(STAGING))

    rows = json.loads((RAW / "06-import-folder.json").read_text())["data"]
    variant_a = next(r["variant_id"] for r in rows if r.get("path") == "a/clip.mp4")
    variant_b = next(r["variant_id"] for r in rows if r.get("path") == "b/clip.mp4")

    proc, _ = cli("timelines", "create", "--project", project, "--name", "IP-6 macOS proof film", "--json")
    emit("13-timeline-create.json", proc.stdout or proc.stderr)
    timeline = json.loads(proc.stdout)["data"]["timeline_id"]
    emit("14-variant-handles.txt", f"variant_a={variant_a}\nvariant_b={variant_b}\ntimeline_id={timeline}")

    operations = {"operations": [
        {"op": "add", "source": f"variant:{variant_a}", "at": 0, "hold": 2, "track": "V1", "id": "a"},
        {"op": "add", "source": f"variant:{variant_b}", "at": 2, "hold": 2, "track": "V1", "id": "b"},
    ]}
    (SCRATCH / "ops.json").write_text(json.dumps(operations, indent=2) + "\n")
    emit("15-operations.json", json.dumps(operations, indent=2))
    emit("16-before-placement.txt",
         f"store_allocated_before_placement_bytes={alloc_bytes(CAS)}\n"
         "# staging files before placement\n" + file_listing(STAGING) +
         "\n# media (source) files before placement\n" + file_listing(MEDIA))

    started = time.time()
    proc, elapsed = cli("timelines", "edit", timeline, "--project", project, "--operations",
                        str(SCRATCH / "ops.json"), "--json")
    emit("17-place.json", proc.stdout or proc.stderr)
    emit("17-place.time.txt", f"rc={proc.returncode}\nelapsed_seconds={elapsed:.6f}")
    emit("18-catalog-after-placement.json", harness("catalog_counts.py"))
    emit("19-after-placement.txt",
         f"store_allocated_after_placement_bytes={alloc_bytes(CAS)}\n"
         "# staging files after placement\n" + file_listing(STAGING) +
         "\n# media (source) files after placement\n" + file_listing(MEDIA))

    proc, _ = cli("timelines", "show", timeline, "--project", project, "--json")
    emit("20-reopen-show.json", proc.stdout or proc.stderr)

    emit("21-catalog-before-reimport.json", harness("catalog_counts.py"))
    proc, elapsed = cli("media", "import", "media", "--project", project, "--json")
    emit("22-reimport.json", proc.stdout or proc.stderr)
    emit("22-reimport.time.txt", f"rc={proc.returncode}\nelapsed_seconds={elapsed:.6f}\n"
                                 f"store_allocated_after_reimport_bytes={alloc_bytes(CAS)}")
    emit("23-catalog-after-reimport.json", harness("catalog_counts.py"))

    # Case 7 (Mac row): a Finder folder including .DS_Store and an AppleDouble fork.
    emit("23-finder-fixture.txt", make_finder_fixture())
    emit("24-finder-before.txt", snapshot(FINDER))
    proc, elapsed = cli("media", "import", "finder", "--project", project, "--json")
    emit("25-finder-folder.json", proc.stdout or proc.stderr)
    emit("25-finder-folder.time.txt", f"rc={proc.returncode}\nelapsed_seconds={elapsed:.6f}")
    emit("26-finder-after.txt", snapshot(FINDER))

    emit("27-boundary-refusals.json", harness("boundary_probe.py"))
    emit("28-door-refusal.txt", door_refusal())
    emit("29-fixtures-after-all.txt", snapshot(MEDIA))

    runtime_tests()
    print(f"\nrun_mac_proof: project={project} timeline={timeline}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
