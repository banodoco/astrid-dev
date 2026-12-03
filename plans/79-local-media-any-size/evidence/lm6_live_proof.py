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
from urllib.parse import quote, unquote, urlsplit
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
        self.work = self.scratch / self.id
        self.work.mkdir(mode=0o700)
        self.authenticate_install()
        self.endpoint = local_origin(c["runtime_endpoint"])
        self.app = local_origin(c["app_origin"])
        self.cdp = local_origin(c["cdp_endpoint"])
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
        runtime_env = dict(item.split(b"=", 1) for item in proc.joinpath("environ").read_bytes().split(b"\0") if b"=" in item)
        require(not runtime_env.get(b"PYTHONPATH") and not runtime_env.get(b"PYTHONHOME")
                and runtime_env.get(b"ASTRID_INSTALL_RELEASE") == b"16",
                "Runtime live environment does not identify installed release")
        discovery, discovery_hash = self.trusted_json(self.data / "runtime/discovery.json")
        lock, lock_hash = self.trusted_json(self.data / "runtime/instance.lock")
        instance = discovery["runtime_instance_id"]
        require(discovery["pid"] == pid and discovery["endpoint"] == self.endpoint
                and discovery["realm_id"] == c["realm_id"]
                and lock["pid"] == pid and lock["runtime_instance_id"] == instance
                and lock["realm_id"] == c["realm_id"] and lock["process_birth_id"],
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
        after, after_catalog = self.head(), self.catalog()
        self.record("limit-no-placement", {"head_before": before, "head_after": after,
                                           "catalog_before": catalog, "catalog_after": after_catalog,
                                           "cli_output": self.redact(error)})
        self.unchanged("limit")
        require(after == before and after_catalog == catalog, "limit refusal changed durable state")
        if phrase not in error or "runtime" not in error:
            self.record("limit-attribution-product-failure", {"classification": "product_failure",
                        "expected_runtime_limit": self.limit, "cli_output": self.redact(error),
                        "wire_response": value})
            raise ProductFailure("installed CLI refusal does not name Runtime and actual byte limit")

    def fd_position(self, pid, path):
        proc = Path("/proc") / str(pid)
        for fd in proc.joinpath("fd").iterdir():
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
                            os.kill(process.pid, signal.SIGSTOP)
                            stopped = True
                            for _ in range(1000):
                                state = Path(f"/proc/{process.pid}/status").read_text()
                                if re.search(r"^State:\s+T", state, re.M):
                                    break
                                time.sleep(0.001)
                            else:
                                raise RuntimeError("CLI did not stop for controlled mutation")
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
                if stopped:
                    os.kill(process.pid, signal.SIGCONT)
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
        require(code != 0 and "changed during import" in output.lower(), "changed-file refusal missing")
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

    def browser_cases(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = pw.chromium.connect_over_cdp(self.cdp)
            pages = [p for ctx in browser.contexts for p in ctx.pages
                     if p.url.startswith(self.app + "/") and "/tools/video-editor" in p.url]
            require(len(pages) == 1, "open exactly one installed real editor in the approved Chromium")
            page = pages[0]
            page.set_default_timeout(120_000)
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
            self.record("browser-build", {"build": build, "browser_version": browser.version,
                        "origin": self.app, "served_manifest_sha256": served_hash})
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
            imports = lambda r: r.request.method == "POST" and urlsplit(r.url).path.endswith(self.prefix + "/media-imports")
            commits = lambda r: r.request.method == "POST" and urlsplit(r.url).path.endswith(
                self.prefix + "/timelines/" + self.timeline + "/commit")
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

    def browser_chat(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as playwright:
            browser = playwright.chromium.connect_over_cdp(self.cdp)
            pages = [p for context in browser.contexts for p in context.pages
                     if p.url.startswith(self.app + "/")]
            require(len(pages) == 1, "exactly one real installed App tab required for chat")
            page = pages[0]
            imports = lambda r: (r.request.method == "POST"
                                 and urlsplit(r.url).path.endswith(self.prefix + "/media-imports"))
            self.chat(page, imports)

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
        input("Open a fresh real chat in this project with the approved no-cost local CPU agent, "
              "clear existing attachments, then press Enter: ")
        file_input = page.get_by_label("Attach images or videos", exact=True)
        require(file_input.count() == 1, "real composer file input missing")
        catalog_before = self.catalog()
        responses = []
        turn_rows = []
        nonce = self.id + " attachment witness"
        def walk(value):
            if isinstance(value, dict):
                if isinstance(value.get("attachments"), list) and (
                        value.get("message") == nonce or value.get("text") == nonce or value.get("content") == nonce):
                    ids = sorted(str(a.get("generationId", a.get("generation_id", "")))
                                 for a in value["attachments"] if isinstance(a, dict))
                    turn_rows.append({"generation_ids": ids, "role": value.get("role"),
                                      "request_id": value.get("requestId", value.get("request_id"))})
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)
        def on_response(response):
            if imports(response):
                responses.append(response)
                return
            # Only inspect bounded JSON session/turn responses, never media,
            # browser credentials, or unrelated provider messages.
            path = urlsplit(response.url).path
            if (response.status == 200 and re.search(r"/(?:agent|sessions|agent-sessions|turns)(?:/|$)", path)
                    and "application/json" in response.headers.get("content-type", "")):
                length = response.headers.get("content-length")
                if length and length.isdecimal() and int(length) <= 2 * 1024 ** 2:
                    walk(response.json())
        page.on("response", on_response)
        try:
            file_input.set_input_files([str(p) for p in self.clips])
            for path in self.clips:
                page.get_by_role("list", name="File attachments").get_by_text(path.name + " — Done", exact=True).wait_for(
                    state="visible", timeout=TIMEOUT * 1000)
            require(len(responses) == 3 and all(r.status == 201 for r in responses),
                    "three real composer imports did not succeed")
            data = [r.json()["data"] for r in responses]
            expected = {self.sources[str(p)]["digest"]: self.sources[str(p)]["size"] for p in self.clips}
            require({d["entry"]["object_id"]: d["entry"]["size"] for d in data} == expected,
                    "chat uploads do not match all three actual large clips")
            generation_ids = sorted(d["generation_id"] for d in data)
            require(len(set(generation_ids)) == 3 and not set(generation_ids).intersection(
                r["generation_id"] for r in catalog_before), "chat did not create three fresh generations")
            require(set(generation_ids).issubset(r["generation_id"] for r in self.catalog()),
                    "chat generations missing from durable Runtime catalog")
            page.screenshot(path=str(self.out / "chat-three-attachments.png"))
            self.record("chat-imports", {"imports": data, "generation_ids": generation_ids})
            input("In the approved local chat, send exactly this text: " + nonce +
                  "\nAfter sending press Enter here; the driver will require an actual persisted user turn: ")
            deadline = time.monotonic() + 120
            while time.monotonic() < deadline:
                if any(r["role"] == "user" and r["generation_ids"] == generation_ids for r in turn_rows):
                    break
                page.wait_for_timeout(500)
            else:
                raise RuntimeError("no real session response carried the user turn's three generation IDs")
            self.record("chat-turn", {"generation_ids": generation_ids,
                                      "observed_turns": [r for r in turn_rows if r["generation_ids"] == generation_ids]})
            page.screenshot(path=str(self.out / "chat-sent.png"))
            self.unchanged("chat")
        finally:
            page.remove_listener("response", on_response)

    def lm2(self):
        root = self.references["agent"]
        test = LM2.split("::")[0]
        blob = self.git("agent", "rev-parse", self.expected["agent"] + ":" + test)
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
        proof = Proof(json.loads(config_path.read_text()), out)
        proof.preflight()
        proof.cli_placement()
        proof.browser_cases()
        proof.limit_refusal()
        proof.changed_file()
        proof.handle_cases()
        proof.lm2()
        proof.browser_chat()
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
