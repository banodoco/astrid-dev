"""DD-4: exercise moved workspace roots and refuse structural path literals.

The live copy contains the working bytes of tracked files, not a second
fixture repository. Only the scratch declaration and live Markdown references
are relocated; production Python, existing tests, and frozen history are not
rewritten. The ordinary suite runs on the ordinary checkout in docs.yml.
"""
from __future__ import annotations

import ast
from collections import Counter
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
FROZEN = (PurePosixPath("docs/ledger"), PurePosixPath("docs/handoffs"))

# Release 16 tooling landed after Plan 114 was cut and still spells its paths.
# Skipped until the rename window (DD-5) moves it onto workspace.py; then delete this set.
RELEASE_16_TOOLING = {"release_record.py", "release_gate.py"}

# Narrow, counted exceptions for values that happen to spell a current path.
# Declaration lookup keys (relative_path) and mapping keys are handled separately.
# Each exception is tied to its function; an extra occurrence still fails.
ALLOW = {
    ("auto_merge.py", "eligibility_reason", "releases"): "declared path key iterated with relative_path",
    ("auto_merge.py", "eligibility_reason", "vision"): "declared path key iterated with relative_path",
    ("checks.py", "_workspace_roots", "releases"): "declared path key iterated with relative_path",
    ("checks.py", "_workspace_roots", "vision"): "declared path key iterated with relative_path",
    ("check_docs.py", "release_errors", "agent"): "product publication manifest field, not a folder",
    ("check_gap_boundaries.py", "affected_gaps", "vision/gaps"): "historical Git tree path before relocation",
    ("ember_runner.py", "_source_binding_heads", "agent"): "source-binding.json checkouts field, not a folder",
    ("otto_dev.py", "_dev_release_released", "releases"): "declared path key read through _dev_relative",
    ("task_dispatch.py", "<module>", "agent"): "omp host home segment (~/.omp/agent), not the workspace folder",
}


def declaration(root):
    return tomllib.loads((root / "otto.toml").read_text(encoding="utf-8"))


def path_literals(path, source, paths):
    """Report AST string constants, including literal f-string prefixes."""
    tree = ast.parse(source, filename=path)
    parent = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    words = set(paths.values())
    used = Counter()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
            continue
        value = node.value
        if not any(value == word or value.startswith(word + "/") for word in words):
            continue
        owner = parent.get(node)
        # Dict entries and string subscripts are data keys, not path values.
        if isinstance(owner, ast.Dict) and any(key is node for key in owner.keys):
            continue
        if isinstance(owner, ast.Subscript) and owner.slice is node:
            continue
        # The workspace API takes a declaration key, not the path's spelling.
        if (isinstance(owner, ast.Call) and isinstance(owner.func, ast.Attribute)
                and owner.func.attr == "relative_path" and owner.args
                and owner.args[0] is node and value in paths):
            continue
        while owner is not None and not isinstance(owner, (ast.FunctionDef, ast.AsyncFunctionDef)):
            owner = parent.get(owner)
        key = (path, owner.name if owner else "<module>", value)
        used[key] += 1
        if key in ALLOW and used[key] == 1:
            continue
        yield f"{path}:{node.lineno}:{node.col_offset + 1}: {value!r} is a declared path; use workspace.py"


