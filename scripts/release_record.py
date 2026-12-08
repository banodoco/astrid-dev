#!/usr/bin/env python3
"""Validate Final release records and render or verify their install manifest (no publication)."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

from otto.git import git_show
from records import key_value_lines, release_brief

ROOT = Path(__file__).resolve().parents[1]
FIRST_RELEASE = 16
SOURCE_REPO = "https://github.com/banodoco/astrid-dev"
SHA = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"sha256:[0-9a-fA-F]{64}")
SEMVER = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
REQUIRED = {"version", "kind", "required", "app", "agent", "runtime",
            "runtime_schema_digest", "tools", "versions", "vibecomfy", "lifecycle"}


def git_result(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run Git and retain its status, stdout and stderr."""
    return subprocess.run(["git", *args], cwd=root, text=True, capture_output=True, check=False)


def _version(value):
    match = SEMVER.fullmatch(value) if isinstance(value, str) else None
    return tuple(map(int, match.groups())) if match else None


def _matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _invalid_constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


def _payload(brief):
    publication = brief["sections"]["Publication"]
    blocks = re.findall(r"^\x60{3}json[ \t]*\r?\n(.*?)^\x60{3}[ \t]*$", publication, re.M | re.S)
    if len(blocks) != 1:
        raise ValueError("Final publication must contain exactly one JSON payload")
    payload = json.loads(blocks[0], object_pairs_hook=_unique_object,
                         parse_constant=_invalid_constant)
    if not isinstance(payload, dict):
        raise ValueError("Final publication payload must be an object")
    return payload


def final_version(body: str):
    """Return a Final record's semver, if any; legacy non-semver records are skipped."""
    brief = release_brief(body, strict=False)
    if brief["state"] != "Final":
        return None
    try:
        value = _payload(brief).get("version")
    except ValueError:
        return None
    return value if _version(value) is not None else None


def final_errors(number: int, body: str, previous_version: str | None = None) -> list[str]:
    """Check the R16+ field contract; Drafts and legacy records are not revalidated."""
    if number < FIRST_RELEASE:
        return []
    brief = release_brief(body, strict=False)
    if brief["state"] != "Final":
        return []
    errors = []
    header = re.split(r"^## ", body, maxsplit=1, flags=re.M)[0]
    fields = [(key, value) for key, sep, value in key_value_lines(header, style="bold") if sep]
    if [value for key, value in fields if key == "State"] != ["Final"]:
        errors.append("Final record must have exactly one Final State")
    if [value for key, value in fields if key == "Release"] != [str(number)] or brief["title_number"] != str(number):
        errors.append("Final record number must match its release")
    try:
        payload = _payload(brief)
    except ValueError as exc:
        return errors + [str(exc)]
    missing = REQUIRED - payload.keys()
    if missing:
        errors.append("Final payload missing fields: " + ", ".join(sorted(missing)))
    version = _version(payload.get("version"))
    if version is None:
        errors.append("version must be x.y.z semver")
    kind = payload.get("kind")
    if kind not in ("patch", "minor", "major"):
        errors.append("kind must be patch, minor or major")
    if [value for key, value in fields if key == "Kind"] != [kind]:
        errors.append("kind must match **Kind**")
    previous = _version(previous_version)
    # The published legacy map already assigned 15 -> 0.0.15; the historical
    # R15 Draft receipt remains unmodified. Bind the predecessor to the exact
    # corrected publication payload, not the surrounding Markdown: the scratch
    # workspace relocation test legitimately rewrites local links. The actual
    # Final-to-Final transition remains bound to the entire record below.
    if (number == 16 and _git_blob(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False))
            == R16_CORRECTION_PAYLOAD and (previous is None or previous <= (0, 0, 15))):
        previous = (0, 0, 15)
    if previous is not None and version is not None and kind in ("patch", "minor", "major"):
        x, y, z = previous
        expected = {"patch": (x, y, z + 1), "minor": (x, y + 1, 0),
                    "major": (x + 1, 0, 0)}[kind]
        if version != expected:
            errors.append(f"version must be {'.'.join(map(str, expected))} for {kind} after {previous_version}")
    for key in ("app", "agent", "runtime"):
        if not _matches(SHA, payload.get(key)):
            errors.append(f"{key} must be a 40-character lowercase hex SHA")
    if not _matches(DIGEST, payload.get("runtime_schema_digest")):
        errors.append("runtime_schema_digest must be sha256: followed by 64 hex digits")
    if not isinstance(payload.get("tools"), dict):
        errors.append("tools must be an object")
    vibecomfy = payload.get("vibecomfy")
    if (not isinstance(vibecomfy, dict) or vibecomfy.keys() != {"sha"}
            or not _matches(SHA, vibecomfy.get("sha"))):
        errors.append("vibecomfy must contain its full lowercase SHA")
    lifecycle = payload.get("lifecycle")
    if (not isinstance(lifecycle, dict) or lifecycle.keys() != {"repo", "sha", "version"}
            or not _matches(SHA, lifecycle.get("sha"))
            or any(not isinstance(lifecycle.get(key), str) or not lifecycle[key].strip()
                   for key in ("repo", "version"))):
        errors.append("lifecycle must contain its repository, full lowercase SHA and version")
    required = payload.get("required")
    if required is not None:
        if (not isinstance(required, dict) or type(required.get("release")) is not int
                or not 0 <= required["release"] <= number
                or not isinstance(required.get("reason"), str) or not required["reason"].strip()):
            errors.append("required must be null or have a non-negative release <= N and a non-empty reason")
    versions = payload.get("versions")
    if not isinstance(versions, dict) or versions.keys() != {str(n) for n in range(1, number + 1)}:
        errors.append("versions must have exactly the keys 1 through N")
    else:
        ordered = [_version(versions[str(n)]) for n in range(1, number + 1)]
        if any(v is None for v in ordered):
            errors.append("versions values must be x.y.z semver")
        elif any(left >= right for left, right in zip(ordered, ordered[1:])):
            errors.append("versions must be strictly increasing")
        if versions[str(number)] != payload.get("version"):
            errors.append("versions[N] must equal version")
    return errors


