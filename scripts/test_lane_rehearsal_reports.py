"""Open-branch freshness and sibling-change intersection reports, on real local git repositories."""
import os
import shutil
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import lane_intersections as li
import release_branches as rb

T0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)


class Repo:
    """A throwaway git repository with deterministic commit dates and no network."""

    def __init__(self, path: Path):
        self.path = path
        self.tick = 0
        subprocess.run(["git", "init", "-q", "-b", "main", str(path)], check=True)

    def git(self, *args, when=None):
        self.tick += 1
        stamp = (when or T0 + timedelta(minutes=self.tick)).isoformat()
        env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t",
               "GIT_COMMITTER_EMAIL": "t@example.com", "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp,
               "PATH": os.environ["PATH"], "HOME": str(self.path)}
        done = subprocess.run(["git", "-C", str(self.path), *args], capture_output=True, text=True, env=env)
        if done.returncode:
            raise AssertionError(f"git {args}: {done.stderr}")
        return done.stdout.strip()

    def commit(self, message, files=None, delete=(), rename=(), when=None):
        for name in delete:
            target = self.path / name
            shutil.rmtree(target) if target.is_dir() else target.unlink()
        for old, new in rename:
            (self.path / new).parent.mkdir(parents=True, exist_ok=True)
            (self.path / old).rename(self.path / new)
        for name, body in (files or {}).items():
            target = self.path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message, when=when)
        return self.git("rev-parse", "HEAD")

    def branch(self, name, start):
        self.git("checkout", "-q", "-B", name, start)

    def head(self, name):
        return self.git("rev-parse", name)


BASE = {
    "astrid/__init__.py": "",
    "tests/__init__.py": "",
    "astrid/packs/__init__.py": "",
    "tests/packs/__init__.py": "",
    "astrid/packs/h3_av/__init__.py": "pack\n",
    "astrid/packs/h3_av/pass.py": "def run():\n    return 1\n",
    "astrid/packs/h3_av/shared/generation.py": "x = 1\n",
    "tests/packs/h3_av/test_handle_admission.py": "def test_reuse():\n    pass\n",
    "lib/a.py": "A\n",
    "lib/b.py": "B\n",
    "lib/long.py": "".join(f"line {n}\n" for n in range(40)),
    "pyproject.toml": "[project]\nname = 'x'\n",
    "contract.md": "".join(f"row {n}\n" for n in range(30)),
}


class GitCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Repo(Path(tmp.name))
        self.base = self.repo.commit("base", BASE)

    def plan(self, name, **change):
        self.repo.branch(name, self.base)
        return self.repo.commit(name, **change)

    def delta(self, plan, head):
        return li.plan_delta(self.repo.path, plan, self.base, head)

    def findings(self, plans, **kwargs):
        return li.intersections([self.delta(p, h) for p, h in plans.items()], **kwargs)


class DeltaTests(GitCase):
    def test_name_status_keeps_both_sides_of_a_rename_and_every_deletion(self):
        head = self.plan("p", rename=[("lib/a.py", "lib/moved a.py")], delete=["lib/b.py"],
                         files={"lib/new.py": "N\n"})
        delta = self.delta("p", head)
        self.assertEqual(delta.removed, {"lib/a.py", "lib/b.py"})
        self.assertEqual(delta.written, {"lib/moved a.py", "lib/new.py"})
        renamed = [c for c in delta.changes if c.status == "R"]
        self.assertEqual([(c.old, c.path) for c in renamed], [("lib/a.py", "lib/moved a.py")])

    def test_delta_ignores_what_the_release_did_after_the_plan_forked(self):
        head = self.plan("p", files={"lib/new.py": "N\n"})
        self.repo.branch("main", self.base)
        later = self.repo.commit("release moves", {"lib/b.py": "B2\n"})
        self.assertEqual(li.plan_delta(self.repo.path, "p", later, head).written, {"lib/new.py"})

    def test_removed_directories_are_only_whole_packages(self):
        head = self.plan("p", delete=["lib/a.py", "astrid/packs/h3_av"])
        self.assertEqual(self.delta("p", head).removed_dirs, ["astrid/packs/h3_av"])

    def test_missing_commit_is_not_verified(self):
        with self.assertRaises(li.NotVerified):
            li.plan_delta(self.repo.path, "p", self.base, "9" * 40)