class Relocation:
    """Rename every declared component, with gaps moved independently of vision."""

    def __init__(self, paths):
        self.old = {key: PurePosixPath(value) for key, value in paths.items()}
        prefixes = {PurePosixPath(*path.parts[:depth])
                    for path in self.old.values()
                    for depth in range(1, len(path.parts) + 1)}
        self.prefixes = sorted(prefixes, key=lambda path: (-len(path.parts), path.as_posix()))
        self.new = {key: self.move(path).as_posix() for key, path in self.old.items()}

    def move(self, path):
        # Exercise the separate gaps declaration, not just renamed nesting.
        if path.is_relative_to(self.old["gaps"]):
            return PurePosixPath("dd4-outcomes") / path.relative_to(self.old["gaps"])
        for prefix in self.prefixes:
            if path.is_relative_to(prefix):
                renamed = PurePosixPath(*("dd4-" + part for part in prefix.parts))
                return renamed / path.relative_to(prefix)
        return path

    def write_declaration(self, target, original):
        section = None
        lines = []
        for line in original.splitlines(keepends=True):
            heading = re.match(r"^\s*\[([^\[\]]+)\]\s*(?:#.*)?$", line.strip())
            if heading:
                section = heading[1]
            elif line.lstrip().startswith("[["):
                section = None
            if section == "paths":
                assignment = re.match(r"^(\s*([A-Za-z0-9_-]+)\s*=\s*).*$", line.rstrip("\n"))
                if assignment and assignment[2] in self.new:
                    line = assignment[1] + json.dumps(self.new[assignment[2]]) + "\n"
            lines.append(line)
        target.write_text("".join(lines), encoding="utf-8")

    def write_check_policy(self, target):
        """Rebase literal TP-10 source selectors in the scratch declaration.

        The preceding paths-only assertion remains independent. Policy paths
        are authored references to those roots, not another discovery rule.
        """
        config = declaration(target.parent)
        policy = config["check_policies"]["markdown-links"]
        required = [self.move(PurePosixPath(path)).as_posix()
                    for path in policy["required_files"]]
        library = self.old["templates"].parent
        anchor_roots = (self.old["agent"], library) + (
            () if self.old["pack_templates"].is_relative_to(library)
            else (self.old["pack_templates"],))

        def pattern(roots):
            alternatives = "|".join(re.escape(path.as_posix()) for path in roots)
            return rf"(?:{alternatives})/.+\.md|docs/[^/]+\.md"

        if config["link_anchors"]["target_pattern"] != pattern(anchor_roots):
            raise ValueError("update the relocated anchor policy for the authored target domain")
        anchors = pattern(tuple(self.move(path) for path in anchor_roots))
        updates = {
            ("check_policies.markdown-links", "required_files"): required,
            ("link_anchors", "target_pattern"): anchors,
        }
        seen = set()
        section = None
        lines = []
        for line in target.read_text(encoding="utf-8").splitlines(keepends=True):
            heading = re.match(r"^\s*\[([^\[\]]+)\]\s*(?:#.*)?$", line.strip())
            if heading:
                section = heading[1]
            elif line.lstrip().startswith("[["):
                section = None
            assignment = re.match(r"^(\s*([A-Za-z0-9_-]+)\s*=\s*).*$", line.rstrip("\n"))
            if assignment and (key := (section, assignment[2])) in updates:
                line = assignment[1] + json.dumps(updates[key]) + "\n"
                seen.add(key)
            lines.append(line)
        if seen != set(updates):
            raise ValueError(f"missing authored policy fields: {set(updates) - seen}")
        target.write_text("".join(lines), encoding="utf-8")
        config["check_policies"]["markdown-links"]["required_files"] = required
        config["link_anchors"]["target_pattern"] = anchors
        return config

    def rewrite_markdown(self, text, old, new):
        # Rebase local links, including relative links within nested roots.
        # External URLs and their historical revisions are never rewritten.
        def link(match):
            value = match[1]
            address, title_sep, title = value.partition(' "')
            angled = address.startswith("<") and address.endswith(">")
            address = address[1:-1] if angled else address
            if address.startswith(("#", "/", "//")) or re.match(r"^[A-Za-z][\w+.-]*:", address):
                return match[0]
            filename = re.split(r"[#?]", address, maxsplit=1)[0]
            if not filename:
                return match[0]
            suffix = address[len(filename):]
            target = PurePosixPath(posixpath.normpath((old.parent / filename).as_posix()))
            moved = self.move(target)
            relative = posixpath.relpath(moved.as_posix(), new.parent.as_posix())
            if target == moved and old.parent == new.parent:
                return match[0]
            if posixpath.normpath(filename) == relative:
                return match[0]
            if filename.endswith("/") and not relative.endswith("/"):
                relative += "/"
            address = relative + suffix
            if angled:
                address = "<" + address + ">"
            return "](" + address + title_sep + title + ")"

        text = re.sub(r"\]\(([^)\n]+)\)", link, text)
        # The copyable message names its own live brief from the checkout root.
        # Move that reference with its file, leaving other prose and URLs untouched.
        if old.parent.name == "briefs" and old.is_relative_to(self.old["releases"]):
            before, heading, rest = text.partition("\n## Launch\n")
            launch, end, after = rest.partition("\n## ")
            launch = re.sub(rf"(?<![\w/.-]){re.escape(old.as_posix())}(?![\w/-]|\.\w)",
                            lambda _: new.as_posix(), launch)
            text = before + heading + launch + end + after
        # Agent-test cover/brief metadata is root-relative, unlike Markdown links.
        if old.parent == PurePosixPath("agent-tests/cases") and text.startswith("---\n"):
            end = text.find("\n---\n", 4)
            if end != -1:
                def ref(match):
                    path, sep, fragment = match[2].partition("#")
                    moved = self.move(PurePosixPath(path))
                    return match[1] + moved.as_posix() + sep + fragment
                front = re.sub(r"(?m)^((?:covers|brief):[ \t]+|  - )([^\s\n]+)$", ref, text[:end])
                text = front + text[end:]
        return text


