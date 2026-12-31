"""ci compare: base selection, refusals, union across shards, verbose-line parsing, --known, exit codes, RULING line."""
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location("ci_compare", Path(__file__).resolve().parent / "ci_compare.py")
cc = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(cc)

REPO = "o/r"
STAMP = "2026-12-08T21:13:51.3428504Z "
# R18 steerable-motion 141/EX-3: the parent's push run died in setup, before pytest, so its job has no result.
SETUP_DEATH = "focused proof: expected exactly one Proof: trailer\n"


def log(passed=(), failed=(), final=True, noise=False):
    rows = [f"{t} PASSED [ 50%]" for t in passed] + [f"{t} FAILED [100%]" for t in failed]
    if noise:
        rows.insert(1, "ERROR    astrid.core.execution.generic_host:generic_host.py:18190 boom")
    rows = ["============================= test session starts =============================="] + rows
    rows += ["=========================== short test summary info ============================"]
    rows += [f"FAILED {t} - assert" for t in failed]
    if final:
        rows += [f"= {len(failed)} failed, {len(passed)} passed in 1.00s ="]
    return "".join(STAMP + r + "\n" for r in rows)


class FakeGh:
    """runs: {id: dict(sha, status, jobs=[(name, conclusion, log)], created, workflow_id)}."""

    def __init__(self, runs, parents, ancestors=()):
        self.runs, self.parents, self.ancestors = runs, parents, set(ancestors)
        self.log_calls = 0

    def api(self, path):
        bare = path.split("?")[0]
        parts = bare.split("/")
        if parts[-2:-1] == ["runs"] and "actions" in parts and parts[-3] == "actions":
            r = self.runs.get(int(parts[-1]))
            if not r:
                raise cc.GhError("not found")
            return {"id": int(parts[-1]), "name": "CI", "workflow_id": 7, "head_sha": r["sha"], "status": r["status"],
                    "conclusion": r.get("conclusion", "failure"), "created_at": r.get("created", "")}
        if bare.endswith("/jobs"):
            rid = int(parts[-2])
            return {"jobs": [{"id": rid * 100 + i, "name": n, "status": "completed" if self.runs[rid]["status"] == "completed" else "in_progress",
                              "conclusion": c} for i, (n, c, _) in enumerate(self.runs[rid]["jobs"])]}
        if parts[-2] == "commits":
            return {"parents": [{"sha": p} for p in self.parents.get(parts[-1], [])]}
        if parts[-2] == "workflows" or bare.endswith("/runs"):
            sha = dict(q.split("=") for q in path.split("?")[1].split("&")).get("head_sha") if "head_sha=" in path else None
            return {"workflow_runs": [{"id": i, "head_sha": r["sha"], "conclusion": r.get("conclusion", "failure"),
                                       "created_at": r.get("created", "")}
                                      for i, r in self.runs.items() if r["status"] == "completed" and (sha is None or r["sha"] == sha)]}
        if parts[-2] == "compare":
            base, head = parts[-1].split("...")
            if base in self.ancestors:
                return {"status": "ahead"}
            raise cc.GhError("404")
        raise AssertionError(path)

    def job_log(self, repo, job_id):
        self.log_calls += 1
        rid, i = divmod(job_id, 100)
        return self.runs[rid]["jobs"][i][2]


def run_of(sha, jobs, status="completed", created="2026-01-01", conclusion="failure"):
    return {"sha": sha, "status": status, "jobs": jobs, "created": created, "conclusion": conclusion}


def shards(n, total=2, by_shard=None):
    by_shard = by_shard or {}
    return [(f"unit shard {i} / {total} (ubuntu-latest)", "success", by_shard.get(i, log([f"t{i}.py::ok"])))
            for i in range(1, n + 1)] + [("unit", "success", "aggregate\n")]


def selector(path, passed=(), failed=()):
    """One `pytest -rA -q` selector: progress line, optional FAILURES banner, -rA summary, final line."""
    rows = [f"Running {path}", f"{'.' * len(passed + failed)}   [100%]"]
    if failed:
        rows.append("=" * 35 + " FAILURES " + "=" * 35)
    rows.append("=" * 27 + " short test summary info " + "=" * 27)
    rows += [f"PASSED {t}" for t in passed] + [f"FAILED {t} - boom" for t in failed]
    rows.append(f"{f'{len(failed)} failed, ' if failed else ''}{len(passed)} passed in 1.00s")
    return rows