# Owner's bounded R16 metadata correction, #3336. Git blob identities bind every
# byte of both the published original and the corrected record; no future edit,
# reversal, deletion or other Final transition is authorized by this exception.
R16_CORRECTION_BEFORE = "976480551df927fa905a61adac3e69f5ee208c51"
R16_CORRECTION_AFTER = "e5399656448d315d8965862c0133ab03bd7ce6eb"
R16_CORRECTION_PAYLOAD = "60dd4529bf57bdb29996e46d7bdf7c14b5abe087"
R16_ORIGINAL_MANIFEST = "8bda86fdf260d379dcd4a1834103ec7d3c8c0efb"


def _git_blob(value):
    if value is None:
        return None
    raw = value.encode("utf-8") if isinstance(value, str) else value
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw, usedforsecurity=False).hexdigest()


def is_r16_version_correction(before, after):
    return (_git_blob(before) == R16_CORRECTION_BEFORE
            and _git_blob(after) == R16_CORRECTION_AFTER)


def change_errors(number: int, before: str | bytes | None,
                  after: str | bytes | None) -> list[str]:
    """A Final R16+ record on the base is immutable, including deletion."""
    if number < FIRST_RELEASE or before is None:
        return []
    body = before.decode("utf-8") if isinstance(before, bytes) else before
    if release_brief(body, strict=False)["state"] == "Final" and before != after:
        if number == 16 and is_r16_version_correction(before, after):
            return []
        return ["Final release record cannot be changed or deleted"]
    return []


def render(number: int, body: str, source: str, previous_version: str | None = None) -> str:
    """Render a validated Final record with explicit immutable source identity."""
    brief = release_brief(body, strict=False)
    if number < FIRST_RELEASE or brief["state"] != "Final":
        raise ValueError("render requires a Release 16+ Final record")
    if not _matches(SHA, source):
        raise ValueError("source must be a 40-character lowercase hex SHA")
    errors = final_errors(number, body, previous_version)
    if errors:
        raise ValueError("; ".join(errors))
    p = _payload(brief)
    manifest = {
        "schema_version": 1,
        "release": number,
        "agent": {"sha": p["agent"]},
        "runtime": {"sha": p["runtime"], "schema_digest": p["runtime_schema_digest"].lower()},
    }
    if "packs" in p:
        manifest["packs"] = p["packs"]
    manifest["tools"] = p["tools"]
    for key in ("vibecomfy", "lifecycle"):
        manifest[key] = p[key]
    # The App's existing no-floor representation is an omitted field, not JSON null.
    if p["required"] is not None:
        manifest["required"] = p["required"]
    manifest.update(version=p["version"],
                    versions={str(n): p["versions"][str(n)] for n in range(1, number + 1)},
                    app={"sha": p["app"]},
                    source={"repo": SOURCE_REPO, "sha": source})
    return json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


MANIFEST_PATH = "public/install-manifest.json"


def _manifest_json(raw):
    return json.loads(raw, object_pairs_hook=_unique_object,
                      parse_constant=_invalid_constant)


