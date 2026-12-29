#!/usr/bin/env python3
"""Who is where on a release's coordination boards, and a session's own mailbox.

`roster` and `health` only read. `whoami`, `post` and `inbox` are opt-in helpers for a session
with a shell: a saved identity builds the mailbox header, so it cannot drift by hand.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import uuid
from datetime import datetime, timezone
from pathlib import Path

import gh_cache
from contribution_api import request
from records import is_lane_brief, lane_brief, source_repository
from workspace import ROOT, get_workspace, pin_notice

QUIET_HOURS, STALE_HOURS = 2, 24
ROW = re.compile(r"^\|[^|]*\|\s*`([^`<>]+)`\s*\|(.*)\|\s*$")
SESSION = re.compile(r"session_[A-Za-z0-9]+")
FROM = re.compile(r"^from_session:\s*(\S+)", re.M)
ANNOUNCE = re.compile(r"^session:\s*(session_[A-Za-z0-9]+)", re.M)
COMMENT_URL = re.compile(
    r"\Ahttps://github\.com/(?P<repo>[^/\s]+/[^/\s]+)/issues/(?P<number>[1-9][0-9]*)#issuecomment-(?P<comment>[1-9][0-9]*)\Z")


def planning_repository(root: Path | None = None) -> str:
    identity = source_repository(root)
    if identity is None:
        raise ValueError("workspace repository identity unavailable; set ASTRID_DEV_REPOSITORY")
    return identity


def api(path: str):
    """GET a REST path, with GH_TOKEN if set, else the gh CLI (public REST without credentials
    where gh is not logged in)."""
    if os.environ.get("GH_TOKEN") or not shutil.which("gh"):
        return request("GET", path)
    if gh_cache.enabled():
        return gh_cache.get(path)
    result = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if result.returncode == gh_cache.AUTH_EXIT:
        return gh_cache.public_read(path)
    result.check_returncode()
    return json.loads(result.stdout)


def _walk_pages(path: str, read):
    """Every page of `path`, oldest first, through `read`: `read` answers one page at a time."""
    out, page = [], 1
    while True:
        chunk = read(f"{path}{'&' if '?' in path else '?'}page={page}")
        if not isinstance(chunk, list):
            raise ValueError(f"expected a page of JSON objects from {path}")
        out += chunk
        if len(chunk) < 100:
            return out
        page += 1


def api_pages(path: str):
    """Every page of a list REST path, in one `gh api --paginate` call where `gh` is the reader.

    N pages cost N `gh` processes before this (6.9-15.2 s each on the AWS fleet, and a
    `task_dispatch.py` controller fast-forward restarted the walk at page 1: #6437 item 1).
    The credentialed and no-cache readers have no `--paginate`, so they walk a page at a time."""
    if os.environ.get("GH_TOKEN") or not shutil.which("gh"):
        return _walk_pages(path, lambda page: request("GET", page))
    if gh_cache.enabled():
        return gh_cache.get_pages(path)
    return _walk_pages(path, api)


def lane_names(release: str, root: Path = ROOT) -> list[str]:
    """Lanes whose lane brief lists `release` in its Releases header (contract §1, §3)."""
    settings = get_workspace()
    if not re.fullmatch(settings.id_pattern("release"), release):
        return []
    try:
        number = int(release)
    except ValueError:
        return []
    names = []
    for path in sorted((root / settings.relative_path("releases")).glob("*/briefs/*.md")):
        text = path.read_text(encoding="utf-8")
        if is_lane_brief(text):
            brief = lane_brief(text, path.relative_to(root).as_posix())
            if brief["lane"] and number in brief["releases"]:
                names.append(brief["lane"])
    return sorted(set(names))


def retired_board(issue: dict) -> bool:
    """A cutover can leave the old issue open for historical reads."""
    title = issue.get("title") or ""
    return issue.get("state") == "closed" or bool(
        re.search(r"^board: .+? \(archived\b", title, re.IGNORECASE))


def search_boards(title: str, pattern: re.Pattern, *, root: Path = ROOT) -> list[dict]:
    q = urllib.parse.quote(f'repo:{planning_repository(root)} is:issue is:open in:title "{title}"', safe=":")
    found = api(f"/search/issues?q={q}&per_page=100")["items"]
    return [i for i in found if pattern.match(i["title"]) and not retired_board(i)]


INITIATIVE_BOARD_TITLE = "board: initiative lead"
INITIATIVE_BOARD_PATTERN = re.compile(r"^board: initiative lead(?:\s.*|$)")


def find_initiative_boards(root: Path = ROOT) -> list[dict]:
    """Open initiative-level coordination boards (`board: initiative lead ...`)."""
    return sorted(
        search_boards(INITIATIVE_BOARD_TITLE, INITIATIVE_BOARD_PATTERN, root=root),
        key=lambda i: i["number"],
    )


def find_boards(release: str, root: Path = ROOT) -> list[dict]:
    """Open release boards (`board: release <N> ...`), initiative lead boards (`board: initiative lead ...`),
    and, for each lane brief listing <N>, its `board: lane <lane>` and its managers' `board: lane <lane> plan <P>`."""
    if str(release).strip().lower() == "initiative":
        return find_initiative_boards(root)
    found = search_boards(f"board: release {release}", re.compile(rf"^board: release {re.escape(release)}( .+)?$"), root=root)
    for lane in lane_names(release, root):
        found += search_boards(f"board: lane {lane}", re.compile(rf"^board: lane {re.escape(lane)}( plan \S+)?$"), root=root)
    found += find_initiative_boards(root)
    unique = {i["number"]: i for i in found}
    return sorted(unique.values(), key=lambda i: i["number"])

def comments(number: int, *, root: Path = ROOT) -> list[dict]:
    repository = planning_repository(root)
    return api_pages(f"/repos/{repository}/issues/{number}/comments?per_page=100")


def parse_table(body: str) -> dict[str, str | None]:
    """Mailbox name -> session id (or None) from the first post's role table."""
    names = {}
    for line in (body or "").splitlines():
        m = ROW.match(line)
        if m and m[1] != "Mailbox name":
            s = SESSION.search(m[2])
            names[m[1]] = s[0] if s else None
    return names


def parse_posts(items: list[dict]) -> dict[str, dict]:
    """from_session name -> {last: ISO time, session: newest self-announced id}."""
    seen: dict[str, dict] = {}
    for c in sorted(items, key=lambda c: c["created_at"]):
        body = c.get("body") or ""
        for name in FROM.findall(body):
            rec = seen.setdefault(name, {"last": None, "session": None})
            rec["last"] = c["created_at"]
            ann = ANNOUNCE.findall(body)
            if ann:
                rec["session"] = ann[-1]
            elif name.startswith("session_"):
                rec["session"] = name
    return seen


def rows_for(board: dict, items: list[dict], now: datetime) -> list[dict]:
    table = parse_table(board.get("body") or "")
    posts = parse_posts(items)
    out = []
    for name in list(table) + [n for n in posts if n not in table]:
        post = posts.get(name, {})
        last = post.get("last")
        age = (now - datetime.fromisoformat(last.replace("Z", "+00:00"))).total_seconds() / 3600 if last else None
        flags = []
        if age is not None and age > QUIET_HOURS:
            flags.append("QUIET")
        if name in table and (age is None or age > STALE_HOURS):
            flags.append("STALE-ROSTER")
        out.append({"board": board["title"], "issue": board["number"], "name": name,
                    "session": post.get("session") or table.get(name), "last_post": last,
                    "age_hours": None if age is None else round(age, 1), "flags": flags})
    return out


def roster(release: str, now: datetime | None = None) -> list[dict]:
    now = now or datetime.now(timezone.utc)
    return [r for b in find_boards(release) for r in rows_for(b, comments(b["number"]), now)]


def render(rows: list[dict]) -> str:
    head = ("BOARD", "#", "NAME", "SESSION", "LAST POST (UTC)", "AGE_H", "FLAGS")
    body = [(r["board"], str(r["issue"]), r["name"], r["session"] or "-",
             (r["last_post"] or "never").replace("T", " ").rstrip("Z"),
             "-" if r["age_hours"] is None else f"{r['age_hours']:.1f}", " ".join(r["flags"])) for r in rows]
    w = [max(len(x[i]) for x in [head] + body) for i in range(len(head))]
    return "\n".join("  ".join(c.ljust(w[i]) for i, c in enumerate(x)).rstrip() for x in [head] + body)


# --- a session's own mailbox: whoami, post, inbox -------------------------------------------------

NAME = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)+")  # a mailbox name, never a bare role like `manager`
IDENTITY_KEYS = ("name", "session", "run", "board")
HEADER_LINE = re.compile(r"(?m)^(run|message_id|from|from_session|to|to_session|type|reply_to):[ \t]*(.*?)[ \t]*$")


