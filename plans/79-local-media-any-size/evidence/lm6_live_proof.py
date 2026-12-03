#!/usr/bin/env python3
"""LM-6 installed Linux CPU witness; orchestrator only (Lead #7385979687).

Run from astrid-dev: python3 plans/79-local-media-any-size/evidence/lm6_live_proof.py
Set LM6_CONFIG to an absolute, private JSON file outside the repository. Required:
  approval: "owner-approved installed Linux CPU LM-6"
  shipping_selection: private JSON receipt of the orchestrator-selected tuple.
    LM6_SELECTION_SHA256 (environment) must independently pin its raw bytes.
    Required receipt fields: release=16, selection_receipt (board comment URL),
    app_sha, agent_installer_sha, agent_landed_sha, runtime_sha, vibecomfy_sha,
    manifest_sha256 (raw selected served manifest), chat (see below).
  reference_repositories: {app, agent, runtime, vibecomfy}: independently
    fetched local Git object stores with the selected commits, read-only
    references separate from the installed archive and venv. Agent reference
    must have the prepared worker environment for the unchanged LM-2 test.
  program_root: selected managed install root (install.json/current/versions)
  cli: actual selected version's py/bin/astrid
  runtime_pid: installed Runtime daemon PID, matched against discovery/lock
  shipping_selection.chat: {agent: "astrid", model_id: "ollama/...",
    backend_origin: loopback Ollama origin, backend_pid: integer,
    backend_model: exact Ollama model name, no_cost_local_cpu: true}.
    Only this observed local CPU backend is admitted; another backend needs
    review, not a bypass.
  runtime_endpoint: loopback HTTP origin; credential: existing credential JSON
  realm_id: expected realm; project_id: dedicated, empty, disposable project
  project_name: exact editor project label; app_origin: local installed App origin
  bridge_origin: loopback origin of actual App ACP transport (/api/astrid)
  cdp_endpoint: local Chromium CDP origin, with the real connected App open
  scratch: private existing writable directory with enough disk for staging
  clips: three distinct, nonsparse, valid >1 GiB video files (first also CLI/drop)
  oversize: real valid video larger than this daemon's actual configured limit
  handle: distinct valid small video, for object-only import and ambiguity
  chat_cpu_approved: true only for the owner-approved no-cost local CPU agent
The separate reference checkout runs the unchanged LM-2 test, not the live
installed CLI. Python 3.11+, Python Playwright, Chromium CDP, ffprobe, ffmpeg, GNU time,
git and ss are prerequisites. Nothing is installed or started by this driver.
The operator selects the disposable project/timeline and seeks playback in the
real editor when prompted. No operator assertion substitutes for wire, revision,
catalog, source identity or playback observations. No route interception, fake
transport, synthetic sizes, private API mutation or generated product build.
The sole exception to live-only proof is the separately labeled, unchanged
LM-2 regression required by the card (#7296881263). No LM-6 closure is asserted.
"""
from __future__ import annotations

import base64
import hashlib
import http.client
import json
import mimetypes
import os
from pathlib import Path
import re
import shutil
import signal
import tarfile
import subprocess
import sys
import time
from urllib.parse import parse_qs, quote, unquote, urlsplit
import uuid

FIXED_PINS = {
    "runtime": "d4274c6be12eda6662d64c164490edc742fdda34",
    "vibecomfy": "c6c897c24556cadf6b36b0ec2e8235bcfad3600c",
}
SUPERSEDED_APP = "3d3fbe07163083e1b5237842da9e3e387bc8cfe2"
REPOS = {"app": "astrid-app", "agent": "astrid-agent",
         "runtime": "astrid-runtime", "vibecomfy": "VibeComfy"}


class ProductFailure(RuntimeError):
    """Observed product contradiction of a required claim."""


class Inconclusive(RuntimeError):
    """Missing observation, not a demonstrated product failure."""
LM2 = "tests/timeline/test_local_media_rss.py::test_300_mib_local_media_absolute_peak_rss"
GIB = 1024 ** 3
TIMEOUT = 1800
PREVIEW = '[data-testid="video-editor-preview-surface"]'


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def local_origin(value):
    parsed = urlsplit(value)
    require(parsed.scheme == "http" and parsed.hostname in ("127.0.0.1", "::1", "localhost")
            and parsed.port and not parsed.username and not parsed.password
            and parsed.path in ("", "/") and not parsed.query and not parsed.fragment,
            "only explicit loopback HTTP origins are admitted")
    return value.rstrip("/")


def real_path(value):
    path = Path(value)
    require(path.is_absolute() and path.resolve(strict=True) == path,
            "use an absolute canonical path without symlinks: " + str(path))
    return path


def snapshot(path):
    before = path.stat()
    require(path.is_file() and not path.is_symlink() and path.resolve() == path,
            "source must be an ordinary canonical file")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.stat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)
    require(fields(before) == fields(after), "source changed during evidence hash")
    return {"path": str(path), "device": after.st_dev, "inode": after.st_ino,
            "size": after.st_size, "mtime_ns": after.st_mtime_ns,
            "digest": "sha256:" + digest, "allocated_bytes": after.st_blocks * 512}


def command(args, **kwargs):
    argv = [str(x) for x in args]
    with subprocess.Popen(argv, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          start_new_session=True, **kwargs) as process:
        try:
            stdout, stderr = process.communicate(timeout=TIMEOUT)
        except BaseException:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
            process.communicate()
            raise
        return subprocess.CompletedProcess(argv, process.returncode, stdout, stderr)


def checked(args, **kwargs):
    result = command(args, **kwargs)
    require(result.returncode == 0, "command failed: " + str(args[0]))
    return result.stdout.strip()


def payload(value):
    if isinstance(value, dict) and isinstance(value.get("data"), dict):
        return value["data"]
    return value


def error_text(value):
    return json.dumps(value, ensure_ascii=False).lower()


