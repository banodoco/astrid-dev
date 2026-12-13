#!/usr/bin/env python3
"""Run ONE route-N (Muse) attempt on one Plan 91 card, locally. Never pushes, posts or dispatches.

    python3 -I muse_card.py --card card.json --worktree /home/user/wt/91-AG-A10 --attempt 1 \
        --out ~/ember/runs/AG-A10/a1 [--timeout-min 60] [--max-steps 80] [--prior verdict.json ...]

What it does:
  1. Refuses to start at or after 2026-12-16T07:14:00Z (the last Muse start), and clamps the wall deadline to the
     window's end, 07:59:00Z. Refuses a worktree that is not clean on branch task/91/<card>, or a missing key.
  2. Builds the prompt from the card (card_prompt.py) into <out>/prompt.md.
  3. Runs `muse exec --json --model muse-ember-1.1 --contributor-mode off --api-key-stdin --prompt-file ...` in the
     worktree, in its own process group, with HOME and XDG_* pointing at a fresh empty <out>/home and a minimal env
     (PATH with the worktree venv first if there is one, LANG, proxy and CA variables, UV_CACHE_DIR and PIP_CACHE_DIR
     under ~/ember/cache). META_API_KEY is read from this process's env and written to muse's stdin only; it is never
     in argv or the child's env, and is redacted from every saved file. Git pushes from the child are rewritten to
     an unusable URL.
  4. Enforces the wall timeout: SIGTERM then SIGKILL to the whole process group (pytest grandchildren included).
  5. Saves <out>/events.jsonl, <out>/stderr.txt and the final message <out>/final.md, then deletes <out>/home.
  6. Commits the worktree's changes on task/91/<card> as "task/91/<card>: attempt <n> (muse)" (fix cards only;
     a diagnosis card must leave the tree unchanged). NEVER pushes.
  7. Writes <out>/result.json {card, attempt, route: "N", exit, timed_out, commit, started, ended, status, ...} and
     prints it. Exit 0 when status is DONE, 1 for any other finished attempt, 2 when it refused to start.

Status: DONE (muse finished and, for a fix card, left a commit; for a diagnosis card, left the tree unchanged),
NO_CHANGE (fix card, nothing changed), FAILED (muse exit != 0 or run.terminal.failed), TIMEOUT, DIRTY (diagnosis
card edited files; not committed), BRANCH_CHANGED (worker left task/91/<card>; nothing committed), PUSHED (the
remote holds this attempt's commit: report to the Lead), REFUSED_* (did not start).

--provider echo runs Muse's offline echo provider (no key, no --model, no network): the smoke test.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import card_prompt  # noqa: E402

UTC = dt.timezone.utc
LAST_START = dt.datetime(2026, 12, 16, 7, 14, tzinfo=UTC)
WINDOW_END = dt.datetime(2026, 12, 16, 7, 59, tzinfo=UTC)
MODEL = "muse-ember-1.1"
KEY_VAR = "META_API_KEY"
PASS_ENV = ("PATH", "LANG", "LC_ALL", "TZ",
            "HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY", "https_proxy", "http_proxy", "no_proxy",
            "SSL_CERT_FILE", "SSL_CERT_DIR", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE", "GIT_SSL_CAINFO",
            "NODE_EXTRA_CA_CERTS", "PIP_CERT")
SECRET_WORDS = ("KEY", "TOKEN", "SECRET", "PASSWORD", "CREDENTIAL", "AUTH")
NO_PUSH_PREFIXES = ("https://", "http://", "ssh://", "git://", "git@", "file://", "/")
KILL_GRACE = 10.0


def iso(t: dt.datetime) -> str:
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def git(wt, *args, check=True, env=None, timeout=120):
    r = subprocess.run(["git", "-C", str(wt), *args], capture_output=True, text=True, env=env, timeout=timeout)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args[:3])} failed: {r.stderr.strip()[-400:]}")
    return r.stdout.strip()


def worker_env(worktree: Path, home: Path, tmp: Path, cache: Path) -> dict:
    env = {k: os.environ[k] for k in PASS_ENV if k in os.environ}
    assert not any(w in k.upper() for k in env for w in SECRET_WORDS), "a secret-named variable in the pass list"
    env.setdefault("PATH", "/usr/local/bin:/usr/bin:/bin")
    env.setdefault("LANG", "C.UTF-8")
    venv = Path(str(worktree) + ".env") / "venv"
    if (venv / "bin" / "python").exists():
        env["PATH"] = f"{venv / 'bin'}:{env['PATH']}"
        env["VIRTUAL_ENV"] = str(venv)
    env.update(HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), XDG_DATA_HOME=str(home / ".local/share"),
               XDG_STATE_HOME=str(home / ".local/state"), XDG_CACHE_HOME=str(home / ".cache"), TMPDIR=str(tmp),
               UV_CACHE_DIR=str(cache / "uv"), PIP_CACHE_DIR=str(cache / "pip"), GIT_TERMINAL_PROMPT="0")
    # A push from inside the worker goes to an unusable URL (belt and braces: the prompt forbids it, the clean HOME
    # has no gh login, and the runner checks the remote afterwards).
    env["GIT_CONFIG_COUNT"] = str(len(NO_PUSH_PREFIXES))
    for i, prefix in enumerate(NO_PUSH_PREFIXES):
        env[f"GIT_CONFIG_KEY_{i}"] = "url.no-push-from-worker://blocked/.pushInsteadOf"
        env[f"GIT_CONFIG_VALUE_{i}"] = prefix
    return env


def muse_cmd(muse: str, provider: str, prompt: Path, worktree: Path, max_steps: int) -> list:
    cmd = [muse, "exec", "--json"]
    if provider == "meta":
        cmd += ["--provider", "meta", "--model", MODEL]
    else:
        cmd += ["--provider", provider]  # echo takes neither --model nor --api-key-stdin
    cmd += ["--contributor-mode", "off"]
    if provider == "meta":
        cmd += ["--api-key-stdin"]
    cmd += ["--prompt-file", str(prompt), "--workspace", str(worktree), "--max-model-steps", str(max_steps),
            "--yolo", "--no-foreign-personal-context", "--disable-web-tools", "--disable-request-user-input"]
    return cmd


def kill_group(pgid: int, sig) -> None:
    try:
        os.killpg(pgid, sig)
    except (ProcessLookupError, PermissionError):
        pass


def group_alive(pgid: int) -> bool:
    try:
        os.killpg(pgid, 0)
        return True
    except (ProcessLookupError, PermissionError):
        return False


def run_muse(cmd, cwd, env, stdin_text, events, stderr, deadline_s):
    """(exit code, timed_out). Kills the whole process group on timeout, and any stragglers after exit."""
    with open(events, "wb") as out, open(stderr, "wb") as err:
        proc = subprocess.Popen(cmd, cwd=str(cwd), env=env, stdin=subprocess.PIPE, stdout=out, stderr=err,
                                start_new_session=True)
        pgid = proc.pid
        timed_out = False
        try:
            try:
                if stdin_text:
                    proc.stdin.write(stdin_text.encode())
                proc.stdin.close()
            except BrokenPipeError:
                pass
            stdin_text = None
            try:
                proc.wait(timeout=max(deadline_s, 0.1))
            except subprocess.TimeoutExpired:
                timed_out = True
                kill_group(pgid, signal.SIGTERM)
                try:
                    proc.wait(timeout=KILL_GRACE)
                except subprocess.TimeoutExpired:
                    pass
        finally:
            kill_group(pgid, signal.SIGKILL)  # the group: muse, its shells, pytest and anything they left behind
            if proc.poll() is None:
                proc.wait()
            end = time.monotonic() + 5
            while group_alive(pgid) and time.monotonic() < end:
                time.sleep(0.05)
        return proc.returncode, timed_out


def parse_events(path: Path):
    """(steps, terminal, reason, final message) from muse --json events."""
    steps = proposed = 0
    terminal, reason, final, deltas = None, None, None, []
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        lines = []
    for line in lines:
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        pt = e.get("payload_type", "")
        p = e.get("payload") or {}
        if pt == "run.usage":
            steps = max(steps, int(p.get("completed_calls") or p.get("calls") or 0))
        elif pt == "task.lifecycle.proposed":
            proposed += 1
        elif pt == "run.output.delta" and isinstance(p.get("text"), str):
            deltas.append(p["text"])
        elif pt.startswith("run.terminal."):
            terminal = p.get("terminal") or pt.split(".")[-1]
            reason = p.get("reason")
            if isinstance(p.get("text"), str):
                final = p["text"]
    return steps or proposed, terminal, reason, final if final is not None else "".join(deltas)


def redact(paths, secret: str) -> bool:
    found = False
    if not secret:
        return False
    for p in paths:
        try:
            data = Path(p).read_bytes()
        except OSError:
            continue
        if secret.encode() in data:
            found = True
            Path(p).write_bytes(data.replace(secret.encode(), b"[REDACTED]"))
    return found


def remote_branch(wt, branch) -> str | None:
    """The remote's sha for the task branch, '' when it has none, None when the check could not run."""
    try:
        r = subprocess.run(["git", "-C", str(wt), "ls-remote", "--heads", "origin", f"refs/heads/{branch}"],
                           capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return None
    if r.returncode:
        return None
    return r.stdout.split()[0] if r.stdout.strip() else ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--card", required=True, help="card JSON (card.schema.json)")
    ap.add_argument("--worktree", required=True, help="astrid-agent worktree on task/91/<card> (new_worktree.sh)")
    ap.add_argument("--attempt", type=int, required=True)
    ap.add_argument("--out", required=True, help="attempt directory (created; must not hold a result.json)")
    ap.add_argument("--timeout-min", type=float, default=60.0)
    ap.add_argument("--max-steps", type=int, default=None, help="muse --max-model-steps (default: card or 80)")
    ap.add_argument("--prior", action="append", default=[], help="verifier verdict JSON of an earlier attempt")
    ap.add_argument("--provider", choices=("meta", "echo"), default="meta", help="echo = offline smoke test")
    ap.add_argument("--muse", default="muse", help="muse binary (default: muse on PATH)")
    ap.add_argument("--cache-dir", default=str(Path.home() / "ember" / "cache"))
    ap.add_argument("--keep-home", action="store_true", help="keep <out>/home (muse session logs) after the run")
    ap.add_argument("--now", help=argparse.SUPPRESS)  # tests: pretend the clock reads this (ISO 8601, UTC)
    a = ap.parse_args(argv)

    now = dt.datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else dt.datetime.now(UTC)
    out = Path(a.out).resolve()
    wt = Path(a.worktree).resolve()
    result = {"card": None, "attempt": a.attempt, "route": "N", "exit": None, "timed_out": False, "commit": None,
              "started": None, "ended": None, "status": None, "provider": a.provider,
              "model": MODEL if a.provider == "meta" else None, "pushed": False}

    def refuse(status, why):
        result.update(status=status, reason=why)
        try:
            out.mkdir(parents=True, exist_ok=True)
            if not (out / "result.json").exists():
                (out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
        except OSError:
            pass
        print(json.dumps(result, indent=2))
        print(f"muse_card: refused: {why}", file=sys.stderr)
        return 2

    if now >= LAST_START:
        return refuse("REFUSED_CUTOFF", f"no Muse attempt starts at or after {iso(LAST_START)} (now {iso(now)})")
    try:
        card = card_prompt.load_card(a.card)
    except card_prompt.CardError as e:
        return refuse("REFUSED_CARD", str(e))
    result["card"] = card["card"]
    if a.attempt < 1:
        return refuse("REFUSED_INPUT", "--attempt must be >= 1")
    if a.timeout_min <= 0:
        return refuse("REFUSED_INPUT", "--timeout-min must be > 0")
    if (out / "result.json").exists():
        return refuse("REFUSED_INPUT", f"{out} already holds a result.json; use a fresh --out per attempt")
    branch = f"task/91/{card['card']}"
    try:
        if git(wt, "rev-parse", "--show-toplevel") != str(wt):
            return refuse("REFUSED_WORKTREE", f"{wt} is not the top of a git checkout")
        if git(wt, "branch", "--show-current") != branch:
            return refuse("REFUSED_WORKTREE", f"{wt} is not on {branch}")
        if git(wt, "status", "--porcelain", "--untracked-files=all"):
            return refuse("REFUSED_WORKTREE", f"{wt} has uncommitted changes")
        start_sha = git(wt, "rev-parse", "HEAD")
    except (RuntimeError, OSError) as e:
        return refuse("REFUSED_WORKTREE", str(e))
    key = os.environ.get(KEY_VAR, "") if a.provider == "meta" else ""
    if a.provider == "meta" and not key:
        return refuse("REFUSED_KEY", f"{KEY_VAR} is not set")
    muse = shutil.which(a.muse)
    if not muse:
        return refuse("REFUSED_INPUT", f"muse binary not found: {a.muse}")

    out.mkdir(parents=True, exist_ok=True)
    home, tmp = out / "home", out / "tmp"
    if home.exists():
        shutil.rmtree(home)
    home.mkdir()
    tmp.mkdir(exist_ok=True)
    prompt, events, stderr, final_md = out / "prompt.md", out / "events.jsonl", out / "stderr.txt", out / "final.md"
    priors = []
    for p in a.prior:
        try:
            priors.append(json.loads(Path(p).read_text()))
        except (OSError, json.JSONDecodeError) as e:
            return refuse("REFUSED_INPUT", f"cannot read --prior {p}: {e}")
    prompt.write_text(card_prompt.build_prompt(card, worktree=str(wt), attempt=a.attempt, priors=priors))
    max_steps = a.max_steps or card.get("max_steps") or 80
    cmd = muse_cmd(muse, a.provider, prompt, wt, max_steps)
    env = worker_env(wt, home, tmp, Path(a.cache_dir).expanduser())
    deadline = min(now + dt.timedelta(minutes=a.timeout_min), WINDOW_END)
    result.update(card=card["card"], branch=branch, base=start_sha, mode=card.get("mode", "fix"),
                  max_steps=max_steps, deadline=iso(deadline), started=iso(now), argv=cmd,
                  prompt=str(prompt), events=str(events), stderr=str(stderr), final_message=str(final_md))
    (out / "result.json.partial").write_text(json.dumps(result, indent=2) + "\n")

    remote_before = remote_branch(wt, branch)
    result["remote_branch_sha_before"] = remote_before
    t0 = time.monotonic()
    code, timed_out = run_muse(cmd, wt, env, (key + "\n") if key else "", events, stderr,
                               (deadline - now).total_seconds())
    ended = now + dt.timedelta(seconds=time.monotonic() - t0) if a.now else dt.datetime.now(UTC)
    if not a.keep_home:
        shutil.rmtree(home, ignore_errors=True)
    shutil.rmtree(tmp, ignore_errors=True)
    steps, terminal, reason, final = parse_events(events)
    final_md.write_text(final or "")
    kept = [p for p in home.rglob("*") if p.is_file()] if home.exists() else []
    leaked = redact([events, stderr, final_md, *kept], key)
    key = ""
    result.update(exit=code, timed_out=timed_out, ended=iso(ended), steps=steps, terminal=terminal,
                  terminal_reason=reason, elapsed_s=round(time.monotonic() - t0, 1))
    if leaked:
        result["key_redacted_from_output"] = True

    # ---- commit (never push)
    status = None
    try:
        now_branch = git(wt, "branch", "--show-current")
        if now_branch != branch:
            status = "BRANCH_CHANGED"
            result["worker_branch"] = now_branch
        else:
            head = git(wt, "rev-parse", "HEAD")
            result["worker_commits"] = int(git(wt, "rev-list", "--count", f"{start_sha}..{head}") or 0)
            dirty = git(wt, "status", "--porcelain", "--untracked-files=all")
            if card.get("mode", "fix") == "diagnose":
                if dirty or head != start_sha:
                    status = "DIRTY"
                    result["dirty_files"] = sorted(set(
                        git(wt, "diff", "--name-only", start_sha).splitlines() +
                        git(wt, "ls-files", "--others", "--exclude-standard").splitlines()))
            elif dirty:
                git(wt, "add", "-A")
                git(wt, "-c", "core.hooksPath=/dev/null", "commit", "-q", "--no-verify", "-m",
                    f"{branch}: attempt {a.attempt} (muse)")
            head = git(wt, "rev-parse", "HEAD")
            if head != start_sha and card.get("mode", "fix") == "fix":
                result["commit"] = head
                result["changed_files"] = git(wt, "diff", "--name-only", start_sha, head).splitlines()
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as e:
        status = "FAILED"
        result["commit_error"] = str(e)
    remote = remote_branch(wt, branch)
    result["remote_branch_sha"] = remote
    if remote is not None and remote_before is not None and remote != remote_before:
        result["pushed"] = True  # the runner never pushes: something in the worker did
        status = "PUSHED"
    if status is None:
        if timed_out:
            status = "TIMEOUT"
        elif code != 0 or terminal == "failed":
            status = "FAILED"
        elif card.get("mode", "fix") == "fix" and not result["commit"]:
            status = "NO_CHANGE"
        else:
            status = "DONE"
    result["status"] = status
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    (out / "result.json.partial").unlink(missing_ok=True)
    print(json.dumps(result, indent=2))
    return 0 if status == "DONE" else 1


if __name__ == "__main__":
    sys.exit(main())