_AS: str | None = None  # `--as <name>`: whose identity file this command uses


def identity_path(name: str | None = None) -> Path:
    """`$ASTRID_BOARD_IDENTITY`, else `~/.config/astrid/identities/<name>.json` for `--as <name>`.

    Several sessions can share one machine and home directory, so there is no shared default:
    a session names itself on every command, and never posts under another session's identity."""
    env = os.environ.get("ASTRID_BOARD_IDENTITY")
    if env:
        return Path(env)
    name = name or _AS
    if not name:
        raise ValueError("pass --as <your mailbox name> (sessions on one machine share a home directory), "
                         "or set ASTRID_BOARD_IDENTITY to your own identity file")
    if not NAME.fullmatch(name):
        raise ValueError(f"--as needs a full mailbox name such as r17-p87-manager, not {name!r}")
    return Path.home() / ".config" / "astrid" / "identities" / f"{name}.json"


def load_identity(path: Path | None = None) -> dict:
    path = path or identity_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"{path}: identity must be a JSON object")
    return data


def save_identity(data: dict, path: Path | None = None) -> Path:
    path = path or identity_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".json")
    with os.fdopen(handle, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, sort_keys=True)
        file.write("\n")
    os.replace(temporary, path)
    return path


def set_identity(pairs: list[str], current: dict) -> dict:
    """Merge `key=value` pairs into the identity; the read position is kept."""
    out = dict(current)
    for pair in pairs:
        key, eq, value = pair.partition("=")
        if not eq or key not in IDENTITY_KEYS:
            raise ValueError(f"expected one of {', '.join(k + '=<value>' for k in IDENTITY_KEYS)}; got {pair!r}")
        value = value.strip()
        if key == "board":
            if not value.isdigit() or int(value) < 1:
                raise ValueError(f"board must be an issue number; got {value!r}")
            out[key] = int(value)
        elif key == "name" and not NAME.fullmatch(value):
            raise ValueError(f"name must be a full mailbox name such as r17-p87-manager-1, not a bare role; got {value!r}")
        elif not value or not value.isprintable() or any(ch.isspace() for ch in value):
            raise ValueError(f"{key} must be one word; got {value!r}")
        else:
            out[key] = value
    return out


