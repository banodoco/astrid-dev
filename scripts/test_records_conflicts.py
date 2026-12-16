"""Offline tests for the records-only table-row conflict resolver."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from records_conflicts import Refused, records_only_reason, records_path, resolve, resolve_hunk, resolve_text
from workspace import get_workspace

REPO = "example/records"
HEADER = "| Task | Route | Progress |\n| --- | --- | --- |\n"


def table(routes=None, **progress):
    progress = {"R1.1": "open", "R1.2": "open", "R1.3": "open", "R1.4": "open", "R1.5": "open"} | {
        key.replace("_", "."): value for key, value in progress.items()}
    routes = {key: "N" for key in progress} | {key.replace("_", "."): value for key, value in (routes or {}).items()}
    return "# Tasks\n\n" + HEADER + "".join(f"| {key} Finding | {routes[key]} | {progress[key]} |\n" for key in progress)


def project_path(name):
    return (get_workspace().relative_path("projects") / "121-example" / name).as_posix()


def tasks_path():
    return project_path("tasks.md")


def inputs_path():
    return project_path("inputs.md")


class PathTests(unittest.TestCase):
    def test_only_modified_project_tasks_and_inputs_are_records(self):
        projects = get_workspace().relative_path("projects").as_posix()
        self.assertTrue(records_path(tasks_path()))
        self.assertTrue(records_path(inputs_path()))
        for path in (f"{projects}/121-example/plan.md", f"{projects}/tasks.md",
                     f"{projects}/x/tasks.md", f"{projects}/x/inputs.md", f"{projects}/121-example/evidence/tasks.md",
                     f"{projects}/121-example/evidence/inputs.md",
                     f"{projects}/121-example/../121-other/tasks.md", "scripts/tasks.md", None):
            with self.subTest(path=path):
                self.assertFalse(records_path(path))
        self.assertIsNone(records_only_reason([{"filename": tasks_path(), "status": "modified"},
                                               {"filename": inputs_path(), "status": "modified"}]))
        for files in ([], [{"filename": tasks_path(), "status": "modified"},
                           {"filename": "scripts/x.py", "status": "modified"}],
                      [{"filename": tasks_path(), "status": "added"}],
                      [{"filename": tasks_path(), "status": "renamed",
                        "previous_filename": f"{projects}/121-old/tasks.md"}]):
            with self.subTest(files=files):
                self.assertIsNotNone(records_only_reason(files))


class HunkTests(unittest.TestCase):
    def test_disjoint_modified_rows_take_each_side(self):
        base = ["| R1.3 a | open |", "| R1.4 b | open |"]
        rows, changed = resolve_hunk(base, ["| R1.3 a | open |", "| R1.4 b | done |"],
                                     ["| R1.3 a | done |", "| R1.4 b | open |"])
        self.assertEqual(rows, ["| R1.3 a | done |", "| R1.4 b | done |"])
        self.assertEqual(changed, {"R1.3", "R1.4"})

    def test_rows_appended_on_both_sides_keep_main_first(self):
        base = ["| R1.1 a | open |"]
        rows, _ = resolve_hunk(base, base + ["| R1.3 pr | open |"], base + ["| R1.2 main | open |"])
        self.assertEqual(rows, base + ["| R1.2 main | open |", "| R1.3 pr | open |"])

    def test_same_row_cell_edits_merge(self):
        base = ["| R1.4 a | N | open |", "| R1.5 b | N | open |"]
        holder = ["| R1.4 a | S | open |", "| R1.5 b | N | open |"]
        state = ["| R1.4 a | N | done |", "| R1.5 b | N | open |"]
        for ours, theirs in ((holder, state), (state, holder)):
            with self.subTest(ours=ours):
                rows, changed = resolve_hunk(base, ours, theirs)
                self.assertEqual(rows, ["| R1.4 a | S | done |", "| R1.5 b | N | open |"])
                self.assertEqual(changed, {"R1.4"})

    def test_identical_cell_edits_merge(self):
        base = ["| R1.3 a | N | open |", "| R1.4 b | N | open |"]
        rows, changed = resolve_hunk(base, ["| R1.3 a | S | done |", "| R1.4 b | N | open |"],
                                     ["| R1.3 a | S | done |", "| R1.4 b | N | open |"])
        self.assertEqual(rows, ["| R1.3 a | S | done |", "| R1.4 b | N | open |"])
        self.assertEqual(changed, {"R1.3"})

    def test_a_cell_changed_differently_on_both_sides_is_refused(self):
        with self.assertRaisesRegex(Refused, "both sides changed row R1.4"):
            resolve_hunk(["| R1.4 a | N | open |"], ["| R1.4 a | S | done |"], ["| R1.4 a | N | held |"])

    def test_rows_added_on_either_side_are_kept(self):
        base, added = ["| R1.4 a | N | open |"], ["| R1.6 c | N | open |"]
        holder, state = ["| R1.4 a | S | open |"], ["| R1.4 a | N | done |"]
        for ours, theirs in ((holder + added, state), (holder, state + added)):
            with self.subTest(ours=ours):
                rows, changed = resolve_hunk(base, ours, theirs)
                self.assertEqual(rows, ["| R1.4 a | S | done |", added[0]])
                self.assertEqual(changed, {"R1.4", "R1.6"})

    def test_refusals(self):
        base = ["| R1.3 a | open |", "| R1.4 b | open |"]
        for ours, theirs in (
            (["| R1.3 a | done |", "| R1.4 b | open |"], ["| R1.3 a | held |", "| R1.4 b | open |"]),
            (["| R1.4 b | open |", "| R1.3 a | open |"], ["| R1.3 a | open |"]),
            (["| R1.3 a | open |", "prose", "| R1.4 b | open |"], base),
            (["| --- | --- |"], base),
            (["| R1.3 a | open |", "| R1.3 c | open |"], base),
        ):
            with self.subTest(ours=ours, theirs=theirs), self.assertRaises(Refused):
                resolve_hunk(base, ours, theirs)

    def test_text_resolution_refuses_marker_lookalikes_and_prose(self):
        with self.assertRaises(Refused):
            resolve_text(table(), table(R1_4="done") + "<" * 41 + " x\n", table(R1_3="done"))
        prose = "# Tasks\n\nIntro\n"
        with self.assertRaises(Refused):
            resolve_text(prose, prose.replace("Intro", "Ours"), prose.replace("Intro", "Main"))


class ResolveTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        environment = patch.dict(os.environ, {
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"})
        environment.start()
        self.addCleanup(environment.stop)
        self.origin = self.root / "origin.git"
        self.work = self.root / "work"
        self.git(self.root, "init", "--quiet", "--bare", "-b", "main", str(self.origin))
        self.git(self.root, "clone", "--quiet", str(self.origin), str(self.work))
        self.git(self.work, "checkout", "--quiet", "-b", "main")
        self.commit("base", {tasks_path(): table(), inputs_path(): table(), "notes.md": "notes\n"})
        self.git(self.work, "push", "--quiet", "origin", "main")

    def git(self, cwd, *args):
        return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, message, files):
        for path, text in files.items():
            (self.work / path).parent.mkdir(parents=True, exist_ok=True)
            (self.work / path).write_text(text, encoding="utf-8")
        self.git(self.work, "add", "-A")
        self.git(self.work, "commit", "--quiet", "-m", message)
        return self.git(self.work, "rev-parse", "HEAD")

    def diverge(self, pr_files, main_files):
        self.git(self.work, "checkout", "--quiet", "-b", "records/x", "main")
        head = self.commit("pr", pr_files)
        self.git(self.work, "push", "--quiet", "origin", "records/x")
        self.git(self.work, "checkout", "--quiet", "main")
        main = self.commit("main", main_files)
        self.git(self.work, "push", "--quiet", "origin", "main")
        return head, main

    def api(self, head, files):
        repo = {"full_name": REPO, "default_branch": "main"}
        user = {"id": 7, "login": "agent"}
        responses = {
            f"repos/{REPO}/pulls/5": {
                "number": 5, "state": "open", "draft": False, "mergeable": False, "mergeable_state": "dirty",
                "user": user, "labels": [], "body": "", "changed_files": len(files),
                "author_association": "CONTRIBUTOR",
                "base": {"ref": "main", "repo": repo}, "head": {"ref": "records/x", "sha": head, "repo": repo}},
            f"repos/{REPO}/pulls/5/files?per_page=100": [files],
            f"repos/{REPO}/collaborators/agent/permission": {"permission": "write", "user": user},
        }
        return lambda path, paginate=False: responses[path]

    def resolve(self, head, files):
        return resolve(5, repo=REPO, git_dir=self.work, remote="origin", push=True, api=self.api(head, files))

    def remote_head(self):
        return self.git(self.root, "--git-dir", str(self.origin), "rev-parse", "refs/heads/records/x")

    def test_resolves_disjoint_adjacent_rows_with_a_merge_commit(self):
        head, main = self.diverge({tasks_path(): table(R1_4="done")}, {tasks_path(): table(R1_3="done"),
                                                                     "notes.md": "main notes\n"})
        commit, resolved = self.resolve(head, [{"filename": tasks_path(), "status": "modified"}])
        self.assertEqual(self.remote_head(), commit)
        parents = self.git(self.root, "--git-dir", str(self.origin), "rev-list", "--parents", "-n1", commit)
        self.assertEqual(parents.split()[1:], [head, main])
        merged = self.git(self.root, "--git-dir", str(self.origin), "show", f"{commit}:{tasks_path()}")
        self.assertEqual(merged + "\n", table(R1_3="done", R1_4="done"))
        self.assertEqual(resolved, [f"{tasks_path()}: R1.3, R1.4"])

    def test_refuses_the_same_row_changed_on_both_sides(self):
        head, _ = self.diverge({tasks_path(): table(R1_4="done")}, {tasks_path(): table(R1_4="held")})
        with self.assertRaisesRegex(Refused, "both sides changed row R1.4"):
            self.resolve(head, [{"filename": tasks_path(), "status": "modified"}])
        self.assertEqual(self.remote_head(), head)

    def test_refuses_non_records_files(self):
        head, _ = self.diverge({tasks_path(): table(R1_4="done"), "notes.md": "pr notes\n"},
                               {tasks_path(): table(R1_3="done")})
        with self.assertRaisesRegex(Refused, "notes.md is not a project tasks.md or inputs.md"):
            self.resolve(head, [{"filename": tasks_path(), "status": "modified"},
                                {"filename": "notes.md", "status": "modified"}])
        self.assertEqual(self.remote_head(), head)

    def test_resolves_same_row_cell_edits_with_a_merge_commit(self):
        head, main = self.diverge({tasks_path(): table(routes={"R1_4": "S"})}, {tasks_path(): table(R1_4="done")})
        commit, resolved = self.resolve(head, [{"filename": tasks_path(), "status": "modified"}])
        self.assertEqual(self.remote_head(), commit)
        parents = self.git(self.root, "--git-dir", str(self.origin), "rev-list", "--parents", "-n1", commit)
        self.assertEqual(parents.split()[1:], [head, main])
        merged = self.git(self.root, "--git-dir", str(self.origin), "show", f"{commit}:{tasks_path()}")
        self.assertEqual(merged + "\n", table(routes={"R1_4": "S"}, R1_4="done"))
        self.assertEqual(resolved, [f"{tasks_path()}: R1.4"])

    def test_admits_inputs_under_the_same_rules(self):
        head, _ = self.diverge({inputs_path(): table(routes={"R1_4": "S"})}, {inputs_path(): table(R1_4="done")})
        commit, resolved = self.resolve(head, [{"filename": inputs_path(), "status": "modified"}])
        self.assertEqual(self.remote_head(), commit)
        merged = self.git(self.root, "--git-dir", str(self.origin), "show", f"{commit}:{inputs_path()}")
        self.assertEqual(merged + "\n", table(routes={"R1_4": "S"}, R1_4="done"))
        self.assertEqual(resolved, [f"{inputs_path()}: R1.4"])

    def test_refuses_a_moved_head(self):
        head, _ = self.diverge({tasks_path(): table(R1_4="done")}, {tasks_path(): table(R1_3="done")})
        with self.assertRaisesRegex(Refused, "head branch moved"):
            self.resolve("0" * 40, [{"filename": tasks_path(), "status": "modified"}])
        self.assertEqual(self.remote_head(), head)


if __name__ == "__main__":
    unittest.main()