def tracked(root):
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
    return [PurePosixPath(os.fsdecode(path)) for path in raw.split(b"\0") if path]


class RenamedPathsTests(unittest.TestCase):
    def test_scan_declared_path_literals(self):
        paths = declaration(ROOT)["paths"]
        failures = []
        for script in sorted((ROOT / "scripts").glob("*.py")):
            if (script.name.startswith("test_") or script.name == "workspace.py"
                    or script.name in RELEASE_16_TOOLING):
                continue
            failures.extend(path_literals(script.name, script.read_text(encoding="utf-8"), paths))
        self.assertEqual(failures, [], "\n".join(failures))
        # Check the scan's discrimination without writing to the real checkout.
        sample = next(iter(paths.values()))
        self.assertEqual(list(path_literals("probe.py", f"data = {{{sample!r}: 1}}\n", paths)), [])
        self.assertEqual(len(list(path_literals("probe.py", f"p = {sample!r}\n", paths))), 1)

    def test_renamed_copy(self):
        config = declaration(ROOT)
        relocation = Relocation(config["paths"])
        self.assertFalse(PurePosixPath(relocation.new["gaps"]).is_relative_to(
            PurePosixPath(relocation.new["vision"])))
        with tempfile.TemporaryDirectory(prefix="astrid-renamed-") as directory:
            copy = Path(directory).resolve() / "repo"
            copy.mkdir()
            for old in tracked(ROOT):
                new = relocation.move(old)
                src, dst = ROOT / old, copy / new
                dst.parent.mkdir(parents=True, exist_ok=True)
                self.assertFalse(dst.exists() or dst.is_symlink(), f"relocation collision: {old} -> {new}")
                if src.is_symlink():
                    dst.symlink_to(os.readlink(src))
                else:
                    shutil.copy2(src, dst)
                    if (old.suffix == ".md"
                            and not any(old.is_relative_to(prefix) for prefix in FROZEN)
                            and not old.is_relative_to(PurePosixPath("scripts/fixtures"))):
                        text = src.read_text(encoding="utf-8")
                        dst.write_text(relocation.rewrite_markdown(text, old, new), encoding="utf-8")
            relocation.write_declaration(copy / "otto.toml", (ROOT / "otto.toml").read_text(encoding="utf-8"))
            self.assertEqual(declaration(copy), {**config, "paths": relocation.new})
            relocated_policy = relocation.write_check_policy(copy / "otto.toml")
            self.assertEqual(declaration(copy), relocated_policy)
            self.assertEqual(relocated_policy["paths"], relocation.new)
            self.assertEqual(relocated_policy["check_policies"]["markdown-links"]["exclude"],
                             config["check_policies"]["markdown-links"]["exclude"])
            self.assertEqual(relocated_policy["check_policies"]["link-anchors"]["exclude"],
                             config["check_policies"]["link-anchors"]["exclude"])
            for key, old in relocation.old.items():
                target = copy / relocation.new[key]
                self.assertNotEqual(old.as_posix(), relocation.new[key])
                self.assertFalse((copy / old).exists() or (copy / old).is_symlink(), str(old))
                if key != "skills_output":
                    self.assertTrue(target.is_dir(), str(target))
            for prefix in FROZEN:
                for path in (ROOT / prefix).rglob("*"):
                    if path.is_file() and (copy / path.relative_to(ROOT)).is_file():
                        self.assertEqual(path.read_bytes(), (copy / path.relative_to(ROOT)).read_bytes())

            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
            # A fresh Git index is needed by shared block views and ledger checks.
            # Do not carry credentials, config, hooks, generated output, or history
            # from the real checkout into the scratch repository.
            def run(*args):
                result = subprocess.run(args, cwd=copy, env=env, text=True,
                                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                self.assertEqual(result.returncode, 0,
                                 " ".join(args) + "\n" + result.stdout)
            run("git", "init", "-q", "--template=")
            sys.path.insert(0, str(ROOT / "scripts"))
            try:
                from workspace import repository_identity
                identity = repository_identity(ROOT)
            finally:
                sys.path.pop(0)
            if identity:
                run("git", "remote", "add", "origin", "https://github.com/" + identity + ".git")
            run("git", "add", "-f", "--", ".")
            run("git", "-c", "user.name=Renamed paths test", "-c", "user.email=renamed@example.invalid",
                "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
                "commit", "-qm", "Scratch relocated workspace")

            dev = (sys.executable, "scripts/astrid_dev.py")
            run(*dev, "sync")
            run(*dev, "skills", "build")
            run(*dev, "check")
            # Run the installed Otto CLI, not a local subset of its checks.
            otto = (sys.executable, "-m", "otto.cli", "check")
            run(*otto)

            # A moved agent target must still be in the actual Otto heading
            # domain. A green check alone could hide a stale target pattern.
            probe = copy / "dd3-policy-probe.md"
            agent_target = PurePosixPath(relocation.new["agent"]) / "start.md"
            self.assertTrue((copy / agent_target).is_file())
            probe.write_text(
                f"[missing file](dd3-no-such-file.md)\n\n"
                f"[missing heading]({agent_target}#dd3-no-such-heading)\n",
                encoding="utf-8")
            try:
                result = subprocess.run(otto, cwd=copy, env=env, text=True,
                                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("ERROR markdown-links: dd3-policy-probe.md: missing link target dd3-no-such-file.md",
                              result.stdout)
                self.assertIn(f"ERROR link-anchors: dd3-policy-probe.md: link to {agent_target}#dd3-no-such-heading matches no heading",
                              result.stdout)
                self.assertNotIn("Traceback", result.stdout)
            finally:
                probe.unlink()
            # The full moved tree includes the actual reviewer gap. Verify
            # ordered primary/supporting refs in the public projection, not
            # merely that generated views and the graph can be constructed.
            run(sys.executable, "-c", """
import sys
sys.path.insert(0, 'scripts')
from export_public_vision import build
from project_delivery import load_delivery
from workspace import ROOT
page = build(ROOT, '0' * 40)
gap = next(item for item in page['gaps'] if item['id'] == 'CA-005')
assert gap['aspiration'] == 'pillar:shared-endeavour/many-hands-one-clear-way-in'
assert gap['supportingAspirations'] == ['principle:open-by-design/open-decisions-and-working-knowledge']
assert gap['primaryAppliesTo'] == 'pillar:shared-endeavour'
assert gap['appliesTo'] == ['pillar:shared-endeavour', 'principle:open-by-design']
assert gap['githubUrl'].endswith('/dd4-outcomes/CA-005-parallel-contribution.md')
load_delivery(ROOT)
""")
            self.assertTrue(any((copy / relocation.new["skills_output"]).glob("*/SKILL.md")),
                            "skills build did not populate the relocated output")
            for old in relocation.old.values():
                self.assertFalse((copy / old).exists() or (copy / old).is_symlink(),
                                 f"command recreated the original root: {old}")


if __name__ == "__main__":
    unittest.main()
