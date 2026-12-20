"""Normalize author trust from GitHub's repository permission response.

The pull request association can hide private organization membership from an
installation token. Public repositories give unrelated users read permission,
so only a verified write or admin permission qualifies.

A GitHub App is not a repository collaborator, so its permission response is
"none" even when it is installed here. The pinned planning worker is trusted by
its own identity instead, but only for a same-repository pull request whose
author login and numeric account id both match the pin; a fork, a lookalike
login or any other bot is refused, and every other eligibility guard still
applies downstream.
"""
import argparse
import json
import os
from pathlib import Path

# The App this repository pins as its planning worker. A deployment may override
# both through the WORKER_APP_BOT_LOGIN / WORKER_APP_BOT_ID repository variables;
# an unset or empty variable falls back to the value this repository trusts.
WORKER_APP_BOT_LOGIN = "astrid-worker-c954b8f9[bot]"
WORKER_APP_BOT_ID = 370383414


def trusted_worker_bot(pr):
    """True only for the pinned worker App's same-repository pull requests.

    GitHub is the sole source of all four values, so the identity cannot be
    spoofed: an author cannot borrow another account's login or numeric id. The
    head and base repositories must agree, refusing a fork, where the worker
    never opens planning pull requests.
    """
    author = pr.get("user") or {}
    head = (pr.get("head") or {}).get("repo") or {}
    base = (pr.get("base") or {}).get("repo") or {}
    login = os.environ.get("WORKER_APP_BOT_LOGIN") or WORKER_APP_BOT_LOGIN
    raw_id = os.environ.get("WORKER_APP_BOT_ID") or str(WORKER_APP_BOT_ID)
    if not raw_id.isdigit():
        return False
    return (author.get("type") == "Bot"
            and author.get("login") == login
            and author.get("id") == int(raw_id)
            and isinstance(head.get("full_name"), str)
            and head.get("full_name") == base.get("full_name"))


def with_verified_author(pr, permission):
    author = pr.get("user") or {}
    user = permission.get("user") or {}
    # Both identities come from GitHub; reject missing or inconsistent identities.
    author_id = author.get("id")
    if not isinstance(author_id, int) or isinstance(author_id, bool) or author_id <= 0:
        raise ValueError("PR author identity unavailable")
    if not isinstance(author.get("login"), str) or not author["login"]:
        raise ValueError("PR author login unavailable")
    if type(user.get("id")) is not int or user["id"] != author_id or user.get("login") != author["login"]:
        raise ValueError("permission response author mismatch")
    role = permission.get("permission")
    if role not in {"admin", "write", "read", "none"}:
        raise ValueError("unknown repository permission")
    result = dict(pr)
    trusted = role in {"admin", "write"} or trusted_worker_bot(pr)
    result["author_association"] = "COLLABORATOR" if trusted else "NONE"
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pr", required=True, type=Path)
    parser.add_argument("--permission", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(with_verified_author(json.loads(args.pr.read_text()),
                                          json.loads(args.permission.read_text()))))


if __name__ == "__main__":
    main()