def require_identity(identity: dict, keys=IDENTITY_KEYS) -> None:
    missing = [k for k in keys if not identity.get(k)]
    if missing:
        raise ValueError(f"identity at {identity_path()} lacks {', '.join(missing)}; "
                         "run `boards.py whoami --set name=<name> session=<id> run=<run> board=<n>`")


def compose(identity: dict, *, to: str, to_session: str, kind: str, reply_to: str, text: str,
            message_id: str | None = None) -> str:
    """The full comment body: canonical header from the identity, the text, then `Signed: <name>`.

    Raises otto.boards.BoardFormatError if the result would not parse as health reads it."""
    from otto.boards import BoardFormatError, parse_message
    text = text.strip("\n")
    if not text.strip():
        raise BoardFormatError("message text is empty")
    header = [("run", identity["run"]), ("message_id", message_id or str(uuid.uuid4())),
              ("from", identity["name"]), ("from_session", identity["session"]), ("to", to),
              ("to_session", to_session), ("type", kind), ("reply_to", reply_to)]
    body = "\n".join(f"{k}: {v}" for k, v in header) + f"\n\n{text}\n\nSigned: {identity['name']}"
    message = parse_message(body, extra_types=get_workspace().config.board_type_extensions)
    parsed = (message.run, message.message_id, message.from_role, message.from_session, message.to_role,
              message.to_session, message.message_type, message.reply_to or "none")
    if parsed != tuple(v for _, v in header):
        raise BoardFormatError("header does not read back as written")
    return body


def create_comment(board: int, body: str, root: Path = ROOT, *, explicit_run=False) -> int:
    """POST one issue comment through `gh issue comment` and return its id."""
    repo = planning_repository(root)
    run = header_value(body, "run")
    if run:
        # Ordinary responses and interrupts do not use the scheduled-report writer.
        check_root_run(api(f"/repos/{repo}/issues/{board}"), repo, board, run, explicit_run=explicit_run)
    result = subprocess.run(["gh", "issue", "comment", str(board), "--repo", repo, "--body-file", "-"],
                            input=body, check=True, capture_output=True, text=True)
    match = COMMENT_URL.fullmatch(result.stdout.strip())
    if match is None or match["repo"].lower() != repo.lower() or int(match["number"]) != int(board):
        raise ValueError(f"unexpected `gh issue comment` output: {result.stdout.strip()!r}")
    return int(match["comment"])


