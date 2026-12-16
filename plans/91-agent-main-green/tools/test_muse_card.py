"""Tests for muse_card.py, card_prompt.py, card.schema.json and new_worktree.sh.

A fake `muse` on PATH stands in for the real one (no Muse/Meta call is ever made); one smoke test runs the real
`muse exec --provider echo` (offline) when muse is installed.

Run: python3 -I test_muse_card.py   (from anywhere)
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import card_prompt  # noqa: E402

MUSE_CARD = HERE / "muse_card.py"
NEW_WT = HERE / "new_worktree.sh"
FAKE_KEY = "sk-fake-test-key-0123456789abcdef"
PLAN_BRANCH = "release/18/plan-91"
REAL_MUSE = shutil.which("muse")

CARD = {
    "card": "AG-T1",
    "goal": "The fake client accepts the timeout= the SDK passes.",
    "kind": "stale-test",
    "cause": "lambda endpoint, credential: at tests/editing_conformance/test_native_batch_ingress.py:97 lacks **kwargs.",
    "ids": ["tests/editing_conformance/test_native_batch_ingress.py::test_one[a b]",
            {"id": "tests/core/test_lane.py::test_two", "job": "lanes"}],
    "scope": ["tests/editing_conformance/test_native_batch_ingress.py"],
    "source": "astrid/sdk/workspace_client.py:236-238 passes timeout= since PR #700",
    "evidence": "E   TypeError: <lambda>() got an unexpected keyword argument 'timeout'",
}

FAKE_MUSE = r'''#!/usr/bin/env python3
import json, os, signal, subprocess, sys, time
from pathlib import Path
MODE = __MODE__
LOG = Path(__LOG__)
args = sys.argv[1:]
stdin = sys.stdin.read() if "--api-key-stdin" in args else ""
home = Path(os.environ.get("HOME", "/nonexistent"))
rec = {"argv": sys.argv, "env": dict(os.environ), "cwd": os.getcwd(), "stdin": stdin,
       "home_listing": sorted(os.listdir(home)) if home.is_dir() else None}
def ev(pt, payload):
    print(json.dumps({"payload_type": pt, "payload": payload}), flush=True)
def done(text):
    ev("run.usage", {"completed_calls": 3})
    ev("run.terminal.completed", {"terminal": "completed", "reason": None, "text": text})
ev("task.lifecycle.proposed", {})
if MODE == "ok":
    Path("fixed.txt").write_text("fixed\n")
    Path("README").write_text("changed\n")
    done("Changed: fixed.txt\nIds now passing: all\n")
elif MODE == "sleep":
    signal.signal(signal.SIGTERM, signal.SIG_IGN)          # forces the SIGKILL fallback
    child = subprocess.Popen(["sleep", "300"])               # a grandchild, like pytest under a shell
    rec["grandchild"] = child.pid
    LOG.write_text(json.dumps(rec))
    time.sleep(300)
elif MODE == "push":
    Path("pushed.txt").write_text("x\n")
    subprocess.run(["git", "add", "-A"])
    c = subprocess.run(["git", "-c", "user.name=w", "-c", "user.email=w@x.invalid", "commit", "-qm", "w"])
    url = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    rec["push_rc"] = [subprocess.run(["git", "push", "origin", "HEAD:refs/heads/task/91/AG-T1"]).returncode,
                      subprocess.run(["git", "push", url, "HEAD:refs/heads/task/91/AG-T1"]).returncode,
                      subprocess.run(["git", "push", "file://" + url, "HEAD:refs/heads/task/91/AG-T1"]).returncode]
    done("tried to push\n")
elif MODE == "fail":
    ev("run.terminal.failed", {"terminal": "failed", "reason": "provider_error"})
    LOG.write_text(json.dumps(rec)); sys.exit(3)
elif MODE == "leak":
    sys.stderr.write("debug key=" + stdin.strip() + "\n")
    done("my key is " + stdin.strip() + "\n")
elif MODE == "edit_diag":
    Path("README").write_text("edited\n")
    done("Cause: x\n")
elif MODE == "noop":
    done("Cause: the fixture lacks **kwargs.\nKind: stale-test\n")
LOG.write_text(json.dumps(rec))
'''


def sh(*args, cwd=None, env=None, check=True):
    return subprocess.run(args, cwd=cwd, env=env, check=check, capture_output=True, text=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="muse-card-test-"))
        self.hosthome = self.tmp / "hosthome"
        (self.hosthome / ".claude" / "skills" / "personal").mkdir(parents=True)
        (self.hosthome / ".claude" / "skills" / "personal" / "SKILL.md").write_text("personal skill\n")
        (self.hosthome / ".config" / "gh").mkdir(parents=True)
        (self.hosthome / ".gitconfig").write_text("[user]\n\tname = Runner\n\temail = runner@example.invalid\n")
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(HOME=str(self.hosthome), META_API_KEY=FAKE_KEY, GH_TOKEN="ghp_fake_token_value",
                        ANTHROPIC_API_KEY="anthropic-fake", MODAL_PROXY_TOKEN="modal-fake")
        # remote (bare) with the plan branch; a source clone that the base symlink points at
        self.remote = self.tmp / "remote.git"
        sh("git", "init", "-q", "--bare", "-b", "main", str(self.remote), env=self.env)
        seed = self.tmp / "seed"
        sh("git", "init", "-q", "-b", "main", str(seed), env=self.env)
        (seed / "README").write_text("base\n")
        sh("git", "add", "-A", cwd=seed, env=self.env)
        sh("git", "commit", "-qm", "base", cwd=seed, env=self.env)
        sh("git", "push", "-q", str(self.remote), f"HEAD:refs/heads/{PLAN_BRANCH}", cwd=seed, env=self.env)
        self.src = self.tmp / "src"
        sh("git", "clone", "-q", "--no-local", str(self.remote), str(self.src), env=self.env)
        self.base_clone = self.tmp / "ember" / "base" / "astrid-agent"
        self.env.update(AG_BASE_CLONE=str(self.base_clone), AG_SOURCE_CLONE=str(self.src),
                        AG_WT_ROOT=str(self.tmp / "wt"))
        self.bin = self.tmp / "bin"
        self.bin.mkdir()

    def tearDown(self):
        subprocess.run(["chmod", "-R", "u+w", str(self.tmp)], capture_output=True)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def new_wt(self, card="AG-T1", *extra):
        r = sh("bash", str(NEW_WT), card, *extra, env=self.env, check=False)
        return r

    def fake(self, mode):
        log = self.tmp / f"fake-{mode}.json"
        path = self.bin / "muse"
        path.write_text(FAKE_MUSE.replace("__MODE__", repr(mode)).replace("__LOG__", repr(str(log))))
        path.chmod(0o755)
        self.env["PATH"] = f"{self.bin}:{os.environ['PATH']}"
        return log

    def card_file(self, **over):
        card = {**CARD, **over}
        p = self.tmp / f"card-{len(list(self.tmp.glob('card-*')))}.json"
        p.write_text(json.dumps(card))
        return p

    def run_card(self, wt, *extra, card=None, attempt=1, out=None, timeout=60):
        out = out or self.tmp / "runs" / f"a{attempt}-{time.monotonic_ns()}"
        cmd = [sys.executable, "-I", str(MUSE_CARD), "--card", str(card or self.card_file()), "--worktree", str(wt),
               "--attempt", str(attempt), "--out", str(out), "--cache-dir", str(self.tmp / "ember" / "cache"),
               *extra]
        r = subprocess.run(cmd, env=self.env, capture_output=True, text=True, timeout=timeout)
        res = json.loads((out / "result.json").read_text()) if (out / "result.json").exists() else None
        return r, res, out


class NewWorktree(Base):
    def test_creates_task_branch_from_plan_branch_and_symlinks_base(self):
        r = self.new_wt()
        self.assertEqual(r.returncode, 0, r.stderr)
        wt, sha = r.stdout.split()[-2:]
        self.assertTrue(self.base_clone.is_symlink())
        self.assertEqual(os.readlink(self.base_clone), str(self.src))
        self.assertEqual(sh("git", "branch", "--show-current", cwd=wt).stdout.strip(), "task/91/AG-T1")
        self.assertEqual(sha, sh("git", "rev-parse", f"refs/heads/{PLAN_BRANCH}", cwd=self.remote).stdout.strip())
        self.assertEqual(Path(wt), self.tmp / "wt" / "91-AG-T1")

    def test_refuses_existing_branch_unless_keep_old(self):
        self.assertEqual(self.new_wt().returncode, 0)
        sh("git", "worktree", "remove", "--force", str(self.tmp / "wt" / "91-AG-T1"), cwd=self.src)
        r = self.new_wt()
        self.assertEqual(r.returncode, 3)
        self.assertIn("exists", r.stderr)
        r = self.new_wt("AG-T1", "--keep-old")
        self.assertEqual(r.returncode, 0, r.stderr)
        branches = sh("git", "branch", "--list", "attempts/91/AG-T1/*", cwd=self.src).stdout
        self.assertIn("attempts/91/AG-T1/", branches)

    def test_rejects_bad_card_id(self):
        self.assertEqual(self.new_wt("../evil").returncode, 2)


class MuseCard(Base):
    def setUp(self):
        super().setUp()
        r = self.new_wt()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.wt = Path(r.stdout.split()[-2])
        self.base_sha = r.stdout.split()[-1]

    def remote_has_task_branch(self):
        return bool(sh("git", "for-each-ref", "refs/heads/task", cwd=self.remote).stdout.strip())

    def test_success_commits_locally_and_writes_result(self):
        log = self.fake("ok")
        r, res, out = self.run_card(self.wt)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for k in ("card", "attempt", "route", "exit", "timed_out", "commit", "started", "ended"):
            self.assertIn(k, res)
        self.assertEqual((res["card"], res["attempt"], res["route"], res["exit"], res["timed_out"], res["status"]),
                         ("AG-T1", 1, "N", 0, False, "DONE"))
        head = sh("git", "rev-parse", "HEAD", cwd=self.wt).stdout.strip()
        self.assertEqual(res["commit"], head)
        self.assertNotEqual(head, self.base_sha)
        self.assertEqual(sh("git", "log", "-1", "--format=%s", cwd=self.wt).stdout.strip(),
                         "task/91/AG-T1: attempt 1 (muse)")
        self.assertEqual(sorted(res["changed_files"]), ["README", "fixed.txt"])
        self.assertEqual(sh("git", "status", "--porcelain", cwd=self.wt).stdout, "")
        self.assertFalse(self.remote_has_task_branch())
        self.assertFalse(res["pushed"])
        self.assertIn("Changed: fixed.txt", (out / "final.md").read_text())
        self.assertEqual(res["steps"], 3)
        self.assertGreater(len((out / "events.jsonl").read_text().splitlines()), 1)
        rec = json.loads(log.read_text())
        argv = rec["argv"][1:]
        for flag in ("exec", "--json", "--contributor-mode", "--api-key-stdin", "--prompt-file", "--yolo"):
            self.assertIn(flag, argv)
        self.assertEqual(argv[argv.index("--model") + 1], "muse-ember-1.1")
        self.assertEqual(argv[argv.index("--contributor-mode") + 1], "off")
        self.assertEqual(rec["cwd"], str(self.wt))
        prompt = Path(argv[argv.index("--prompt-file") + 1]).read_text()
        self.assertIn("test_native_batch_ingress.py::test_one[a b]", prompt)

    def test_clean_home_minimal_env_and_key_only_on_stdin(self):
        venv_py = Path(str(self.wt) + ".env") / "venv" / "bin" / "python"
        venv_py.parent.mkdir(parents=True)
        venv_py.write_text("")
        log = self.fake("ok")
        r, res, out = self.run_card(self.wt)
        self.assertEqual(r.returncode, 0, r.stderr)
        rec = json.loads(log.read_text())
        env = rec["env"]
        self.assertEqual(rec["stdin"], FAKE_KEY + "\n")
        self.assertNotIn(FAKE_KEY, json.dumps(rec["argv"]))
        self.assertNotIn(FAKE_KEY, json.dumps(env))
        for k in ("META_API_KEY", "GH_TOKEN", "ANTHROPIC_API_KEY", "MODAL_PROXY_TOKEN"):
            self.assertNotIn(k, env)
        self.assertFalse([k for k in env if any(w in k for w in ("TOKEN", "SECRET")) or k.endswith("_KEY")])
        self.assertEqual(Path(env["HOME"]), out / "home")
        self.assertEqual(rec["home_listing"], [])                       # fresh and empty at start
        self.assertEqual(env["XDG_CONFIG_HOME"], str(out / "home" / ".config"))
        self.assertNotEqual(env["HOME"], str(self.hosthome))
        self.assertTrue(env["UV_CACHE_DIR"].endswith("ember/cache/uv"))
        self.assertEqual(env["LANG"], os.environ.get("LANG", "C.UTF-8"))
        self.assertTrue(env["PATH"].startswith(str(venv_py.parent) + ":"))
        self.assertEqual(env["VIRTUAL_ENV"], str(venv_py.parent.parent))
        self.assertFalse((out / "home").exists())                       # removed after the run
        for f in out.rglob("*"):
            if f.is_file():
                self.assertNotIn(FAKE_KEY, f.read_text(errors="replace"), f)
        self.assertNotIn(FAKE_KEY, r.stdout + r.stderr)

    def test_key_echoed_by_worker_is_redacted(self):
        self.fake("leak")
        r, res, out = self.run_card(self.wt)
        self.assertTrue(res.get("key_redacted_from_output"))
        for f in out.rglob("*"):
            if f.is_file():
                self.assertNotIn(FAKE_KEY, f.read_text(errors="replace"), f)
        self.assertIn("[REDACTED]", (out / "final.md").read_text())
        self.assertNotIn(FAKE_KEY, r.stdout + r.stderr)

    def test_timeout_kills_the_whole_process_group(self):
        log = self.fake("sleep")
        t0 = time.monotonic()
        r, res, out = self.run_card(self.wt, "--timeout-min", "0.05", timeout=120)
        elapsed = time.monotonic() - t0
        self.assertLess(elapsed, 60)
        self.assertEqual(r.returncode, 1)
        self.assertTrue(res["timed_out"])
        self.assertEqual(res["status"], "TIMEOUT")
        self.assertIsNone(res["commit"])
        grandchild = json.loads(log.read_text())["grandchild"]
        time.sleep(0.2)
        alive = Path(f"/proc/{grandchild}").exists() and \
            "Z" not in (Path(f"/proc/{grandchild}/stat").read_text().split()[2:3] or ["Z"])
        self.assertFalse(alive, "the grandchild survived the timeout")

    def test_worker_push_is_blocked_and_runner_never_pushes(self):
        log = self.fake("push")
        r, res, out = self.run_card(self.wt)
        rec = json.loads(log.read_text())
        self.assertTrue(all(rc != 0 for rc in rec["push_rc"]), rec["push_rc"])
        self.assertFalse(self.remote_has_task_branch())
        self.assertFalse(res["pushed"])
        self.assertEqual(res["remote_branch_sha"], "")
        self.assertEqual(res["status"], "DONE")
        self.assertEqual(res["worker_commits"], 1)
        self.assertEqual(res["commit"], sh("git", "rev-parse", "HEAD", cwd=self.wt).stdout.strip())

    def test_runner_source_has_no_push(self):
        src = MUSE_CARD.read_text()
        self.assertNotRegex(src, r'"push"|\'push\'|gh api|gh issue|workflow run')

    def test_refuses_at_and_after_the_cutoff(self):
        log = self.fake("ok")
        for now in ("2026-12-16T07:14:00Z", "2026-12-16T09:00:00Z", "2027-01-01T00:00:00Z"):
            r, res, out = self.run_card(self.wt, "--now", now)
            self.assertEqual(r.returncode, 2, now)
            self.assertEqual(res["status"], "REFUSED_CUTOFF")
            self.assertFalse(log.exists(), "muse ran after the cutoff")
        self.assertEqual(sh("git", "rev-parse", "HEAD", cwd=self.wt).stdout.strip(), self.base_sha)

    def test_just_before_cutoff_runs_with_deadline_clamped_to_window_end(self):
        self.fake("ok")
        r, res, out = self.run_card(self.wt, "--now", "2026-12-16T07:13:30Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(res["deadline"], "2026-12-16T07:59:00Z")

    def test_refuses_without_key(self):
        log = self.fake("ok")
        del self.env["META_API_KEY"]
        r, res, out = self.run_card(self.wt)
        self.assertEqual((r.returncode, res["status"]), (2, "REFUSED_KEY"))
        self.assertFalse(log.exists())

    def test_refuses_wrong_branch_or_dirty_tree(self):
        log = self.fake("ok")
        (self.wt / "stray.txt").write_text("x")
        r, res, _ = self.run_card(self.wt)
        self.assertEqual((r.returncode, res["status"]), (2, "REFUSED_WORKTREE"))
        (self.wt / "stray.txt").unlink()
        sh("git", "switch", "-q", "-c", "other", cwd=self.wt)
        r, res, _ = self.run_card(self.wt)
        self.assertEqual((r.returncode, res["status"]), (2, "REFUSED_WORKTREE"))
        self.assertFalse(log.exists())

    def test_refuses_reused_out_dir(self):
        self.fake("ok")
        out = self.tmp / "runs" / "same"
        r, res, _ = self.run_card(self.wt, out=out)
        self.assertEqual(r.returncode, 0)
        r2, _, _ = self.run_card(self.wt, out=out)
        self.assertEqual(r2.returncode, 2)

    def test_terminal_failure_is_failed(self):
        self.fake("fail")
        r, res, out = self.run_card(self.wt)
        self.assertEqual((r.returncode, res["status"], res["exit"], res["terminal"]), (1, "FAILED", 3, "failed"))

    def test_diagnosis_card_never_commits(self):
        self.fake("edit_diag")
        card = self.card_file(mode="diagnose", kind="unknown")
        r, res, out = self.run_card(self.wt, card=card)
        self.assertEqual(res["status"], "DIRTY")
        self.assertIsNone(res["commit"])
        self.assertEqual(sh("git", "rev-parse", "HEAD", cwd=self.wt).stdout.strip(), self.base_sha)
        self.assertEqual(res["dirty_files"], ["README"])

    def test_diagnosis_card_clean_is_done(self):
        self.fake("noop")
        r, res, out = self.run_card(self.wt, card=self.card_file(mode="diagnose", kind="unknown"))
        self.assertEqual((r.returncode, res["status"]), (0, "DONE"))
        self.assertIn("Kind: stale-test", (out / "final.md").read_text())

    @unittest.skipUnless(REAL_MUSE, "muse not installed")
    def test_smoke_real_muse_echo_provider(self):
        """The real muse binary, offline echo provider: no key, no network, no model call."""
        env = dict(self.env)
        env.pop("META_API_KEY", None)
        env["PATH"] = os.environ["PATH"]
        self.env = env
        r, res, out = self.run_card(self.wt, "--provider", "echo", "--timeout-min", "2", timeout=300)
        self.assertEqual(res["exit"], 0, (out / "stderr.txt").read_text())
        self.assertEqual(res["terminal"], "completed")
        self.assertFalse(res["timed_out"])
        self.assertEqual(res["status"], "NO_CHANGE")                   # echo edits nothing
        self.assertTrue((out / "final.md").read_text().startswith("echo: # Plan 91, card AG-T1"))
        self.assertNotIn("--api-key-stdin", res["argv"])
        self.assertFalse((out / "home").exists())


class Prompt(unittest.TestCase):
    def test_fix_prompt_carries_everything(self):
        p = card_prompt.build_prompt(CARD, worktree="/w/91-AG-T1", attempt=1)
        tasks = (HERE.parent / "tasks.md").read_text()
        triage = card_prompt.section(tasks, "Triage rules")
        self.assertIn(triage, p)                                      # verbatim
        self.assertIn("Nothing is added to a skip list, a deselect list or a baseline that only grows.", p)
        self.assertIn("| D5 |", p)
        self.assertIn(CARD["goal"], p)
        self.assertIn(CARD["cause"], p)
        self.assertIn(CARD["source"], p)
        self.assertIn("bash scripts/worker-env/agent-setup.sh", p)
        self.assertIn("bash scripts/worker-env/agent-pytest.sh -v -rA "
                      "'tests/editing_conformance/test_native_batch_ingress.py::test_one[a b]'   # ci ids", p)
        self.assertIn("agent-pytest.sh -v -rA -m 'integration and not opt_in and not app_checkout' "
                      "tests/core/test_lane.py::test_two   # lanes ids", p)
        self.assertIn("`tests/editing_conformance/test_native_batch_ingress.py`", p)
        self.assertIn("Never push", p)
        self.assertIn("task/91/AG-T1: attempt 1 (muse)", p)
        for section in ("Changed:", "Why:", "Ids now passing:", "Still failing:", "Proof:"):
            self.assertIn(section, p)
        self.assertNotIn("-q -rA", p)
        self.assertNotIn("$", p.replace("$TMPDIR", ""))  # no unfilled template fields

    def test_diagnose_prompt(self):
        p = card_prompt.build_prompt({**CARD, "mode": "diagnose", "kind": "unknown"}, worktree="/w", attempt=1)
        self.assertIn("read-only diagnosis card", p)
        for section in ("Cause:", "Kind:", "Evidence:", "Proposed fix:"):
            self.assertIn(section, p)
        self.assertNotIn("the runner\n  commits them", p)
        self.assertIn("$TMPDIR", p)

    def test_prior_verdict_is_included(self):
        prior = {"verdict": "FAIL", "code": "HIDING:skip", "hint": "reject-and-review",
                 "details": {"attempt": 1, "findings": [{"code": "HIDING", "file": "tests/x.py", "line": 4,
                                                         "why": "added skip"}],
                             "ids": {"tests/x.py::t": {"base": ["failed"], "head": ["failed"]}}}}
        p = card_prompt.build_prompt(CARD, worktree="/w", attempt=2, priors=[prior])
        self.assertIn("Earlier attempts on this card", p)
        self.assertIn("HIDING:skip", p)
        self.assertIn("tests/x.py:4 added skip", p)
        self.assertIn("still red on head: tests/x.py::t", p)
        self.assertIn("attempt 2", p)


class Schema(unittest.TestCase):
    def test_schema_is_json_and_matches_validator_fields(self):
        schema = json.loads((HERE / "card.schema.json").read_text())
        self.assertEqual(set(schema["required"]), {"card", "goal", "kind", "cause", "ids", "scope"})
        self.assertEqual(schema["properties"]["kind"]["enum"], list(card_prompt.KINDS))
        self.assertEqual(schema["properties"]["mode"]["enum"], list(card_prompt.MODES))
        try:
            import jsonschema  # optional
        except ImportError:
            return
        jsonschema.validate(CARD, schema)
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate({k: v for k, v in CARD.items() if k != "source"}, schema)

    def test_validator_rejects_bad_cards(self):
        card_prompt.validate_card(CARD)
        bad = [
            {k: v for k, v in CARD.items() if k != "ids"},
            {**CARD, "ids": []},
            {**CARD, "kind": "whatever"},
            {**CARD, "mode": "edit"},
            {**CARD, "card": "../x"},
            {**CARD, "scope": []},
            {**CARD, "surprise": 1},
            {k: v for k, v in CARD.items() if k != "source"},          # stale-test fix needs a source
            {**CARD, "ids": [{"id": "t.py::x", "job": "nightly"}]},
        ]
        for card in bad:
            with self.assertRaises(card_prompt.CardError, msg=json.dumps(card)[:120]):
                card_prompt.validate_card(card)
        card_prompt.validate_card({**{k: v for k, v in CARD.items() if k != "source"}, "mode": "diagnose"})


if __name__ == "__main__":
    unittest.main()
