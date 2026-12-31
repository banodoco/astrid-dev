"""`task landing-scope` tests: fake GitHub reads, no network."""
from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
from types import SimpleNamespace
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import landing_scope as ls

ROOT = Path(__file__).resolve().parent.parent

# The Plan 125 EA-2f Scope cell, shortened (its two repositories and their file lists).
SCOPE = ("astrid-agent `astrid/packs/rendering/actions/render/task_adapter.py` (`_clip_identity`, "
         "`execute_clip_task`), `tests/packs/rendering/test_clip_render.py`; astrid-runtime "
         "`runtime_protocol/store.py` (`freeze_clip_render_request`), `runtime_protocol/server.py` "
         "(`_clip_render`), `contract/openapi/workspace-v1.yaml`, `contract/artifacts.json`, "
         "`packages/typescript/src/generated.ts`, `tests/test_clip_render_request.py` (only quality "
         "field). Vendor adoption and cross-plan pin are orchestrator/Lead decisions.")
IN_SCOPE = ["runtime_protocol/store.py", "runtime_protocol/server.py", "contract/openapi/workspace-v1.yaml",
            "contract/artifacts.json", "packages/typescript/src/generated.ts", "tests/test_clip_render_request.py"]


def commit(sha, message):
    return {"sha": sha * 40 if len(sha) == 1 else sha.ljust(40, "0"), "commit": {"message": message}}


def fake_api(head, commits, files, *, total_commits=None, total_files=None, number=166):
    """A `get` answering the three PR reads, 100 items per page like GitHub."""
    calls = []
    pull = {"head": {"ref": head}, "base": {"ref": "release/18/main"},
            "commits": len(commits) if total_commits is None else total_commits,
            "changed_files": len(files) if total_files is None else total_files}
    listing = {"commits": commits, "files": [{"filename": name} for name in files]}

    def get(endpoint):
        calls.append(endpoint)
        base = f"/repos/banodoco/astrid-runtime/pulls/{number}"
        if endpoint == base:
            return pull
        path, _, query = endpoint.partition("?")
        kind = path.rsplit("/", 1)[-1]
        page = int(dict(part.split("=") for part in query.split("&"))["page"])
        return listing[kind][(page - 1) * 100:page * 100]

    get.calls = calls
    return get


def pr_166():
    """Modelled on astrid-runtime#166: the card's commits on top of another plan's lineage."""
    other = [commit(f"{i:x}", message) for i, message in enumerate(
        ["Expose commit and import error outcomes", "Merge release 17 final base into US-3 candidate",
         "Plan 121 RS1.1/RS1.2: require verified provider movement (WIP, unproved)",
         "TS-1: replace track role with an open status on tracks and clips",
         "Plan 126 RS1.9: match Agent and App at the status export boundary"], start=1)]
    own = [commit("e1", "EA-2f: admit optional clip quality on frozen Runtime selector"),
           commit("e2", "EA-2f: project clip quality in generated clients and schema digests"),
           commit("e3", "Merge release/18/main into task/125/EA-2f (EA-2f replay onto the Release 18 base)")]
    foreign_files = ["runtime_protocol/timeline_status.py", "runtime_protocol/visual_seam.py",
                     "tests/test_timeline_history_page_cost.py", "contract/commit-v2.md",
                     "tests/fixtures/precut-v31.tar.gz"]
    return fake_api("release/18/plan-125-ea-2f", other + own, IN_SCOPE + foreign_files), foreign_files


def pr_167(extra=()):
    """Modelled on astrid-runtime#167: re-cut from the base with the card's commits only."""
    commits = [commit("d1", "Expose saved-revision clip render requests through the product HTTP door"),
               commit("e1", "EA-2f: admit optional clip quality on frozen Runtime selector"),
               commit("e2", "EA-2f: regenerate clients, schema digests and artifact manifest")]
    return fake_api("release/18/plan-125-ea-2f-r2", commits, IN_SCOPE + list(extra), number=167)


