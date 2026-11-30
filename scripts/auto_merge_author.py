"""Normalize author trust from GitHub's repository permission response.

The pull request association can hide private organization membership from an
installation token. Public repositories give unrelated users read permission,
so only a verified write or admin permission qualifies.
"""
import argparse
import json
from pathlib import Path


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
    result["author_association"] = "COLLABORATOR" if role in {"admin", "write"} else "NONE"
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