class IntersectionTests(GitCase):
    def test_clean_siblings_report_nothing(self):
        a = self.plan("a", files={"lib/a.py": "A2\n"})
        b = self.plan("b", files={"lib/b.py": "B2\n", "docs/new.md": "d\n"})
        self.assertEqual(self.findings({"107": a, "141": b}), [])

    def test_delete_vs_edit_holds_until_a_successor_owns_it(self):
        gone = self.plan("gone", delete=["lib/a.py"])
        edit = self.plan("edit", files={"lib/a.py": "A2\n"})
        found = self.findings({"10": gone, "20": edit})
        self.assertEqual([(f.kind, f.a, f.b, f.paths, f.hold) for f in found],
                         [("delete-vs-edit", "10", "20", ["lib/a.py"], True)])
        owned = self.findings({"10": gone, "20": edit}, successors={"lib": "30"})
        self.assertEqual([(f.kind, f.hold, f.note) for f in owned],
                         [("delete-vs-edit", False, "successor: plan 30")])

    def test_removed_package_descendant_107_edits_inside_what_141_deletes(self):
        removes = self.plan("141", delete=["astrid/packs/h3_av"])
        edits = self.plan("107", files={"astrid/packs/h3_av/pass.py": "def run():\n    return 2\n"})
        found = self.findings({"141": removes, "107": edits})
        self.assertEqual([(f.kind, f.a, f.b, f.hold) for f in found], [("removed-package-descendant", "141", "107", True)])
        self.assertEqual(found[0].paths, ["astrid/packs/h3_av/ <- astrid/packs/h3_av/pass.py"])
        # a file added inside the removed package is the same finding, not a delete-vs-edit of the pack's own files
        adds = self.plan("108", files={"astrid/packs/h3_av/new_pass.py": "n\n"})
        self.assertEqual([f.kind for f in self.findings({"141": removes, "108": adds})], ["removed-package-descendant"])

    def test_successor_for_the_package_clears_the_hold_but_stays_reported(self):
        removes = self.plan("141", delete=["astrid/packs/h3_av"])
        edits = self.plan("107", files={"astrid/packs/h3_av/shared/generation.py": "x = 2\n"})
        found = self.findings({"141": removes, "107": edits}, successors={"astrid/packs/h3_av": "141"})
        self.assertEqual([(f.kind, f.hold) for f in found], [("removed-package-descendant", False)])
        partial = self.findings({"141": removes, "107": edits}, successors={"astrid/packs/h3_av/shared": "150"})
        self.assertTrue(partial[0].hold is False and "plan 150" in partial[0].note)
        wrong = self.findings({"141": removes, "107": edits}, successors={"tests": "150"})
        self.assertTrue(wrong[0].hold)

    def test_a_package_with_a_surviving_file_is_not_removed_and_edits_are_plain_delete_vs_edit(self):
        removes = self.plan("141", delete=["astrid/packs/h3_av/pass.py"])
        edits = self.plan("107", files={"astrid/packs/h3_av/pass.py": "def run():\n    return 2\n"})
        self.assertEqual([f.kind for f in self.findings({"141": removes, "107": edits})], ["delete-vs-edit"])

    def test_pure_rename_with_edit_at_the_old_path_is_a_note(self):
        renames = self.plan("r", rename=[("lib/long.py", "lib/longer.py")])
        edits = self.plan("e", files={"lib/long.py": "".join(f"line {n}\n" for n in range(40)).replace("line 3\n", "line 3!\n")})
        found = self.findings({"10": renames, "20": edits})
        self.assertEqual([(f.kind, f.a, f.b, f.hold, f.paths) for f in found],
                         [("rename-vs-edit", "10", "20", False, ["lib/long.py -> lib/longer.py"])])

    def test_rename_that_also_rewrites_the_file_holds_against_an_edit_at_the_old_path(self):
        body = "".join(f"line {n}\n" for n in range(40))
        renames = self.plan("r", rename=[("lib/long.py", "lib/longer.py")])
        self.repo.commit("rewrite", {"lib/longer.py": body.replace("line 1\n", "one\n").replace("line 2\n", "two\n")
                                      .replace("line 4\n", "four\n").replace("line 6\n", "six\n")
                                      .replace("line 8\n", "eight\n").replace("line 10\n", "ten\n")})
        head = self.repo.head("r")
        edits = self.plan("e", files={"lib/long.py": body.replace("line 30\n", "thirty\n")})
        found = self.findings({"10": head, "20": edits})
        rename = [f for f in found if f.kind == "rename-vs-edit"]
        self.assertEqual([(f.hold, "rewrites" in f.note) for f in rename], [(True, True)])

    def test_shared_edit_is_reported_and_holds_only_when_the_merge_conflicts(self):
        text = BASE["contract.md"]
        top = self.plan("top", files={"contract.md": text.replace("row 1\n", "top\n")})
        bottom = self.plan("bottom", files={"contract.md": text.replace("row 28\n", "bottom\n")})
        same = self.plan("same", files={"contract.md": text.replace("row 1\n", "other\n")})
        clean = self.findings({"10": top, "20": bottom})
        self.assertEqual([(f.kind, f.hold) for f in clean], [("shared-edit", False)])
        merged = li.merge_conflicts(self.repo.path, top, bottom)
        self.assertEqual(merged, [])
        clash = li.merge_conflicts(self.repo.path, top, same)
        self.assertEqual(clash, ["contract.md"])
        held = self.findings({"10": top, "30": same}, conflicts={("10", "30"): clash})
        self.assertEqual([(f.kind, f.hold) for f in held], [("shared-edit", True)])
        self.assertIn("contract.md", held[0].note)

    def test_forecast_scopes_meet_actual_deltas(self):
        removes = self.plan("141", delete=["astrid/packs/h3_av"])
        edits = self.plan("107", files={"lib/a.py": "A2\n"})
        found = self.findings({"141": removes, "107": edits},
                              forecasts={"150": ["astrid/packs/h3_av/shared/*.py"], "160": ["lib"]})
        kinds = sorted((f.kind, f.a, f.b, f.hold) for f in found)
        self.assertEqual(kinds, [("forecast-overlap", "141", "150", True), ("forecast-overlap", "160", "107", False)])

    def test_sm_readmission_replay(self):
        """The historical shape: the extraction deleted the H3 pack and its admission test while a sibling
        plan still wrote to both, and nothing named who owned the guard afterwards."""
        extraction = self.plan("EX-4", delete=["astrid/packs/h3_av", "tests/packs/h3_av"],
                               files={"pyproject.toml": "[project]\nname = 'x'\n# default switched\n"})
        passes = self.plan("107", files={"astrid/packs/h3_av/pass.py": "def run():\n    return 2\n",
                                         "tests/packs/h3_av/test_handle_admission.py":
                                             "def test_reuse():\n    assert True\n"})
        guard = self.plan("EX-14", files={"tests/packs/steerable_motion/test_handle_admission.py": "g\n"})
        plans = {"141": extraction, "107": passes, "144": guard}
        found = self.findings(plans)
        self.assertEqual(sorted((f.kind, f.a, f.b, f.hold) for f in found), [
            ("removed-package-descendant", "141", "107", True)] * 2)
        self.assertEqual(sorted(p for f in found for p in f.paths), [
            "astrid/packs/h3_av/ <- astrid/packs/h3_av/pass.py",
            "tests/packs/h3_av/ <- tests/packs/h3_av/test_handle_admission.py"])
        owned = self.findings(plans, successors={"astrid/packs/h3_av": "141", "tests/packs/h3_av": "144"})
        self.assertEqual([f.hold for f in owned], [False, False])


