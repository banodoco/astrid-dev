#!/usr/bin/env python3
"""LM-6 installed Linux CPU witness; orchestrator only (Lead #7385979687).

Run from astrid-dev: python3 plans/79-local-media-any-size/evidence/lm6_live_proof.py
Set LM6_CONFIG to an absolute, private JSON file outside the repository. Required:
  approval: "owner-approved installed Linux CPU LM-6"
  roots: {app, agent, runtime, vibecomfy}: actual installed Git checkout paths
  cli: installed astrid console executable; agent_python: its interpreter
  runtime_pid: installed Runtime daemon PID; runtime_python: its interpreter
  runtime_endpoint: loopback HTTP origin; credential: existing credential JSON
  realm_id: expected realm; project_id: dedicated, empty, disposable project
  project_name: exact editor project label; app_origin: local installed App origin
  cdp_endpoint: local Chromium CDP origin, with the real connected App open
  scratch: private existing writable directory with enough disk for staging
  clips: three distinct, nonsparse, valid >1 GiB video files (first also CLI/drop)
  oversize: real valid video larger than this daemon's actual configured limit
  handle: distinct valid small video, for object-only import and ambiguity
  chat_cpu_approved: true only for the owner-approved no-cost local CPU agent
The installed agent checkout must contain the unchanged LM-2 test and prepared
worker environment. Python 3.11+, Python Playwright, Chromium CDP, ffprobe, ffmpeg, GNU time,
git and ss are prerequisites. Nothing is installed or started by this driver.
The operator selects the disposable project/timeline and seeks playback in the
real editor when prompted. No operator assertion substitutes for wire, revision,
catalog, source identity or playback observations. No route interception, fake
transport, synthetic sizes, private API mutation or generated product build.
The sole exception to live-only proof is the separately labeled, unchanged
LM-2 regression required by the card (#7296881263). No LM-6 closure is asserted.
"""
from __future__ import annotations

import hashlib
import http.client
import json
import mimetypes
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time
from urllib.parse import quote, urlsplit
import uuid

