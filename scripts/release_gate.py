"""Read-only account approval gate for a merged Final release PR, and the contribution check its
publication step runs: no release publishes while a miscellaneous contribution is unresolved."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from otto.markdown import key_value_lines


class Refused(Exception):
    pass


def api(path, *, pages=False, raw=False):
    command = ["gh", "api", "-X", "GET", path]
    if pages:
        command += ["--paginate"]
    if raw:
        command += ["-H", "Accept: application/vnd.github.raw+json"]
    # Raw record bytes must not pass through universal-newline translation.
    output = subprocess.run(command, check=True, capture_output=True, text=not raw).stdout
    if raw:
        return output
    if pages:
        return _flatten_pages(output)
    return json.loads(output)


def _flatten_pages(output):
    # `--slurp` is absent from the fleet's gh 2.45, so `--paginate` writes one
    # JSON array per page, concatenated; decode each array and flatten in order.
    decoder = json.JSONDecoder()
    pages, position = [], 0
    while True:
        while position < len(output) and output[position] in " \t\r\n":
            position += 1
        if position >= len(output):
            break
        page, position = decoder.raw_decode(output, position)
        pages.append(page)
    if not pages or not all(isinstance(page, list) for page in pages):
        raise Refused("invalid paginated API response")
    return [item for page in pages for item in page]


def sha(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{40}", value):
        raise Refused("missing or invalid commit SHA")
    return value


def field_values(text, name):
    return [value for key, separator, value in key_value_lines(text, style="bold")
            if separator and key == name]


def state(record, release):
    # Match the release record parser's header boundary and field semantics.
    header = re.split(r"^## ", record.decode("utf-8"), maxsplit=1, flags=re.M)[0]
    numbers = field_values(header, "Release")
    states = field_values(header, "State")
    if numbers != [str(release)] or len(states) != 1:
        return None
    return states[0]


def patch_states(patch, marker):
    changed = "\n".join(line[1:] for line in patch.splitlines() if line.startswith(marker))
    return field_values(changed, "State")


def approval(repo, pr, release, owner):
    root = f"repos/{repo}"
    pull = f"{root}/pulls/{pr}"
    info = api(pull)
    if (info["number"] != pr or info["merged"] is not True or info["state"] != "closed"
            or info["base"]["ref"] != "main" or info["base"]["repo"]["full_name"].lower() != repo.lower()):
        raise Refused("PR is not merged into main")
    path = f"releases/{release}.md"
    files = api(f"{pull}/files?per_page=100", pages=True)
    matches = [f for f in files if f["filename"] == path]
    failure = f"PR does not finalize {path}"
    if len(files) != info["changed_files"] or len(matches) != 1 or matches[0]["status"] != "modified":
        raise Refused(failure)
    patch = matches[0].get("patch", "")
    if (patch_states(patch, "-").count("Draft") != 1
            or patch_states(patch, "+").count("Final") + patch_states(patch, "+").count("Released") != 1):
        raise Refused(failure)
    head = sha(info["head"]["sha"])
    merged = sha(info["merge_commit_sha"])
    commit = api(f"{root}/commits/{merged}")
    if commit["sha"] != merged or not commit["parents"]:
        raise Refused("merge commit identity is unavailable")
    parent = sha(commit["parents"][0]["sha"])
    def record(ref):
        return api(f"{root}/contents/{path}?ref={ref}", raw=True)
    before, after, approved = record(parent), record(merged), record(head)
    if after != approved or state(before, release) != "Draft" or state(after, release) not in ("Final", "Released"):
        raise Refused(failure)
    # GitHub returns reviews in chronological order; retain every owner review,
    # including comments and dismissals, rather than searching for any approval.
    reviews = api(f"{pull}/reviews?per_page=100", pages=True)
    owned = [r for r in reviews if r["user"]["login"].lower() == owner.lower()]
    if not owned or owned[-1]["state"] != "APPROVED":
        raise Refused("owner's latest review is not APPROVED")
    if owned[-1]["commit_id"] != head:
        raise Refused("owner's approval is not on the PR's final head")
    return merged


def _unresolved_contributions(release):
    """The release's unresolved contributions, read from its Lead board."""
    import release_contributions
    return release_contributions.unresolved(release, root=Path(__file__).resolve().parents[1])


def refuse_unresolved_contributions(release, find=None):
    """Refuse publication while any miscellaneous release contribution is unresolved.

    [Release step 11] asks the owner for the go only once every contribution has landed, been
    carried or been declined; a request that still owes a step, or that names a repository the
    readers cannot look in, is unresolved. Fails closed: a reader error propagates to the caller.
    """
    open_ones = (find or _unresolved_contributions)(release)
    if open_ones:
        named = "; ".join(f"{request.post.sender} REQUEST {request.post.id} ({request.state})"
                          for request in open_ones)
        raise Refused(f"release {release} has {len(open_ones)} unresolved contribution(s): {named}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("approval")
    check.add_argument("--repo", required=True)
    check.add_argument("--pr", required=True, type=int)
    check.add_argument("--release", required=True, type=int)
    check.add_argument("--owner", required=True)
    args = parser.parse_args(argv)
    if (not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repo)
            or not re.fullmatch(r"[A-Za-z0-9-]+", args.owner) or min(args.pr, args.release) < 1):
        parser.error("invalid repository, owner, PR or release")
    try:
        merged = approval(args.repo, args.pr, args.release, args.owner)
        refuse_unresolved_contributions(args.release)
        print(merged)
    except (Refused, OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"approval refused: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
