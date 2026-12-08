"""Read-only account approval gate for a merged Final release PR."""
import argparse
import json
import re
import subprocess
import sys

from otto.markdown import key_value_lines


class Refused(Exception):
    pass


def api(path, *, pages=False, raw=False):
    command = ["gh", "api", "-X", "GET", path]
    if pages:
        command += ["--paginate", "--slurp"]
    if raw:
        command += ["-H", "Accept: application/vnd.github.raw+json"]
    # Raw record bytes must not pass through universal-newline translation.
    output = subprocess.run(command, check=True, capture_output=True, text=not raw).stdout
    if raw:
        return output
    value = json.loads(output)
    if pages:
        if not isinstance(value, list) or not value or not all(isinstance(p, list) for p in value):
            raise Refused("invalid paginated API response")
        return [item for page in value for item in page]
    return value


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


def approval(repo, pr, release, owner, *, r16_version_correction=False):
    if r16_version_correction and (repo.lower() != "banodoco/astrid-dev" or release != 16):
        raise Refused("R16 version correction is only for banodoco/astrid-dev Release 16")
    root = f"repos/{repo}"
    pull = f"{root}/pulls/{pr}"
    info = api(pull)
    if (info["number"] != pr or info["merged"] is not True or info["state"] != "closed"
            or info["base"]["ref"] != "main" or info["base"]["repo"]["full_name"].lower() != repo.lower()):
        raise Refused("PR is not merged into main")
    path = f"releases/{release}.md"
    files = api(f"{pull}/files?per_page=100", pages=True)
    matches = [f for f in files if f["filename"] == path]
    failure = (f"PR does not make the exact R16 version correction to {path}" if r16_version_correction
               else f"PR does not finalize {path}")
    if len(files) != info["changed_files"] or len(matches) != 1 or matches[0]["status"] != "modified":
        raise Refused(failure)
    patch = matches[0].get("patch", "")
    if not r16_version_correction and (patch_states(patch, "-").count("Draft") != 1
            or patch_states(patch, "+").count("Final") != 1):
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
    if after != approved or state(after, release) != "Final":
        raise Refused(failure)
    if r16_version_correction:
        from release_record import is_r16_version_correction
        if state(before, release) != "Final" or not is_r16_version_correction(before, after):
            raise Refused(failure)
    elif state(before, release) != "Draft":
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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("approval")
    check.add_argument("--repo", required=True)
    check.add_argument("--pr", required=True, type=int)
    check.add_argument("--release", required=True, type=int)
    check.add_argument("--owner", required=True)
    check.add_argument("--r16-version-correction", action="store_true", help="only the exact #3336 Final-to-Final transition")
    args = parser.parse_args(argv)
    if (not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repo)
            or not re.fullmatch(r"[A-Za-z0-9-]+", args.owner) or min(args.pr, args.release) < 1):
        parser.error("invalid repository, owner, PR or release")
    try:
        print(approval(args.repo, args.pr, args.release, args.owner,
                       r16_version_correction=args.r16_version_correction))
    except (Refused, OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"approval refused: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