class ScopeParsingTests(unittest.TestCase):
    def test_paths_are_grouped_by_the_repository_named_before_them(self):
        paths = ls.scope_paths(SCOPE)
        self.assertEqual(paths["astrid-agent"], ["astrid/packs/rendering/actions/render/task_adapter.py",
                                                 "tests/packs/rendering/test_clip_render.py"])
        self.assertEqual(paths["astrid-runtime"], IN_SCOPE)
        self.assertNotIn(None, paths)

    def test_symbols_branches_links_issue_refs_and_json_names_are_not_paths_or_repositories(self):
        scope = ("Read `CHANGELOG.md` and `runtime_protocol/service.py::_execute_timeline_commit`; "
                 "continue `task/125/EA-2f`, see astrid-dev#3031 and https://github.com/banodoco/"
                 "astrid-app/pull/1; astrid-runtime `config/astrid-app.json`, `tests/` and `tests/fixtures/*.json`")
        self.assertEqual(ls.scope_paths(scope), {
            None: ["CHANGELOG.md", "runtime_protocol/service.py"],
            "astrid-runtime": ["config/astrid-app.json", "tests/", "tests/fixtures/*.json"]})

    def test_directory_and_glob_patterns(self):
        self.assertTrue(ls.in_scope("tests/a/b.py", ["tests/"]))
        self.assertTrue(ls.in_scope("tests/fixtures/x.json", ["tests/fixtures/*.json"]))
        self.assertFalse(ls.in_scope("tests2/a.py", ["tests/"]))

    def test_card_names_match_whole_ids_only(self):
        self.assertTrue(ls.names_card("Merge release/18/main into task/125/EA-2f", "EA-2f"))
        self.assertTrue(ls.names_card("ea-2f: lower case", "EA-2f"))
        self.assertFalse(ls.names_card("EA-2f: quality", "EA-2"))
        self.assertFalse(ls.names_card("RS1.4: validate", "RS1"))
        self.assertTrue(ls.names_card("Close RS1.", "RS1"))

    def test_the_real_ea_2f_row_declares_its_runtime_files(self):
        row = ls.task_row(ROOT, 125, "EA-2f")
        runtime = ls.scope_paths(row.scope)["astrid-runtime"]
        self.assertIn("runtime_protocol/store.py", runtime)
        self.assertIn("conformance/typescript/generated.ts", runtime)
        self.assertNotIn("runtime_protocol/door.py", runtime)


class LineRangeScopeTests(unittest.TestCase):
    """A card may pin its edit to a line range inside one file (Plan 102's R20 TE-6 rows). What a
    reservation locks is that containing file: before this, #6737's narrow-scope guard saw no paths
    for such a card and refused it as a repository-wide reservation."""

    def test_a_line_range_names_the_containing_file(self):
        self.assertEqual(
            ls.scope_paths("Release 20 retirement. Delete `astrid-app/src/tools/video-editor/lib/"
                           "timeline-mutation-engine.ts:175-211,266-271` and its competing mutation "
                           "semantics"),
            {None: ["astrid-app/src/tools/video-editor/lib/timeline-mutation-engine.ts"]})

    def test_a_single_line_and_a_bare_file_name_pinned_to_one(self):
        self.assertEqual(ls.scope_paths("`runtime_protocol/store.py:42` and `daemon.py:7-9`"),
                         {None: ["runtime_protocol/store.py", "daemon.py"]})

    def test_several_ranges_in_one_file_reserve_it_once_under_its_repository(self):
        self.assertEqual(
            ls.scope_paths("astrid-runtime `contract/openapi/workspace-v1.yaml:12-40`, "
                           "`contract/openapi/workspace-v1.yaml:52`, `runtime_protocol/store.py:120-180`"),
            {"astrid-runtime": ["contract/openapi/workspace-v1.yaml", "runtime_protocol/store.py"]})

    def test_a_suffix_that_is_no_line_range_names_no_file(self):
        for token in ("`daemon.py:later`", "`store.py:10-20x`", "`store.py:10-20,`",
                      "`:169-172,302-305`", "`../store.py:10-20`", "`/etc/astrid/store.py:10`"):
            self.assertEqual(ls.scope_paths(token), {}, token)

    def test_r20_line_range_rows_reserve_their_file_and_are_not_refused(self):
        import task_dispatch as td

        # The R20 TE-6a and TE-6b Scope cells, verbatim.
        te_6a = ("Release 20 retirement via Plan 130's AOT-7 ledger. Delete `astrid-app/src/tools/"
                 "video-editor/lib/timeline-mutation-engine.ts:175-211,266-271` and its competing "
                 "mutation semantics")
        te_6b = ("Release 20 retirement. Delete timeline mutation dispatch in `astrid-app/src/tools/"
                 "video-editor/runtime/element-adapter.ts:212-385`, keeping `timeline-domain.ts:368-372,"
                 "505-520` strictly for read-only App projections.")
        self.assertEqual(td.card_paths(SimpleNamespace(scope=te_6a), "banodoco/astrid-app"),
                         ["astrid-app/src/tools/video-editor/lib/timeline-mutation-engine.ts"])
        self.assertEqual(td.card_paths(SimpleNamespace(scope=te_6b), "banodoco/astrid-app"),
                         ["astrid-app/src/tools/video-editor/runtime/element-adapter.ts",
                          "timeline-domain.ts"])
        self.assertIsNone(td.check_scoped({}, "banodoco/astrid-app", tuple(td.card_paths(
            SimpleNamespace(scope=te_6a), "banodoco/astrid-app"))))

    def test_a_broad_or_empty_scope_is_still_refused_unless_the_grant_opts_in(self):
        import task_dispatch as td

        for scope in ("`astrid/`", "`tests/`", "`[]`", "", "the whole repository"):
            paths = td.card_paths(SimpleNamespace(scope=scope), "banodoco/astrid-app")
            self.assertTrue(td.catch_all(paths), scope)
            with self.assertRaises(ValueError):
                td.check_scoped({}, "banodoco/astrid-app", paths)