def message_text(body: str) -> str:
    """The first non-empty line after a mailbox header, else of the whole body."""
    text = body.lstrip("\r\n")
    first = next((line for line in text.splitlines() if line.strip()), "")
    if HEADER_LINE.match(first):
        separator = re.search(r"\r?\n\r?\n", text)
        text = text[separator.end():] if separator else ""
    return next((line.strip() for line in text.splitlines() if line.strip()), "")


def header_value(body: str, key: str) -> str:
    """A header field from the lines before the first blank line, or ''."""
    head = re.split(r"\r?\n\r?\n", body.lstrip("\r\n"), maxsplit=1)[0]
    return next((m[2] for m in HEADER_LINE.finditer(head) if m[1] == key), "")


def declared_run(issue: dict) -> str:
    """Some readers prepend the title. Ignore examples below the first blank line."""
    body = issue.get("body") or ""
    first, _, rest = body.partition("\n")
    if first.rstrip("\r") == issue.get("title"):
        body = rest
    return header_value(body, "run")


def check_root_run(issue: dict, repo: str, board: int, run: str, *, explicit_run=False):
    if retired_board(issue):
        raise ValueError(f"{repo}#{board} is archived or closed, verify the active board before posting")
    declared = declared_run(issue)
    if explicit_run and not declared:
        raise ValueError(f"{repo}#{board} has no declared run to verify --board-run against")
    if declared and declared != run:
        raise ValueError(f"{repo}#{board} declares run {declared}, verify the selected run {run} before posting")


def parse_since(value: str | None):
    """A comment id (int) or an ISO time (datetime), or None."""
    if not value:
        return None
    if value.isdigit():
        return int(value)
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def inbox_rows(identity: dict, board: int, items: list[dict], *, since=None, everything: bool = False) -> list[dict]:
    """Posts on one board newer than the read position (or `since`), addressed to this session unless `everything`."""
    import board_health
    position = since if since is not None else (identity.get("read") or {}).get(str(board), 0)
    rows = []
    for c in sorted(items, key=lambda c: int(c["id"])):
        if isinstance(position, datetime):
            if datetime.fromisoformat(c["created_at"].replace("Z", "+00:00")) <= position:
                continue
        elif int(c["id"]) <= int(position):
            continue
        post = board_health.parse(c, board)
        to_session = header_value(post.body, "to_session")
        if not post.to and (legacy := re.search(r"\bto:\s*(\S+)", post.body.split("\n", 1)[0])):
            post.to = legacy[1]  # first-line shorthand: health's NAME pattern does not read `to: all`
        mine = post.to in (identity.get("name"), "all") or (to_session and to_session == identity.get("session"))
        if not (everything or mine):
            continue
        rows.append({"board": board, "id": post.id, "at": c["created_at"], "from": post.sender, "to": post.to or "?",
                     "type": post.type or "?", "reply_to": post.reply_to or "-", "first_line": message_text(post.body)})
    return rows


def render_inbox(rows: list[dict]) -> str:
    head = ("BOARD", "ID", "TIME (UTC)", "FROM", "TYPE", "REPLY_TO", "FIRST LINE")
    body = [(str(r["board"]), str(r["id"]), r["at"].replace("T", " ").rstrip("Z"), r["from"], r["type"], r["reply_to"],
             r["first_line"][:100]) for r in rows]
    w = [max(len(x[i]) for x in [head] + body) for i in range(len(head))]
    return "\n".join("  ".join(c.ljust(w[i]) for i, c in enumerate(x)).rstrip() for x in [head] + body)


def run_whoami(args) -> int:
    global _AS
    named = [p.partition("=")[2].strip() for p in (args.set or []) if p.startswith("name=")]
    if named and not os.environ.get("ASTRID_BOARD_IDENTITY"):
        if _AS and _AS != named[-1]:
            raise ValueError(f"--as {_AS} and name={named[-1]} differ; one session, one name")
        _AS = named[-1]
    identity = load_identity()
    if args.set:
        identity = set_identity(args.set, identity)
        if _AS and identity.get("name") != _AS and not os.environ.get("ASTRID_BOARD_IDENTITY"):
            raise ValueError(f"the identity file for {_AS} holds name={identity.get('name')}")
        save_identity(identity)
    if not identity:
        print(f"no identity at {identity_path()}; run `boards.py whoami --set name=<name> session=<id> run=<run> board=<n>`",
              file=sys.stderr)
        return 1
    print(json.dumps(identity, indent=2, sort_keys=True))
    return 0