class Proof:
    def __init__(self, config, out):
        self.c, self.out = config, out
        self.id = "lm6-" + uuid.uuid4().hex[:16]
        self.evidence = {"run_id": self.id, "status": "incomplete",
                         "authority": "#7385979687 / #7386287506",
                         "dependency_receipts": ["#7296881263", "#7384115387"],
                         "cases": {}}
        self.token = ""
        self.sources = {}
        self.write()

    def write(self):
        target = self.out / "receipt.json"
        temporary = self.out / ".receipt.tmp"
        temporary.write_text(json.dumps(self.evidence, indent=2, sort_keys=True) + "\n")
        temporary.replace(target)

    def record(self, name, data):
        self.evidence["cases"][name] = data
        self.write()

    def redact(self, text):
        return text.replace(self.token, "[credential redacted]") if self.token else text

    def log(self, name, text):
        (self.out / (name + ".log")).write_text(self.redact(text))

    def trusted_json(self, path):
        path = real_path(path)
        st = path.stat()
        require(path.is_file() and st.st_uid == os.getuid() and not (st.st_mode & 0o022),
                "foreign or writable identity receipt: " + str(path))
        data = path.read_bytes()
        require(len(data) <= 8 * 1024 ** 2, "oversized identity receipt")
        return json.loads(data), hashlib.sha256(data).hexdigest()

    def git(self, key, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_NO_REPLACE_OBJECTS="1")
        return checked(["git", "-C", self.references[key], *args], env=env)

    def selection(self):
        path = real_path(self.c["shipping_selection"])
        require(not path.is_relative_to(Path(__file__).resolve().parents[3]),
                "shipping selection must be private and independent of task checkout")
        selected, digest = self.trusted_json(path)
        approval = os.environ.get("LM6_SELECTION_SHA256", "")
        require(re.fullmatch(r"[a-f0-9]{64}", approval) and digest == approval,
                "exact independently approved shipping receipt hash required")
        require(selected["release"] == 16 and re.fullmatch(
            r"https://github\.com/banodoco/astrid-dev/issues/(2086|2030)#issuecomment-\d+",
            selected["selection_receipt"]), "missing exact release selection authority")
        self.expected = {"app": selected["app_sha"], "agent": selected["agent_installer_sha"],
                         "runtime": selected["runtime_sha"], "vibecomfy": selected["vibecomfy_sha"]}
        landed = selected["agent_landed_sha"]
        require(all(re.fullmatch(r"[0-9a-f]{40}", x) for x in [*self.expected.values(), landed])
                and self.expected["app"] != SUPERSEDED_APP,
                "full selected post-Docker-fix App and Agent identities required")
        require(all(self.expected[k] == v for k, v in FIXED_PINS.items()), "Runtime/VibeComfy reservation changed")
        require(re.fullmatch(r"[a-f0-9]{64}", selected["manifest_sha256"]), "missing selected manifest digest")
        self.references = {k: real_path(self.c["reference_repositories"][k]) for k in REPOS}
        self.trees = {}
        for key, repo in REPOS.items():
            origin = self.git(key, "remote", "get-url", "origin").lower().removesuffix(".git")
            require(origin in ("https://github.com/banodoco/" + repo.lower(),
                               "git@github.com:banodoco/" + repo.lower(),
                               "ssh://git@github.com/banodoco/" + repo.lower()),
                    "foreign reference repository: " + key)
            require(self.git(key, "cat-file", "-t", self.expected[key]) == "commit",
                    "missing exact reference commit: " + key)
            self.trees[key] = self.git(key, "rev-parse", self.expected[key] + "^{tree}")
        require(self.git("agent", "cat-file", "-t", landed) == "commit"
                and self.git("agent", "rev-parse", landed + "^{tree}") == self.trees["agent"],
                "Agent installer pin is not tree-equal to selected landed head")
        self.selected = selected
        self.evidence.update(expected_tuple=self.expected, agent_landed_sha=landed,
                             selection_receipt=selected["selection_receipt"],
                             selection_sha256=digest, reference_trees=self.trees)
        self.write()

    def verify_archive(self, key, root):
        # Independently reproduce the exact Git archive projection. No .git
        # metadata is required or accepted in a managed installed source root.
        require(not (root / ".git").exists(), "editable checkout is not managed archive evidence")
        archive = self.work / (key + ".reference.tar")
        self.git(key, "archive", "--format=tar", "--output=" + str(archive), self.expected[key])
        members = {}
        try:
            with tarfile.open(archive, "r:") as bundle:
                for member in bundle:
                    relative = Path(member.name)
                    require(not relative.is_absolute() and ".." not in relative.parts,
                            "unsafe pinned archive member")
                    if member.isdir():
                        continue
                    require(member.isfile(), "nonregular member in pinned archive")
                    if key == "vibecomfy" and (relative.parts[0] == "examples" or
                            relative.parts[0] == "docs" and relative.parts !=
                            ("docs", "templates", "strict_ready_exceptions.json")):
                        continue  # installer tools.py's exact VibeComfy projection
                    installed = root / relative
                    require(installed.is_file() and installed.resolve() == installed,
                            "missing or linked pinned source member: " + str(relative))
                    with bundle.extractfile(member) as expected, installed.open("rb") as actual:
                        reference_hash = hashlib.file_digest(expected, "sha256").hexdigest()
                        installed_hash = hashlib.file_digest(actual, "sha256").hexdigest()
                    require(member.size == installed.stat().st_size and reference_hash == installed_hash,
                            "pinned source bytes differ: " + key + "/" + str(relative))
                    members[relative.as_posix()] = reference_hash
        finally:
            archive.unlink(missing_ok=True)
        require(members, "empty pinned source archive")
        self.archive_members[key] = members
        return {"source_root": str(root), "sha": self.expected[key], "tree": self.trees[key],
                "verified_members": len(members), "member_inventory_sha256": hashlib.sha256(
                    json.dumps(members, sort_keys=True).encode()).hexdigest()}

    def authenticate_install(self):
        program = real_path(self.c["program_root"])
        marker, marker_hash = self.trusted_json(program / "install.json")
        current = real_path(program / "current")
        require(current.stat().st_uid == os.getuid() and not current.stat().st_mode & 0o022,
                "foreign current pointer")
        name = current.read_text().strip()
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]+", name) and name not in (".", ".."),
                "invalid managed current pointer")
        version_root = real_path(program / "versions" / name)
        version, version_hash = self.trusted_json(version_root / "version.json")
        profile, profile_hash = self.trusted_json(version_root / "profile.json")
        manifest, manifest_hash = self.trusted_json(version_root / "manifest.json")
        self.data = real_path(marker["data_root"])
        self.python = version_root / "py/bin/python"
        self.cli = version_root / "py/bin/astrid"
        require(Path(self.c["cli"]) == self.cli and self.cli.is_file() and os.access(self.cli, os.X_OK)
                and self.python.is_file() and Path(version["python"]) == self.python
                and Path(version["root"]) == version_root and Path(version["profile"]) == version_root / "profile.json",
                "managed current version/venv/console entry point mismatch")
        require(marker["owner"] == "haus.astrid.runtime" and marker.get("managed_by") in (None, "pinokio")
                and version["identity"] == {"release": 16, "managed_by": marker.get("managed_by")},
                "managed Release 16 installer ownership required")
        self.roots = {key: real_path(version_root / suffix)
                      for key, suffix in (("agent", "a"), ("runtime", "r"), ("vibecomfy", "v"))}
        require(not any(root == ref or root.is_relative_to(ref) or ref.is_relative_to(root)
                        for root in self.roots.values() for ref in self.references.values()),
                "reference checkout must be distinct from installed source")
        require(profile["profile"] == "astrid" and Path(profile["runtime_checkout"]) == self.roots["runtime"]
                and Path(profile["runtime_environment"]) == version_root / "py"
                and Path(profile["source_checkout"]).is_relative_to(version_root / "py")
                and profile["source_digest"], "managed installed profile mismatch")
        self.product_root = real_path(profile["source_checkout"])
        require(manifest["release"] == 16 and all(manifest[key]["sha"] == self.expected[key]
                for key in ("agent", "runtime", "vibecomfy")), "installed manifest pins differ")
        require(all("repo" not in manifest[k] for k in ("agent", "runtime", "vibecomfy")),
                "shipping proof requires the managed remote archive path, not developer repo overrides")
        self.installed_manifest = manifest
        self.install_identity = version["identity"]
        self.version_root = version_root
        self.record("managed-selection", {"program_root": str(program), "version_root": str(version_root),
                    "install_marker_sha256": marker_hash, "version_receipt_sha256": version_hash,
                    "profile_sha256": profile_hash, "installed_manifest_sha256": manifest_hash,
                    "identity": self.install_identity, "source_digest": profile["source_digest"]})
        self.archive_members = {}
        self.record("component-archives", {k: self.verify_archive(k, root) for k, root in self.roots.items()})
        self.env = {k: v for k, v in os.environ.items()
                    if k not in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP")}
        self.env.update({k: v for k, v in version["env"].items()
                         if k not in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP")})
        self.env.update(CUDA_VISIBLE_DEVICES="", HIP_VISIBLE_DEVICES="", PYTHONDONTWRITEBYTECODE="1")
        # Validate installed noneditable wheel provenance, RECORD and actual
        # package bytes against independently verified archive members.
        observed = json.loads(checked([self.python, "-I", "-B", "-c", """
import importlib.metadata as m, importlib.util as u, json, sys
result = {}
for name in ("astrid", "astrid-runtime", "astrid-runtime-client", "vibecomfy"):
    d = m.distribution(name)
    result[name] = {"location":str(d.locate_file("")), "direct_url":json.loads(d.read_text("direct_url.json")),
                    "files":[{"path":str(f),"hash":f.hash.value if f.hash else None,
                              "mode":f.hash.mode if f.hash else None} for f in d.files]}
print(json.dumps({"prefix":sys.prefix,"distributions":result,
   "modules":{n:u.find_spec(n).origin for n in ("astrid","runtime_protocol","astrid_runtime","astrid_runtime_client","vibecomfy")}}))
"""], env=self.env))
        require(Path(observed["prefix"]) == version_root / "py", "interpreter is outside selected installed venv")
        origins = {"astrid": ("agent", ""), "astrid-runtime": ("runtime", ""),
                   "astrid-runtime-client": ("runtime", "packages/python/"), "vibecomfy": ("vibecomfy", "")}
        executable_members, reports = set(), {}
        for dist, (key, prefix) in origins.items():
            row = observed["distributions"][dist]
            location = real_path(row["location"])
            require(location == self.product_root, "foreign site-packages for " + dist)
            direct = row["direct_url"]
            uri = urlsplit(direct["url"])
            require(uri.scheme == "file" and uri.netloc in ("", "localhost")
                    and Path(unquote(uri.path)) == self.roots[key] / prefix
                    and isinstance(direct.get("dir_info"), dict) and not direct["dir_info"].get("editable"),
                    "noneditable pinned archive provenance missing for " + dist)
            files = {}
            for item in row["files"]:
                relative = Path(item["path"])
                require(not relative.is_absolute(), "absolute RECORD member")
                actual = (location / relative).resolve()
                if ".." in relative.parts:
                    require(actual.parent == version_root / "py/bin"
                            and relative.name in ("astrid", "astrid-tools", "astrid-credential",
                            "astrid-with-credential", "astrid-upgrade", "astrid-runtime",
                            "astrid-runtime-protocol", "vibecomfy", "vibecomfy-agent"),
                            "unexpected external installed RECORD member")
                else:
                    require(actual == location / relative, "linked installed package member")
                if not item["hash"]:
                    require(relative.name == "RECORD" or "__pycache__" in relative.parts
                            and relative.suffix == ".pyc", "unhashed installed package member")
                    continue
                require(item["mode"] == "sha256" and actual.is_file(), "missing or nonregular RECORD member")
                with actual.open("rb") as stream:
                    digest = hashlib.file_digest(stream, "sha256").digest()
                require(base64.urlsafe_b64encode(digest).decode().rstrip("=") == item["hash"],
                        "installed distribution RECORD mismatch: " + str(relative))
                if ".." in relative.parts or relative.parts[0].endswith(".dist-info"):
                    continue
                rel = relative.as_posix()
                expected_path = prefix + rel
                # Hatch's documented VibeComfy wheel projections.
                if dist == "vibecomfy" and rel.startswith("vibecomfy/ready_templates/"):
                    expected_path = rel.removeprefix("vibecomfy/")
                elif dist == "vibecomfy" and rel == "vibecomfy/porting/strict_ready_exceptions.json":
                    expected_path = "docs/templates/strict_ready_exceptions.json"
                elif dist == "vibecomfy" and rel in ("vibecomfy/custom_nodes.lock", "vibecomfy/template_index.json"):
                    expected_path = relative.name
                expected_hash = self.archive_members[key].get(expected_path)
                require(expected_hash == digest.hex(),
                        "installed executable/resource differs from pinned archive: " + rel)
                files[rel] = expected_hash
                executable_members.add(rel)
            require(files, "no verified installed source files: " + dist)
            reports[dist] = {"source": str(self.roots[key] / prefix), "site_packages": str(location),
                             "verified_members": len(files), "inventory_sha256": hashlib.sha256(
                                 json.dumps(files, sort_keys=True).encode()).hexdigest()}
        for name, origin in observed["modules"].items():
            module = real_path(origin)
            require(module.is_relative_to(self.product_root)
                    and module.relative_to(self.product_root).as_posix() in executable_members,
                    "module resolved outside verified installed venv: " + name)
            for file in module.parent.rglob("*"):
                if file.is_file() and file.suffix in (".py", ".so", ".mjs", ".js", ".pyd"):
                    require(file.resolve() == file and file.relative_to(self.product_root).as_posix() in executable_members,
                            "unrecorded executable in installed package: " + str(file))
        actual_digest = checked([self.python, "-I", "-B", "-c",
             "from astrid.core.execution.generic_host import source_checkout_digest; import pathlib,sys; print(source_checkout_digest(pathlib.Path(sys.argv[1])))",
             self.product_root], env=self.env)
        require(actual_digest == profile["source_digest"], "installed product profile source digest differs")
        selection_path = checked([self.python, "-I", "-B", "-c",
             "from pathlib import Path; from astrid.installer.service import install_selection; print(install_selection(Path.home(),'linux'))"],
             env=self.env)
        service_selection, selection_hash = self.trusted_json(selection_path)
        require(service_selection.get("owner") == "haus.astrid.runtime"
                and not service_selection.get("uninstalled")
                and service_selection.get("program_root") == str(program)
                and service_selection.get("data_root") == str(self.data)
                and service_selection.get("realm_id") == self.c["realm_id"],
                "installer service owner/realm selection does not bind this version")
        self.realm_root = real_path(service_selection["realm_root"])
        self.record("installed-source-integrity", {"distributions": reports, "modules": observed["modules"],
                    "profile_source_digest": actual_digest, "service_selection_sha256": selection_hash})
        self.module = observed["modules"]["astrid"]
        self.runtime_module = observed["modules"]["runtime_protocol"]
        launcher = self.cli.read_text()
        require(launcher.startswith("#!" + str(self.python) + "\n")
                and "from astrid.console import main" in launcher,
                "managed console entry point differs from installed Agent")

    def preflight(self):
        c = self.c
        require(sys.platform == "linux" and c["approval"] == "owner-approved installed Linux CPU LM-6",
                "orchestrator and Linux CPU approval required")
        require(c["chat_cpu_approved"] is True, "owner-approved no-cost local CPU chat required")
        self.selection()
        self.scratch = real_path(c["scratch"])
        require(self.scratch.is_dir() and self.scratch.stat().st_uid == os.getuid()
                and not (self.scratch.stat().st_mode & 0o077), "private owner-only scratch directory required")
        self.work = self.scratch / self.id
        self.work.mkdir(mode=0o700)
        self.authenticate_install()
        self.endpoint = local_origin(c["runtime_endpoint"])
        self.app = local_origin(c["app_origin"])
        self.cdp = local_origin(c["cdp_endpoint"])
        self.bridge = local_origin(c["bridge_origin"])
        require(len({self.endpoint, self.app, self.cdp}) == 3, "distinct local endpoints required")
        self.credential = real_path(c["credential"])
        credential = json.loads(self.credential.read_text())
        self.token = credential["token"]
        require(isinstance(self.token, str) and self.token and credential["actor_id"], "invalid credential")
        self.project = c["project_id"]
        require(re.fullmatch(r"[A-Za-z0-9_-]+", self.project), "use canonical project ID")
        self.prefix = "/v1/projects/" + quote(self.project, safe="")
        self.env.update(ASTRID_TIMELINE_EVAL_ENDPOINT=self.endpoint,
                        ASTRID_TIMELINE_EVAL_CREDENTIAL=str(self.credential),
                        ASTRID_TIMELINE_EVAL_REALM_ID=c["realm_id"],
                        ASTRID_TIMELINE_EVAL_ACTOR_ID=credential["actor_id"])
        # Bind the actual daemon process to selected venv and owner receipts.
        pid = int(c["runtime_pid"])
        proc = Path("/proc") / str(pid)
        listener = checked(["ss", "-ltnp", "sport", "=", ":" + str(urlsplit(self.endpoint).port)])
        require(re.search(r"\bpid=" + str(pid) + r"[,)]", listener),
                "Runtime PID does not own the configured listener")
        argv = proc.joinpath("cmdline").read_bytes().split(b"\0")
        require(Path(os.fsdecode(argv[0])).parent == self.python.parent
                and Path(os.fsdecode(argv[0])).resolve() == self.python.resolve(),
                "Runtime daemon is not executing selected venv")
        arguments = [os.fsdecode(arg) for arg in argv]
        def argument(flag):
            return arguments[arguments.index(flag) + 1] if flag in arguments else None
        child = (argument("--runtime-checkout") == str(self.roots["runtime"])
                 and argument("--agent-checkout") == str(self.product_root))
        foreground = (argument("--source-manifest") == str(self.version_root / "profile.json"))
        require(child or foreground, "live Runtime arguments do not bind selected archive/profile")
        runtime_env = dict(item.split(b"=", 1) for item in proc.joinpath("environ").read_bytes().split(b"\0") if b"=" in item)
        require(not runtime_env.get(b"PYTHONPATH") and not runtime_env.get(b"PYTHONHOME")
                and runtime_env.get(b"ASTRID_INSTALL_RELEASE") == b"16",
                "Runtime live environment does not identify installed release")
        discovery, discovery_hash = self.trusted_json(self.data / "runtime/discovery.json")
        lock, lock_hash = self.trusted_json(self.data / "runtime/instance.lock")
        instance = discovery["runtime_instance_id"]
        require(discovery["pid"] == pid and discovery["endpoint"] == self.endpoint
                and discovery["active_realm"] == c["realm_id"]
                and discovery["realm_root"] == str(self.realm_root)
                and discovery["identity"] == self.install_identity
                and lock["pid"] == pid and lock["runtime_instance_id"] == instance
                and lock["realm_id"] == c["realm_id"] and lock["realm_root"] == str(self.realm_root)
                and lock["process_birth_id"] and discovery["process_birth_id"] == lock["process_birth_id"],
                "installed owner discovery and lock differ")
        identity = json.loads(checked([self.python, "-I", "-B", "-c", """
from pathlib import Path
import json,sys
from astrid_runtime.runtime_boundary import LocalRuntimeBoundary
from astrid_runtime.identity import validate_live_owner_identity
b=LocalRuntimeBoundary()
endpoint,pid,instance,lock,birth,realm,root=sys.argv[1:]
if not b.validate_owner(endpoint=endpoint,pid=int(pid),instance_id=instance,
    owner_lock=Path(lock),process_birth_id=birth,expected_realm_id=realm,expected_realm_root=Path(root)):
    raise RuntimeError("installed Runtime owner mismatch")
print(json.dumps(validate_live_owner_identity(b.owner_startup_identity(endpoint=endpoint,instance_id=instance),
    instance_id=instance)))
""", self.endpoint, pid, instance, self.data / "runtime/instance.lock",
             lock["process_birth_id"], c["realm_id"], self.realm_root], env=self.env))
        require(identity == self.install_identity, "live canonical owner is not selected managed release")
        require(self.bridge == self.app or discovery.get("door_endpoint", "").rstrip("/") == self.bridge,
                "browser bridge is neither selected App proxy nor this owner's published door")
        self.record("live-owner", {"pid": pid, "instance": instance, "identity": identity,
                    "process_birth_id": lock["process_birth_id"], "discovery_sha256": discovery_hash,
                    "owner_lock_sha256": lock_hash})
        self.limit = int(runtime_env.get(b"RUNTIME_MAX_OBJECT_BYTES", b"5368709120"))
        require(GIB < self.limit <= 5 * GIB, "actual Runtime limit cannot admit required witness")
        health = self.get("/v1/health")
        realm = self.get("/v1/realm")
        require(health.get("status") == "ok" and health.get("protocol") == "workspace.v1"
                and health.get("runtime_instance_id"), "Runtime health/identity missing")
        require(realm.get("id", realm.get("realm_id")) == c["realm_id"], "wrong Runtime realm")
        self.health_identity = health["runtime_instance_id"]
        require(self.health_identity == instance, "ordinary health differs from validated owner")
        project = self.get(self.prefix)
        require(project.get("id", project.get("project_id")) == self.project and project["name"] == c["project_name"],
                "configured scratch project does not match installed Runtime")
        require(not self.rows(self.prefix + "/timelines") and not self.catalog(),
                "project is not an empty disposable proof project")
        self.clips = [real_path(p) for p in c["clips"]]
        self.oversize, self.handle = real_path(c["oversize"]), real_path(c["handle"])
        require(len(self.clips) == 3 and len(set(self.clips + [self.oversize, self.handle])) == 5,
                "three distinct large clips and separate negative/handle witnesses required")
        require(len({p.name for p in self.clips}) == 3, "chat filenames must be distinct")
        for path in self.clips + [self.oversize, self.handle]:
            snap = snapshot(path)
            require(snap["allocated_bytes"] >= snap["size"] > 0, "sparse/size-spoof witness refused")
            require((mimetypes.guess_type(path.name)[0] or "").startswith("video/"), "video extension required")
            probe = json.loads(checked(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                                        "-of", "json", path]))
            require(any(s.get("codec_type") == "video" for s in probe["streams"])
                    and float(probe["format"]["duration"]) >= 5, "valid video of at least five seconds required")
            # Full CPU decode, not just container headers or a fabricated size.
            checked(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-hwaccel", "none",
                     "-i", path, "-map", "0:v:0", "-f", "null", "-"])
            self.sources[str(path)] = snap
            self.record("source-" + str(len(self.sources)), {"snapshot": snap, "probe": probe})
        require(len({s["digest"] for s in self.sources.values()}) == 5,
                "all source digests must be distinct")
        require(all(GIB < self.sources[str(p)]["size"] <= self.limit for p in self.clips)
                and self.sources[str(self.oversize)]["size"] > self.limit
                and self.sources[str(self.handle)]["size"] < 64 * 1024 ** 2,
                "witness sizes do not exercise both sides of actual Runtime limit")
        needed = sum(self.sources[str(p)]["size"] for p in self.clips) + 2 * self.sources[str(self.oversize)]["size"]
        require(shutil.disk_usage(self.scratch).free > needed, "insufficient scratch space for live proof")
        self.record("installed", {"agent_module": self.module, "cli": str(self.cli),
                                  "cli_sha256": snapshot(self.cli.resolve())["digest"],
                                  "runtime_module": self.runtime_module, "runtime_pid": pid,
                                  "runtime_instance_id": self.health_identity, "realm": c["realm_id"],
                                  "runtime_limit_bytes": self.limit, "runtime_health": health,
                                  "project_id": self.project, "disk_free": shutil.disk_usage(self.scratch).free})

    def connection(self):
        parsed = urlsplit(self.endpoint)
        return http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=TIMEOUT)

    def request(self, method, route, body=None, headers=None, header_only=False):
        conn = self.connection()
        try:
            all_headers = {"Authorization": "Bearer " + self.token, "Connection": "close", **(headers or {})}
            if header_only:
                conn.sock = None
                conn.putrequest(method, route)
                for key, value in all_headers.items():
                    conn.putheader(key, str(value))
                conn.endheaders()  # deliberately no body, not even one byte
                conn.sock.settimeout(15)
            else:
                conn.request(method, route, body=body, headers=all_headers)
            response = conn.getresponse()
            data = response.read(8 * 1024 ** 2 + 1)
            require(len(data) <= 8 * 1024 ** 2, "unexpected unbounded JSON response")
            return response.status, json.loads(data)
        finally:
            conn.close()

    def get(self, route):
        status, value = self.request("GET", route)
        require(status == 200, "Runtime GET failed: " + route)
        return payload(value)

    def rows(self, route):
        result = self.get(route + "?limit=100")
        require(isinstance(result.get("items"), list) and not result.get("next_cursor")
                and not (result.get("pagination") or {}).get("next_cursor"),
                "disposable proof project exceeds one catalog/history page")
        return result["items"]

    def catalog(self):
        matches = []
        for gen in self.rows(self.prefix + "/generations"):
            for variant in self.rows("/v1/generations/" + quote(gen["generation_id"], safe="") + "/variants"):
                matches.append({"generation_id": gen["generation_id"], "variant_id": variant["variant_id"],
                                "object_id": variant["object_id"], "metadata": gen["metadata"]})
        return sorted(matches, key=lambda x: (x["generation_id"], x["variant_id"]))

    def matches(self, digest):
        return [r for r in self.catalog() if r["object_id"] == digest]

    def head(self):
        base = self.prefix + "/timelines/" + quote(self.timeline, safe="") + "/composition-revisions"
        heads = [r for r in self.rows(base) if r["is_current_head"]]
        require(len(heads) == 1, "no unique current timeline head")
        rid = heads[0]["revision_id"]
        value = self.get(base + "/" + quote(rid, safe=""))
        return {"revision_id": rid, "payload": value["payload"]}

    def clips_at_head(self, head):
        clips = head["payload"]["clips"]
        require(isinstance(clips, list) and len({c["id"] for c in clips}) == len(clips),
                "canonical parent clip inventory is invalid")
        return {c["id"]: c for c in clips}

    def unchanged(self, name):
        after = {str(p): snapshot(p) for p in self.clips + [self.oversize, self.handle]}
        self.record(name + "-source-identities", {"before": self.sources, "after": after})
        require(after == self.sources, "original source path/identity/bytes/mtime changed")
        require(self.get("/v1/health")["runtime_instance_id"] == self.health_identity,
                "Runtime instance changed during proof")

    def cli_args(self, *args):
        return [str(self.cli), *map(str, args)]

    def run_cli(self, name, *args, good=True, measure=False):
        argv = self.cli_args(*args)
        if measure:
            argv = ["/usr/bin/time", "-f", "%M", "-o", str(self.out / (name + ".rss-kib")), *argv]
        result = command(argv, env=self.env, cwd=self.work)
        self.log(name, json.dumps({"argv": argv, "exit_code": result.returncode}) +
                 "\nSTDOUT\n" + result.stdout + "\nSTDERR\n" + result.stderr)
        require((result.returncode == 0) == good, name + " unexpected CLI exit")
        if not good:
            return (result.stdout + "\n" + result.stderr).lower()
        value = json.loads(result.stdout)
        require(value.get("ok") is True and value.get("error") is None, name + " unsuccessful CLI envelope")
        return value

    def next_at(self):
        return int(max((row["at"] + row["hold"] for row in self.clips_at_head(self.head()).values()),
                       default=0)) + 5

    def edit_args(self, source, clip_id, at):
        return ("timelines", "edit", self.timeline, "--project", self.project,
                "--add-layer", "media", "--layer-asset", str(source), "--track", "V1",
                "--on", str(at), "--for", "5", "--id", clip_id,
                "--idempotency-key", self.id + "-" + clip_id, "--json")

    def check_placement(self, clip_id, digest):
        head = self.head()
        row = self.clips_at_head(head).get(clip_id)
        require(row and row["hold"] > 0 and row["track"] == "V1", "durable native placement missing")
        require(any(row["asset"] == m["variant_id"] for m in self.matches(digest)),
                "placed asset does not identify source digest")
        return head

    def cli_placement(self):
        name = self.id
        created = self.run_cli("create-timeline", "timelines", "create", "--project", self.project,
                               "--name", name, "--idempotency-key", self.id + "-timeline", "--json")
        self.timeline = created["data"]["timeline_id"]
        rows = self.rows(self.prefix + "/timelines")
        require(len(rows) == 1 and rows[0].get("timeline_id", rows[0].get("id")) == self.timeline,
                "CLI timeline creation not reflected in installed Runtime")
        before = self.head()
        require(not self.clips_at_head(before), "new timeline is not empty")
        result = self.run_cli("large-cli", *self.edit_args(self.clips[0], "lm6-cli", 0), measure=True)
        peak = int((self.out / "large-cli.rss-kib").read_text().strip())
        self.record("large-cli", {"before": before, "response": result, "peak_rss_kib": peak,
                                  "source": self.sources[str(self.clips[0])]})
        require(0 < peak < 262144, "absolute CLI peak must be strictly below 256 MiB")
        require(self.check_placement("lm6-cli", self.sources[str(self.clips[0])]["digest"])["revision_id"]
                != before["revision_id"], "CLI did not publish new head")
        self.record("large-cli-head", self.head())
        self.unchanged("large-cli")

    def import_headers(self, path, key):
        snap = self.sources[str(path)]
        return {"Content-Length": str(snap["size"]), "Content-Type": mimetypes.guess_type(path.name)[0],
                "X-Original-Name": path.name, "X-Expected-Digest": snap["digest"], "Idempotency-Key": key}

    def limit_refusal(self):
        before, catalog = self.head(), self.catalog()
        # The Content-Length is the measured size of a real, fully decoded
        # file. The socket remains open; a prompt final rejection while zero
        # body bytes have been sent proves it could not need to read the body.
        headers = self.import_headers(self.oversize, self.id + "-limit-probe")
        started = time.monotonic()
        status, value = self.request("POST", self.prefix + "/media-imports", headers=headers, header_only=True)
        phrase = "request body exceeds " + str(self.limit) + " byte limit"
        self.record("limit-wire", {"status": status, "response": value, "elapsed_s": time.monotonic() - started,
                                   "declared_actual_bytes": int(headers["Content-Length"]), "body_bytes_sent": 0,
                                   "runtime_limit_bytes": self.limit})
        require(status in (400, 413) and phrase in error_text(value) and "protocol_error" in error_text(value),
                "actual Runtime did not return its configured limit before body")
        error = self.run_cli("limit-cli", *self.edit_args(self.oversize, "lm6-limit", self.next_at()), good=False)
        # Examine the actual CLI error envelope, not incidental "runtime" text
        # in a path, stack trace, or command details.
        try:
            error_envelope = json.JSONDecoder().raw_decode(error.lstrip())[0]
            error_message = error_envelope["error"]["message"]
            error_code = error_envelope["error"]["code"]
            require(error_envelope["ok"] is False and isinstance(error_message, str),
                    "CLI did not return structured refusal")
        except (ValueError, KeyError, TypeError):
            error_message, error_code = "", None
        after, after_catalog = self.head(), self.catalog()
        self.record("limit-no-placement", {"head_before": before, "head_after": after,
                                           "catalog_before": catalog, "catalog_after": after_catalog,
                                           "cli_output": self.redact(error)})
        self.unchanged("limit")
        require(after == before and after_catalog == catalog, "limit refusal changed durable state")
        if phrase not in error_message or error_code != "protocol_error":
            raise Inconclusive("installed CLI did not expose the matching structured Runtime limit refusal")
        if "runtime" not in error_message:
            self.record("limit-attribution-product-failure", {"classification": "product_failure",
                        "expected_runtime_limit": self.limit, "cli_error_message": self.redact(error_message),
                        "cli_error_code": error_code, "cli_output": self.redact(error),
                        "wire_response": value})
            raise ProductFailure("installed CLI limit refusal omits Runtime attribution")

    def fd_position(self, pid, path):
        proc = Path("/proc") / str(pid)
        try:
            descriptors = list(proc.joinpath("fd").iterdir())
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            return None
        for fd in descriptors:
            try:
                if fd.resolve(strict=True) == path:
                    line = proc.joinpath("fdinfo", fd.name).read_text().splitlines()[0]
                    if line.startswith("pos:"):
                        return int(line.split()[1])
            except (FileNotFoundError, ProcessLookupError, PermissionError):
                continue
        return None

    def changed_file(self):
        original = self.clips[0]
        path = self.work / ("controlled-mutation" + original.suffix)
        shutil.copyfile(original, path)
        initial = snapshot(path)
        require(initial["digest"] == self.sources[str(original)]["digest"], "mutation copy differs before import")
        before, catalog = self.head(), self.catalog()
        # Source _metadata hashes once, then _staged_local_media opens and
        # hashes again while copying. Observe the actual CLI's two read passes
        # via /proc; never patch its importer or its returned result.
        argv = self.cli_args(*self.edit_args(path, "lm6-changed", self.next_at()))
        observed = False
        high = 0
        offset = initial["size"] - 4096
        mutation = {}
        with (self.work / "changed.stdout").open("w+") as stdout, (self.work / "changed.stderr").open("w+") as stderr:
            process = subprocess.Popen(argv, env=self.env, cwd=self.work, stdout=stdout, stderr=stderr,
                                       start_new_session=True)
            stopped = False
            try:
                deadline = time.monotonic() + 180
                while process.poll() is None and time.monotonic() < deadline:
                    pos = self.fd_position(process.pid, path)
                    if pos is not None:
                        if high > initial["size"] // 2 and pos < high // 4:
                            try:
                                os.kill(process.pid, signal.SIGSTOP)
                            except ProcessLookupError:
                                self.record("mutation-overlap", {"classification": "inconclusive",
                                            "first_pass_high_water": high, "process_exit": process.poll()})
                                raise Inconclusive("CLI exited before controlled overlap")
                            stopped = True
                            for _ in range(1000):
                                try:
                                    state = Path(f"/proc/{process.pid}/status").read_text()
                                except FileNotFoundError:
                                    break
                                if re.search(r"^State:\s+T", state, re.M):
                                    break
                                time.sleep(0.001)
                            else:
                                raise Inconclusive("CLI did not stop for controlled mutation")
                            current = self.fd_position(process.pid, path)
                            if current is None or current >= offset:
                                self.record("mutation-overlap", {"classification": "inconclusive",
                                            "first_pass_high_water": high, "second_pass_position": current})
                                raise Inconclusive("missed second hash window")
                            with path.open("r+b", buffering=0) as stream:
                                stream.seek(offset)
                                old = stream.read(1)
                                require(len(old) == 1, "mutation byte missing")
                                new = bytes([old[0] ^ 1])
                                stream.seek(offset)
                                stream.write(new)
                                os.fsync(stream.fileno())
                            mutation = {"offset": offset, "old_byte": old.hex(), "new_byte": new.hex(),
                                        "first_pass_high_water": high, "second_pass_position": current,
                                        "after_controlled_write": snapshot(path)}
                            observed = True
                            os.kill(process.pid, signal.SIGCONT)
                            stopped = False
                            break
                        high = max(high, pos)
                    time.sleep(0.0005)
                if not observed:
                    self.record("mutation-overlap", {"classification": "inconclusive",
                                "first_pass_high_water": high, "process_exit": process.poll()})
                    raise Inconclusive("could not observe real first/second CLI hashing passes")
                code = process.wait(timeout=TIMEOUT)
            finally:
                if stopped and process.poll() is None:
                    try:
                        os.kill(process.pid, signal.SIGCONT)
                    except ProcessLookupError:
                        pass
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
            stdout.seek(0)
            stderr.seek(0)
            output = stdout.read() + "\n" + stderr.read()
        self.log("changed-cli", json.dumps({"argv": argv, "exit_code": code}) + "\n" + output)
        final = snapshot(path)
        self.record("changed-file", {"initial": initial, "mutation": mutation, "final": final,
                                     "head_before": before, "head_after": self.head(), "exit_code": code})
        if code == 0 or "changed during import" not in output.lower():
            raise ProductFailure("observed controlled mutation did not produce expected changed-file refusal")
        require(final == mutation["after_controlled_write"] and final["digest"] != initial["digest"]
                and final["mtime_ns"] != initial["mtime_ns"] and final["size"] == initial["size"],
                "source changed beyond controlled byte write or mutation not observed")
        require(self.head() == before and self.catalog() == catalog, "changed import placed/cataloged media")
        self.unchanged("changed-file")

    def handle_cases(self):
        digest = self.sources[str(self.handle)]["digest"]
        require(not self.matches(digest), "handle witness was already cataloged")
        imported = self.run_cli("handle-import", "media", "import", self.handle, "--project", self.project,
                                "--idempotency-key", self.id + "-object", "--json")
        data = imported["data"]
        require(imported["ok"] and imported["receipt"] and data["object_id"] == digest
                and data["filename"] == self.handle.name and "generation_id" not in data
                and "variant_id" not in data and not self.matches(digest), "CLI object-only handle contract changed")
        self.run_cli("handle-place", *self.edit_args(digest, "lm6-handle", self.next_at()))
        head = self.check_placement("lm6-handle", digest)
        one = self.matches(digest)
        require(len(one) == 1, "handle did not catalog exactly one variant")
        meta = one[0]["metadata"]["params"]
        require(meta["filename"] == self.handle.name and meta["size"] == self.sources[str(self.handle)]["size"]
                and meta["mime_type"] == mimetypes.guess_type(self.handle.name)[0], "handle metadata differs")
        self.record("handle-placement", {"object_import": imported, "catalog": one, "head": head})
        self.unchanged("handle")
        # Use the real public host import settlement with a different operation
        # key to create a second legitimate generation for the same object.
        with self.handle.open("rb") as stream:
            status, value = self.request("POST", self.prefix + "/media-imports", body=stream,
                                         headers=self.import_headers(self.handle, self.id + "-duplicate"))
        two = self.matches(digest)
        require(status == 201 and len(two) == 2 and len({r["variant_id"] for r in two}) == 2,
                "could not establish real ambiguous catalog")
        before, catalog = self.head(), self.catalog()
        error = self.run_cli("ambiguous-handle", *self.edit_args(digest, "lm6-ambiguous", self.next_at()), good=False)
        require("media handle needs one exact catalog variant" in error, "ambiguity refusal missing")
        require(self.head() == before and self.catalog() == catalog, "ambiguous handle changed durable state")
        self.record("ambiguous-catalog", {"duplicate_import": value, "catalog": two,
                                          "head_before": before, "head_after": self.head()})
        self.unchanged("ambiguous")

    def check_browser_identity(self, page, browser):
        build = page.evaluate("async () => (await fetch('/build.json', {cache:'no-store'})).json()")
        require(build.get("app") == self.expected["app"] and build.get("release") == 16,
                "served App build is not the reserved R16 Git identity")
        served = page.evaluate("""async () => {
            const r=await fetch('/install-manifest.json',{cache:'no-store'});
            if(!r.ok) throw Error('served manifest unavailable');
            return Array.from(new Uint8Array(await r.arrayBuffer()));
        }""")
        raw = bytes(served)
        served_hash = hashlib.sha256(raw).hexdigest()
        require(served_hash == self.selected["manifest_sha256"], "served manifest differs from selected shipping bytes")
        require(json.loads(raw) == self.installed_manifest, "installed manifest differs from served selected manifest")
        # Git show is text; compare semantic JSON with the selected App
        # commit as well as the independently pinned served bytes.
        committed = json.loads(self.git("app", "show", self.expected["app"] + ":public/install-manifest.json"))
        require(committed == self.installed_manifest, "selected App commit manifest differs from installed pins")
        bridge_health = page.evaluate("""async url => {
            const r=await fetch(url,{cache:'no-store',credentials:'include'});
            if(!r.ok) throw Error('App-selected Runtime bridge health unavailable');
            return await r.json();
        }""", self.bridge + "/api/runtime/v1/health")
        require(bridge_health.get("runtime_instance_id") == self.health_identity
                and bridge_health.get("status") == "ok", "browser bridge is not the selected installed owner")
        self.record("browser-build", {"build": build, "browser_version": browser.version,
                    "origin": self.app, "served_manifest_sha256": served_hash,
                    "bridge_origin": self.bridge, "bridge_runtime_instance": self.health_identity})

    def browser_preflight(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = pw.chromium.connect_over_cdp(self.cdp)
            pages = [p for ctx in browser.contexts for p in ctx.pages
                     if p.url.startswith(self.app + "/") and "/tools/video-editor" in p.url]
            require(len(pages) == 1, "open exactly one installed real editor in approved Chromium")
            self.check_browser_identity(pages[0], browser)

    def browser_cases(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = pw.chromium.connect_over_cdp(self.cdp)
            pages = [p for ctx in browser.contexts for p in ctx.pages
                     if p.url.startswith(self.app + "/") and "/tools/video-editor" in p.url]
            require(len(pages) == 1, "open exactly one installed real editor in the approved Chromium")
            page = pages[0]
            page.set_default_timeout(120_000)
            self.check_browser_identity(page, browser)
            input(f"Select the disposable project {self.c['project_name']} and timeline {self.id} in the real editor, "
                  "zoom out to leave an empty V1 lane after the CLI clip, then press Enter here: ")
            page.get_by_role("combobox", name="Select project").wait_for(state="visible")
            require(self.c["project_name"] in page.get_by_role("combobox", name="Select project").inner_text(),
                    "wrong browser project")
            page.locator('.clip-action[data-clip-id="lm6-cli"]').wait_for(state="visible")
            require(page.locator('[data-testid="runtime-not-connected"]').count() == 0, "editor is not connected")
            lane = page.locator('[data-row-id="V1"]').first
            wrapper = page.locator(".timeline-wrapper").first
            boxes = [x.bounding_box() for x in (lane, wrapper, page.locator('.clip-action[data-clip-id="lm6-cli"]'))]
            require(all(boxes), "real timeline lane or seed clip not visible")
            row, wrap, cli = boxes
            left = max(cli["x"] + cli["width"] + 20, wrap["x"] + 20, row["x"] + 20)
            right = min(wrap["x"] + wrap["width"], row["x"] + row["width"]) - 20
            require(right > left, "no free visible runway; zoom out before running")
            x, y = (left + right) / 2, row["y"] + row["height"] / 2
            require(page.evaluate("""([x,y]) => !!document.elementFromPoint(x,y)?.closest('.timeline-wrapper')
                 && !document.elementFromPoint(x,y)?.closest('.clip-action')""", [x, y]),
                    "drop point is not free timeline")
            before = self.head()
            digest = self.sources[str(self.clips[0])]["digest"]
            imports = lambda r: self.browser_runtime_post(r, self.prefix + "/media-imports")
            commits = lambda r: self.browser_runtime_post(r, self.prefix + "/timelines/" + self.timeline + "/commit")
            session = page.context.new_cdp_session(page)
            # Chromium receives actual filesystem paths through its native drag
            # protocol, not a constructed File, byte array or forged size.
            data = {"items": [], "files": [str(self.clips[0])], "dragOperationsMask": 1}
            try:
                with page.expect_response(commits, timeout=TIMEOUT * 1000) as committed:
                    with page.expect_response(imports, timeout=TIMEOUT * 1000) as imported:
                        for event in ("dragEnter", "dragOver", "drop"):
                            session.send("Input.dispatchDragEvent", {"type": event, "x": x, "y": y, "data": data})
                imp, commit = imported.value, committed.value
                require(imp.status == 201 and commit.status == 200, "browser import/commit refused")
                wire = imp.json()["data"]
                require(wire["entry"]["size"] == self.sources[str(self.clips[0])]["size"]
                        and wire["entry"]["object_id"] == digest, "browser did not upload actual large source")
                body = commit.request.post_data_json
                commands = [c for c in body["commands"] if c["op"] == "clip.add-media"]
                require(len(commands) == 1, "browser did not send one native media placement")
                placed = commands[0]["args"]["row"]
                pin = commands[0]["args"]["media"]
                require(pin["object_id"] == digest and pin["generation_id"] == wire["generation_id"]
                        and pin["variant_id"] == wire["variant_id"], "browser media selection differs from import")
                require(placed["id"] not in self.clips_at_head(before), "drop reused existing clip")
                head = self.check_placement(placed["id"], digest)
                require(head["revision_id"] == commit.json()["data"]["accepted_revision_id"]
                        and self.clips_at_head(head)[placed["id"]]["asset"] == wire["variant_id"],
                        "browser commit not current durable head")
                self.record("browser-drop-save", {"import": wire, "commit_commands": commands,
                                                  "before": before, "after": head})
                selector = '.clip-action[data-clip-id=' + json.dumps(placed["id"]) + ']'
                page.locator(selector).wait_for(state="visible")
                page.screenshot(path=str(self.out / "browser-saved.png"))
                # The native save is the acknowledged commit, not a separate
                # synthetic save action. Close and reopen by full page reload.
                page.reload(wait_until="domcontentloaded")
                page.locator(selector).wait_for(state="visible", timeout=120_000)
                require(self.head() == head, "reopen did not retain the exact saved revision")
                page.screenshot(path=str(self.out / "browser-reopened.png"))
                self.unchanged("browser-drop-reopen")
                input(f"Seek inside dropped clip {placed['id']} at {placed['at']}s, pause there, then press Enter: ")
                preview = page.locator(PREVIEW)
                preview.wait_for(state="visible")
                # Require the visible preview to decode the actual selected
                # variant/object and present advancing video frames, not merely
                # a moving playhead or an unrelated preview video.
                ids = [wire["variant_id"], digest.split(":")[1]]
                before_video = page.evaluate("""({selector,ids}) => {
                  const nodes=[...document.querySelectorAll(selector+' video')].filter(v =>
                    v.getBoundingClientRect().width>0 && v.getBoundingClientRect().height>0 &&
                    ids.some(id=>decodeURIComponent(v.currentSrc||'').includes(id)));
                  return nodes.map(v=>({time:v.currentTime,frames:v.getVideoPlaybackQuality().totalVideoFrames,
                    width:v.videoWidth,height:v.videoHeight,paused:v.paused}));
                }""", {"selector": PREVIEW, "ids": ids})
                require(len(before_video) == 1 and before_video[0]["paused"] and before_video[0]["width"] > 0,
                        "cannot bind visible paused preview to dropped variant")
                page.get_by_role("button", name="Play", exact=True).click()
                after_video = page.wait_for_function("""({selector,ids,before}) => {
                  const v=[...document.querySelectorAll(selector+' video')].find(v =>
                    v.getBoundingClientRect().width>0 && v.getBoundingClientRect().height>0 &&
                    ids.some(id=>decodeURIComponent(v.currentSrc||'').includes(id)));
                  if(!v || v.paused || v.error || v.readyState<2) return false;
                  const frames=v.getVideoPlaybackQuality().totalVideoFrames;
                  return v.currentTime>before.time+0.15 && frames>=before.frames+3 ?
                    {time:v.currentTime,frames,width:v.videoWidth,height:v.videoHeight}:false;
                }""", arg={"selector": PREVIEW, "ids": ids, "before": before_video[0]}, timeout=30_000).json_value()
                page.screenshot(path=str(self.out / "browser-playing.png"))
                page.get_by_role("button", name="Pause", exact=True).click()
                self.record("browser-reopen-play", {"head": head["revision_id"], "clip": placed,
                                                   "before": before_video[0], "after": after_video})
                self.unchanged("browser-play")
            finally:
                session.detach()

    def browser_runtime_post(self, response, route):
        url = urlsplit(response.url)
        return (response.request.method == "POST" and url.scheme + "://" + url.netloc == self.bridge
                and url.path in ("/api/runtime" + route, "/api/astrid" + route))

    def browser_chat(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as playwright:
            browser = playwright.chromium.connect_over_cdp(self.cdp)
            pages = [p for context in browser.contexts for p in context.pages
                     if p.url.startswith(self.app + "/")]
            require(len(pages) == 1, "exactly one real installed App tab required for chat")
            page = pages[0]
            self.check_browser_identity(page, browser)
            imports = lambda r: self.browser_runtime_post(r, self.prefix + "/media-imports")
            self.chat(page, imports)

    def local_chat_backend(self, *, require_loaded):
        # The approved local backend has a concrete observable protocol. No
        # model pull, generation, paid API, provider fallback or GPU is issued.
        chat = self.selected["chat"]
        require(chat["agent"] == "astrid" and chat["no_cost_local_cpu"] is True
                and chat["model_id"] == "ollama/" + chat["backend_model"]
                and "cloud" not in chat["backend_model"].lower(),
                "only approved explicit local Ollama CPU model is admitted")
        origin = local_origin(chat["backend_origin"])
        parsed = urlsplit(origin)
        pid = chat["backend_pid"]
        require(type(pid) is int and pid > 0, "missing local backend PID")
        listener = checked(["ss", "-ltnp", "sport", "=", ":" + str(parsed.port)])
        require(re.search(r"\bpid=" + str(pid) + r"[,)]", listener),
                "approved local backend does not own its listener")
        exe = Path("/proc") / str(pid) / "exe"
        require(exe.resolve().name == "ollama", "local backend is not Ollama")
        def read(route):
            conn = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=15)
            try:
                conn.request("GET", route)
                res = conn.getresponse()
                raw = res.read(2 * 1024 ** 2 + 1)
                require(res.status == 200 and len(raw) <= 2 * 1024 ** 2, "local backend observation failed")
                return json.loads(raw)
            finally:
                conn.close()
        tags = [m for m in read("/api/tags")["models"] if m["name"] == chat["backend_model"]]
        require(len(tags) == 1 and tags[0]["size"] > 0 and tags[0]["digest"],
                "selected local model not present; never pull or substitute")
        running = read("/api/ps")["models"]
        require(all(m.get("size_vram") == 0 for m in running),
                "GPU-backed model observed on the approved backend")
        active = [m for m in running if m["name"] == chat["backend_model"]
                  and m["digest"] == tags[0]["digest"]]
        if require_loaded:
            require(len(active) == 1 and active[0]["size"] > 0 and active[0]["size_vram"] == 0,
                    "accepted prompt did not leave the selected local model observably loaded on CPU")
        return {"agent": chat["agent"], "model_id": chat["model_id"], "backend_pid": pid,
                "backend_origin": origin, "model_digest": tags[0]["digest"],
                "loaded_cpu": bool(active), "loaded_model_size": active[0]["size"] if active else None,
                "size_vram": active[0]["size_vram"] if active else None}

    def chat(self, page, imports):
        input("Open the real editor asset panel in the disposable project, then press Enter: ")
        checkbox = page.get_by_role("checkbox", name="Show all", exact=True)
        checkbox.wait_for(state="visible")
        panel = checkbox.locator("xpath=ancestor::div[contains(@class,'space-y-3') and contains(@class,'transition-colors')][1]")
        require(panel.count() == 1 and panel.get_by_role("checkbox", name="Show hidden", exact=True).count() == 1,
                "cannot identify the actual mounted asset panel")
        require(panel.locator('input[type=file]').count() == 0
                and panel.get_by_role("button", name="Upload assets").count() == 0,
                "unexpected asset picker in mounted asset panel")
        page.screenshot(path=str(self.out / "asset-panel.png"))
        self.record("asset-panel", {"mounted": True, "file_inputs": 0, "upload_assets_buttons": 0})
        approved_backend = self.local_chat_backend(require_loaded=False)
        self.record("chat-local-backend-before", approved_backend)
        prompt_route = "/api/astrid/acp/projects/" + quote(self.project, safe="") + "/chat/prompt"
        project_route = prompt_route.removesuffix("/prompt")
        prefix = "/api/astrid/acp/"
        nonce = self.id + " attachment witness. Reply only OK; do not use tools, generate media or modify anything."
        epoch = 0
        requests, responses, imports_seen, wire_requests = [], [], [], []
        callback_errors = []

        def route_of(url):
            value = urlsplit(url)
            if value.scheme + "://" + value.netloc != self.bridge:
                return None
            return value.path

        def on_request(request):
            route = route_of(request.url)
            if not route or not route.startswith(prefix):
                return
            try:
                if request.method == "POST" and (route == prompt_route or
                        re.fullmatch(re.escape(prefix) + r"[^/]+/rpc", route)):
                    body = request.post_data_json
                    if route == prompt_route or body.get("method") == "session/load":
                        entry = {"epoch": epoch, "route": route, "request": request, "body": body}
                        requests.append(entry)
                        wire_requests.append(entry)
                elif request.method == "GET" and (route == project_route or
                        re.fullmatch(re.escape(prefix) + r"[^/]+/(events|models)", route)):
                    wire_requests.append({"epoch": epoch, "route": route, "request": request})
            except Exception as exc:
                callback_errors.append("request parse: " + type(exc).__name__)

        def on_response(response):
            if imports(response):
                imports_seen.append(response)
                return
            matches = [r for r in wire_requests if r["request"] == response.request]
            if not matches:
                return
            route = matches[0]["route"]
            request_epoch = matches[0]["epoch"]
            if request_epoch != epoch:
                return  # never relabel an in-flight pre-reload response as replay
            try:
                # The exact ACP endpoints return JSON, never file bodies.
                raw = response.body()
                require(len(raw) <= 8 * 1024 ** 2, "oversized ACP evidence response")
                body = json.loads(raw)
                responses.append({"epoch": request_epoch, "route": route, "request": response.request,
                                  "status": response.status, "body": body,
                                  "query": parse_qs(urlsplit(response.url).query)})
            except Exception as exc:
                callback_errors.append("response parse: " + type(exc).__name__)

        def wait_until(predicate, message, seconds=120):
            deadline = time.monotonic() + seconds
            while time.monotonic() < deadline:
                if callback_errors:
                    raise Inconclusive("could not observe ACP wire: " + ", ".join(callback_errors))
                value = predicate()
                if value:
                    return value
                page.wait_for_timeout(250)
            raise Inconclusive(message)

        def chat_state(e):
            states = [r["body"] for r in responses if r["epoch"] == e
                      and r["route"] == project_route and r["status"] == 200]
            if states:
                state = states[-1]
                require(state["project_id"] == self.project, "ACP chat project differs")
                if state["selected_session_id"]:
                    return state
            return None

        def model_binding(session, e):
            for response in reversed(responses):
                if response["epoch"] != e or response["status"] != 200 or not response["route"].endswith("/models"):
                    continue
                if response["query"].get("sessionId") != [session]:
                    continue
                model = (response["body"].get("models") or {}).get("currentModelId")
                if model:
                    require(model == approved_backend["model_id"], "live chat model is not approved local CPU backend")
                    return {"model_id": model, "connection_id": unquote(response["route"][len(prefix):].split("/")[0])}
            return None

        def context_in(text):
            if text.count("<astrid_editor_context>") != 1 or text.count("</astrid_editor_context>") != 1:
                return None
            match = re.search(r"<astrid_editor_context>\s*([\s\S]*?)\s*</astrid_editor_context>", text)
            if not match:
                return None
            try:
                return json.loads(match[1])
            except (TypeError, ValueError):
                return None

        def context_projection(ctx, request_id, expected_pairs):
            require(ctx and ctx.get("schema") == "astrid.editor-context/v1"
                    and ctx.get("request_id") == request_id and ctx["project"]["id"] == self.project
                    and ctx["editor"]["tool"] == "video-editor" and ctx["timeline"]["id"] == self.timeline
                    and isinstance(ctx.get("context_revision"), str) and isinstance(ctx.get("captured_at"), str),
                    "ACP prompt editor context is not the selected project/timeline/request")
            assets = ctx["selection"]["assets"]
            pairs = [(a.get("generation_id"), a.get("variant_id")) for a in assets]
            require(len(pairs) == 3 and len(set(pairs)) == 3 and set(pairs) == expected_pairs
                    and all(a.get("media_type") == "video" for a in assets),
                    "ACP prompt did not carry exactly the three imported generation/variant IDs")
            return {"schema": ctx["schema"], "request_id": request_id, "project_id": self.project,
                    "timeline_id": self.timeline, "context_revision": ctx["context_revision"],
                    "captured_at": ctx["captured_at"], "assets": sorted(pairs)}

        page.on("request", on_request)
        page.on("response", on_response)
        try:
            input("Open a fresh real Astrid chat in this project with the approved local model. "
                  "Clear attachments; do not send anything. Press Enter here: ")
            page.reload(wait_until="domcontentloaded")
            file_input = page.get_by_label("Attach images or videos", exact=True)
            file_input.wait_for(state="attached")
            require(file_input.count() == 1, "real composer file input missing")
            state = wait_until(lambda: chat_state(0), "no real project chat selection")
            session = state["selected_session_id"]
            require(":" not in session, "selected chat is not the local Astrid agent")
            selected_rows = [s for s in state["sessions"] if s["id"] == session]
            require(len(selected_rows) == 1 and selected_rows[0].get("model_id") == approved_backend["model_id"]
                    and not selected_rows[0].get("missing"),
                    "durable selected session does not identify approved local model")
            input("Open the selected chat's model details (read-only), then press Enter; do not send: ")
            model = wait_until(lambda: model_binding(session, 0), "could not observe current model on the exact session")
            require(not requests or not any(r["route"] == prompt_route for r in requests),
                    "unexpected prompt before model/attachment verification")
            self.record("chat-model-binding", {"session_id": session, "selected": selected_rows[0], "live": model})
            catalog_before = self.catalog()
            file_input.set_input_files([str(p) for p in self.clips])
            for path in self.clips:
                page.get_by_role("list", name="File attachments").get_by_text(path.name + " — Done", exact=True).wait_for(
                    state="visible", timeout=TIMEOUT * 1000)
            require(len(imports_seen) == 3 and all(r.status == 201 for r in imports_seen),
                    "three real composer imports did not succeed")
            data = [r.json()["data"] for r in imports_seen]
            expected = {self.sources[str(p)]["digest"]: self.sources[str(p)]["size"] for p in self.clips}
            require({d["entry"]["object_id"]: d["entry"]["size"] for d in data} == expected,
                    "chat uploads do not match all three actual large clips")
            generation_ids = sorted(d["generation_id"] for d in data)
            expected_pairs = {(d["generation_id"], d["variant_id"]) for d in data}
            require(len(expected_pairs) == 3 and len(set(generation_ids)) == 3
                    and not set(generation_ids).intersection(r["generation_id"] for r in catalog_before),
                    "chat did not create three fresh distinct generations")
            after = self.catalog()
            require(all(sum(row["generation_id"] == g and row["variant_id"] == v for row in after) == 1
                        for g, v in expected_pairs), "chat generations missing or duplicate in durable Runtime catalog")
            page.screenshot(path=str(self.out / "chat-three-attachments.png"))
            self.record("chat-imports", {"imports": data, "generation_ids": generation_ids,
                                         "generation_variant_pairs": sorted(expected_pairs)})
            composer = file_input.locator("xpath=..").locator("textarea")
            require(composer.count() == 1 and composer.is_enabled(), "actual chat composer not ready")
            composer.fill(nonce)
            send = file_input.locator("xpath=..").get_by_role("button", name="Send", exact=True)
            require(send.count() == 1 and send.is_enabled(), "actual chat send button not ready")
            send.click()

            def submitted():
                rows = [r for r in requests if r["route"] == prompt_route]
                require(len(rows) <= 1, "duplicate ACP prompt submission")
                return rows[0] if rows else None

            submission = wait_until(submitted, "no exact project ACP prompt request")
            body = submission["body"]
            request_id = body["request_id"]
            require(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,127}", request_id)
                    and body["session_id"] == session and body["connection_id"] == model["connection_id"],
                    "prompt request does not bind selected session/model connection")
            blocks = body["prompt"]
            require(len(blocks) >= 2 and blocks[0] == {"type": "text", "text": nonce}
                    and blocks[1]["type"] == "text", "unexpected ACP prompt content")
            projection = context_projection(context_in(blocks[1]["text"]), request_id, expected_pairs)
            self.record("chat-prompt-request", {"route": prompt_route, "method": "POST",
                        "connection_id": body["connection_id"], "session_id": session,
                        "request_id": request_id, "message": nonce, "context": projection,
                        "prompt_sha256": hashlib.sha256(json.dumps(blocks, sort_keys=True).encode()).hexdigest()})

            def accepted():
                matches = [r for r in responses if r["route"] == prompt_route
                           and r["request"] == submission["request"]]
                require(len(matches) <= 1, "duplicate response for exact prompt request")
                return matches[0] if matches else None

            reply = wait_until(accepted, "exact ACP prompt did not return", seconds=TIMEOUT)
            require(reply["status"] == 200 and isinstance(reply["body"].get("result"), dict)
                    and reply["body"]["result"].get("stopReason") == "end_turn",
                    "local ACP prompt did not complete successfully")
            self.record("chat-prompt-response", {"request_id": request_id, "session_id": session,
                        "status": reply["status"], "result": reply["body"]["result"]})
            cpu_after = self.local_chat_backend(require_loaded=True)
            require(cpu_after["model_digest"] == approved_backend["model_digest"],
                    "local backend model identity changed during turn")
            self.record("chat-local-backend-after", cpu_after)
            page.get_by_text(nonce, exact=True).wait_for(state="visible")
            page.screenshot(path=str(self.out / "chat-sent.png"))

            # Reload the real App, then observe the new session/load RPC and
            # its non-live user_message_chunk replay from the same connection.
            # The App's durableAcceptedRequestIds uses this exact replay
            # contract, not optimistic UI, generic JSON, or live echo.
            epoch = 1
            page.reload(wait_until="domcontentloaded")
            def loaded_session():
                for request in requests:
                    if request["epoch"] != 1 or request["body"].get("method") != "session/load":
                        continue
                    if request["body"].get("params", {}).get("sessionId") != session:
                        continue
                    for response in responses:
                        if response["epoch"] == 1 and response["request"] == request["request"]:
                            control = response["body"].get("result", {}).get("_astridSession")
                            if control is None:
                                control = response["body"].get("result", {}).get("_meta", {}).get("_astridSession")
                            if response["status"] == 200 and isinstance(control, dict) and control.get("active") is False:
                                return {"connection_id": unquote(request["route"][len(prefix):].split("/")[0]),
                                        "route": request["route"], "control": control}
                return None
            loaded = wait_until(loaded_session, "no completed post-reload session/load for exact accepted session")
            state_after = wait_until(lambda: chat_state(1), "no real project chat selection after reload")
            require(state_after["selected_session_id"] == session and any(
                row["id"] == session and row.get("model_id") == approved_backend["model_id"]
                for row in state_after["sessions"]), "reload selected another project chat or model")

            def replay():
                messages = {}
                event_route = prefix + quote(loaded["connection_id"], safe="") + "/events"
                for response in responses:
                    if response["epoch"] != 1 or response["route"] != event_route or response["status"] != 200:
                        continue
                    for notification in response["body"]["notifications"]:
                        params = notification.get("params", notification)
                        update = params.get("update") or {}
                        if (params.get("sessionId", params.get("session_id")) != session
                                or update.get("sessionUpdate") != "user_message_chunk"
                                or update.get("live") is True):
                            continue
                        message_id = update.get("messageId", update.get("message_id"))
                        content = update.get("content") or {}
                        if isinstance(message_id, str) and content.get("type") == "text":
                            messages[message_id] = messages.get(message_id, "") + content["text"]
                rows = []
                for message_id, text in messages.items():
                    ctx = context_in(text)
                    if text.split("<astrid_editor_context>", 1)[0].strip() == nonce and ctx:
                        require(ctx.get("request_id") == request_id, "duplicate/rebound request in durable replay")
                    if ctx and ctx.get("request_id") == request_id:
                        require(text.split("<astrid_editor_context>", 1)[0].strip() == nonce,
                                "replayed context is not the actual submitted user message")
                        rows.append({"message_id": message_id, "context": context_projection(ctx, request_id, expected_pairs),
                                     "raw_message_sha256": hashlib.sha256(text.encode()).hexdigest()})
                require(len(rows) <= 1, "duplicate durable user turn for request ID")
                return rows[0] if rows else None

            durable = wait_until(replay, "no non-live durable replay of exact request and attachment IDs")
            page.get_by_text(nonce, exact=True).wait_for(state="visible")
            require(page.get_by_text(nonce, exact=True).count() == 1, "reopened chat duplicated user message")
            page.wait_for_timeout(500)
            require(replay() == durable and len([r for r in requests if r["route"] == prompt_route]) == 1,
                    "reload duplicated prompt or durable turn")
            self.record("chat-durable-turn-after-reload", {"request_id": request_id, "session_id": session,
                        "load": loaded, "replay": durable, "selected_session": state_after["selected_session_id"],
                        "prompt_request_count": 1})
            page.screenshot(path=str(self.out / "chat-reopened.png"))
            self.unchanged("chat")
        finally:
            page.remove_listener("request", on_request)
            page.remove_listener("response", on_response)

    def lm2(self):
        root = self.references["agent"]
        test = LM2.split("::")[0]
        blob = self.git("agent", "rev-parse", self.expected["agent"] + ":" + test)
        require(blob == self.git("agent", "rev-parse", "cf0708b1:" + test),
                "selected LM-2 test differs from the accepted landed LM-2 witness")
        require(self.git("agent", "rev-parse", "HEAD") in (self.expected["agent"], self.selected["agent_landed_sha"])
                and not self.git("agent", "status", "--porcelain", "--untracked-files=no")
                and self.git("agent", "hash-object", test) == blob,
                "unchanged LM-2 test on a separate clean tree-equal reference checkout required")
        # The regression must not touch the live installed owner.
        test_env = {k:v for k,v in os.environ.items() if not k.startswith(("ASTRID_", "BANODOCO_", "RUNTIME_", "PYTHON"))}
        test_env.update(CUDA_VISIBLE_DEVICES="", HIP_VISIBLE_DEVICES="", PYTHONDONTWRITEBYTECODE="1")
        result = command(["bash", "scripts/worker-env/agent-pytest.sh", "-s", LM2], cwd=root, env=test_env)
        output = result.stdout + "\n" + result.stderr
        self.log("lm2-unchanged", output)
        peaks = re.findall(r"LM2_PEAK_RSS_KIB=(\d+)", output)
        require(result.returncode == 0 and len(peaks) == 1 and 0 < int(peaks[0]) < 262144
                and re.search(r"\b1 passed\b", output), "unchanged 300 MiB absolute RSS regression failed")
        self.record("lm2-unchanged-regression", {"selector": LM2, "blob": blob, "actual_bytes": 300 * 1024 ** 2,
                                                 "peak_rss_kib": int(peaks[0]), "exit_code": result.returncode,
                                                 "separate_test_not_live_proof": True})
        self.unchanged("lm2")


def main():
    directory = Path(__file__).resolve().parent
    os.umask(0o077)
    out = directory / ("lm6-live-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-" + uuid.uuid4().hex[:8])
    out.mkdir(mode=0o700)
    proof = None
    try:
        require("LM6_CONFIG" in os.environ, "LM6_CONFIG must name the orchestrator's private installed-stack descriptor")
        config_path = real_path(os.environ["LM6_CONFIG"])
        require(not config_path.is_relative_to(directory.parents[2]), "keep private config outside repository")
        require(config_path.stat().st_uid == os.getuid() and not config_path.stat().st_mode & 0o077,
                "LM6_CONFIG must be owner-only")
        proof = Proof(json.loads(config_path.read_text()), out)
        proof.preflight()
        proof.browser_preflight()
        proof.local_chat_backend(require_loaded=False)
        proof.cli_placement()
        proof.browser_cases()
        limit_failure = None
        try:
            proof.limit_refusal()
        except ProductFailure as exc:
            # The refusal case already verified the head, catalog and original
            # stayed unchanged. Retain the finding and collect independent cases.
            limit_failure = exc
        proof.changed_file()
        proof.handle_cases()
        proof.lm2()
        proof.browser_chat()
        if limit_failure:
            raise limit_failure
        proof.evidence["status"] = "driver checks passed; orchestrator review and LM-R remain"
        proof.write()
        print("LM-6 evidence:", out)
        return 0
    except BaseException as exc:
        # Keep partial evidence and refuse a missing/failed stage. Never write
        # a success marker on exceptions, skipped checks or a missing browser.
        message = proof.redact(str(exc)) if proof else str(exc)
        if proof:
            classification = ("product_failure" if isinstance(exc, ProductFailure)
                              else "inconclusive" if isinstance(exc, Inconclusive) else "blocked")
            proof.evidence.update(status="BLOCKED", failure=message, classification=classification)
            proof.write()
        else:
            (out / "receipt.json").write_text(json.dumps({"status": "BLOCKED", "failure": message}) + "\n")
        print("LM-6 BLOCKED:", message, "evidence:", out, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