class ReportTests(unittest.TestCase):
    def test_contaminated_landing_like_166_surfaces_foreign_files_for_review(self):
        get, foreign = pr_166()
        lines, ok = ls.report(125, "EA-2f", SCOPE, "banodoco/astrid-runtime", 166, get)
        text = "\n".join(lines)
        self.assertTrue(ok)
        self.assertIn("Commits ahead of base: 8 (3 name EA-2f, 5 do not)", text)
        self.assertIn("Files changed: 11; forecast: 6; allowed by --allow: 0; unexpected: 5", text)
        for name in foreign:
            self.assertIn(f"  {name}", lines)
        self.assertIn("Plan 121 RS1.1/RS1.2", text)
        self.assertTrue(lines[-1].startswith("ADVISORY: review 5"))

    def test_minimal_recut_like_167_passes(self):
        lines, ok = ls.report(125, "EA-2f", SCOPE, "banodoco/astrid-runtime", 167, pr_167())
        self.assertTrue(ok, lines)
        self.assertIn("Files changed: 6; forecast: 6; allowed by --allow: 0; unexpected: 0", lines)
        self.assertNotIn("Unexpected files for review:", lines)
        self.assertEqual(lines[-1], "PASS: every changed file is in EA-2f's declared scope.")

    def test_a_carried_dependency_file_is_advisory_until_acknowledged(self):
        get = pr_167(["runtime_protocol/door.py"])
        lines, ok = ls.report(125, "EA-2f", SCOPE, "banodoco/astrid-runtime", 167, get)
        self.assertTrue(ok)
        self.assertIn("  runtime_protocol/door.py", lines)
        lines, ok = ls.report(125, "EA-2f", SCOPE, "banodoco/astrid-runtime", 167, get,
                              allow=("runtime_protocol/door.py",))
        self.assertTrue(ok, lines)
        self.assertEqual(lines[lines.index("Allowed (carried, named with --allow):") + 1],
                         "  runtime_protocol/door.py")
        self.assertIn("or explicitly allowed", lines[-1])

    def test_a_repository_the_card_does_not_name_flags_every_file(self):
        lines, ok = ls.report(125, "EA-2f", "astrid-agent `astrid/x.py`", "banodoco/astrid-runtime", 167,
                              pr_167())
        self.assertFalse(ok)
        self.assertIn("Scope names no astrid-runtime files", lines[-1])

    def test_prose_paths_and_bare_file_names_count_as_scope(self):
        # The 38-L9 Scope cell writes its files in prose, not backticks (#2693 7664899054).
        scope = ("Runtime only. Serialize ServiceSupervisor._attempt in runtime_protocol/services.py, "
                 "daemon.py instance binding and focused tests. Writer branch: `task/38/38-L9-2`.")
        self.assertEqual(ls.scope_paths(scope), {None: ["runtime_protocol/services.py", "daemon.py"]})
        get = fake_api("release/18/plan-38", [commit("a", "38-L9: bind the owner")],
                       ["runtime_protocol/services.py", "runtime_protocol/daemon.py", "tests/test_l9.py"],
                       number=170)
        lines, ok = ls.report(38, "38-L9", scope, "banodoco/astrid-runtime", 170, get)
        self.assertTrue(ok)
        self.assertEqual(lines[lines.index("Unexpected files for review:") + 1:], ["  tests/test_l9.py", lines[-1]])
        lines, ok = ls.report(38, "38-L9", scope, "banodoco/astrid-runtime", 170, get,
                              allow=("tests/test_l9.py",))
        self.assertTrue(ok, lines)

    def test_a_prose_only_scope_passes_when_every_file_is_allowed_by_name(self):
        # CR-3d's Scope names its route, generators and client in words only (#2696 7664895245).
        files = ["door.py", "generators/generate.py"]
        get = fake_api("release/18/plan-128-cr-3d", [commit("c", "CR-3d: freeze clip renders")], files,
                       number=168)
        scope = "the HTTP route and its contract fields, generators and the TypeScript client"
        lines, ok = ls.report(128, "CR-3d", scope, "banodoco/astrid-runtime", 168, get, allow=files[:1])
        self.assertTrue(ok)
        self.assertIn("Scope names no astrid-runtime files", " ".join(lines))
        lines, ok = ls.report(128, "CR-3d", scope, "banodoco/astrid-runtime", 168, get, allow=tuple(files))
        self.assertTrue(ok, lines)
        self.assertIn("every file is allowed by name", " ".join(lines))

    def test_a_task_branch_into_a_release_main_flags(self):
        # astrid-runtime#170 came from task/38/38-L9-2; its landing reference job refused it.
        get = fake_api("task/38/38-L9-2", [commit("a", "38-L9: bind")], ["runtime_protocol/services.py"],
                       number=170)
        lines, ok = ls.report(38, "38-L9", "`runtime_protocol/services.py`", "banodoco/astrid-runtime", 170, get)
        self.assertFalse(ok)
        self.assertIn("must come from release/18/plan-<PP> or release/18/<topic>, not task/38/38-L9-2",
                      " ".join(lines))

    def test_listings_are_paged_and_an_incomplete_listing_flags(self):
        commits = [commit("e", f"EA-2f: step {i}") for i in range(130)]
        get = fake_api("release/18/plan-125-ea-2f", commits, IN_SCOPE, total_files=3500, number=166)
        lines, ok = ls.report(125, "EA-2f", SCOPE, "banodoco/astrid-runtime", 166, get)
        self.assertFalse(ok)
        self.assertIn("Commits ahead of base: 130 (130 name EA-2f, 0 do not)", lines)
        self.assertIn("listing is incomplete", lines[-1])
        self.assertIn("/repos/banodoco/astrid-runtime/pulls/166/commits?per_page=100&page=2", get.calls)