def preview_status(role, kind, text):
    """Advice only. Never change a post or advance a cursor here."""
    if kind == "STATUS" and role.endswith(("-lead", "-orchestrator")):
        if not re.search(r"(?mi)^flags:\s*raised\s+\d+", text):
            print("Check flags: include numeric counts even on a quiet hour.", file=sys.stderr)
        if not re.search(r"(?mi)^cursor:[^\n]*#?\d+[ \t]*[=:/][ \t]*\d+\b", text):
            print("Check cursor: include each board and last read comment ID, e.g. #9200=90.", file=sys.stderr)

BOT_LOGIN_SUFFIX = "[bot]"


def canonical_poster(poster: str) -> str:
    """The canonical login for a configured board poster.

    A GitHub App posts as its ``<slug>[bot]`` login, so Otto verifies a board
    write against that exact author and refuses a bare ``<slug>`` whose
    credentials cannot match. Compare the login component, so a bare login and
    its ``[bot]`` form are one identity.
    """
    login = poster.strip().lower()
    return login if login.endswith(BOT_LOGIN_SUFFIX) else login + BOT_LOGIN_SUFFIX


def normalise_board_poster() -> str | None:
    """Canonicalise ``OTTO_BOARD_POSTER`` in place before Otto binds a board write.

    Otto reads the permitted poster from the environment itself, so normalising
    here, at the read, is what makes a bare login and its ``[bot]`` form compare
    equal. Returns the canonical poster, or None when it is unset or blank.
    """
    poster = os.environ.get("OTTO_BOARD_POSTER", "")
    if not poster.strip():
        return None
    canonical = canonical_poster(poster)
    os.environ["OTTO_BOARD_POSTER"] = canonical
    return canonical



def _managed_slot(message, slot):
    """Only the assignment's staged slot can use the managed check-in sender."""
    from otto.pulse_review_cli import _routes, writer
    workspace = get_workspace()
    route = _routes(workspace).get(message.from_role)
    if route and os.getenv("OTTO_PULSE_REVIEWS") != "off":
        binding = route.binding(workspace, slot)
        if writer.active_pass(workspace.root, binding):
            return binding
    return None