def _require_manifest(raw, expected, label):
    actual = _manifest_json(raw)

    # The Runtime schema digest names bytes, not a particular hex spelling.
    # Normalize only this field, and only valid sha256 digests. Leave all
    # other strings, source pins, keys and JSON types exactly as supplied.
    def normalize_schema_digest(manifest):
        runtime = manifest.get("runtime") if isinstance(manifest, dict) else None
        if isinstance(runtime, dict) and _matches(DIGEST, runtime.get("schema_digest")):
            return {**manifest, "runtime": {**runtime, "schema_digest": runtime["schema_digest"].lower()}}
        return manifest

    # Compare parsed JSON values, treating integers and floats as numbers
    # but keeping booleans distinct from numbers at every nesting level.
    def equal(left, right):
        if type(left) in (int, float) and type(right) in (int, float):
            return left == right
        if type(left) is not type(right):
            return False
        if isinstance(left, dict):
            return left.keys() == right.keys() and all(
                equal(left[key], right[key]) for key in left)
        if isinstance(left, list):
            return len(left) == len(right) and all(
                equal(a, b) for a, b in zip(left, right))
        return left == right

    if not equal(normalize_schema_digest(actual), normalize_schema_digest(expected)):
        raise ValueError(f"{label} manifest differs from render")


R16_CORRECTION_APP_FILES = {
    MANIFEST_PATH, "scripts/installer/release-guard.mjs", "scripts/installer/release.test.mjs",
    "scripts/installer/fixtures/release16-before-correction.json",
}