class CommandTests(unittest.TestCase):
    def run_main(self, arguments, get, root=ROOT):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ls.main(root, arguments, get=get)
        return code, out.getvalue(), err.getvalue()

    def test_exit_codes(self):
        get, _ = pr_166()
        code, out, _ = self.run_main(["125", "EA-2f", "--repo", "banodoco/astrid-runtime", "--pr", "166"], get)
        self.assertEqual(code, 0)
        self.assertIn("ADVISORY:", out)
        code, out, _ = self.run_main(["125", "EA-2f", "--repo", "banodoco/astrid-runtime", "--pr", "167"],
                                     pr_167())
        self.assertEqual((code, out.splitlines()[-1].split(":")[0]), (0, "PASS"))

    def test_usage_and_unknown_card(self):
        self.assertEqual(self.run_main(["125", "EA-2f", "--repo", "banodoco/astrid-runtime"], None)[0], 2)
        self.assertEqual(self.run_main(["125", "EA-2f", "--pr", "1", "--pr", "2", "--repo", "a/b"], None)[0], 2)
        code, _, err = self.run_main(["125", "NOPE", "--repo", "banodoco/astrid-runtime", "--pr", "1"],
                                     pr_167())
        self.assertEqual(code, 1)
        self.assertIn("no card 'NOPE'", err)

    def test_astrid_dev_dispatches_the_subcommand(self):
        import astrid_dev
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as tmp, patch.object(ls, "main", return_value=7) as run:
            self.assertEqual(astrid_dev.main(["task", "landing-scope", "125", "EA-2f"], root=tmp), 7)
        run.assert_called_once_with(tmp, ["125", "EA-2f"])


if __name__ == "__main__":
    unittest.main()