EXPECTED = {
    "app": "3d3fbe07163083e1b5237842da9e3e387bc8cfe2",
    "agent": "6d621e407b2753069035ccb264871198fa24d32d",
    "runtime": "d4274c6be12eda6662d64c164490edc742fdda34",
    "vibecomfy": "c6c897c24556cadf6b36b0ec2e8235bcfad3600c",
}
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
                         "expected_tuple": EXPECTED, "cases": {}}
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

    def preflight(self):
        c = self.c
        require(sys.platform == "linux" and c["approval"] == "owner-approved installed Linux CPU LM-6",
                "orchestrator and Linux CPU approval required")
        require(c["chat_cpu_approved"] is True, "owner-approved no-cost local CPU chat required")
        self.roots = {key: real_path(c["roots"][key]) for key in EXPECTED}
        identities = {}
        for key, root in self.roots.items():
            sha = checked(["git", "-C", root, "rev-parse", "HEAD"])
            require(sha == EXPECTED[key], key + " installed head differs from reservation")
            require(not checked(["git", "-C", root, "status", "--porcelain", "--untracked-files=no"]),
                    key + " has modified tracked files")
            identities[key] = {"root": str(root), "sha": sha,
                               "tree": checked(["git", "-C", root, "rev-parse", "HEAD^{tree}"])}
        self.evidence["component_identities"] = identities
        self.write()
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
        self.cli = Path(c["cli"])
        self.python = Path(c["agent_python"])
        require(self.cli.is_absolute() and self.cli.is_file() and os.access(self.cli, os.X_OK)
                and self.python.is_absolute() and self.python.is_file(), "installed CLI/interpreter required")
        # Require the actual console entry point, not python -m from a checkout
        # or a command supplied by an evidence adapter.
        launcher = self.cli.read_text()
        require(self.cli.name == "astrid" and launcher.startswith("#!" + str(self.python) + "\n")
                and "astrid" in launcher, "CLI must be the installed Agent console entry point")
        self.env = {k: v for k, v in os.environ.items()
                    if k not in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP")}
        self.env.update(ASTRID_TIMELINE_EVAL_ENDPOINT=self.endpoint,
                        ASTRID_TIMELINE_EVAL_CREDENTIAL=str(self.credential),
                        ASTRID_TIMELINE_EVAL_REALM_ID=c["realm_id"],
                        ASTRID_TIMELINE_EVAL_ACTOR_ID=credential["actor_id"],
                        CUDA_VISIBLE_DEVICES="", HIP_VISIBLE_DEVICES="",
                        PYTHONDONTWRITEBYTECODE="1")
        module = checked([self.python, "-I", "-c",
                          "import astrid; print(astrid.__file__)"], env=self.env)
        require(Path(module).resolve().is_relative_to(self.roots["agent"]),
                "installed Agent interpreter is not importing reserved checkout")
        # Bind the actual listening daemon, not a second test Runtime.
        pid = int(c["runtime_pid"])
        proc = Path("/proc") / str(pid)
        listener = checked(["ss", "-ltnp", "sport", "=", ":" + str(urlsplit(self.endpoint).port)])
        require(re.search(r"\bpid=" + str(pid) + r"[,)]", listener),
                "Runtime PID does not own the configured listener")
        argv = proc.joinpath("cmdline").read_bytes().split(b"\0")
        runtime_python = Path(c["runtime_python"])
        require(runtime_python.is_absolute() and Path(os.fsdecode(argv[0])).resolve() == runtime_python.resolve(),
                "Runtime daemon interpreter differs")
        runtime_env = dict(item.split(b"=", 1) for item in proc.joinpath("environ").read_bytes().split(b"\0") if b"=" in item)
        require(not runtime_env.get(b"PYTHONPATH") and not runtime_env.get(b"PYTHONHOME"),
                "Runtime source override prevents installed identity verification")
        runtime_module = checked([runtime_python, "-I", "-c",
                                  "import runtime_protocol; print(runtime_protocol.__file__)"], env=self.env)
        require(Path(runtime_module).resolve().is_relative_to(self.roots["runtime"]),
                "installed Runtime interpreter is not importing reserved checkout")
        require(proc.joinpath("cwd").resolve().is_relative_to(self.roots["runtime"])
                or any(str(self.roots["runtime"]) in os.fsdecode(arg) for arg in argv)
                or b"runtime_protocol" in argv, "Runtime daemon source binding is not established")
        self.limit = int(runtime_env.get(b"RUNTIME_MAX_OBJECT_BYTES", b"5368709120"))
        require(GIB < self.limit <= 5 * GIB, "actual Runtime limit cannot admit required witness")
        health = self.get("/v1/health")
        realm = self.get("/v1/realm")
        require(health.get("status") == "ok" and health.get("protocol") == "workspace.v1"
                and health.get("runtime_instance_id"), "Runtime health/identity missing")
        require(realm.get("id", realm.get("realm_id")) == c["realm_id"], "wrong Runtime realm")
        self.health_identity = health["runtime_instance_id"]
        require(not self.rows(self.prefix + "/timelines") and not self.catalog(),
                "project is not an empty disposable proof project")
        self.scratch = real_path(c["scratch"])
        self.work = self.scratch / self.id
        self.work.mkdir(mode=0o700)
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
        self.record("installed", {"agent_module": module, "cli": str(self.cli),
                                  "cli_sha256": snapshot(self.cli.resolve())["digest"],
                                  "runtime_module": runtime_module, "runtime_pid": pid,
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
        require(phrase in error and "runtime" in error, "CLI refusal does not name Runtime and actual byte limit")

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
                            require(current is not None and current < offset, "missed second hash window")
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
                require(observed, "could not observe real first/second CLI hashing passes")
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
            require(build.get("app") == EXPECTED["app"] and build.get("release") == 16,
                    "served App build is not the reserved R16 Git identity")
            self.record("browser-build", {"build": build, "browser_version": browser.version, "origin": self.app})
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
        root = self.roots["agent"]
        test = LM2.split("::")[0]
        blob = checked(["git", "-C", root, "rev-parse", "HEAD:" + test])
        require(not checked(["git", "-C", root, "status", "--porcelain", "--", test]),
                "unchanged LM-2 absolute RSS test required")
        result = command(["bash", "scripts/worker-env/agent-pytest.sh", "-s", LM2], cwd=root, env=self.env)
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
            proof.evidence.update(status="BLOCKED", failure=message)
            proof.write()
        else:
            (out / "receipt.json").write_text(json.dumps({"status": "BLOCKED", "failure": message}) + "\n")
        print("LM-6 BLOCKED:", message, "evidence:", out, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