def post_report(args, identity, board, text):
    """Use Otto's slot ids, readback and replay-safe writer for scheduled reports."""
    from otto.boards import (BoardMessage, default_board_reader, format_message, parse_message,
                             post_message, read_messages)
    from otto.comms import plan_checkin, plan_dive_record, reconcile_posted, require_log_home
    from otto.checkin import parse_checkin
    from otto.pulse_review_cli import writer
    from board_progress import check_continuity, commitments

    # A host may export the App's bare slug. Canonicalise it at the read, so the
    # write is verified against the ``<slug>[bot]`` login GitHub reports.
    normalise_board_poster()

    config = get_workspace().config
    repo = planning_repository()
    extra = config.board_type_extensions
    role, session, run = (identity[k] for k in ("name", "session", "run"))
    if args.slot and not re.fullmatch(r"[^\s|]+", args.slot):
        raise ValueError("use a single token for the scheduled slot")
    if args.type == "DEEP":
        require_log_home("DEEP", f"{repo}#{board}", config.deep_dive_log)
        if not args.slot:
            raise ValueError("use the scheduled --slot for a DEEP record")
        plan = plan_dive_record(text, workspace=config.name, role=role, slot=args.slot,
                                log=config.deep_dive_log)
        message_id = plan.message_id
        # Otto binds one run per root. All Dev roles share this log.
        run = f"{config.name}-deep"
        text = plan.body
    else:
        fields = parse_checkin(text)
        message_id = f"checkin:{config.name}:{role}:{fields['slot']}"
    # Keep both routing fields and the thread this report is answering.
    message = BoardMessage(run=run, message_id=message_id, from_role=role, from_session=session,
                           to_role=args.to, to_session=args.to_session, message_type=args.type,
                           reply_to=None if args.reply_to == "none" else args.reply_to, body=text)
    wire = format_message(message, extra_types=extra)
    if parse_message(wire, extra_types=extra) != message:
        raise ValueError("report did not survive the board round trip")
    if args.dry_run:
        preview_status(role, args.type, text)
        print(wire)
        return 0
    reader = default_board_reader(repository=repo, cwd=ROOT)
    # A carried board can still declare the previous release's run. Never
    # create a conflicting local binding, even on a pin predating the guard.
    check_root_run(reader.get_issue(repo, board), repo, board, run)
    records = read_messages(reader, repository=repo, root_issue=board, run=run, extra_types=extra)
    binding = None
    if (args.type == "STATUS" and fields["state"] != "failed"
            and "pulse-sender: blocked" not in text.splitlines()):
        binding = _managed_slot(message, fields["slot"])
    root = get_workspace().root
    previous = reconcile_posted(records, message_id, text)
    if previous.found:
        matches = [m for m, _ in records if m.message_id == message_id]
        if len(matches) != 1 or any(getattr(matches[0], k) != getattr(message, k)
                                    for k in ("from_role", "to_role", "message_type", "run")):
            raise ValueError(f"{message_id} has conflicting routing or duplicates, reconcile before retry")
        if binding:
            frozen = writer.frozen_slot(root, binding)
            if (not frozen or not frozen.get("url") or frozen["base_body"] != text
                    or not reconcile_posted(records, message_id, frozen["body"]).same
                    or any(getattr(matches[0], k) != getattr(message, k)
                           for k in ("from_session", "to_session", "reply_to"))):
                raise ValueError(f"{message_id} already occupied, reconcile managed receipt before retry")
        elif not previous.same:
            raise ValueError(f"{message_id} already has different content, reconcile before retry")
        print(f"{message_id} already posted on {repo}#{board}")
        return 0
    silent = False
    if args.type == "STATUS":
        check_continuity(records, role, text)
        if args.pulse:
            # The pinned planner consumes newest-first records. Also retain
            # changes to open promises even when all numeric counts are flat.
            recent = sorted(((m, at) for m, at in records if m.from_role == role
                             and m.message_type == "STATUS" and parse_checkin(m.body)),
                            key=lambda pair: pair[1], reverse=True)
            plan = plan_checkin(recent, workspace=config.name, role=role, slot=fields["slot"],
                                fields=fields, body=text.partition("\n")[2])
            if not plan.post and recent and commitments(recent[0][0].body, errors=[]) == commitments(text):
                silent = True
    if binding:
        from dataclasses import replace
        from types import SimpleNamespace
        from otto.pulse_review_cli import checkin_sender, review_binding
        context = SimpleNamespace(role=role, actor=role, actor_session=session, repo=repo, issue=board,
                                  run=run, slot=fields["slot"], to=args.to, to_session=args.to_session)
        workspace = get_workspace()
        with checkin_sender(context, workspace):
            # Recheck the real claim, host, mailbox, recipient and sender immediately before freezing.
            if review_binding(context, workspace, config) != binding:
                raise ValueError("managed check-in changed, read the slot again")
            def validate(body):
                candidate = replace(message, body=body)
                if parse_message(format_message(candidate, extra_types=extra), extra_types=extra) != candidate:
                    raise ValueError("managed report did not survive the board round trip")
                post_message(repo, board, candidate, run=run, actor=role, actor_session=session,
                             extra_types=extra).needed()
            frozen = writer.freeze(root, binding, text, force=not silent, preflight=validate)
            if frozen:
                url = _publish_report(repo, board, replace(message, body=frozen["body"]), extra)
                writer.settle(root, binding, url)
                print(url)
                return 0
            if not silent:
                raise ValueError("managed review unavailable, reconcile before posting this slot")
            writer.settle_silent(root, binding)
    if silent:
        print(plan.line)
        return 0
    print(_publish_report(repo, board, message, extra))
    return 0


def _publish_report(repo, board, message, extra):
    from otto.boards import post_message
    from otto.send import SendError
    # A new slot requires an initial send. Otto's reconcile-only mode
    # rejects absent operations as pending, even on a pristine log.
    options = dict(run=message.run, actor=message.from_role, actor_session=message.from_session, extra_types=extra)
    effect = post_message(repo, board, message, **options)
    effect.needed()
    try:
        effect.apply()
    except SendError as exc:
        # A lost acknowledgment ("unknown") and a provider write whose confirmation came
        # back missing or unsafe ("confirmation") are the same delivered-but-unacknowledged
        # case: the post may already be live, so verify that exact attempt once instead of
        # failing the tick. Reconcile-only refuses a new send.
        if exc.code not in ("unknown", "confirmation"):
            raise
        effect = post_message(repo, board, message, **options, reconcile=True)
        effect.needed()
        effect.apply()
    result = effect.confirmed_result()
    if not result or not result.get("url"):
        raise ValueError(f"unverified {message.message_id}, reconcile before retry")
    return result["url"]