def focused(selectors):
    """A GitHub job step that runs several pytest selectors back to back, each with its own summary."""
    rows = ["##[group]Run python3 .github/focused-proof.py"]
    for path, passed, failed in selectors:
        rows += selector(path, passed, failed)
    return "".join(STAMP + r + "\n" for r in rows)


class CiCompareTests(unittest.TestCase):
    def go(self, gh, *argv):
        with tempfile.TemporaryDirectory() as t:
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = cc.main(["--repo", REPO, *argv], gh=gh, cache_root=t)
            return code, out.getvalue(), err.getvalue()

    def pair(self, base_jobs, proof_jobs, **kw):
        return FakeGh({1: run_of("a" * 40, base_jobs, created="2026-01-01"), 2: run_of("b" * 40, proof_jobs)},
                      {"b" * 40: ["a" * 40]}, **kw)

    def test_first_parent_is_chosen_and_reported(self):
        gh = self.pair(shards(2), shards(2))
        code, out, _ = self.go(gh, "2")
        self.assertEqual(code, 0)
        self.assertIn("first parent", out)
        self.assertIn("ci compare: proof 2 vs base 1 (aaaaaaaa, first parent): new 0, already failing 0, fixed 0, missing 0", out)

    def test_ancestor_fallback_when_the_parent_has_no_run(self):
        gh = FakeGh({1: run_of("c" * 40, shards(2), created="2026-01-01"), 3: run_of("d" * 40, shards(2), created="2026-01-02"),
                     2: run_of("b" * 40, shards(2))}, {"b" * 40: ["a" * 40]}, ancestors=["c" * 40])
        code, out, _ = self.go(gh, "2")
        self.assertEqual(code, 0)
        self.assertIn("base 1 (cccccccc, nearest ancestor)", out)  # run 3's sha is not an ancestor

    def test_base_override(self):
        gh = FakeGh({1: run_of("a" * 40, shards(2)), 2: run_of("b" * 40, shards(2)), 5: run_of("e" * 40, shards(2))},
                    {"b" * 40: ["a" * 40]})
        code, out, _ = self.go(gh, "2", "--base", "5")
        self.assertIn("base 5 (eeeeeeee, given with --base)", out)

    def test_refuses_a_base_that_ran_one_of_two_shards(self):
        gh = self.pair(shards(1), shards(2))
        code, out, err = self.go(gh, "2")
        self.assertEqual(code, 2)
        self.assertIn("unit shard 2 / 2 (ubuntu-latest)", err)
        code, _, err = self.go(gh, "2", "--base", "1")
        self.assertEqual(code, 2)
        self.assertIn("lacks the proof's test jobs", err)

    def test_an_earlier_covering_base_is_preferred_over_a_partial_newer_one(self):
        gh = FakeGh({1: run_of("a" * 40, shards(2), created="2026-01-01"), 3: run_of("a" * 40, shards(1), created="2026-01-02"),
                     2: run_of("b" * 40, shards(2))}, {"b" * 40: ["a" * 40]})
        _, out, _ = self.go(gh, "2")
        self.assertIn("base 1 ", out)

    def test_a_base_that_stopped_in_setup_is_passed_over_for_the_next_candidate(self):
        proof = [("proof", "failure", log(failed=["t.py::new"]))]
        gh = FakeGh({1: run_of("a" * 40, [("proof", "failure", SETUP_DEATH)], created="2026-01-02"),
                     3: run_of("c" * 40, [("proof", "success", log(["t.py::new"]))], created="2026-01-01",
                               conclusion="success"),
                     2: run_of("b" * 40, proof)}, {"b" * 40: ["a" * 40]}, ancestors=["c" * 40])
        code, out, _ = self.go(gh, "2")
        self.assertEqual(code, 1)
        self.assertIn("base 3 (cccccccc, nearest ancestor)", out)
        self.assertIn("new 1, already failing 0, fixed 0, missing 0", out)
        self.assertIn("t.py::new", out)

    def test_refuses_when_no_candidate_base_ran_the_tests(self):
        proof = [("proof", "failure", log(failed=["t.py::new"]))]
        gh = FakeGh({1: run_of("a" * 40, [("proof", "failure", SETUP_DEATH)], created="2026-01-02"),
                     2: run_of("b" * 40, proof)}, {"b" * 40: ["a" * 40]})
        code, _, err = self.go(gh, "2")
        self.assertEqual(code, 2)
        self.assertIn("no test result for proof", err)
        # An explicit --base is taken as given, and its setup death is named rather than passed over.
        code, _, err = self.go(gh, "2", "--base", "1")
        self.assertEqual(code, 2)
        self.assertIn("job 'proof' of base run 1 has no pytest output", err)

    def test_refuses_an_in_progress_run(self):
        code, _, err = self.go(FakeGh({1: run_of("a" * 40, shards(2)), 2: run_of("b" * 40, shards(2), status="in_progress")},
                                      {"b" * 40: ["a" * 40]}), "2")
        self.assertEqual((code, "not completed" in err), (2, True))
        code, _, err = self.go(FakeGh({1: run_of("a" * 40, shards(2), status="in_progress"), 2: run_of("b" * 40, shards(2))},
                                      {"b" * 40: ["a" * 40]}), "2", "--base", "1")
        self.assertEqual((code, "not completed" in err), (2, True))

    def test_refuses_a_truncated_log(self):
        jobs = [("unit shard 1 / 1 (ubuntu-latest)", "failure", log(["a.py::t"], final=False))]
        code, _, err = self.go(self.pair(shards(1, 1), jobs), "2")
        self.assertEqual(code, 2)
        self.assertIn("truncated", err)

    def test_union_across_shards(self):
        base = shards(2, 2, {1: log(["a.py::one"]), 2: log(["b.py::two"])})
        proof = shards(2, 2, {1: log(["a.py::one"]), 2: log(failed=["b.py::two"])})
        code, out, _ = self.go(self.pair(base, proof), "2")
        self.assertEqual(code, 1)
        self.assertIn("new (1)", out)
        self.assertIn("b.py::two", out)
        self.assertIn("new 1, already failing 0, fixed 0, missing 0", out)

    def test_a_test_missing_from_the_proof_exits_1(self):
        base = shards(1, 1, {1: log(["a.py::one", "a.py::gone"])})
        proof = shards(1, 1, {1: log(["a.py::one"])})
        code, out, _ = self.go(self.pair(base, proof), "2")
        self.assertEqual(code, 1)
        self.assertIn("missing 1", out)

    def test_progress_lines_timestamps_and_logger_noise(self):
        base = [("tests", "success", log(["a.py::x", "a.py::y"], noise=True))]
        proof = [("tests", "failure", log(["a.py::x"], failed=["a.py::y"], noise=True))]
        code, out, _ = self.go(self.pair(base, proof), "2", "--json")
        res = json.loads(out)
        self.assertEqual(res["buckets"]["new"], ["a.py::y"])
        self.assertEqual(res["buckets"]["regression"], ["a.py::y"])
        self.assertNotIn("astrid.core", out)

    def test_already_failing_and_fixed(self):
        base = [("tests", "failure", log(["a.py::ok"], failed=["a.py::red", "a.py::fixme"]))]
        proof = [("tests", "failure", log(["a.py::ok", "a.py::fixme"], failed=["a.py::red"]))]
        code, out, _ = self.go(self.pair(base, proof), "2")
        self.assertEqual(code, 0)
        self.assertIn("new 0, already failing 1, fixed 1, missing 0", out)

    def test_known_list_moves_new_failures_to_known_red(self):
        base = [("tests", "success", log(["a.py::x", "a.py::y"]))]
        proof = [("tests", "failure", log(failed=["a.py::x", "a.py::y"]))]
        with tempfile.TemporaryDirectory() as t:
            known = Path(t, "known.txt")
            known.write_text("# flaky\na.py::x  # since Monday\n\n")
            code, out, _ = self.go(self.pair(base, proof), "2", "--known", str(known))
        self.assertEqual(code, 1)
        self.assertIn("new 1, already failing 0, fixed 0, missing 0, known red 1", out)
        with tempfile.TemporaryDirectory() as t:
            known = Path(t, "known.txt")
            known.write_text("a.py::x\na.py::y\n")
            code, out, _ = self.go(self.pair(base, proof), "2", "--known", str(known))
        self.assertEqual(code, 0)

    def _jobs(self, base, proof, *argv):
        code, out, _ = self.go(self.pair(base, proof), "2", "--json", *argv)
        return code, json.loads(out)

    def test_new_and_missing_ids_list_their_jobs_and_a_by_job_table(self):
        base = [("unit (ubuntu-latest)", "success", log(["a.py::x", "a.py::gone"])),
                ("unit (macos-latest)", "success", log(["a.py::x", "a.py::mac"]))]
        proof = [("unit (ubuntu-latest)", "success", log(["a.py::x"])),
                 ("unit (macos-latest)", "failure", log(failed=["a.py::x", "a.py::mac"]))]
        code, res = self._jobs(base, proof)
        self.assertEqual(res["buckets"]["new"], ["a.py::mac", "a.py::x"])
        self.assertEqual(res["buckets"]["jobs"]["new"]["a.py::x"], ["unit (macos-latest)"])
        self.assertEqual(res["buckets"]["jobs"]["missing"], {"a.py::gone": ["unit (ubuntu-latest)"]})
        self.assertEqual(res["buckets"]["new_by_job"], {"unit (macos-latest)": 2})
        code, out, _ = self.go(self.pair(base, proof), "2")
        self.assertIn("new by job: unit (macos-latest): 2", out)
        self.assertIn("a.py::x  [unit (macos-latest)]", out)
        self.assertIn("a.py::gone  [unit (ubuntu-latest)]", out)

    def test_already_failing_is_per_job_group(self):
        # base failed a.py::t only on macOS; the proof fails it on ubuntu too, where the base passed: a regression there
        base = [("unit (ubuntu-latest)", "success", log(["a.py::t"])),
                ("unit (macos-latest)", "failure", log(failed=["a.py::t"]))]
        proof = [("unit (ubuntu-latest)", "failure", log(failed=["a.py::t"])),
                 ("unit (macos-latest)", "failure", log(failed=["a.py::t"]))]
        code, res = self._jobs(base, proof)
        self.assertEqual(code, 1)
        self.assertEqual(res["buckets"]["regression"], ["a.py::t"])
        self.assertEqual(res["buckets"]["jobs"]["new"]["a.py::t"], ["unit (macos-latest)", "unit (ubuntu-latest)"])
        # failing on the same group on both sides is already failing
        proof2 = [("unit (ubuntu-latest)", "success", log(["a.py::t"])),
                  ("unit (macos-latest)", "failure", log(failed=["a.py::t"]))]
        code, res = self._jobs(base, proof2)
        self.assertEqual((code, res["buckets"]["already_failing"]), (0, ["a.py::t"]))

    def test_a_test_may_move_between_shards(self):
        base = shards(2, 2, {1: log(["a.py::x"]), 2: log(["b.py::y"])})
        proof = shards(2, 2, {1: log(["b.py::y"]), 2: log(["a.py::x"])})
        code, out, _ = self.go(self.pair(base, proof), "2")
        self.assertEqual(code, 0)
        self.assertIn("missing 0", out)

    def test_a_proof_only_group_uses_the_union_of_base_jobs(self):
        base = [("tests", "success", log(["a.py::x"], failed=["a.py::red"]))]
        proof = [("tests", "success", log(["a.py::x"], failed=["a.py::red"])),
                 ("host-spawn (macos-latest)", "failure", log(failed=["a.py::x", "a.py::red", "a.py::fresh"]))]
        code, res = self._jobs(base, proof)
        self.assertEqual(res["buckets"]["new"], ["a.py::fresh", "a.py::x"])
        self.assertEqual(res["buckets"]["already_failing"], ["a.py::red"])
        self.assertEqual(res["buckets"]["jobs"]["new"]["a.py::x"], ["host-spawn (macos-latest)"])

    def test_already_failing_elsewhere(self):
        base = [("tests", "success", log(["a.py::x"])), ("darwin-native", "failure", log(failed=["a.py::spawn"]))]
        proof = [("tests", "success", log(["a.py::x"])), ("darwin-native", "failure", log(failed=["a.py::spawn"])),
                 ("host-spawn (ubuntu-latest)", "failure", log(failed=["a.py::spawn"]))]
        code, res = self._jobs(base, proof)
        self.assertEqual(code, 0)
        self.assertEqual(res["buckets"]["already_failing"], ["a.py::spawn"])  # also failing in its own group
        self.assertEqual(res["buckets"]["already_failing_elsewhere"], [])
        proof = [proof[0], ("darwin-native", "success", log(["a.py::spawn"])), proof[2]]
        base = [("tests", "success", log(["a.py::x"])), ("darwin-native", "failure", log(failed=["a.py::spawn"]))]
        code, res = self._jobs(base, proof)
        self.assertEqual(code, 0)
        self.assertEqual(res["buckets"]["already_failing"], [])
        self.assertEqual(res["buckets"]["already_failing_elsewhere"], ["a.py::spawn"])
        self.assertEqual(res["buckets"]["jobs"]["already_failing_elsewhere"]["a.py::spawn"],
                         {"proof_jobs": ["host-spawn (ubuntu-latest)"], "base_jobs": ["darwin-native"]})
        code, out, _ = self.go(self.pair(base, proof), "2")
        self.assertIn("a.py::spawn  proof: [host-spawn (ubuntu-latest)]  base: [darwin-native]", out)
        self.assertTrue(out.strip().endswith("missing 0, already failing elsewhere 1"))
        code, out, _ = self.go(self.pair(shards(1, 1), shards(1, 1)), "2")
        self.assertNotIn("elsewhere", out)

    def test_proof_only_job_is_reported_not_refused(self):
        base = [("tests", "success", log(["a.py::x"]))]
        proof = [("tests", "success", log(["a.py::x"])),
                 ("host-spawn (macos-latest)", "failure", log(failed=["h.py::spawn"]))]
        code, out, _ = self.go(self.pair(base, proof), "2")
        self.assertEqual(code, 1)
        self.assertIn("proof-only jobs: host-spawn (macos-latest)", out)
        self.assertIn("h.py::spawn", out)

    def test_skipped_and_unexpanded_jobs_are_absent(self):
        extra = [("release wheel / Python ${{ matrix.python-version }}", "skipped", ""), ("mac", "skipped", "")]
        code, out, _ = self.go(self.pair(shards(1, 1), shards(1, 1) + extra), "2")
        self.assertEqual(code, 0)

    def test_a_proof_with_fewer_shards_than_the_base_does_not_report_missing(self):
        code, out, _ = self.go(self.pair(shards(2), shards(1)), "2")
        self.assertEqual(code, 0)
        self.assertIn("missing 0", out)

    # Astrid #5476 (8221981805): a proof that ran shards 1-N of a group read only base shards 1-N, so a test the base
    # ran and failed on one of its other shards was reported "no baseline".
    @staticmethod
    def os_shards(os_name, total, by_shard, ran=None, skipped=()):
        return [(f"unit shard {i} / {total} ({os_name})", "skipped" if i in skipped else "success",
                 "" if i in skipped else by_shard.get(i, log([f"{os_name}{i}.py::ok"])))
                for i in range(1, (ran or total) + 1)]

    def test_a_shard_subset_proof_reads_every_base_shard_of_its_group(self):
        red = "tests/a.py::red"
        base = self.os_shards("ubuntu-latest", 4, {3: log(failed=[red]), 1: log(["tests/b.py::ok"])})
        proof = self.os_shards("ubuntu-latest", 4, {1: log(failed=[red])}, ran=2)
        code, out, _ = self.go(self.pair(base, proof), "2")
        self.assertEqual(code, 0)
        self.assertIn("new 0, already failing 1, fixed 0, missing 0, partial groups 1", out)
        self.assertIn("partial group 'unit shard (ubuntu-latest)': the proof ran 2 of the base's 4 jobs", out)

    def test_a_shard_subset_never_pools_another_os_group(self):
        t = "tests/a.py::t"
        base = (self.os_shards("ubuntu-latest", 2, {2: log([t])}) + self.os_shards("macos-latest", 2, {2: log(failed=[t])}))
        # ubuntu fails t where the base's ubuntu shard 2 passed it: a regression, though macOS failed t on the base
        # (pooling every OS would call it already failing).
        proof = (self.os_shards("ubuntu-latest", 2, {1: log(failed=[t])}, ran=1)
                 + self.os_shards("macos-latest", 2, {1: log([t])}, ran=1))
        code, out, _ = self.go(self.pair(base, proof), "2", "--json")
        res = json.loads(out)["buckets"]
        self.assertEqual(code, 1)
        self.assertEqual(res["regression"], [t])
        self.assertEqual(res["jobs"]["new"][t], ["unit shard 1 / 2 (ubuntu-latest)"])
        self.assertEqual(res["already_failing"], [])

    def test_a_clean_shard_subset_with_the_same_failures_exits_zero(self):
        t = "tests/a.py::t"
        base = self.os_shards("ubuntu-latest", 2, {2: log(failed=[t])}) + self.os_shards("macos-latest", 2, {1: log([t])})
        proof = self.os_shards("ubuntu-latest", 2, {1: log(failed=[t])}, ran=1)
        code, out, _ = self.go(self.pair(base, proof), "2")
        self.assertEqual(code, 0)
        self.assertIn("already failing 1", out)

    def test_a_base_group_missing_one_of_its_shards_is_refused(self):
        base = self.os_shards("ubuntu-latest", 4, {}, skipped=(4,))
        proof = self.os_shards("ubuntu-latest", 4, {}, ran=2)
        code, _, err = self.go(self.pair(base, proof), "2", "--base", "1")
        self.assertEqual(code, 2)
        self.assertIn("unit shard 4 / 4 (ubuntu-latest)", err)
        code, _, err = self.go(self.pair(base, proof), "2")  # chosen base: the only candidate has the gap
        self.assertEqual(code, 2)
        self.assertIn("unit shard 4 / 4 (ubuntu-latest)", err)

    def test_a_base_sibling_shard_with_no_pytest_output_is_refused(self):
        base = self.os_shards("ubuntu-latest", 2, {2: SETUP_DEATH})
        proof = self.os_shards("ubuntu-latest", 2, {}, ran=1)
        code, _, err = self.go(self.pair(base, proof), "2", "--base", "1")
        self.assertEqual(code, 2)
        self.assertIn("unit shard 2 / 2 (ubuntu-latest)", err)

    def test_run_url_names_the_repo_and_bad_input_exits_2(self):
        gh = self.pair(shards(1, 1), shards(1, 1))
        with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cc.main([f"https://github.com/{REPO}/actions/runs/2"], gh=gh, cache_root=t), 0)
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(cc.main(["nope"], gh=gh, cache_root=t), 2)
                self.assertEqual(cc.main(["2", "--repo", "x/y", "--base", "1", "--bogus"], gh=gh, cache_root=t), 2)
                self.assertEqual(cc.main(["99"], gh=gh, cache_root=t), 2)

    def test_logs_are_cached(self):
        gh = self.pair(shards(1, 1), shards(1, 1))
        with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):
            cc.main(["--repo", REPO, "2"], gh=gh, cache_root=t)
            first = gh.log_calls
            cc.main(["--repo", REPO, "2"], gh=gh, cache_root=t)
            self.assertEqual(gh.log_calls, first)
            self.assertTrue(list(Path(t, "ci-compare", "o_r", "2").glob("*.log")))

    def test_every_selector_summary_in_a_step_is_read(self):
        # A job step runs several pytest selectors; the earlier group passed, so it is not missing from the proof.
        base = [("unit (ubuntu-latest)", "success",
                 log(["tests/a.py::one", "tests/a.py::two", "tests/b.py::three"]))]
        proof = [("unit (ubuntu-latest)", "success",
                  focused([("tests/a.py", ["tests/a.py::one", "tests/a.py::two"], []),
                           ("tests/b.py", ["tests/b.py::three"], [])]))]
        code, out, _ = self.go(self.pair(base, proof), "2")
        self.assertEqual(code, 0)
        self.assertIn("missing 0", out)

    def test_a_base_failure_in_an_earlier_selector_is_already_failing(self):
        # The base's earlier selector failed this test; a later selector passing others must not hide it.
        test = "tests/sdk/test_x.py::test_fixed"
        base = [("unit (ubuntu-latest)", "failure",
                 focused([("tests/a.py", ["tests/a.py::one"], [test]),
                          ("tests/b.py", ["tests/b.py::three"], [])]))]
        proof = [("unit (ubuntu-latest)", "failure",
                  focused([("tests/a.py", ["tests/a.py::one"], []),
                           ("tests/b.py", ["tests/b.py::three"], [test])]))]
        code, out, _ = self.go(self.pair(base, proof), "2")
        self.assertEqual(code, 0)
        self.assertIn("new 0, already failing 1, fixed 0, missing 0", out)
        self.assertIn(test, out)



    def test_gh_prefixes_leading_slash_for_wrapper_compatibility(self):
        seen = []

        class FakeCompleted:
            returncode = 0
            stdout = b'{"ok": true}'  # gh output is read as bytes
            stderr = b""

        orig = cc.subprocess.run
        def fake_run(cmd, **kwargs):
            seen.append(cmd)
            return FakeCompleted()

        cc.subprocess.run = fake_run
        try:
            self.assertEqual(cc.Gh().api("repos/o/r/actions/runs/1"), {"ok": True})
            self.assertEqual(cc.Gh().api("/repos/o/r/actions/runs/2"), {"ok": True})
            cc.Gh().job_log("o/r", 42)
        finally:
            cc.subprocess.run = orig

        self.assertEqual(seen, [
            ["gh", "api", "/repos/o/r/actions/runs/1"],
            ["gh", "api", "/repos/o/r/actions/runs/2"],
            ["gh", "api", "/repos/o/r/actions/jobs/42/logs"],
        ])


if __name__ == "__main__":
    unittest.main()