class FreshnessTests(GitCase):
    def setUp(self):
        super().setUp()
        self.now = T0 + timedelta(days=3)

    def fresh(self, plan_head, release_head):
        return rb.branch_freshness(self.repo.path, "astrid-agent", "release/14/plan-107", release_head, plan_head,
                                   now=self.now)

    def test_up_to_date_branch_contains_the_release_head(self):
        release = self.repo.commit("release", {"lib/b.py": "B2\n"})
        self.repo.branch("plan", release)
        plan = self.repo.commit("plan work", {"lib/a.py": "A2\n"})
        report = self.fresh(plan, release)
        self.assertEqual((report.ahead, report.behind, report.contains_release_head, report.status),
                         (1, 0, True, "fresh"))
        self.assertEqual((report.overlap, report.oldest_unmerged, report.overdue), ([], None, False))
        self.assertEqual((report.release_head, report.plan_head), (release, plan))

    def test_behind_with_overlapping_release_commits_is_reported_with_the_files(self):
        plan = self.plan("plan", files={"lib/a.py": "A-plan\n", "lib/long.py": "mine\n"})
        self.repo.branch("rel", self.base)
        self.repo.commit("release one", {"lib/a.py": "A-release\n"}, when=self.now - timedelta(hours=2))
        release = self.repo.commit("release two", {"lib/b.py": "B2\n"}, when=self.now - timedelta(hours=1))
        report = self.fresh(plan, release)
        self.assertEqual((report.ahead, report.behind, report.contains_release_head), (1, 2, False))
        self.assertEqual(report.overlap, ["lib/a.py"])
        self.assertEqual(report.synced_at, self.repo.git("show", "-s", "--format=%cI", self.base))
        self.assertFalse(report.overdue)
        self.assertEqual(report.status, "behind, overlapping release changes")
        self.assertIn("changed on both sides since the base: lib/a.py", "\n".join(report.lines()))

    def test_a_release_commit_older_than_a_day_is_past_the_forward_merge(self):
        plan = self.plan("plan", files={"lib/a.py": "A-plan\n"})
        self.repo.branch("rel", self.base)
        release = self.repo.commit("release", {"lib/b.py": "B2\n"}, when=self.now - timedelta(hours=30))
        report = self.fresh(plan, release)
        self.assertEqual((report.behind, report.overlap, report.overdue), (1, [], True))
        self.assertEqual(report.status, "behind, past the daily forward-merge")

    def test_a_renamed_file_overlaps_through_both_sides(self):
        plan = self.plan("plan", rename=[("lib/long.py", "lib/longer.py")])
        self.repo.branch("rel", self.base)
        release = self.repo.commit("release", {"lib/long.py": BASE["lib/long.py"].replace("line 3\n", "x\n")})
        self.assertEqual(self.fresh(plan, release).overlap, ["lib/long.py"])