def run_post(args) -> int:
    from otto.boards import BoardFormatError
    import board_progress
    identity = load_identity()
    require_identity(identity, ("name", "session", "run"))
    board = args.board or identity.get("board")
    if not board:
        raise ValueError("no board: pass --board <n> or save one with `boards.py whoami --set board=<n>`")
    text = args.text if args.text is not None else Path(args.file).read_text(encoding="utf-8") if args.file else sys.stdin.read()
    if args.pulse and (args.type != "STATUS" or not args.slot):
        raise ValueError("--pulse requires --type STATUS and --slot")
    if args.board_run is not None:
        if (not args.board or args.type == "DEEP" or args.slot or
                (args.type == "STATUS" and text.lstrip("\r\n").startswith("check-in:"))):
            raise ValueError("--board-run is only for an ordinary message with an explicit --board")
        if not re.fullmatch(r"\S+", args.board_run):
            raise ValueError("--board-run needs a single declared run")
        identity = dict(identity, run=args.board_run)
    if args.type == "DEEP":
        if any(v is not None for v in (args.state, args.next_at, args.ack)):
            raise ValueError("DEEP requires --slot only, not STATUS fields")
        return post_report(args, identity, int(board), text.strip())
    options = dict(slot=args.slot, state=args.state, next_at=args.next_at, ack=args.ack)
    if any(v is not None for v in options.values()) and (args.type != "STATUS" or not args.slot):
        raise ValueError("check-in options require --type STATUS and --slot")
    # Milestones and urgent interrupts must still be deliverable. Only a
    # terminal check-in is subject to the progress contract.
    if args.type == "STATUS" and (args.slot or text.lstrip("\r\n").startswith("check-in:")):
        text = board_progress.prepare(text, **options)
        return post_report(args, identity, int(board), text)
    try:
        body = compose(identity, to=args.to, to_session=args.to_session, kind=args.type, reply_to=args.reply_to, text=text)
    except BoardFormatError as exc:
        print(f"refused: the post would not parse ({exc}); nothing was posted", file=sys.stderr)
        return 1
    if args.dry_run:
        preview_status(identity["name"], args.type, text)
        print(body)
        return 0
    try:
        print(create_comment(int(board), body, explicit_run=args.board_run is not None))
    except subprocess.CalledProcessError as exc:
        print(f"post failed: {(exc.stderr or exc.stdout or '').strip()}", file=sys.stderr)
        return 1
    return 0



def run_reset_reserved(args) -> int:
    """Clear one orphaned pre-attempt `reserved` row in the shared board send store.

    A send interrupted between reserving and posting leaves a row no later attempt may take. Otto
    owns the fail-closed custody check; this is the Astrid Dev front door to it, so recovery is a
    `boards.py` command rather than manual SQLite access (#5476).
    """
    from otto.boards import reset_board_reserved
    result = reset_board_reserved(args.operation_id, args.attempt_id,
                                  evidence=args.evidence, dry_run=args.dry_run)
    if args.json:
        print(json.dumps(result, sort_keys=True))
    else:
        print(f"{result['status']}: {result['operation_id']} attempt={result['attempt_id']}")
    return 0


def run_inbox(args) -> int:
    identity = load_identity()
    require_identity(identity, ("name", "session"))
    notice = pin_notice(ROOT, identity["name"], identity["session"])
    if notice:
        print(notice, file=sys.stderr)
    boards = [int(b) for b in args.boards.split(",")] if args.boards else [identity.get("board")]
    if not all(boards):
        raise ValueError("no board: pass --boards n,n or save one with `boards.py whoami --set board=<n>`")
    since = parse_since(args.since)
    rows, read = [], dict(identity.get("read") or {})
    for board in boards:
        items = comments(board)
        rows += inbox_rows(identity, board, items, since=since, everything=args.all)
        if items:
            read[str(board)] = max(int(read.get(str(board), 0)), max(int(c["id"]) for c in items))
    rows.sort(key=lambda r: (r["at"], r["id"]))
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        print(render_inbox(rows) if rows else "inbox: nothing new")
    if not args.peek and read != (identity.get("read") or {}):
        identity["read"] = read
        save_identity(identity)
    return 0