def _require_r16_manifest_correction(raw, expected):
    if _git_blob(raw) != R16_ORIGINAL_MANIFEST:
        raise ValueError("R16 correction base must have the exact originally published manifest")
    original = _manifest_json(raw)
    source = expected.get("source")
    if (not isinstance(source, dict) or not _matches(SHA, source.get("sha"))
            or source["sha"] == original["source"]["sha"]):
        raise ValueError("R16 correction requires a new exact source SHA")
    original["version"] = "0.0.16"
    original["versions"]["16"] = "0.0.16"
    original["source"]["sha"] = source["sha"]
    if json.dumps(original, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError("R16 correction must change only the version mapping and source SHA")


def verify(rendered: str, *, app: Path | None = None, ref: str | None = None,
           served_url: str | None = None, r16_correction_base: str | None = None):
    """Read back the generated copy and/or served manifest without changing either."""
    if (app is None) != (ref is None) or ref == "":
        raise ValueError("--app and --ref must be supplied together")
    if app is None and not served_url:
        raise ValueError("verify requires --app with --ref and/or --served-url")
    expected = _manifest_json(rendered)
    if r16_correction_base is not None and (app is None or not _matches(SHA, r16_correction_base)):
        raise ValueError("R16 correction verification requires --app, --ref and an exact served App base SHA")
    if app is not None:
        # Resolve once so a moving ref cannot mix different commits across checks.
        resolved = git_result(app, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}")
        head = resolved.stdout.strip()
        if resolved.returncode or not _matches(SHA, head):
            raise ValueError("App ref must identify a commit")
        pinned = expected["app"]["sha"]
        identity = git_result(app, "cat-file", "-t", pinned)
        if identity.returncode or identity.stdout.strip() != "commit":
            raise ValueError("record's app must identify an App commit")
        ancestor = git_result(app, "merge-base", "--is-ancestor", pinned, head)
        if ancestor.returncode:
            raise ValueError("record's app is not an ancestor of App ref (or ancestry unavailable)")
        if r16_correction_base is not None:
            base = r16_correction_base
            for left, right in ((pinned, base), (base, head)):
                if git_result(app, "merge-base", "--is-ancestor", left, right).returncode:
                    raise ValueError("R16 correction App base/head ancestry is unavailable or divergent")
            _require_r16_manifest_correction(git_show(app, base, MANIFEST_PATH), expected)
            changed = git_result(app, "diff", "--no-renames", "--name-only", "-z", base, head, "--")
            if changed.returncode or set(changed.stdout.split("\0")) != R16_CORRECTION_APP_FILES | {""}:
                raise ValueError("R16 correction App diff must contain only the manifest, guard and its test evidence")
        else:
            changed = git_result(app, "diff", "--no-renames", "--name-only", "-z", pinned, head, "--")
            if changed.returncode or changed.stdout.split("\0") != [MANIFEST_PATH, ""]:
                raise ValueError("App diff must change only " + MANIFEST_PATH)
        _require_manifest(git_show(app, head, MANIFEST_PATH), expected, "App")
    if served_url is not None:
        if urlsplit(served_url).scheme not in ("http", "https"):
            raise ValueError("--served-url must be HTTP(S)")
        with urlopen(served_url, timeout=30) as response:
            raw = response.read()
        actual = _manifest_json(raw)
        required = expected.get("required")
        if required is not None:
            served = actual.get("required") if isinstance(actual, dict) else None
            floor = served.get("release") if isinstance(served, dict) else None
            if type(floor) is not int or floor < required["release"]:
                raise ValueError("served required.release is below the record's floor or missing")
        _require_manifest(raw, expected, "served")


def _records(root: Path, source: str | None = None):
    if source is None:
        return {int(p.stem): p.read_text(encoding="utf-8")
                for p in (root / "releases").glob("[0-9]*.md")
                if re.fullmatch(r"[1-9][0-9]*", p.stem)}
    identity = git_result(root, "cat-file", "-t", source)
    if identity.returncode or identity.stdout.strip() != "commit":
        raise ValueError("source must identify a commit")
    listing = git_result(root, "ls-tree", "-r", "--name-only", source, "--", "releases")
    if listing.returncode:
        raise ValueError(listing.stderr.strip() or "cannot list source release records")
    result = {}
    for path in listing.stdout.splitlines():
        match = re.fullmatch(r"releases/([1-9][0-9]*)\.md", path)
        if match:
            result[int(match.group(1))] = git_show(root, source, path)
    return result


R15_HISTORICAL_DRAFT_DISPOSITION = (
    "**Historical Draft disposition:** No publication-time freeze receipt exists "
    "([owner decision, 5 Dec 2026](https://github.com/banodoco/astrid-dev/pull/2941))."
)


def finalized_number_errors(records: dict[int, str]) -> list[str]:
    """Final numbers form an uninterrupted interval; leading/trailing Drafts are allowed.

    The first recorded Final anchors the ledger, not the earliest release ever
    shipped. An interior Draft is a gap like an absent record, except for the
    explicitly disposed historical Release 15. It remains Draft for all other checks.
    """
    finalized = sorted(n for n, body in records.items()
                       if release_brief(body, strict=False)["state"] == "Final")
    covered = finalized
    if (15 in records and finalized and finalized[0] < 15 < finalized[-1]
            and 15 not in finalized):
        brief = release_brief(records[15], strict=False)
        publication = brief["sections"]["Publication"]
        header = re.split(r"^## ", records[15], maxsplit=1, flags=re.M)[0]
        states = [value for key, sep, value in key_value_lines(header, style="bold")
                  if sep and key == "State"]
        if (brief["number"] == brief["title_number"] == "15"
                and states == ["Draft"] and not brief["errors"]
                and "Not pinned." in publication
                and publication.splitlines().count(R15_HISTORICAL_DRAFT_DISPOSITION) == 1):
            covered = sorted([*finalized, 15])
    errors = []
    for left, right in zip(covered, covered[1:]):
        if right > left + 1:
            missing = str(left + 1) if right == left + 2 else f"{left + 1}-{right - 1}"
            errors.append(f"finalized release number gap: {missing} must be Final between {left} and {right}")
    return errors


def main(argv=None, *, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check").add_argument("number", type=int)
    renderer = commands.add_parser("render")
    renderer.add_argument("number", type=int)
    renderer.add_argument("--source", required=True)
    renderer.add_argument("--out", type=Path)
    verifier = commands.add_parser("verify")
    verifier.add_argument("number", type=int)
    verifier.add_argument("--source", required=True)
    verifier.add_argument("--app", type=Path)
    verifier.add_argument("--ref")
    verifier.add_argument("--served-url")
    verifier.add_argument("--r16-correction-base", help="exact previously served App SHA for #3336 only")
    args = parser.parse_args(argv)
    try:
        source = args.source if args.command in ("render", "verify") else None
        if source is not None and not _matches(SHA, source):
            raise ValueError("source must be a 40-character lowercase hex SHA")
        records = _records(Path(root), source)
        number = args.number
        if number not in records:
            raise ValueError(f"release {number} does not exist")
        body = records[number]
        previous = next((v for n in sorted(records, reverse=True) if n < number
                         and (v := final_version(records[n])) is not None), None)
        if args.command == "check":
            errors = finalized_number_errors(records) + final_errors(number, body, previous)
            if errors:
                raise ValueError("; ".join(errors))
        else:
            rendered = render(number, body, source, previous)
            if args.command == "verify":
                verify(rendered, app=args.app, ref=args.ref, served_url=args.served_url,
                       r16_correction_base=args.r16_correction_base)
            elif args.out:
                args.out.write_bytes(rendered.encode("utf-8"))
            else:
                sys.stdout.write(rendered)
    except (OSError, ValueError) as exc:
        print(f"ERROR release record: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