class LaneReportTests(GitCase):
    def rows(self, plans, state="open"):
        rows = [{"repo": "astrid-agent", "branch": "release/14/main", "role": "release", "cut": self.base,
                 "state": "open", "head": self.repo.head("main")}]
        for number, head in plans.items():
            rows.append({"repo": "astrid-agent", "branch": f"release/14/plan-{number}", "role": f"plan {number}",
                         "cut": self.base, "state": state, "head": head})
        return rows

    def test_lane_reports_cover_open_plan_rows_only_and_say_what_they_could_not_read(self):
        removes = self.plan("141", delete=["astrid/packs/h3_av"])
        edits = self.plan("107", files={"astrid/packs/h3_av/pass.py": "def run():\n    return 2\n"})
        self.repo.branch("main", self.base)
        rows = self.rows({"141": removes, "107": edits})
        rows.append({**rows[1], "branch": "release/14/plan-99", "role": "plan 99", "state": "merged"})
        rows.append({**rows[1], "branch": "release/14/plan-98", "role": "plan 98", "head": "9" * 40})
        fresh, found, unverified = rb.lane_reports(rows, {"astrid-agent": self.repo.path}, now=T0)
        self.assertEqual(sorted(f.plan_head for f in fresh), sorted([removes, edits]))
        self.assertEqual([(f.kind, f.hold) for _, f in found], [("removed-package-descendant", True)])
        self.assertEqual(len(unverified), 1)
        self.assertIn("plan-98", unverified[0])
        _, _, none = rb.lane_reports(rows[:3], {}, now=T0)
        self.assertEqual(none, ["astrid-agent: no --clone, 2 open plan branch(es) not compared"])

    def test_simulate_merge_turns_a_clashing_shared_edit_into_a_hold(self):
        text = BASE["contract.md"]
        one = self.plan("one", files={"contract.md": text.replace("row 1\n", "one\n")})
        two = self.plan("two", files={"contract.md": text.replace("row 1\n", "two\n")})
        self.repo.branch("main", self.base)
        rows = self.rows({"10": one, "20": two})
        clones = {"astrid-agent": self.repo.path}
        plain = rb.lane_reports(rows, clones, now=T0)[1]
        self.assertEqual([(f.kind, f.hold) for _, f in plain], [("shared-edit", False)])
        simulated = rb.lane_reports(rows, clones, now=T0, simulate_merge=True)[1]
        self.assertEqual([(f.kind, f.hold) for _, f in simulated], [("shared-edit", True)])

    def test_pairs_rejects_a_malformed_option(self):
        self.assertEqual(rb.pairs(["a=b=c"], "--x"), [("a", "b=c")])
        with self.assertRaises(ValueError):
            rb.pairs(["nope"], "--x")


if __name__ == "__main__":
    unittest.main()