def main(argv: list[str] | None = None) -> int:
    import importlib.util
    if importlib.util.find_spec("otto") is None:
        raise SystemExit("Otto is not installed for this Python; from the astrid-dev checkout root run: "
                         "bash env/otto-setup.sh")
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    r = sub.add_parser("roster", help="Who is where on a release's boards")
    r.add_argument("release")
    r.add_argument("--json", action="store_true")
    h = sub.add_parser("health", help="Health signals for a release: quiet sessions, unanswered asks, load, flags lines, merges without ACCEPT, rows depending on moved rows")
    h.add_argument("release")
    h.add_argument("--hours", type=float, default=2.0, help="window for load, flags-line and merged-without-accept (default 2)")
    h.add_argument("--only", help="comma-separated signals. Explicit only: gates (live PRs), sample (spot check), intake (local carry records)")
    h.add_argument("--flags-since", help="ISO time the flags: line rule began (flags-line is skipped without it)")
    h.add_argument("--closed-since", help="ISO time the closed: line rule began (closed-line is skipped without it)")
    h.add_argument("--json", action="store_true")
    pf = sub.add_parser("preflight", help="inspect the dispatcher's derived paths and tests without starting work")
    pf.add_argument("plan")
    pf.add_argument("cards", nargs="+")
    pf.add_argument("--checkout", action="append", default=[], metavar="OWNER/REPO@SHA=PATH",
                    help="inspect proof filenames at the exact local base (repeat for every repository)")
    w = sub.add_parser("whoami", help="Print this session's saved board identity, or --set it")
    w.add_argument("--set", nargs="+", metavar="KEY=VALUE", help="name=<name> session=<id> run=<run> board=<n>")
    po = sub.add_parser("post", help="Post one mailbox message with a header built from the saved identity")
    po.add_argument("--to", required=True, help="recipient mailbox name, or all")
    po.add_argument("--to-session", default="all", help="recipient session id, or all (default)")
    po.add_argument("--type", required=True, help="board message type, e.g. STATUS")
    po.add_argument("--reply-to", default="none", help="message id or comment id this answers (default none)")
    po.add_argument("--board", type=int, help="issue number (default: the identity's board)")
    po.add_argument("--board-run", help="use this verified root run for one ordinary post to --board")
    src = po.add_mutually_exclusive_group()
    src.add_argument("--text")
    src.add_argument("--file")
    po.add_argument("--dry-run", action="store_true", help="print the body; post nothing")
    po.add_argument("--slot", help="scheduled slot for a generated STATUS or DEEP record")
    po.add_argument("--pulse", action="store_true", help="stay silent on unchanged Fast Pulses")
    po.add_argument("--state", choices=("ok", "idle", "blocked", "failed"))
    po.add_argument("--next", dest="next_at", help="next UTC check-in instant or none when finished")
    po.add_argument("--ack", help="comma-separated numeric comment IDs, default none")
    i = sub.add_parser("inbox", help="Posts addressed to this session since its saved read position")
    i.add_argument("--boards", help="comma-separated issue numbers (default: the identity's board)")
    i.add_argument("--since", help="comment id or ISO time; overrides the saved read position")
    i.add_argument("--all", action="store_true", help="every post, not only those addressed to this session")
    i.add_argument("--peek", action="store_true", help="do not advance the saved read position")
    i.add_argument("--json", action="store_true")
    rs = sub.add_parser(
        "reset-reserved",
        help="Clear one orphaned pre-attempt reserved row in the shared board send store "
             "(Otto's `board reset-reserved`; requires OTTO_BOARD_SEND_STORE and OTTO_BOARD_POSTER)")
    rs.add_argument("--operation-id", required=True, help="exact operation_id of the orphaned reserved row")
    rs.add_argument("--attempt-id", required=True, help="exact attempt_id recorded on the reserved row")
    rs.add_argument("--evidence", required=True, help="operator evidence explaining why the reservation is orphaned")
    rs.add_argument("--dry-run", action="store_true", help="verify custody preconditions without modifying SQLite")
    rs.add_argument("--json", action="store_true")
    for command in (w, po, i):
        command.add_argument("--as", dest="as_name", metavar="NAME",
                             help="your mailbox name: selects ~/.config/astrid/identities/NAME.json")
    args = p.parse_args(argv)
    if args.command == "preflight":
        import board_progress
        try:
            return board_progress.preflight(args.plan, args.cards, args.checkout)
        except (ValueError, OSError) as exc:
            print(exc, file=sys.stderr)
            return 1
    if args.command == "reset-reserved":
        try:
            return run_reset_reserved(args)
        except (ValueError, OSError) as exc:
            print(exc, file=sys.stderr)
            return 1
    if args.command in ("whoami", "post", "inbox"):
        global _AS
        _AS = args.as_name
        try:
            return {"whoami": run_whoami, "post": run_post, "inbox": run_inbox}[args.command](args)
        except (ValueError, OSError) as exc:
            print(exc, file=sys.stderr)
            return 1
    if args.command == "health":
        import board_health
        return board_health.main(args)
    rows = roster(args.release)
    print(json.dumps(rows, indent=2) if args.json else render(rows) if rows else f"no open boards for release {args.release}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
