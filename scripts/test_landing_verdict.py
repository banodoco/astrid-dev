"""landing / no-regressions: the evaluator, the trusted publisher and the policy they share.

Every scenario is a fake GitHub (pull request, base tip, runs, jobs, logs); no network, no candidate code runs."""
import base64
import contextlib
import copy
import importlib.util
import io
import json
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, path):
    """Load a script once per process, as the scripts load each other, so one module family serves them all."""
    known = sys.modules.get(name)
    if known is not None and Path(known.__file__).resolve() == Path(path).resolve():
        return known
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


lv = load("landing_verdict", HERE / "landing_verdict.py")
la = lv.la
la_paths = lv.wp
FIXTURES = HERE / "fixtures" / "landing"
GUARD_ON = ("name: guard\non:\n  pull_request:\n    branches: [release/*/main]\n    paths:\n      - 'src/**'\n"
            "      - '!src/vendor/**'\n  workflow_dispatch:\njobs:\n  guard:\n    runs-on: ubuntu-latest\n")
pub = load("publish_landing_verdict", HERE / "publish_landing_verdict.py")
cc = lv.cc

REPO = "o/r"
B, H, T, OLD = "b" * 40, "a" * 40, "c" * 40, "d" * 40
STAMP = "2026-12-31T10:00:00.0000000Z "
POLICY = {
    "version": 2,
    "landing": {"check": lv.CHECK_NAME, "wire": lv.SCHEMA, "branches": ["^release/[0-9]+/main$"],
                "candidate_events": ["pull_request", "push", "workflow_dispatch"], "base_events": ["push"],
                "inherited_red": {"allowed_classes": ["completed_base_failure"],
                                  "decision": [{"repository": "o/r", "base_ref": "release/19/main",
                                                "authority": "R19 Step 0", "scope": "completed_base_failure"}]}},
    "repositories": {REPO: {"ceiling": "ci/ceiling.tsv", "explained_missing": [], "checks": [
        {"class": "hard", "workflow_file": "ci.yml", "job": "fast checks"},
        {"class": "hard", "workflow_file": "ci.yml", "job": "landing reference", "scope": "candidate", "checkout": False},
        {"class": "comparable", "workflow_file": "ci.yml", "job": r"unit shard [0-9]+ / 2 \(ubuntu-latest\)",
         "family": "unit", "expect": 2, "evidence": "pytest"},
        {"class": "comparable", "workflow_file": "ci.yml", "job": "chat", "family": "chat", "expect": 1, "evidence": "auto"},
        {"class": "aggregate", "workflow_file": "ci.yml", "job": "unit"},
        {"class": "qualification_only", "workflow_file": "ci.yml", "job": "darwin native"}]}},
}


def pytest_log(passed=(), failed=(), *, merge=None, push=None, final=True, errored=()):
    """A GitHub job log: its checkout (`merge=(head, base)` for a PR merge, `push=sha` otherwise) and a pytest -rA run."""
    rows = ["Syncing repository: " + REPO, "##[group]Checking out the ref"]
    if merge:
        rows.append(f"HEAD is now at {'e' * 7} Merge {merge[0]} into {merge[1]}")
    elif push:
        rows += ["[command]/usr/bin/git log -1 --format=%H", push]
    rows += ["##[group]Run pytest", "============================= test session starts =============================="]
    rows += [f"{t} PASSED [ 50%]" for t in passed] + [f"{t} FAILED [100%]" for t in failed]
    rows.append("=========================== short test summary info ============================")
    rows += [f"FAILED {t} - assert" for t in failed]
    rows += [f"ERROR {t} - fixture" for t in errored]
    if final:
        rows.append(f"= {len(failed)} failed, {len(passed)} passed{f', {len(errored)} errors' if errored else ''} in 1.00s =")
    return "".join(STAMP + r + "\n" for r in rows)


def plain_log(*, merge=None, push=None):
    rows = ["Syncing repository: " + REPO, "##[group]Checking out the ref"]
    if merge:
        rows.append(f"HEAD is now at {'e' * 7} Merge {merge[0]} into {merge[1]}")
    elif push:
        rows += ["[command]/usr/bin/git log -1 --format=%H", push]
    return "".join(STAMP + r + "\n" for r in rows + ["all good"])


def job(name, conclusion="success", log="", status="completed"):
    return (name, status, conclusion, log)


def checked(name, base_side=False, conclusion="success"):
    """A job with a log that shows its checkout and nothing else (a hard check)."""
    return job(name, conclusion, plain_log(**({"push": B} if base_side else {"merge": (H, B)})))


def shards(*, base_side, failed=(), passed=("t::ok",), per_shard=None, count=2, conclusion=None, extra=()):
    """The two unit shards of a run; `failed` fail on shard 1."""
    out = []
    for i in range(1, count + 1):
        bad = tuple(failed) if i == 1 else ()
        ids = tuple(passed) + (f"t{i}::only",)
        if per_shard and i in per_shard:
            bad_i, pass_i = per_shard[i]
            bad, ids = tuple(bad_i), tuple(pass_i)
        log = pytest_log(ids, bad, **({"push": B} if base_side else {"merge": (H, B)}))
        out.append(job(f"unit shard {i} / 2 (ubuntu-latest)", conclusion or ("failure" if bad else "success"), log))
    return out + list(extra)


class FakeGh:
    def __init__(self, world):
        self.w = world
        self.posted = []

    def api(self, path):
        bare, _, query = path.lstrip("/").partition("?")
        q = dict(p.split("=", 1) for p in query.split("&") if "=" in p)
        parts = bare.split("/")
        w = self.w
        if bare in (f"repos/{REPO}/pulls/7", f"repos/{REPO}/pulls/8"):
            return {"state": w.get("state", "open"), "draft": False, "base": {"ref": "release/19/main", "sha": OLD},
                    "head": {"sha": H}}
        if bare == f"repos/{REPO}/git/ref/heads/release/19/main":
            return {"object": {"sha": w.get("tip", B)}}
        if bare == f"repos/{REPO}/git/commits/{H}":
            return {"tree": {"sha": T}}
        if parts[3] == "compare":
            return w.get("compare", {"status": "ahead", "behind_by": 0, "files": []})
        if parts[3] == "contents":
            key = ("/".join(parts[4:]), q["ref"])
            if key not in w.get("contents", {}):
                raise cc.GhError("gh api: HTTP 404 Not Found")
            return {"content": base64.b64encode(w["contents"][key].encode()).decode()}
        if bare == f"repos/{REPO}/actions/runs":
            # newest first and paged, as GitHub lists them
            found = sorted((self.run(i) for i, r in w["runs"].items() if r["sha"] == q["head_sha"]
                            and (not q.get("branch") or r.get("branch") == q["branch"])),
                           key=lambda r: (r["created_at"], r["id"]), reverse=True)
            per, page = int(q.get("per_page", 30)), int(q.get("page", 1))
            return {"total_count": len(found) + w.get("unreadable_runs", 0),
                    "workflow_runs": found[(page - 1) * per: page * per]}
        if parts[3:5] == ["actions", "runs"] and parts[-1] == "artifacts":
            rid = int(parts[5])
            return {"artifacts": [{"id": rid * 1000 + i, "name": n, "expired": False,
                                   "workflow_run": {"id": rid, "head_sha": w["runs"][rid]["sha"]}}
                                  for i, (n, _) in enumerate(w.get("artifacts", {}).get(rid, ()))]}
        if parts[3:5] == ["actions", "runs"] and len(parts) in (6, 8):
            return self.run(int(parts[5]), int(parts[7]) if len(parts) == 8 else None)
        if parts[3:5] == ["actions", "runs"] and parts[-1] == "jobs":
            rid, attempt = int(parts[5]), int(parts[7]) if len(parts) == 9 else None
            return {"jobs": [{"id": rid * 10000 + (attempt or 0) * 100 + i, "name": n, "status": s, "conclusion": c}
                             for i, (n, s, c, _) in enumerate(self.jobs_of(rid, attempt))]}
        raise AssertionError(path)

    def jobs_of(self, rid, attempt):
        r = self.w["runs"][rid]
        return r["earlier"][attempt] if attempt and attempt < r.get("attempt", 1) else r["jobs"]

    def run(self, rid, attempt=None):
        r = self.w["runs"][rid]
        return {"id": rid, "name": "CI", "workflow_id": r.get("workflow", rid),
                "path": f".github/workflows/{r.get('workflow_file', 'ci.yml')}", "head_sha": r["sha"],
                "status": r.get("status", "completed"), "conclusion": r.get("conclusion", "failure"),
                "created_at": r.get("created", "2026-12-31T09:00:00Z"), "event": r["event"],
                "head_branch": r.get("branch"), "run_attempt": attempt or r.get("attempt", 1)}

    def job_log(self, repo, job_id):
        rid, rest = divmod(job_id, 10000)
        attempt, i = divmod(rest, 100)
        return self.jobs_of(rid, attempt or None)[i][3]

    def artifact_zip(self, repo, artifact_id):
        rid, i = divmod(artifact_id, 1000)
        blob = self.w["artifacts"][rid][i][1]
        if isinstance(blob, Exception):
            raise blob
        return blob


def candidate_jobs(**kw):
    return [checked("fast checks"), job("landing reference"), job("unit"),
            job("darwin native", "skipped"), job("chat", "success", pytest_log(["c::1"], merge=(H, B)))] + \
        shards(base_side=False, **kw)


def base_jobs(**kw):
    return [checked("fast checks", True), job("landing reference", "skipped"), job("unit", "failure"),
            job("darwin native", "failure", pytest_log(["d::1"], push=B)),
            job("chat", "success", pytest_log(["c::1"], push=B))] + shards(base_side=True, **kw)


def world(candidate=None, base=None, **extra):
    w = {"runs": {101: {"sha": H, "event": "pull_request", "jobs": candidate if candidate is not None else candidate_jobs(failed=("t::bad",))},
                  201: {"sha": B, "event": "push", "branch": "release/19/main",
                        "jobs": base if base is not None else base_jobs(failed=("t::bad",))}}}
    w.update(extra)
    return w


class Evaluate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cache = tmp.name
        self.policy = copy.deepcopy(POLICY)

    def verdict(self, w=None, *, policy=None, shadow=False, candidate_runs=(), base_runs=()):
        gh = FakeGh(w or world())
        policy = policy or self.policy
        facts = lv.collect(gh, policy, REPO, 7, candidate_runs=candidate_runs, base_runs=base_runs)
        with tempfile.TemporaryDirectory() as cache:  # logs are cached by run and job: never across scenarios
            return lv.evaluate(gh, policy, facts, cache, shadow=shadow)

    def reasons(self, evidence):
        return {b["reason"] for b in evidence["blockers"]}

    def refused(self, evidence, reason, text=None):
        self.assertEqual(evidence["verdict_reason"], reason, evidence["blockers"])
        self.assertEqual(evidence["conclusion"], "failure")
        if text:
            self.assertTrue(any(text in b["detail"] for b in evidence["blockers"]), evidence["blockers"])

    # ---- the pass ----

    def test_a_candidate_with_nothing_new_and_nothing_missing_lands_on_a_red_completed_base(self):
        ev = self.verdict()
        self.assertEqual((ev["verdict_reason"], ev["conclusion"], ev["blockers"]), ("ok", "success", []))
        self.assertEqual(ev["comparison"]["unit shard (ubuntu-latest)"]["already_failing"], ["t::bad"])
        self.assertEqual(ev["inherited"], [{"family": "unit shard (ubuntu-latest)", "id": "t::bad"}])
        t = ev["tuple"]
        self.assertEqual((t["base_sha"], t["head_sha"], t["tree_sha"], t["base_ref"], t["pr"]), (B, H, T, "release/19/main", 7))
        self.assertEqual(t["run_ids"], {"candidate": [101], "base": [201]})
        self.assertEqual(t["attempts"], {"101": 1, "201": 1})
        self.assertEqual(t["policy_sha"], lv.policy_sha(self.policy, REPO))
        self.assertEqual(ev["external_id"], f"landing-verdict/v1|repo={REPO}|pr=7|base_ref=release/19/main|base={B}|head={H}|tree={T}")
        self.assertEqual(lv.parse_external_id(ev["external_id"]), (REPO, 7, "release/19/main", B, H, T))
        self.assertTrue(lv.summary_text(ev).startswith("verdict_reason=ok\n"))

    def test_the_aggregate_and_a_qualification_job_are_neither_required_nor_compared(self):
        ev = self.verdict()  # `unit` failed on the base and `darwin native` is skipped on the candidate
        self.assertEqual(ev["verdict_reason"], "ok")
        self.assertEqual(sorted(ev["comparison"]), ["chat", "unit shard (ubuntu-latest)"])

    def test_a_fixed_failure_is_reported_not_blocking(self):
        ev = self.verdict(world(candidate=candidate_jobs(failed=(), passed=("t::ok", "t::bad"))))
        self.assertEqual(ev["verdict_reason"], "ok")
        self.assertEqual(ev["comparison"]["unit shard (ubuntu-latest)"]["fixed"], ["t::bad"])

    # ---- identities, not counts ----

    def test_one_new_failing_id_refuses_even_when_fewer_checks_are_red(self):
        ev = self.verdict(world(candidate=candidate_jobs(failed=("t::bad", "t::fresh"))))
        self.refused(ev, "new_failure")
        self.assertEqual(ev["comparison"]["unit shard (ubuntu-latest)"]["new"], ["t::fresh"])
        self.assertEqual(ev["conclusion"], "failure")

    def test_a_test_that_passed_on_the_base_and_fails_now_is_a_regression_even_if_the_count_fell(self):
        base = base_jobs(failed=("t::old1", "t::old2"))
        ev = self.verdict(world(candidate=candidate_jobs(failed=("t::ok",), passed=("t::fine", "t::old1", "t::old2")), base=base))
        self.refused(ev, "new_failure")
        self.assertIn("t::ok", ev["comparison"]["unit shard (ubuntu-latest)"]["new"])

    def test_one_unexplained_missing_id_refuses_and_a_reviewed_mapping_explains_it(self):
        cand = candidate_jobs(per_shard={1: ((), ("t::ok",)), 2: ((), ("t2::only",))})
        ev = self.verdict(world(candidate=cand))
        self.refused(ev, "missing_coverage", "unexplained missing")
        self.assertIn("t1::only", ev["comparison"]["unit shard (ubuntu-latest)"]["missing"])
        self.policy["repositories"][REPO]["explained_missing"] = [
            {"family": "unit shard (ubuntu-latest)", "id": i, "reviewed": "plan 91 map"}
            for i in ev["comparison"]["unit shard (ubuntu-latest)"]["missing"]]
        again = self.verdict(world(candidate=cand))
        self.assertEqual(again["verdict_reason"], "ok", again["blockers"])

    def test_a_test_may_move_between_shards(self):
        cand = candidate_jobs(failed=("t::bad",), per_shard={1: (("t::bad",), ("t::ok", "t2::only")),
                                                            2: ((), ("t1::only",))})
        self.assertEqual(self.verdict(world(candidate=cand))["verdict_reason"], "ok")

    # ---- coverage before comparison ----

    def test_a_collection_error_that_hides_tests_is_no_result_not_inherited(self):
        cand = candidate_jobs(failed=("t::bad",))
        cand[-1] = job("unit shard 2 / 2 (ubuntu-latest)", "failure",
                       pytest_log(["t2::only"], [], merge=(H, B), errored=["tests/test_x.py"]))
        self.refused(self.verdict(world(candidate=cand)), "missing_coverage", "errored in setup")

    def test_a_partial_log_and_a_zero_test_job_are_no_result(self):
        cand = candidate_jobs(failed=("t::bad",))
        cand[-1] = job("unit shard 2 / 2 (ubuntu-latest)", "failure", pytest_log(["t2::only"], merge=(H, B), final=False))
        self.refused(self.verdict(world(candidate=cand)), "missing_coverage", "partial log")
        cand[-1] = job("unit shard 2 / 2 (ubuntu-latest)", "success", pytest_log([], [], merge=(H, B)))
        self.refused(self.verdict(world(candidate=cand)), "missing_coverage")
        cand[-1] = job("unit shard 2 / 2 (ubuntu-latest)", "success", plain_log(merge=(H, B)))
        self.refused(self.verdict(world(candidate=cand)), "missing_coverage", "no pytest output")

    def test_a_missing_skipped_cancelled_or_timed_out_shard_is_no_result(self):
        for conclusion in ("skipped", "cancelled", "timed_out"):
            with self.subTest(conclusion):
                cand = candidate_jobs(failed=("t::bad",))
                cand[-1] = job("unit shard 2 / 2 (ubuntu-latest)", conclusion, "")
                self.refused(self.verdict(world(candidate=cand)), "missing_coverage")
        cand = candidate_jobs(failed=("t::bad",))[:-1]
        self.refused(self.verdict(world(candidate=cand)), "missing_coverage", "1 of the 2")

    def test_a_partial_base_is_never_a_baseline(self):
        base = base_jobs(failed=("t::bad",))[:-1]  # shard 2 of 2 never ran
        self.refused(self.verdict(world(base=base)), "missing_coverage", "base has 1 of the 2")

    def test_no_completed_push_run_for_the_base_tip_is_missing_coverage_not_inherited(self):
        w = world()
        del w["runs"][201]
        self.refused(self.verdict(w), "missing_coverage", "no completed push run for the base tip")

    def test_a_base_run_for_an_older_commit_is_not_the_base(self):
        w = world()
        w["runs"][202] = dict(w["runs"][201], sha=OLD)
        self.refused(self.verdict(w, base_runs=(202,)), "missing_coverage", "not the pinned")

    def test_runs_still_in_progress_wait_for_evidence(self):
        w = world()
        w["runs"][101]["status"] = "in_progress"
        w["runs"][101]["jobs"][-1] = job("unit shard 2 / 2 (ubuntu-latest)", None, "", status="in_progress")
        self.refused(self.verdict(w), "waiting_for_evidence")

    def test_no_candidate_run_yet_waits_for_evidence(self):
        w = world()
        del w["runs"][101]
        self.refused(self.verdict(w), "waiting_for_evidence")

    def test_a_job_no_inventory_class_names_that_failed_is_an_unknown_failing_context(self):
        cand = candidate_jobs(failed=("t::bad",)) + [job("surprise", "failure")]
        self.refused(self.verdict(world(candidate=cand)), "missing_coverage", "unknown failing context")
        cand = candidate_jobs(failed=("t::bad",)) + [job("surprise")]
        self.assertEqual(self.verdict(world(candidate=cand))["verdict_reason"], "ok")

    def test_a_job_kind_that_changes_between_base_and_candidate_is_not_compared(self):
        cand = candidate_jobs(failed=("t::bad",))
        cand[4] = job("chat", "success", plain_log(merge=(H, B)))  # tests no longer report
        self.refused(self.verdict(world(candidate=cand)), "missing_coverage", "no pytest output")

    # ---- the base moved ----

    def test_a_base_tip_that_is_not_an_ancestor_of_the_head_is_stale(self):
        for compare in ({"status": "diverged", "behind_by": 3}, {"status": "behind", "behind_by": 3},
                        {"status": "ahead", "behind_by": 1}):
            with self.subTest(compare):
                self.refused(self.verdict(world(compare=compare)), "stale_base", "not incorporated")

    def test_a_pull_request_run_that_tested_an_older_base_is_stale(self):
        cand = [job("fast checks"), job("landing reference"), job("unit"), job("chat", "success", pytest_log(["c::1"], merge=(H, OLD)))] + \
            shards(base_side=False, failed=("t::bad",))
        stale = [(n, s, c, l.replace(f"into {B}", f"into {OLD}")) for n, s, c, l in cand]
        self.refused(self.verdict(world(candidate=stale)), "stale_base", "not the base tip")

    # ---- hard checks ----

    def test_a_hard_check_must_pass_on_its_own_even_when_the_base_is_red_the_same_way(self):
        cand = candidate_jobs(failed=("t::bad",))
        cand[0] = job("fast checks", "failure")
        base = base_jobs(failed=("t::bad",))
        base[0] = job("fast checks", "failure")
        self.refused(self.verdict(world(candidate=cand, base=base)), "hard_gate", "fast checks")

    def test_a_hard_check_that_is_skipped_or_absent_is_no_result(self):
        cand = candidate_jobs(failed=("t::bad",))
        cand[1] = job("landing reference", "skipped")
        self.refused(self.verdict(world(candidate=cand)), "missing_coverage", "landing reference")
        self.refused(self.verdict(world(candidate=[j for j in candidate_jobs(failed=("t::bad",)) if j[0] != "landing reference"])),
                     "missing_coverage", "no live job on the candidate")

    # ---- the ceiling only shrinks ----

    def test_a_failure_not_on_the_ceiling_is_re_entry_even_if_the_base_also_failed_it(self):
        tsv = "job_family\tid\nunit\tt::other\n"
        w = world(contents={("ci/ceiling.tsv", B): tsv, ("ci/ceiling.tsv", H): tsv})
        ev = self.verdict(w)
        self.refused(ev, "new_failure")
        self.assertIn("t::bad", ev["comparison"]["unit shard (ubuntu-latest)"]["new"])
        tsv = "job_family\tid\nunit\tt::bad\n"
        ok = self.verdict(world(contents={("ci/ceiling.tsv", B): tsv, ("ci/ceiling.tsv", H): tsv}))
        self.assertEqual((ok["verdict_reason"], ok["ceiling"]["enforced"], ok["ceiling"]["rows"]), ("ok", True, 1))

    def test_a_fixed_id_cannot_re_enter_and_a_pr_cannot_grow_the_ceiling(self):
        base_tsv = "job_family\tid\nunit\tt::bad\n"
        grown = base_tsv + "unit\tt::fresh\n"
        w = world(candidate=candidate_jobs(failed=("t::bad", "t::fresh")),
                  contents={("ci/ceiling.tsv", B): base_tsv, ("ci/ceiling.tsv", H): grown})
        ev = self.verdict(w)
        self.assertIn("new_failure", self.reasons(ev))
        self.assertIn("authority", self.reasons(ev))
        self.assertEqual(ev["verdict_reason"], "authority")

    def test_a_ceiling_that_does_not_exist_is_not_pretended(self):
        ev = self.verdict()
        self.assertEqual((ev["ceiling"]["enforced"], ev["ceiling"]["rows"]), (False, None))

    # ---- provenance ----

    def test_a_candidate_run_for_another_commit_is_forged_provenance(self):
        w = world()
        w["runs"][102] = dict(w["runs"][101], sha=OLD)
        self.refused(self.verdict(w, candidate_runs=(102,)), "missing_coverage", "not the pinned")

    def test_logs_that_do_not_say_what_they_tested_are_unverifiable(self):
        cand = [(n, s, c, re.sub(r"(?m)^.*(Checking out the ref|HEAD is now at).*\n", "", l)) for n, s, c, l in candidate_jobs(failed=("t::bad",))]
        self.refused(self.verdict(world(candidate=cand)), "missing_coverage", "unverifiable provenance")

    def test_a_base_log_that_tested_another_commit_is_not_the_base(self):
        base = [(n, s, c, l.replace(B, OLD)) for n, s, c, l in base_jobs(failed=("t::bad",))]
        self.refused(self.verdict(world(base=base)), "missing_coverage", "tested")

    def test_a_pull_request_run_that_did_not_test_a_merge_is_unverifiable(self):
        cand = [(n, s, c, l.replace(f"Merge {H} into {B}", "something else")) for n, s, c, l in candidate_jobs(failed=("t::bad",))]
        self.refused(self.verdict(world(candidate=cand)), "missing_coverage")

    def test_a_full_run_at_the_same_head_pairs_with_a_pull_request_subset(self):
        subset = candidate_jobs(failed=("t::bad",))[:-1]  # the pull_request run ran 1 of 2 shards
        w = world(candidate=subset)
        # a dispatch run of all shards at the same head; its logs state a plain checkout of H
        full = [(n, s, c, pytest_log(re.findall(r"(\S+) PASSED", l), re.findall(r"(\S+) FAILED \[", l), push=H))
                for n, s, c, l in shards(base_side=False, failed=("t::bad",))]
        w["runs"][102] = {"sha": H, "event": "workflow_dispatch", "workflow": 99, "created": "2026-12-31T09:30:00Z",
                          "jobs": full}
        self.refused(self.verdict(w, candidate_runs=(101,)), "missing_coverage", "1 of the 2")
        ev = self.verdict(w, candidate_runs=(101, 102))
        self.assertEqual(ev["verdict_reason"], "ok", ev["blockers"])
        self.assertEqual(ev["tuple"]["run_ids"]["candidate"], [101, 102])

    def test_a_later_attempt_supersedes_and_attempts_are_pinned(self):
        w = world()
        w["runs"][101]["attempt"] = 3
        self.assertEqual(self.verdict(w)["tuple"]["attempts"]["101"], 3)

    # ---- authority ----

    def test_a_failure_the_base_also_had_needs_the_recorded_inherited_red_decision(self):
        self.policy["landing"]["inherited_red"]["decision"] = None
        ev = self.verdict()
        self.refused(ev, "authority", "inherited-red decision")
        self.policy["landing"]["inherited_red"] = {"allowed_classes": [], "decision": "R19"}
        self.refused(self.verdict(), "authority")

    def test_only_a_release_branch_of_the_policy_is_a_landing_branch(self):
        self.policy["landing"]["branches"] = ["^release/[0-9]+/never$"]
        self.refused(self.verdict(), "authority", "not a landing branch")

    def test_a_closed_pull_request_and_an_uninventoried_repository_are_authority_refusals(self):
        self.refused(self.verdict(world(state="closed")), "authority", "not open")
        self.policy["repositories"] = {}
        self.refused(self.verdict(), "authority", "no inventory")

    def test_the_most_blocking_reason_leads_and_every_blocker_is_kept(self):
        cand = candidate_jobs(failed=("t::bad", "t::fresh"))
        cand[0] = job("fast checks", "failure")
        ev = self.verdict(world(candidate=cand, compare={"status": "diverged", "behind_by": 1}))
        self.assertEqual(ev["verdict_reason"], "stale_base")
        self.assertTrue({"stale_base", "hard_gate", "new_failure"} <= self.reasons(ev))

    # ---- shadow ----

    def test_shadow_prints_the_exact_verdict_and_cannot_be_published(self):
        gh = FakeGh(world())
        out, err = io.StringIO(), io.StringIO()
        policy = Path(self.cache) / "policy.json"
        policy.write_text(json.dumps(self.policy))
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = lv.main(["--repo", REPO, "--pr", "7", "--policy", str(policy), "--shadow"], gh=gh, cache_root=self.cache)
        ev = json.loads(out.getvalue())
        self.assertEqual((code, ev["mode"], ev["verdict_reason"], ev["conclusion"]), (0, "shadow", "ok", "success"))
        self.assertEqual(ev["external_id"], self.verdict()["external_id"])
        self.assertEqual(gh.posted, [])
        api = FakePublisherApi(B, H)
        with self.assertRaisesRegex(pub.Refused, "shadow"):
            pub.publish(api, ev)
        self.assertEqual(api.posts, [])

    def test_exit_codes_distinguish_ok_refusal_waiting_and_bad_input(self):
        policy = Path(self.cache) / "policy.json"
        policy.write_text(json.dumps(self.policy))
        args = ["--repo", REPO, "--pr", "7", "--policy", str(policy)]

        def run(w, extra=()):
            with tempfile.TemporaryDirectory() as cache, contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                return lv.main(args + list(extra), gh=FakeGh(w), cache_root=cache)

        self.assertEqual(run(world()), 0)
        self.assertEqual(run(world(candidate=candidate_jobs(failed=("t::bad", "t::x")))), 1)
        waiting = world()
        waiting["runs"][101]["status"] = "in_progress"
        waiting["runs"][101]["jobs"][-1] = job("unit shard 2 / 2 (ubuntu-latest)", None, "", status="in_progress")
        self.assertEqual(run(waiting), 3)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(lv.main(["--repo", "bad", "--pr", "7", "--policy", str(policy)], gh=FakeGh(world())), 2)
            self.assertEqual(lv.main(["--repo", REPO, "--pr", "7", "--policy", str(policy) + ".missing"]), 2)
            self.assertEqual(lv.main(["--match-only", "--base-ref", "release/21/main", "--repo", REPO, "--pr", "1",
                                      "--policy", str(policy)]), 0)
            self.assertEqual(lv.main(["--match-only", "--base-ref", "main", "--repo", REPO, "--pr", "1",
                                      "--policy", str(policy)]), 1)
            # release.md#day-0-release-branch-cut-checklist item 1 documents --match-only *without* --pr
            self.assertEqual(lv.main(["--match-only", "--base-ref", "release/20/main", "--repo", REPO,
                                      "--policy", str(policy)]), 0)
            self.assertEqual(lv.main(["--match-only", "--base-ref", "main", "--repo", REPO,
                                      "--policy", str(policy)]), 1)
            # a malformed repository is refused in --match-only too, never silently ignored
            self.assertEqual(lv.main(["--match-only", "--base-ref", "release/20/main", "--repo", "bad",
                                      "--policy", str(policy)]), 2)
            # a well-formed but undeclared repository is refused in --match-only, so Day-0 checklist
            # item 1 (repo declared in ci/required-checks.json) cannot pass on an uncovered repository
            self.assertEqual(lv.main(["--match-only", "--base-ref", "release/20/main", "--repo", "o/undeclared",
                                      "--policy", str(policy)]), 2)


def zip_of(**files):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for name, data in files.items():
            z.writestr(name.replace("__", "."), data)
    return out.getvalue()


def junit_xml(passed=(), failed=(), skipped=()):
    cases = [f'<testcase classname="tests.t" name="{n}" time="1.0" />' for n in passed]
    cases += [f'<testcase classname="tests.t" name="{n}"><failure message="boom">trace</failure></testcase>' for n in failed]
    cases += [f'<testcase classname="tests.t" name="{n}"><skipped message="s"/></testcase>' for n in skipped]
    return (f'<?xml version="1.0" encoding="utf-8"?><testsuites name="pytest tests"><testsuite name="pytest" errors="0" '
            f'failures="{len(failed)}" skipped="{len(skipped)}" tests="{len(cases)}">{"".join(cases)}</testsuite></testsuites>')


class ArtifactReaders(unittest.TestCase):
    """The five structured formats, read from trimmed copies of the real artifacts of runtime#226, app#604 and VibeComfy#266."""

    def read(self, fmt, name):
        return la.FORMATS[fmt](name, (FIXTURES / name).read_bytes())

    def test_junit_names_each_test_and_fails_a_failure_or_error_child(self):
        ids, problems, flaky = self.read("junit", "junit-host-spawn.xml")
        self.assertEqual((problems, flaky), ([], []))
        self.assertEqual(sorted(ids.values()), ["failed", "failed", "passed"])
        self.assertIn("tests.test_host_only_spawn::test_real_host_spawn_runs_builtin_task", ids)
        self.assertEqual(self.read("junit", "junit-boundary.xml")[0],
                         {"tests.test_second_client_e2e::test_second_client_core_journey_is_executable": "passed"})

    def test_junit_skips_have_no_identity_and_a_suite_error_with_no_erroring_case_is_a_problem(self):
        ids, problems, _ = la.parse_junit("x", junit_xml(passed=["a"], failed=["b"], skipped=["c"]).encode())
        self.assertEqual((ids, problems), ({"tests.t::a": "passed", "tests.t::b": "failed"}, []))
        broken = ('<testsuites><testsuite name="pytest" errors="1" failures="0" tests="1">'
                  '<testcase classname="t" name="a"/></testsuite></testsuites>')
        ids, problems, _ = la.parse_junit("x", broken.encode())
        self.assertEqual(ids, {"t::a": "passed"})
        self.assertIn("reports 1 error(s), 0 shown", problems[0])

    def test_junit_refuses_entity_declarations_and_malformed_xml(self):
        bomb = '<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "aaaa">]><testsuites>&a;</testsuites>'
        self.assertIn("DOCTYPE", la.parse_junit("x", bomb.encode())[1][0])
        self.assertIn("not well-formed", la.parse_junit("x", b"<testsuites><testsuite>")[1][0])

    def test_vitest_names_tests_by_repository_relative_file_and_full_name(self):
        ids, problems, _ = self.read("vitest", "vitest-app.json")
        self.assertEqual(problems, [])
        self.assertEqual(sorted(set(ids.values())), ["failed", "passed"])
        self.assertTrue(all("::" in i and not i.startswith("/") for i in ids), list(ids)[:3])
        self.assertTrue(any(i.startswith("src/app/runtime/EditorConnectionLocal.test.tsx::") for i in ids))

    def test_a_vitest_suite_that_failed_to_load_hides_its_tests_and_is_a_problem(self):
        report = {"testResults": [{"name": "/home/runner/work/r/r/src/a.test.ts", "status": "failed",
                                   "assertionResults": [], "message": "Cannot find module"}]}
        ids, problems, _ = la.parse_vitest("v.json", json.dumps(report).encode())
        self.assertEqual(ids, {})
        self.assertIn("failed to load", problems[0])
        report["testResults"][0]["assertionResults"] = [{"fullName": "t", "status": "passed"}]
        ids, problems, _ = la.parse_vitest("v.json", json.dumps(report).encode())
        self.assertEqual(ids, {"src/a.test.ts::t": "passed"})
        self.assertIn("failed with no failing test", problems[0])  # a hook error is a problem, not an invented failure
        report["numTotalTests"] = 3
        report["testResults"][0]["status"] = "passed"
        self.assertIn("partial or truncated", la.parse_vitest("v.json", json.dumps(report).encode())[1][0])

    def test_playwright_counts_unexpected_and_flaky_as_failures_and_names_the_flakes(self):
        ids, problems, flaky = self.read("playwright", "playwright-three-products.json")
        self.assertEqual(problems, [])
        self.assertEqual(sorted(ids.values()).count("failed"), 2)
        self.assertEqual(len(flaky), 1)
        self.assertEqual(ids[flaky[0]], "failed")
        self.assertEqual(len(ids), 14)  # expected 12 + unexpected 1 + flaky 1; the 3 skipped have no identity
        self.assertTrue(all(i.startswith("three-products.spec.ts::") for i in ids))

    def test_a_playwright_report_that_does_not_account_for_its_stats_or_reports_errors_is_a_problem(self):
        report = json.loads((FIXTURES / "playwright-three-products.json").read_text())
        report["stats"]["expected"] += 5
        self.assertIn("partial report", la.parse_playwright("p.json", json.dumps(report).encode())[1][0])
        report["stats"]["expected"] -= 5
        report["errors"] = [{"message": "global setup failed"}]
        self.assertIn("global error", la.parse_playwright("p.json", json.dumps(report).encode())[1][0])

    def test_parity_names_each_template_and_fails_fail_missing_and_extra(self):
        ids, problems, _ = self.read("parity", "parity-report.json")
        self.assertEqual(problems, [])
        self.assertEqual(len(ids), 69)
        self.assertEqual(sorted(ids.values()).count("passed"), 39)
        self.assertEqual(ids["video/ltx2_3_iamccs_long_i2v"], "failed")   # missing
        self.assertEqual(ids["audio/hunyuan_video_foley"], "failed")      # extra

    def test_strict_ready_reads_the_json_object_inside_the_gate_log(self):
        ids, problems, _ = self.read("strict-ready", "strict-ready-gate.log")
        self.assertEqual(problems, [])
        self.assertEqual(ids["audio/ace_step_1_5_t2a_song"], "failed")
        diagnostics = [i for i in ids if i.count("::") == 2]
        self.assertTrue(diagnostics and all(i.startswith(("audio/",)) for i in diagnostics))
        self.assertEqual(la.parse_strict_ready("x.log", b"make: *** Error 1\n")[1][0], "x.log: no strict-ready JSON report in the log")

    def test_an_artifact_zip_is_read_by_member_pattern_and_is_bounded(self):
        blob = zip_of(a__xml=junit_xml(["t1"]), b__txt="not xml")
        ids, problems, _ = la.read_artifact("junit", blob, "*.xml")
        self.assertEqual((ids, problems), ({"tests.t::t1": "passed"}, []))
        self.assertIn("no file matching", la.read_artifact("junit", blob, "*.json")[1][0])
        self.assertIn("not readable", la.read_artifact("junit", b"not a zip")[1][0])
        old = la.MAX_MEMBER
        la.MAX_MEMBER = 10
        try:
            self.assertIn("too large", la.read_artifact("junit", blob, "*.xml")[1][0])
        finally:
            la.MAX_MEMBER = old

    def test_every_format_the_policy_names_has_a_reader(self):
        for repo, rp in lv.load_policy()["repositories"].items():
            for e in rp["checks"]:
                for spec in e.get("artifacts", ()):
                    self.assertIn(spec["format"], la.FORMATS, (repo, e["job"]))
                    re.compile(spec["match"])


ART_ENTRY = {"class": "comparable", "workflow_file": "ci.yml", "job": r"host-spawn \((ubuntu|macos)-latest\)", "family": "host-spawn", "expect": 2,
             "evidence": "auto",
             "artifacts": [{"match": "^results-(?P<os>ubuntu|macos)$", "format": "junit", "files": "*.xml",
                            "job": "host-spawn ({os}-latest)"}]}


class ArtifactEvidence(unittest.TestCase):
    """A job whose inventory entry names structured artifacts is compared by them, not by its log."""

    def setUp(self):
        self.policy = copy.deepcopy(POLICY)
        self.policy["repositories"][REPO]["checks"].append(copy.deepcopy(ART_ENTRY))

    def world(self, candidate_art, base_art, *, candidate_hs=None, base_hs=None):
        def spawn(base_side):
            log = plain_log(push=B) if base_side else plain_log(merge=(H, B))
            return [job(f"host-spawn ({os}-latest)", "success", log) for os in ("ubuntu", "macos")]

        w = world(candidate=candidate_jobs(failed=("t::bad",)) + spawn(False), base=base_jobs(failed=("t::bad",)) + spawn(True))
        w["artifacts"] = {101: candidate_art, 201: base_art}
        return w

    def arts(self, ubuntu, macos=None):
        return [("results-ubuntu", zip_of(r__xml=ubuntu)), ("results-macos", zip_of(r__xml=macos or junit_xml(["m1"])))]

    def verdict(self, w, policy=None):
        gh = FakeGh(w)
        policy = policy or self.policy
        facts = lv.collect(gh, policy, REPO, 7)
        with tempfile.TemporaryDirectory() as cache:
            return lv.evaluate(gh, policy, facts, cache)

    def test_artifacts_are_read_per_job_through_the_name_template_and_compared_by_identity(self):
        base = self.arts(junit_xml(["u1", "u2"], ["ub"]))
        ok = self.verdict(self.world(self.arts(junit_xml(["u1", "u2"], ["ub"])), base))
        self.assertEqual(ok["verdict_reason"], "ok", ok["blockers"])
        self.assertEqual(sorted(ok["comparison"]), ["chat", "host-spawn (macos-latest)", "host-spawn (ubuntu-latest)",
                                                    "unit shard (ubuntu-latest)"])
        self.assertEqual(ok["comparison"]["host-spawn (ubuntu-latest)"]["already_failing"], ["tests.t::ub"])
        new = self.verdict(self.world(self.arts(junit_xml(["u1", "u2"], ["ub", "u3"])), base))
        self.assertEqual(new["verdict_reason"], "new_failure")
        self.assertEqual(new["comparison"]["host-spawn (ubuntu-latest)"]["new"], ["tests.t::u3"])
        self.assertEqual(new["comparison"]["host-spawn (macos-latest)"]["new"], [])  # the other OS is its own family

    def test_a_test_skipped_now_that_passed_on_the_base_is_unexplained_missing(self):
        base = self.arts(junit_xml(["u1", "u2"], ["ub"]))
        ev = self.verdict(self.world(self.arts(junit_xml(["u1"], ["ub"], skipped=["u2"])), base))
        self.assertEqual(ev["verdict_reason"], "missing_coverage")
        self.assertEqual(ev["comparison"]["host-spawn (ubuntu-latest)"]["missing"], ["tests.t::u2"])

    def test_results_that_stop_being_reported_as_artifacts_are_not_compared_with_logs(self):
        base = self.arts(junit_xml(["u1"], ["ub"]))
        ev = self.verdict(self.world([], base))
        self.assertEqual(ev["verdict_reason"], "missing_coverage")
        self.assertTrue(any("host-spawn (ubuntu-latest)" in b["detail"] and "no pytest output" in b["detail"]
                            for b in ev["blockers"]), ev["blockers"])

    def test_an_unreadable_empty_or_unavailable_artifact_is_no_result(self):
        base = self.arts(junit_xml(["u1"], ["ub"]))
        for name, bad in {"malformed": zip_of(r__xml="<testsuites"), "zero tests": zip_of(r__xml=junit_xml()),
                          "not a zip": b"junk", "no member": zip_of(r__txt="x"),
                          "download failed": lv.cc.GhError("HTTP 410 expired")}.items():
            with self.subTest(name):
                cand = [("results-ubuntu", bad), ("results-macos", zip_of(r__xml=junit_xml(["m1"])))]
                self.assertEqual(self.verdict(self.world(cand, base))["verdict_reason"], "missing_coverage")

    def test_a_flaky_pass_is_a_failure_that_the_base_may_share_and_is_surfaced(self):
        self.policy["repositories"][REPO]["checks"].append(
            {"class": "comparable", "workflow_file": "ci.yml", "job": "three-products", "family": "three-products", "expect": 1, "evidence": "auto",
             "artifacts": [{"match": "^three-products$", "format": "playwright", "files": "*.json"}]})
        real = (FIXTURES / "playwright-three-products.json").read_text()
        spec = real.replace("LM-4 non-image drop save and reopen: video", "LM-4 non-image drop save and reopen: video")
        w = self.world(self.arts(junit_xml(["u1"])), self.arts(junit_xml(["u1"])))
        for run, side in ((101, "candidate"), (201, "base")):
            log = plain_log(merge=(H, B)) if run == 101 else plain_log(push=B)
            w["runs"][run]["jobs"].append(job("three-products", "failure", log))
            w["artifacts"][run] = w["artifacts"][run] + [("three-products", zip_of(three_products__json=spec))]
        ev = self.verdict(w, self.policy)
        self.assertEqual(ev["verdict_reason"], "ok", ev["blockers"])  # the same flake and failure on both sides: inherited
        self.assertEqual(sorted({f["side"] for f in ev["flaky"]}), ["base", "candidate"])
        self.assertEqual(ev["flaky"][0]["id"], "three-products.spec.ts::LM-4 non-image drop save and reopen: video")
        self.assertEqual(len(ev["inherited"]), 3)  # the unexpected, the flaky and one failing test shared with the base
        fresh = json.loads(spec)
        fresh["suites"][0]["specs"][0]["tests"][0]["status"] = "unexpected"
        fresh["stats"]["expected"] -= 1
        fresh["stats"]["unexpected"] += 1
        w["artifacts"][101][-1] = ("three-products", zip_of(three_products__json=json.dumps(fresh)))
        self.assertEqual(self.verdict(w, self.policy)["verdict_reason"], "new_failure")

    def test_a_hard_job_failure_names_the_failing_ids_from_its_artifact(self):
        self.policy["repositories"][REPO]["checks"][0]["artifacts"] = [
            {"match": "^fast$", "format": "junit", "files": "*.xml"}]
        w = self.world(self.arts(junit_xml(["u1"], ["ub"])), self.arts(junit_xml(["u1"], ["ub"])))
        w["runs"][101]["jobs"][0] = job("fast checks", "failure")
        w["artifacts"][101] = w["artifacts"][101] + [("fast", zip_of(f__xml=junit_xml(["ok1"], ["lint_fails"])))]
        ev = self.verdict(w)
        self.assertEqual(ev["verdict_reason"], "hard_gate")
        hard = next(b for b in ev["blockers"] if b["reason"] == "hard_gate")
        self.assertEqual(hard["ids"], ["tests.t::lint_fails"])
        self.assertIn("lint_fails", hard["detail"])


def dispatch_run(jobs, *, sha=H, created="2026-12-31T09:30:00Z", workflow_file="ci.yml", event="workflow_dispatch", **kw):
    return dict({"sha": sha, "event": event, "workflow_file": workflow_file, "created": created, "workflow": 99,
                 "jobs": jobs}, **kw)


def full_shards(*, base_side=False, failed=("t::bad",)):
    """The unit shards of a full run whose logs state a plain checkout of H (dispatch) or of B (push)."""
    out = []
    for j in shards(base_side=base_side, failed=failed):
        ids_ok = re.findall(r"(\S+) PASSED", j[3])
        ids_bad = re.findall(r"(\S+) FAILED \[", j[3])
        out.append((j[0], j[1], j[2], pytest_log(ids_ok, ids_bad, **({"push": B} if base_side else {"push": H}))))
    return out


class Findings(unittest.TestCase):
    """The six blocking findings of the Astra Max audit of #6850, each red before its fix."""

    def setUp(self):
        self.policy = copy.deepcopy(POLICY)

    def verdict(self, w, *, policy=None, **kw):
        gh = FakeGh(w)
        policy = policy or self.policy
        facts = lv.collect(gh, policy, REPO, 7, **kw)
        with tempfile.TemporaryDirectory() as cache:
            return lv.evaluate(gh, policy, facts, cache)

    def refused(self, ev, reason, text=None):
        self.assertEqual(ev["verdict_reason"], reason, ev["blockers"])
        self.assertEqual(ev["conclusion"], "failure")
        if text:
            self.assertTrue(any(text in b["detail"] for b in ev["blockers"]), ev["blockers"])

    # ---- Finding 1: jobs are keyed by workflow and trigger, not by name ----

    def pr_subset_and_full_dispatch(self):
        """Agent #1156's shape: the pull_request run is a subset (one failing shard) with the green `landing reference`;
        a later full dispatch run has every shard and a skipped `landing reference`."""
        pr = [checked("fast checks"), job("landing reference", "success"), job("chat", "success", pytest_log(["c::1"], merge=(H, B))),
              job("unit shard 1 / 2 (ubuntu-latest)", "failure", pytest_log(["t1::only", "t::ok"], ["t::bad"], merge=(H, B)))]
        full = [job("fast checks", "success", plain_log(push=H)), job("landing reference", "skipped")] + full_shards()
        base = [checked("fast checks", True), job("landing reference", "skipped"),
                job("chat", "success", pytest_log(["c::1"], push=B))] + shards(base_side=True, failed=("t::bad",))
        w = {"runs": {101: {"sha": H, "event": "pull_request", "jobs": pr},
                      102: dispatch_run(full),
                      201: {"sha": B, "event": "push", "branch": "release/19/main", "jobs": base}}}
        w["runs"][201]["workflow"] = 99
        return w

    def test_a_later_dispatch_runs_skipped_job_does_not_overwrite_the_pull_request_runs_green_one(self):
        ev = self.verdict(self.pr_subset_and_full_dispatch())
        self.assertEqual(ev["verdict_reason"], "ok", ev["blockers"])
        hard = {h["job"]: h["jobs"] for h in ev["hard"]}
        self.assertEqual(hard["landing reference"], {"pull_request:landing reference": "success"})
        self.assertEqual(hard["fast checks"], {"pull_request:fast checks": "success", "workflow_dispatch:fast checks": "success"})

    def test_each_comparable_entry_is_read_from_the_run_that_is_complete_for_it(self):
        ev = self.verdict(self.pr_subset_and_full_dispatch())
        picked = {(s["family"], s["side"]): (s["event"], s["runs"]) for s in ev["selection"]}
        self.assertEqual(picked, {("unit", "candidate"): ("workflow_dispatch", [102]), ("unit", "base"): ("push", [201]),
                                  ("chat", "candidate"): ("pull_request", [101]), ("chat", "base"): ("push", [201])})

    def test_a_job_is_read_only_from_the_workflow_its_entry_names(self):
        w = world()
        w["runs"][103] = dispatch_run([job("fast checks", "failure"), job("surprise")], workflow_file="other.yml",
                                      event="pull_request", workflow=7)
        ev = self.verdict(w)
        self.assertEqual(ev["verdict_reason"], "missing_coverage", ev["blockers"])  # an unknown failing context
        self.assertIn("other.yml", " ".join(b["detail"] for b in ev["blockers"]))
        self.assertNotIn("hard_gate", {b["reason"] for b in ev["blockers"]})  # it is not the entry's `fast checks`
        w["runs"][103]["jobs"] = [job("fast checks", "success"), job("surprise")]
        self.assertEqual(self.verdict(w)["verdict_reason"], "ok")

    def guard(self, **extra):
        entry = {"class": "hard", "workflow_file": "guard.yml", "job": "guard", "path_filtered": True}
        entry.update(extra)
        self.policy["repositories"][REPO]["checks"].append(entry)

    def filtered_world(self, files, text=GUARD_ON, workflow="guard.yml", **extra):
        """A pull request that changes `files`, into a repository whose `workflow` (as it is on the base tip) is `text`."""
        contents = {} if text is None else {(f".github/workflows/{workflow}", B): text}
        return world(compare={"status": "ahead", "behind_by": 0, "files": [{"filename": f} for f in files]},
                     contents=contents, **extra)

    def test_a_path_filtered_workflow_that_never_ran_is_not_required_when_its_own_filters_exclude_the_pull_request(self):
        self.guard()
        ev = self.verdict(self.filtered_world(["docs/a.md", "src/vendor/b.py"]))
        self.assertEqual(ev["verdict_reason"], "ok", ev["blockers"])
        self.assertEqual(ev["not_triggered"], [{"side": "candidate", "workflow_file": "guard.yml", "job": "guard"}])

    def test_a_path_filtered_workflow_that_should_have_run_but_did_not_is_no_result(self):
        self.guard()
        self.refused(self.verdict(self.filtered_world(["docs/a.md", "src/app.py"])), "missing_coverage",
                     "filter matches src/app.py, so it should have run")

    def test_the_branch_filter_of_a_path_filtered_workflow_is_evaluated_against_the_base_branch(self):
        self.guard()
        other_branch = GUARD_ON.replace("release/*/main", "release/14/plan-61")
        self.assertEqual(self.verdict(self.filtered_world(["src/app.py"], other_branch))["verdict_reason"], "ok")
        self.refused(self.verdict(self.filtered_world(["src/app.py"], GUARD_ON.replace("release/*/main", "release/19/main"))),
                     "missing_coverage", "should have run")

    def test_paths_ignore_and_unfiltered_triggers_and_unreadable_workflow_files_fail_closed(self):
        self.guard()
        ignore = "on:\n  pull_request:\n    paths-ignore: ['docs/**', '*.md']\n"
        self.assertEqual(self.verdict(self.filtered_world(["docs/a.md", "README.md"], ignore))["verdict_reason"], "ok")
        self.refused(self.verdict(self.filtered_world(["docs/a.md", "src/x.py"], ignore)), "missing_coverage", "should have run")
        for name, (text, why) in {
            "no filter": ("on:\n  pull_request:\n  workflow_dispatch:\n", "no branch or path filter"),
            "dispatch only": ("on:\n  workflow_dispatch:\n", "declares no pull_request or push trigger"),
            "unparseable": ("on:\n  pull_request:\n    paths: *anchor\n", "cannot be parsed"),
            "no on key": ("name: x\njobs: {}\n", "cannot be parsed"),
            "unreadable": (None, "cannot be read at the base tip"),
        }.items():
            with self.subTest(name):
                self.refused(self.verdict(self.filtered_world(["docs/a.md"], text)), "missing_coverage", why)

    def test_the_real_path_filters_of_the_product_workflows_are_read_and_evaluated(self):
        def triggers(name):
            return la_paths.parse_triggers((FIXTURES / "workflows" / name).read_text())

        retention = triggers("astrid-agent__windows-runtime-retention.yml")["pull_request"]
        self.assertFalse(la_paths.would_run(retention, ["docs/a.md"], "release/19/main"))
        self.assertTrue(la_paths.would_run(retention, ["runtime.lock.json"], "release/19/main"))
        self.assertFalse(la_paths.would_run(retention, ["runtime.lock.json"], "feature/x"))  # branches: [main, release/*/main]
        pins = triggers("astrid-app__p61-workflow-pins.yml")["pull_request"]
        self.assertFalse(la_paths.would_run(pins, [".github/workflows/x.yml"], "release/19/main"))  # only release/14/plan-61
        self.assertTrue(la_paths.would_run(pins, [".github/workflows/x.yml"], "release/14/plan-61"))
        journey = triggers("astrid-app__direct-journey.yml")
        self.assertEqual(sorted(journey), ["pull_request", "schedule", "workflow_dispatch"])
        self.assertTrue(la_paths.would_run(journey["pull_request"], ["scripts/dev-local-workspace-x.sh"], "main"))
        self.assertFalse(la_paths.would_run(journey["pull_request"], ["README.md"], "main"))
        for name in ("astrid-agent__windows-install-guard.yml", "astrid-app__installer-windows.yml",
                     "astrid-app__p61-startup.yml", "astrid-app__public-vision.yml"):
            self.assertIn("paths", triggers(name)["pull_request"], name)

    def test_a_path_filtered_workflow_that_ran_is_judged_strictly(self):
        self.guard()
        w = world()
        w["runs"][103] = dispatch_run([checked("guard", conclusion="failure")], workflow_file="guard.yml",
                                      event="pull_request", workflow=8)
        self.refused(self.verdict(w), "hard_gate", "guard")
        w["runs"][103]["jobs"] = [job("guard", "skipped")]
        self.refused(self.verdict(w), "missing_coverage", "guard")
        w["runs"][103]["jobs"] = [checked("guard")]
        self.assertEqual(self.verdict(w)["verdict_reason"], "ok")

    def test_a_pull_request_that_edits_a_path_filtered_workflow_cannot_skip_it_by_not_triggering_it(self):
        self.guard()
        w = world(compare={"status": "ahead", "behind_by": 0, "files": [{"filename": ".github/workflows/guard.yml"}]})
        self.refused(self.verdict(w), "missing_coverage", "pull request edits it")
        unknown = world(compare={"status": "ahead", "behind_by": 0})
        self.refused(self.verdict(unknown), "missing_coverage", "too long to prove")

    def test_a_path_filtered_comparable_workflow_the_candidate_ran_needs_a_base_run_to_compare_with(self):
        self.policy["repositories"][REPO]["checks"].append(
            {"class": "comparable", "workflow_file": "retention.yml", "job": "retention", "family": "retention",
             "expect": 1, "evidence": "auto", "path_filtered": True, "base_events": ["push", "workflow_dispatch"]})
        retention_on = GUARD_ON.replace("guard", "retention")
        quiet = self.filtered_world(["docs/a.md"], retention_on, "retention.yml")
        self.assertEqual(self.verdict(quiet)["verdict_reason"], "ok")  # absent on both sides, and its filter excludes the PR
        w = self.filtered_world(["src/app.py"], retention_on, "retention.yml")
        w["runs"][103] = dispatch_run([job("retention", "success", pytest_log(["r::1"], merge=(H, B)))],
                                      workflow_file="retention.yml", event="pull_request", workflow=8)
        self.refused(self.verdict(w), "missing_coverage", "dispatch it on the base tip")
        w["runs"][203] = dispatch_run([job("retention", "success", pytest_log(["r::1"], push=B))], sha=B,
                                      workflow_file="retention.yml", event="workflow_dispatch", workflow=8,
                                      branch="release/19/main")
        self.assertEqual(self.verdict(w)["verdict_reason"], "ok")

    # ---- Finding 2: incomplete evidence is never an inherited red ----

    def test_a_job_that_failed_with_no_failing_test_is_no_result_never_a_conclusion_id_the_base_shares(self):
        def jobs(base_side):
            log = pytest_log(["t::ok", "t1::only"], [], **({"push": B} if base_side else {"merge": (H, B)}))
            return [job("unit shard 1 / 2 (ubuntu-latest)", "failure", log)] + shards(base_side=base_side)[1:]
        w = world(candidate=[checked("fast checks"), job("landing reference"), job("chat", "success", pytest_log(["c::1"], merge=(H, B)))] + jobs(False),
                  base=[checked("fast checks", True), job("chat", "success", pytest_log(["c::1"], push=B))] + jobs(True))
        ev = self.verdict(w)
        self.refused(ev, "missing_coverage", "shows no failing test")
        self.assertEqual(ev["inherited"], [])

    def test_a_job_without_pytest_output_has_no_identity_to_compare_on_either_side(self):
        w = world(candidate=candidate_jobs(failed=("t::bad",)), base=base_jobs(failed=("t::bad",)))
        w["runs"][101]["jobs"][4] = job("chat", "success", plain_log(merge=(H, B)))
        w["runs"][201]["jobs"][4] = job("chat", "success", plain_log(push=B))
        ev = self.verdict(w)
        self.refused(ev, "missing_coverage", "no pytest output")
        self.assertEqual({b["detail"].split()[0] for b in ev["blockers"]}, {"candidate", "base"})
        self.assertNotIn("chat", ev.get("comparison", {}))

    def test_a_test_that_errored_before_it_ran_has_no_result_but_a_teardown_error_after_a_result_is_a_failure(self):
        base = base_jobs(failed=("t::bad",))
        w = world(candidate=candidate_jobs(failed=("t::bad",)), base=base)
        w["runs"][101]["jobs"][-1] = job("unit shard 2 / 2 (ubuntu-latest)", "failure",
                                         pytest_log(["t::ok", "t2::only"], [], merge=(H, B), errored=["t::setup"]))
        self.refused(self.verdict(w), "missing_coverage", "errored in setup")
        teardown = pytest_log(["t::ok", "t2::only"], [], merge=(H, B)).replace(
            "= 0 failed, 2 passed in 1.00s =",
            "PASSED t2::only\nERROR t2::only - teardown\n= 0 failed, 2 passed, 1 errors in 1.00s =")
        w["runs"][101]["jobs"][-1] = job("unit shard 2 / 2 (ubuntu-latest)", "failure", teardown)
        ev = self.verdict(w)
        self.refused(ev, "new_failure")
        self.assertEqual(ev["comparison"]["unit shard (ubuntu-latest)"]["new"], ["t2::only"])

    def test_junit_errors_before_a_result_are_a_problem_and_after_a_result_a_failure(self):
        setup = ('<testsuites><testsuite name="pytest" errors="1" failures="0" tests="2">'
                 '<testcase classname="t" name="ok"/><testcase classname="t" name="boom"><error message="setup"/></testcase>'
                 '</testsuite></testsuites>')
        ids, problems, _ = la.parse_junit("x.xml", setup.encode())
        self.assertEqual(ids, {"t::ok": "passed"})
        self.assertIn("errored in setup, teardown, collection or import", problems[0])
        teardown = ('<testsuites><testsuite name="pytest" errors="1" failures="0" tests="2">'
                    '<testcase classname="t" name="ok"/><testcase classname="t" name="ok"><error message="teardown"/></testcase>'
                    '</testsuite></testsuites>')
        ids, problems, _ = la.parse_junit("x.xml", teardown.encode())
        self.assertEqual((ids, problems), ({"t::ok": "failed"}, []))

    def test_a_previously_failing_id_that_disappears_is_unexplained_missing_coverage(self):
        w = world(candidate=candidate_jobs(failed=(), passed=("t::ok",)))  # t::bad failed on the base and is gone
        ev = self.verdict(w)
        self.refused(ev, "missing_coverage", "unexplained missing")
        self.assertEqual(ev["comparison"]["unit shard (ubuntu-latest)"]["missing"], ["t::bad"])
        self.policy["repositories"][REPO]["explained_missing"] = [
            {"family": "unit shard (ubuntu-latest)", "id": "t::bad", "reviewed": "moved to t::renamed"}]
        self.assertEqual(self.verdict(w)["verdict_reason"], "ok")

    def artifact_world(self, candidate_art, base_art):
        self.policy["repositories"][REPO]["checks"].append(copy.deepcopy(ART_ENTRY))
        def spawn(base_side):
            log = plain_log(push=B) if base_side else plain_log(merge=(H, B))
            return [job(f"host-spawn ({os}-latest)", "success", log) for os in ("ubuntu", "macos")]
        w = world(candidate=candidate_jobs(failed=("t::bad",)) + spawn(False), base=base_jobs(failed=("t::bad",)) + spawn(True))
        w["artifacts"] = {101: candidate_art, 201: base_art}
        return w

    def arts(self, ubuntu, macos=None):
        return [("results-ubuntu", zip_of(r__xml=ubuntu)), ("results-macos", zip_of(r__xml=macos or junit_xml(["m1"])))]

    def test_an_artifact_must_be_this_runs_own_upload_and_account_for_its_own_totals(self):
        base = self.arts(junit_xml(["u1"], ["ub"]))
        good = self.arts(junit_xml(["u1"], ["ub"]))
        self.assertEqual(self.verdict(self.artifact_world(good, base))["verdict_reason"], "ok")
        w = self.artifact_world(good, base)
        listing = FakeGh.api
        def foreign(self_, path):
            got = listing(self_, path)
            if path.endswith("/runs/101/artifacts?per_page=100&page=1"):
                got["artifacts"][0]["workflow_run"] = {"id": 999, "head_sha": H}
            return got
        FakeGh.api = foreign
        try:
            self.refused(self.verdict(w), "missing_coverage", "was produced by run 999")
        finally:
            FakeGh.api = listing
        partial = junit_xml(["u1"], ["ub"]).replace('tests="2"', 'tests="5"')
        self.refused(self.verdict(self.artifact_world(self.arts(partial), base)), "missing_coverage", "partial or truncated")
        quiet = junit_xml(["u1"], [])  # the job failed on the candidate but its artifact shows no failure
        w = self.artifact_world(self.arts(quiet), base)
        w["runs"][101]["jobs"][-2] = job("host-spawn (ubuntu-latest)", "failure", plain_log(merge=(H, B)))
        self.refused(self.verdict(w), "missing_coverage", "shows no failing test")

    # ---- Finding 3: workflow, trigger, checkout and same-commit provenance ----

    def test_pinning_a_run_does_not_waive_its_workflow_or_trigger(self):
        w = world()
        w["runs"][103] = dispatch_run(candidate_jobs(failed=("t::bad",)), event="schedule", workflow=9)
        self.refused(self.verdict(w, candidate_runs=(103,)), "missing_coverage", "does not permit")
        w["runs"][104] = dispatch_run(candidate_jobs(failed=("t::bad",)), workflow_file="rogue.yml", event="pull_request", workflow=9)
        self.refused(self.verdict(w, candidate_runs=(101, 104)), "missing_coverage", "'rogue.yml' on 'pull_request'")
        w["runs"][202] = dict(w["runs"][201], branch="feature/x")
        self.refused(self.verdict(w, base_runs=(202,)), "missing_coverage", "not 'release/19/main'")

    def test_every_job_the_verdict_relies_on_proves_its_own_checkout(self):
        w = world()
        w["runs"][101]["jobs"][-1] = job("unit shard 2 / 2 (ubuntu-latest)", "success",
                                         pytest_log(["t::ok", "t2::only"], [], merge=None))  # no checkout lines
        ev = self.verdict(w)
        self.refused(ev, "missing_coverage", "its own log shows no checkout")
        self.assertTrue(any("unit shard 2 / 2" in b["detail"] for b in ev["blockers"]))
        w = world()
        w["runs"][101]["jobs"][0] = job("fast checks", "success", "no checkout here")  # a hard job proves itself too
        self.refused(self.verdict(w), "missing_coverage", "'fast checks'")
        self.policy["repositories"][REPO]["checks"][0]["checkout"] = False  # a metadata-only job is pinned by its run
        self.assertEqual(self.verdict(w)["verdict_reason"], "ok")

    def test_a_pull_request_job_may_check_out_the_head_itself_but_not_another_commit(self):
        w = world()
        w["runs"][101]["jobs"][0] = job("fast checks", "success", plain_log(push=H))
        self.assertEqual(self.verdict(w)["verdict_reason"], "ok")
        w["runs"][101]["jobs"][0] = job("fast checks", "success", plain_log(push=OLD))
        self.refused(self.verdict(w), "missing_coverage", "tested")
        w["runs"][101]["jobs"][0] = job("fast checks", "success", plain_log(merge=(OLD, B)))
        self.refused(self.verdict(w), "missing_coverage", "merged a head other than the pinned")

    def base_with_witness(self, earlier_failing=True):
        w = world(candidate=candidate_jobs(failed=("t::bad",)), base=base_jobs(failed=("t::bad",)))
        # an earlier push run of the same commit where t::bad PASSED (a flaky base test)
        w["runs"][200] = {"sha": B, "event": "push", "branch": "release/19/main", "created": "2026-12-31T08:00:00Z",
                          "workflow": 201, "jobs": base_jobs(failed=(), passed=("t::ok", "t::bad"))}
        w["runs"][201]["workflow"] = 201
        return w

    def test_an_earlier_same_commit_pass_of_a_failing_base_test_defeats_inheritance(self):
        w = self.base_with_witness()
        ev = self.verdict(w)
        self.refused(ev, "new_failure")
        self.assertEqual(ev["comparison"]["unit shard (ubuntu-latest)"]["new"], ["t::bad"])
        del w["runs"][200]
        self.assertEqual(self.verdict(w)["verdict_reason"], "ok")

    def test_pinning_a_base_run_adds_to_the_search_of_the_base_commit_and_never_narrows_it(self):
        w = self.base_with_witness()  # run 200 is an earlier same-commit run where t::bad passed
        for pins in ((), (201,), (200, 201)):
            with self.subTest(pins):
                ev = self.verdict(w, base_runs=pins)
                self.refused(ev, "new_failure")
                self.assertEqual(ev["tuple"]["run_ids"]["base"], [200, 201] if 200 in pins else [200, 201])
        elsewhere = dict(w["runs"][200], sha=OLD, event="push")
        w["runs"][199] = elsewhere  # another commit's run is not a witness and is not discovered
        self.assertEqual(self.verdict(w, base_runs=(201,))["tuple"]["run_ids"]["base"], [200, 201])
        w["runs"][202] = dict(w["runs"][200], sha=OLD)
        self.refused(self.verdict(w, base_runs=(202,)), "missing_coverage", "not the pinned")

    def fillers(self, w, n, *, sha, event, branch=None, created="2026-12-31T12:00:00Z", first=300):
        """`n` newer, job-less runs of another workflow for `sha`: they fill the first pages of GitHub's newest-first list."""
        for i in range(first, first + n):
            w["runs"][i] = {"sha": sha, "event": event, "workflow_file": "filler.yml", "workflow": 77, "created": created,
                            "jobs": [], **({"branch": branch} if branch else {})}

    def test_a_passing_witness_on_the_second_page_of_the_base_runs_still_defeats_inheritance(self):
        w = self.base_with_witness()  # run 200 passed t::bad; run 201 failed it
        self.fillers(w, 101, sha=B, event="push", branch="release/19/main")  # 101 newer runs: 200 and 201 are on page 2
        listing = FakeGh(w).api(f"repos/{REPO}/actions/runs?head_sha={B}&per_page=100&page=1")["workflow_runs"]
        self.assertNotIn(200, [r["id"] for r in listing])  # the witness really is past the first page
        ev = self.verdict(w)
        self.refused(ev, "new_failure")
        self.assertEqual(ev["comparison"]["unit shard (ubuntu-latest)"]["new"], ["t::bad"])
        self.assertIn(200, ev["tuple"]["run_ids"]["base"])

    def test_a_run_listing_larger_than_what_could_be_read_is_refused_never_used_short(self):
        w = self.base_with_witness()
        w["unreadable_runs"] = 3
        with self.assertRaisesRegex(lv.Refusal, "lists .* runs .* could be read"):
            self.verdict(w)

    def test_an_earlier_attempt_of_the_same_base_run_is_a_witness_too(self):
        w = world(candidate=candidate_jobs(failed=("t::bad",)), base=base_jobs(failed=("t::bad",)))
        w["runs"][201]["attempt"] = 2
        w["runs"][201]["earlier"] = {1: base_jobs(failed=(), passed=("t::ok", "t::bad"))}
        ev = self.verdict(w)
        self.refused(ev, "new_failure")
        self.assertEqual(ev["tuple"]["witnesses"], ["201#1"])
        self.assertEqual(ev["tuple"]["attempts"]["201"], 2)
        self.assertEqual(ev["tuple"]["run_ids"]["base"], [201])

    def test_an_earlier_same_commit_run_that_cannot_be_read_cannot_rule_a_pass_out(self):
        w = self.base_with_witness()
        w["runs"][200]["jobs"] = [job(n, "success", "unreadable") if n.startswith("unit shard") else (n, s, c, l)
                                  for n, s, c, l in w["runs"][200]["jobs"]]
        self.refused(self.verdict(w), "missing_coverage", "cannot be read, so a pass on it cannot be ruled out")

    # ---- Finding 6 and priority: a scoped inherited-red decision, judged after coverage ----

    def with_decision(self, decision, allowed=("completed_base_failure",)):
        self.policy["landing"]["inherited_red"] = {"allowed_classes": list(allowed), "decision": decision}
        return self.verdict(world())

    def test_only_an_exact_scoped_decision_for_this_repository_and_base_lets_a_shared_red_stand(self):
        good = {"repository": REPO, "base_ref": "release/19/main", "authority": "R19 Step 0", "scope": "completed_base_failure"}
        self.assertEqual(self.with_decision([good])["verdict_reason"], "ok")
        bad = {"null": None, "truthy string": "R19 Step 0", "true": True, "empty list": [], "bare entry": good,
               "extra key": [dict(good, waiver="all")], "missing key": [{k: v for k, v in good.items() if k != "authority"}],
               "blank authority": [dict(good, authority="  ")], "non-string": [dict(good, authority=7)],
               "other repository": [dict(good, repository="o/other")], "other base": [dict(good, base_ref="release/20/main")],
               "other scope": [dict(good, scope="anything")], "one bad entry spoils the list": [good, dict(good, authority="")]}
        for name, decision in bad.items():
            with self.subTest(name):
                self.assertEqual(self.with_decision(decision)["verdict_reason"], "authority")
        with self.subTest("class not allowed"):
            self.assertEqual(self.with_decision([good], allowed=())["verdict_reason"], "authority")
        shipped = lv.load_policy()["landing"]["inherited_red"]
        self.assertEqual(shipped["allowed_classes"], ["completed_base_failure"])
        self.assertTrue(all(set(e) == lv.DECISION_KEYS for e in shipped["decision"]))

    def test_incomplete_coverage_surfaces_before_the_inherited_red_is_judged(self):
        self.policy["landing"]["inherited_red"]["decision"] = None
        self.refused(self.verdict(world()), "authority", "inherited-red decision")  # a clean comparison with a shared red
        w = world(candidate=candidate_jobs(failed=("t::bad",))[:-1])  # a shard is missing as well
        ev = self.verdict(w)
        self.refused(ev, "missing_coverage")
        self.assertNotIn("authority", {b["reason"] for b in ev["blockers"]})
        w = world(candidate=candidate_jobs(failed=("t::bad", "t::fresh")))
        self.refused(self.verdict(w), "new_failure")


class FakePublisherApi:
    """GitHub as the publisher sees it just before posting: the pin, the protected policy and the runs."""

    def __init__(self, tip, head, state="open", base_ref="release/19/main", *, policy=None, runs=None):
        self.tip, self.head, self.state, self.base_ref, self.posts = tip, head, state, base_ref, []
        self.policy = policy if policy is not None else POLICY
        self.runs = FakeGh(runs if runs is not None else world())
        self.checks = []

    def get(self, path):
        if path.startswith(f"repos/{REPO}/pulls?"):
            return self.listing if hasattr(self, "listing") else [
                {"number": 7, "draft": False, "head": {"sha": self.head}, "base": {"ref": self.base_ref}}]
        if "/commits/" in path and "/check-runs?" in path:
            sha = path.split("/commits/")[1].split("/")[0]
            return {"check_runs": [c for c in self.checks if c["head_sha"] == sha]}
        if path.startswith(f"repos/{REPO}/pulls/"):
            return {"state": self.state, "head": {"sha": self.head}, "base": {"ref": self.base_ref}}
        if "/git/ref/heads/" in path:
            return {"object": {"sha": self.tip}}
        if path.startswith("repos/banodoco/astrid-dev/contents/ci/required-checks.json?ref=main"):
            return {"content": base64.b64encode(json.dumps(self.policy).encode()).decode()}
        if "/actions/runs" in path:
            return self.runs.api(path)
        raise AssertionError(path)

    def post(self, path, body):
        self.posts.append((path, body))
        self.checks.append(dict(body, id=len(self.checks) + 1, app={"id": 5}))
        return {}


class Publish(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cache = tmp.name
        self.policy = copy.deepcopy(POLICY)

    def evidence(self, w=None):
        gh = FakeGh(w or world())
        facts = lv.collect(gh, self.policy, REPO, 7)
        with tempfile.TemporaryDirectory() as cache:
            return lv.evaluate(gh, self.policy, facts, cache)

    def test_a_clean_pass_publishes_literal_success_bound_to_the_tuple(self):
        api = FakePublisherApi(B, H)
        body = pub.publish(api, self.evidence())
        (path, posted), = api.posts
        self.assertEqual(path, f"repos/{REPO}/check-runs")
        self.assertEqual(posted, body)
        self.assertEqual((posted["name"], posted["head_sha"], posted["status"], posted["conclusion"]),
                         ("landing / no-regressions", H, "completed", "success"))
        self.assertEqual(posted["external_id"], f"landing-verdict/v1|repo={REPO}|pr=7|base_ref=release/19/main|base={B}|head={H}|tree={T}")
        self.assertEqual(posted["output"]["summary"].splitlines()[0], "verdict_reason=ok")

    def test_every_refusal_publishes_failure_never_neutral_or_skipped(self):
        cases = {"new_failure": world(candidate=candidate_jobs(failed=("t::bad", "t::new"))),
                 "missing_coverage": world(candidate=candidate_jobs(failed=("t::bad",))[:-1]),
                 "stale_base": world(compare={"status": "diverged", "behind_by": 1}),
                 "hard_gate": world(candidate=[checked("fast checks", conclusion="failure")] + candidate_jobs(failed=("t::bad",))[1:])}
        for reason, w in cases.items():
            with self.subTest(reason):
                api = FakePublisherApi(B, H)
                body = pub.publish(api, self.evidence(w))
                self.assertEqual(body["conclusion"], "failure")
                self.assertNotIn(body["conclusion"], ("neutral", "skipped", "success"))
                self.assertEqual(body["output"]["summary"].splitlines()[0], f"verdict_reason={reason}")
        waiting = world()
        waiting["runs"][101]["status"] = "in_progress"
        waiting["runs"][101]["jobs"][-1] = job("unit shard 2 / 2 (ubuntu-latest)", None, "", status="in_progress")
        self.assertEqual(pub.publish(FakePublisherApi(B, H), self.evidence(waiting))["conclusion"], "failure")

    def test_forged_or_altered_evidence_is_refused(self):
        good = self.evidence()
        for name, mutate in {
            "binding forged": lambda e: e.update(external_id=e["external_id"].replace(f"head={H}", f"head={OLD}")),
            "head changed": lambda e: e["tuple"].update(head_sha=OLD),
            "policy digest dropped": lambda e: e["tuple"].update(policy_sha=""),
            "tuple missing": lambda e: e.pop("tuple"),
            "neutral": lambda e: e.update(conclusion="neutral"),
            "unknown reason": lambda e: e.update(verdict_reason="fine"),
            "wrong schema": lambda e: e.update(schema="landing-verdict/v0"),
            "altered after evaluation": lambda e: e["tuple"]["run_ids"]["candidate"].append(999),
        }.items():
            with self.subTest(name):
                forged = copy.deepcopy(good)
                mutate(forged)
                api = FakePublisherApi(B, H)
                with self.assertRaises(pub.Refused):
                    pub.publish(api, forged)
                self.assertEqual(api.posts, [])

    def test_a_refusal_rewritten_into_a_success_is_refused_even_with_a_recomputed_digest(self):
        refusal = self.evidence(world(candidate=candidate_jobs(failed=("t::bad", "t::new"))))
        self.assertEqual(refusal["conclusion"], "failure")
        for name, mutate in {
            "conclusion only": lambda e: e.update(conclusion="success"),
            "reason ok, blockers kept": lambda e: e.update(conclusion="success", verdict_reason="ok"),
            "blockers dropped, reason kept": lambda e: e.update(conclusion="success", blockers=[]),
        }.items():
            with self.subTest(name):
                forged = copy.deepcopy(refusal)
                mutate(forged)
                forged["evidence_sha256"] = lv.digest({k: v for k, v in forged.items() if k != "evidence_sha256"})
                api = FakePublisherApi(B, H)
                with self.assertRaisesRegex(pub.Refused, "conclusion contradicts"):
                    pub.publish(api, forged)
                self.assertEqual(api.posts, [])

    def test_a_moved_head_or_base_never_publishes_the_recorded_success(self):
        for api in (FakePublisherApi(B, OLD), FakePublisherApi(OLD, H), FakePublisherApi(B, H, base_ref="main")):
            with self.subTest(vars(api)):
                body = pub.publish(api, self.evidence())
                self.assertEqual(body["conclusion"], "failure")
                self.assertEqual(body["head_sha"], H)
                self.assertEqual(body["output"]["summary"].splitlines()[0], "verdict_reason=stale_base")
                self.assertEqual(len(api.posts), 1)

    def test_the_protected_policy_is_re_read_and_a_changed_one_is_an_authority_failure(self):
        evidence = self.evidence()
        changed = copy.deepcopy(POLICY)
        changed["repositories"][REPO]["checks"].append({"class": "hard", "workflow_file": "ci.yml", "job": "new gate"})
        other = copy.deepcopy(POLICY)
        other["repositories"]["o/other"] = {"checks": []}
        api = FakePublisherApi(B, H, policy=other)  # another repository's rows are not this verdict's policy
        self.assertEqual(pub.publish(api, evidence)["conclusion"], "success")
        api = FakePublisherApi(B, H, policy=changed)
        body = pub.publish(api, evidence)
        self.assertEqual((body["conclusion"], body["output"]["summary"].splitlines()[0]), ("failure", "verdict_reason=authority"))
        self.assertIn("no longer the one evaluated", body["output"]["summary"])
        self.assertEqual(len(api.posts), 1)
        # An unreadable policy never leaves the success standing: the newest run is an authority refusal.
        api = FakePublisherApi(B, H)
        api.get = lambda path: (_ for _ in ()).throw(lv.cc.GhError("HTTP 404")) if "required-checks" in path else FakePublisherApi.get(api, path)
        body = pub.publish(api, evidence)
        self.assertEqual((body["conclusion"], body["output"]["summary"].splitlines()[0]), ("failure", "verdict_reason=authority"))
        self.assertIn("cannot be read", body["output"]["summary"])
        self.assertEqual(len(api.posts), 1)

    def test_the_policy_is_read_again_as_the_last_read_before_the_post(self):
        """Old evidence, a policy withdrawn after the drift read, and a newer refusal on the fixed base and head: the
        success evaluated earlier cannot become the newest check run."""
        evidence = self.evidence()
        revoked = copy.deepcopy(POLICY)
        revoked["repositories"][REPO]["checks"].append({"class": "hard", "workflow_file": "ci.yml", "job": "new gate"})
        for how in ("changed", "unreadable"):
            with self.subTest(how):
                api = FakePublisherApi(B, H)
                get, reads = api.get, []

                def racing(path):
                    if "required-checks" in path:
                        reads.append(path)
                        if len(reads) > 1:  # the first read is the drift check, the second the last read
                            if how == "unreadable":
                                raise lv.cc.GhError("HTTP 502")
                            api.policy = revoked
                    return get(path)
                api.get = racing
                body = pub.publish(api, evidence)
                self.assertEqual(len(reads), 2)
                self.assertEqual((body["conclusion"], body["output"]["summary"].splitlines()[0]),
                                 ("failure", "verdict_reason=authority"))
                (_, posted), = api.posts
                self.assertEqual(posted["conclusion"], "failure")
        # Unchanged policy at both reads still publishes the success.
        self.assertEqual(pub.publish(FakePublisherApi(B, H), evidence)["conclusion"], "success")

    MALFORMED_POLICIES = ({"landing": {}, "repositories": None}, {"version": 2, "landing": [], "repositories": {}},
                          {"version": 2, "landing": {}, "repositories": []}, [], {"version": 2, "landing": None})

    def test_a_malformed_protected_policy_container_is_an_authority_refusal_never_an_exception(self):
        evidence = self.evidence()
        for policy in self.MALFORMED_POLICIES:
            with self.subTest(policy):
                api = FakePublisherApi(B, H, policy=policy)
                body = pub.publish(api, evidence)
                self.assertEqual((body["conclusion"], body["output"]["summary"].splitlines()[0]),
                                 ("failure", "verdict_reason=authority"))
                self.assertEqual(len(api.posts), 1)
                self.assertRaises(ValueError, lv.policy_sha, policy, REPO)
        # Malformed only at the last read, after the drift read saw the real policy.
        api = FakePublisherApi(B, H)
        get, reads = api.get, []

        def racing(path):
            if "required-checks" in path:
                reads.append(path)
                if len(reads) > 1:
                    api.policy = self.MALFORMED_POLICIES[0]
            return get(path)
        api.get = racing
        body = pub.publish(api, evidence)
        self.assertEqual((body["conclusion"], body["output"]["summary"].splitlines()[0]),
                         ("failure", "verdict_reason=authority"))
        self.assertEqual([posted["conclusion"] for _, posted in api.posts], ["failure"])

    def test_a_concluded_pull_request_is_never_published_or_answered_by_a_refusal(self):
        evidence = self.evidence()
        for state in ("closed", "merged"):
            api = FakePublisherApi(B, H, state=state)
            with self.assertRaises(pub.Concluded):
                pub.publish(api, evidence)
            self.assertEqual(api.posts, [])
        # It merges between the drift read and the post: the last read stops the post.
        api = FakePublisherApi(B, H)
        get, reads = api.get, []

        def merging(path):
            if path == f"repos/{REPO}/pulls/7":
                reads.append(path)
                if len(reads) > 1:
                    api.state = "closed"
            return get(path)
        api.get = merging
        with self.assertRaises(pub.Concluded):
            pub.publish(api, evidence)
        self.assertEqual(api.posts, [])
        path = Path(self.cache) / "e.json"
        path.write_text(json.dumps(evidence))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(pub.main(["--evidence", str(path)], api=FakePublisherApi(B, H, state="closed")), 0)

    def test_a_rerun_or_a_newer_run_supersedes_the_evidence_and_is_never_published_as_a_success(self):
        evidence = self.evidence()
        self.assertEqual(pub.publish(FakePublisherApi(B, H), evidence)["conclusion"], "success")
        rerun = world()
        rerun["runs"][101]["attempt"] = 2
        newer_candidate = world()
        newer_candidate["runs"][105] = {"sha": H, "event": "pull_request", "created": "2026-12-31T11:00:00Z",
                                        "workflow": 101, "jobs": candidate_jobs(failed=("t::bad",))}
        newer_base = world()
        newer_base["runs"][205] = {"sha": B, "event": "push", "branch": "release/19/main", "created": "2026-12-31T11:00:00Z",
                                   "workflow": 201, "jobs": base_jobs(failed=("t::bad",))}
        for name, w in {"re-run": rerun, "newer candidate run": newer_candidate, "newer base run": newer_base}.items():
            with self.subTest(name):
                api = FakePublisherApi(B, H, runs=w)
                body = pub.publish(api, evidence)
                self.assertEqual((body["conclusion"], body["output"]["summary"].splitlines()[0]),
                                 ("failure", "verdict_reason=waiting_for_evidence"))
                self.assertEqual(len(api.posts), 1)
        other_workflow = world()
        other_workflow["runs"][106] = {"sha": H, "event": "pull_request", "created": "2026-12-31T11:00:00Z",
                                       "workflow": 555, "workflow_file": "unrelated.yml", "jobs": []}
        self.assertEqual(pub.publish(FakePublisherApi(B, H, runs=other_workflow), evidence)["conclusion"], "success")

    def test_a_newer_run_on_the_second_page_of_the_head_runs_still_supersedes_the_evidence(self):
        evidence = self.evidence()
        w = world()
        for i in range(300, 401):  # 101 newest runs of another workflow push the newer same-workflow run to page 2
            w["runs"][i] = {"sha": H, "event": "pull_request", "workflow_file": "filler.yml", "workflow": 77,
                            "created": "2026-12-31T12:00:00Z", "jobs": []}
        w["runs"][105] = {"sha": H, "event": "pull_request", "created": "2026-12-31T11:00:00Z", "workflow": 101,
                          "jobs": candidate_jobs(failed=("t::bad",))}
        first_page = FakeGh(w).api(f"repos/{REPO}/actions/runs?head_sha={H}&per_page=100&page=1")["workflow_runs"]
        self.assertNotIn(105, [r["id"] for r in first_page])
        api = FakePublisherApi(B, H, runs=w)
        body = pub.publish(api, evidence)
        self.assertEqual((body["conclusion"], body["output"]["summary"].splitlines()[0]),
                         ("failure", "verdict_reason=waiting_for_evidence"))
        w["unreadable_runs"] = 2
        with self.assertRaises(lv.Refusal):
            pub.publish(FakePublisherApi(B, H, runs=w), evidence)  # a truncated listing is never taken as "nothing newer"

    def test_evidence_that_does_not_describe_one_consistent_run_set_is_refused(self):
        good = self.evidence()
        forged = copy.deepcopy(good)
        del forged["tuple"]["run_meta"]["101"]
        forged["evidence_sha256"] = lv.digest({k: v for k, v in forged.items() if k != "evidence_sha256"})
        with self.assertRaisesRegex(pub.Refused, "run metadata"):
            pub.publish(FakePublisherApi(B, H), forged)

    def workflow_text(self):
        return (HERE.parent / ".github" / "workflows" / "publish-landing-verdict.yml").read_text()

    def test_the_publisher_workflow_runs_only_trusted_main_code_and_never_candidate_code(self):
        text = self.workflow_text()
        on = re.search(r"(?m)^on:\n((?:  .*\n|\n)+)", text).group(1)
        self.assertEqual(sorted(re.findall(r"(?m)^  ([a-z_]+):", on)), ["repository_dispatch", "schedule", "workflow_dispatch"])
        for trigger in ("pull_request", "pull_request_target", "push:", "workflow_run", "issue_comment"):
            self.assertNotIn(trigger, on, trigger)
        self.assertRegex(on, r'cron: "\*/10 \* \* \* \*"')
        self.assertIn("types: [landing-verdict]", on)
        self.assertIn("if: github.ref == 'refs/heads/main'", text)
        self.assertRegex(text, r"ref: main\n\s+persist-credentials: false")
        self.assertRegex(text, r"(?m)^permissions:\n  contents: read\n")
        self.assertNotRegex(text, r"(?m)^\s+(contents|checks|pull-requests): write")
        scripts = re.findall(r"run: \|\n((?:          .*\n)+)", text)
        self.assertEqual(len(scripts), 1)
        self.assertFalse([b for b in scripts if "${{" in b], "an expression inside a shell script (inputs go through env)")
        for script in ("landing_verdict.py", "publish_landing_verdict.py", "sweep_landing_verdicts.py"):
            self.assertIn(f"scripts/{script}", text)
        self.assertIn("LANDING_PUBLISHER_APP_ID", text)
        self.assertRegex(text, r"shell: bash\n")  # GitHub then runs it under `bash -e -o pipefail`
        self.assertNotRegex(text, r"(?i)\bgh pr merge\b|\bmerge_method\b|-X PUT")

    def test_the_publish_cli_prints_the_body_under_shadow_and_posts_nothing(self):
        path = Path(self.cache) / "e.json"
        path.write_text(json.dumps(self.evidence()))
        api = FakePublisherApi(B, H)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(pub.main(["--evidence", str(path), "--shadow"], api=api), 0)
        self.assertEqual(json.loads(out.getvalue())["conclusion"], "success")
        self.assertEqual(api.posts, [])
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(pub.main(["--evidence", str(path) + ".missing"], api=api), 1)


class PublisherStep(unittest.TestCase):
    """The workflow's one shell step, run for real under GitHub's `bash -e -o pipefail` with stub scripts."""

    LEGACY = (
        'set -u\n'
        'python3 scripts/landing_verdict.py --repo "$INPUT_REPO" --pr "$INPUT_PR" --out evidence.json > /dev/null\n'
        'rc=$?\n'
        'case $rc in 0|1|3) exit 0 ;; *) exit "$rc" ;; esac\n'
    )

    def script(self):
        text = (HERE.parent / ".github" / "workflows" / "publish-landing-verdict.yml").read_text()
        block, = re.findall(r"run: \|\n((?:          .*\n)+)", text)
        return "".join(line[10:] + "\n" for line in block.splitlines())

    def run_step(self, evaluator_rc, *, repo="o/r", pr="7", app="true", dry="false", script=None, extra=None, sweep_rc=0):
        import os
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "scripts").mkdir()
            calls = root / "calls"
            (root / "scripts" / "landing_verdict.py").write_text(
                "import sys\nopen('calls','a').write('evaluate ' + ' '.join(sys.argv[1:]) + '\\n')\n"
                "open('evidence.json','w').write('{}')\nsys.exit(%d)\n" % evaluator_rc)
            (root / "scripts" / "publish_landing_verdict.py").write_text(
                "import sys\nopen('calls','a').write('publish ' + ' '.join(sys.argv[1:]) + '\\n')\n")
            (root / "scripts" / "sweep_landing_verdicts.py").write_text(
                "import sys\nopen('calls','a').write(' '.join(['sweep'] + sys.argv[1:]) + '\\n')\nsys.exit(%d)\n" % sweep_rc)
            env = dict(os.environ, INPUT_REPO=repo, INPUT_PR=pr, INPUT_CANDIDATE_RUNS="", INPUT_BASE_RUNS="",
                       APP_CONFIGURED=app, DRY_RUN=dry, GH_TOKEN="x")
            env.update(extra or {})
            result = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script or self.script()],
                                    cwd=d, env=env, capture_output=True, text=True, timeout=30)
            return result, calls.read_text().splitlines() if calls.exists() else []

    def test_every_verdict_the_evaluator_exits_with_is_published_and_only_unreadable_evidence_is_not(self):
        for rc, name in ((0, "ok"), (1, "refused"), (3, "waiting")):
            with self.subTest(name):
                result, calls = self.run_step(rc)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual([c.split()[0] for c in calls], ["evaluate", "publish"])
                self.assertEqual(calls[1], "publish --evidence evidence.json")
        result, calls = self.run_step(2)
        self.assertEqual(result.returncode, 2)
        self.assertEqual([c.split()[0] for c in calls], ["evaluate"])  # nothing to publish
        self.assertIn("could not read its evidence", result.stderr)

    def test_the_step_that_exited_before_publishing_a_refusal_is_the_bug_this_test_exists_for(self):
        result, calls = self.run_step(1, script=self.LEGACY + 'python3 scripts/publish_landing_verdict.py --evidence evidence.json\n')
        self.assertEqual(result.returncode, 1)  # `rc=$?` is reached only for 0: a refusal ends the step first, unpublished
        self.assertEqual([c for c in calls if c.startswith("publish")], [])  # the legacy form never publishes it; the shipped one does
        _, shipped = self.run_step(1)
        self.assertTrue([c for c in shipped if c.startswith("publish")])

    def test_without_the_app_or_on_a_dry_run_the_publisher_only_prints(self):
        for app, dry in (("false", "false"), ("true", "true"), ("", "")):
            with self.subTest(app=app, dry=dry):
                _, calls = self.run_step(1, app=app, dry=dry)
                self.assertEqual(calls[1], "publish --evidence evidence.json --shadow")
        _, calls = self.run_step(0, app="true", dry="")  # a schedule or repository_dispatch has no dry_run input
        self.assertEqual(calls[1], "publish --evidence evidence.json")

    def test_a_blank_target_sweeps_every_open_pull_request_and_its_exit_code_is_the_steps(self):
        result, calls = self.run_step(0, repo="", pr="", app="true")
        self.assertEqual((result.returncode, calls), (0, ["sweep"]))
        result, calls = self.run_step(0, repo="", pr="", app="false", sweep_rc=1)
        self.assertEqual((result.returncode, calls), (1, ["sweep --shadow"]))

    def test_inputs_are_validated_before_anything_runs_and_pinned_runs_are_passed_through(self):
        for kw in ({"repo": "not a repo"}, {"pr": "7; rm -rf /"}, {"repo": "o/r", "pr": ""},
                   {"extra": {"INPUT_CANDIDATE_RUNS": "1 $(id)"}}, {"extra": {"INPUT_BASE_RUNS": "x"}}):
            with self.subTest(kw):
                result, calls = self.run_step(0, **kw)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(calls, [])
        _, calls = self.run_step(0, extra={"INPUT_CANDIDATE_RUNS": "11 12", "INPUT_BASE_RUNS": "21"})
        self.assertEqual(calls[0], "evaluate --repo o/r --pr 7 --out evidence.json --candidate-run 11 --candidate-run 12 --base-run 21")


class WorkflowPaths(unittest.TestCase):
    """GitHub's `on:` filters, read from the workflow file and evaluated against a pull request."""

    def test_globs_follow_githubs_rules(self):
        sel = la_paths.selects
        self.assertTrue(sel(["src/**"], "src/a/b.py"))
        self.assertFalse(sel(["src/*"], "src/a/b.py"))  # `*` stops at `/`
        self.assertTrue(sel(["**/README.md"], "README.md"))  # `**/` also matches no directory
        self.assertTrue(sel(["**/README.md"], "a/b/README.md"))
        self.assertTrue(sel(["docs/*.md"], "docs/a.md"))
        self.assertFalse(sel(["docs/*.md"], "docs/a.txt"))
        self.assertTrue(sel(["release/*/main"], "release/19/main"))
        self.assertFalse(sel(["release/*/main"], "release/19/plan-91"))
        self.assertTrue(sel(["file[12].txt"], "file2.txt"))
        self.assertTrue(sel(["colou?r.md"], "color.md"))  # `?` makes the preceding character optional
        self.assertTrue(sel(["src/**", "!src/vendor/**"], "src/a.py"))
        self.assertFalse(sel(["src/**", "!src/vendor/**"], "src/vendor/a.py"))
        self.assertTrue(sel(["src/**", "!src/vendor/**", "src/vendor/keep.py"], "src/vendor/keep.py"))  # the last match wins
        with self.assertRaises(ValueError):
            sel(["bad[class"], "x")

    def test_a_pull_request_runs_a_workflow_only_when_both_its_branch_and_path_filters_select_it(self):
        both = {"branches": ["release/*/main"], "paths": ["src/**"]}
        self.assertTrue(la_paths.would_run(both, ["src/a.py"], "release/19/main"))
        self.assertFalse(la_paths.would_run(both, ["docs/a.md"], "release/19/main"))
        self.assertFalse(la_paths.would_run(both, ["src/a.py"], "main"))
        self.assertTrue(la_paths.would_run(both, ["src/a.py"], None))  # a branch that is not known never hides a workflow
        self.assertTrue(la_paths.would_run({"branches-ignore": ["main"]}, ["x"], "release/19/main"))
        self.assertFalse(la_paths.would_run({"branches-ignore": ["main"]}, ["x"], "main"))
        self.assertTrue(la_paths.would_run({}, ["x"], "main"))
        self.assertFalse(la_paths.would_run({"paths": ["src/**"]}, [], "main"))  # no changed file selects nothing
        ignore = {"paths-ignore": ["docs/**"]}
        self.assertFalse(la_paths.would_run(ignore, ["docs/a.md"], "main"))
        self.assertTrue(la_paths.would_run(ignore, ["docs/a.md", "src/a.py"], "main"))

    def test_the_on_block_is_read_in_every_shape_the_workflows_use_and_anything_else_fails_closed(self):
        parse = la_paths.parse_triggers
        self.assertEqual(parse("on: push\njobs: {}\n"), {"push": {}})
        self.assertEqual(parse("on: [push, pull_request]\n"), {"push": {}, "pull_request": {}})
        self.assertEqual(parse('"on":\n  pull_request:\n    paths: ["a/**", \'b, c\']\n'),
                         {"pull_request": {"paths": ["a/**", "b, c"]}})
        block = ("# a comment\non:\n  pull_request:\n    types: [opened]\n    branches:\n    - main  # trailing\n"
                 "    paths:\n      - 'x/**'\n      - \"y/*.md\"\n  schedule:\n    - cron: '1 2 * * *'\n"
                 "  workflow_dispatch:\n    inputs:\n      ref:\n        required: false\njobs:\n  j: {}\n")
        self.assertEqual(parse(block), {"pull_request": {"branches": ["main"], "paths": ["x/**", "y/*.md"]},
                                        "schedule": {}, "workflow_dispatch": {}})
        for bad in ("name: x\n", "on:\n", "on:\n  pull_request:\n    paths: *shared\n",
                    "on:\n  pull_request:\n    paths: ${{ vars.P }}\n", "on:\n  pull_request:\n    paths: [a\n",
                    "on:\n  pull_request:\n    paths:\n      key: v\n", "on:\n  pull_request:\n    paths: []\n"):
            with self.subTest(bad):
                with self.assertRaises(ValueError):
                    parse(bad)


ESC_LOG_BYTES = (
    b"2026-12-31T10:00:00.0000000Z Syncing repository: o/r\n"
    b"2026-12-31T10:00:00.0000000Z \x1b]0;runner title\x07\x1b[31;1mcolour\x1b[0m and \x1b]8;;https://x\x1b\\link\x1b]8;;\x1b\\\n"
    b"2026-12-31T10:00:00.0000000Z bad byte \xff\xfe here, charset \x1b(B, lone \x1bZ, then a stray \x1b\n"
)


class LogReader(unittest.TestCase):
    """Job logs reach the evaluator through `gh api`, whose current versions refuse a response with terminal escape
    sequences (every CI log can carry them) unless told `--allow-escape-sequences`, and whose older versions have no such
    flag. Either way the log must read as clean text with the tests' ids intact."""

    def fake_gh(self, directory, *, new, zip_bytes=b""):
        script = Path(directory) / "gh"
        script.write_text(f"""#!{sys.executable}
import sys
args = sys.argv[1:]
allow = "--allow-escape-sequences" in args
if allow and {not new!r}:
    sys.stderr.write("unknown flag: --allow-escape-sequences\\n"); sys.exit(1)
path = [a for a in args[1:] if a.startswith("/")][0]
if path.endswith("/logs"):
    body = {ESC_LOG_BYTES!r}
elif path.endswith("/zip"):
    body = {zip_bytes!r}
else:
    sys.stdout.write('{{"ok": true}}'); sys.exit(0)
if {new!r} and not allow:
    sys.stderr.write("gh api " + path + ": the response contains terminal escape sequences; pass --allow-escape-sequences to output it anyway\\n")
    sys.exit(1)
sys.stdout.buffer.write(body)
""")
        script.chmod(0o755)

    def with_gh(self, **kw):
        import os
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.fake_gh(d.name, **kw)
        old = os.environ["PATH"]
        os.environ["PATH"] = f"{d.name}:{old}"
        self.addCleanup(os.environ.__setitem__, "PATH", old)
        return cc.Gh()

    def test_a_gh_that_refuses_terminal_escapes_is_asked_again_with_the_flag_and_the_log_reads_clean(self):
        gh = self.with_gh(new=True)
        text = gh.job_log("o/r", 5)
        self.assertNotIn("\x1b", text)
        self.assertIn("colour and link\n", text)
        self.assertIn("bad byte \ufffd\ufffd here", text)  # undecodable bytes are replaced, never an exception
        self.assertTrue(text.startswith("2026-12-31T10:00:00.0000000Z Syncing repository: o/r\n"))

    def test_an_older_gh_without_the_flag_still_reads_the_same_log(self):
        text = self.with_gh(new=False).job_log("o/r", 5)
        self.assertEqual(text, self.with_gh(new=True).job_log("o/r", 5))

    def test_json_and_an_artifact_are_unchanged_by_the_retry_and_an_artifact_keeps_its_exact_bytes(self):
        raw = zip_of(a__txt="\x1b[31mnot a log\x1b[0m")
        gh = self.with_gh(new=True, zip_bytes=raw)
        self.assertEqual(gh.api("/repos/o/r"), {"ok": True})
        self.assertEqual(gh.artifact_zip("o/r", 9), raw)  # escapes inside a zip are data, not terminal output

    def test_a_real_gh_failure_is_still_an_error_and_is_not_retried_into_a_success(self):
        import os
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        script = Path(d.name) / "gh"
        script.write_text(f"#!{sys.executable}\nimport sys\nsys.stderr.write('HTTP 404 Not Found')\nsys.exit(1)\n")
        script.chmod(0o755)
        old = os.environ["PATH"]
        os.environ["PATH"] = f"{d.name}:{old}"
        self.addCleanup(os.environ.__setitem__, "PATH", old)
        with self.assertRaisesRegex(cc.GhError, "404"):
            cc.Gh().job_log("o/r", 5)

    def test_escape_sequences_of_every_kind_are_removed_and_ordinary_text_is_not(self):
        strip = cc.strip_terminal_escapes
        self.assertEqual(strip("\x1b[32mPASSED\x1b[0m [ 50%]"), "PASSED [ 50%]")
        self.assertEqual(strip("a\x1b[2K\x1b[1Ab\x1b[38;5;196mc\x1b[?25l"), "abc")
        self.assertEqual(strip("\x1b]0;title\x07x\x1b]8;;http://u\x1b\\y"), "xy")
        self.assertEqual(strip("\x1bPdcs data\x1b\\ok"), "ok")
        self.assertEqual(strip("##[group]Run a [b] (c) {d} 100% \\n"), "##[group]Run a [b] (c) {d} 100% \\n")
        self.assertEqual(strip("tests/a.py::t[\x1b-param] PASSED"), "tests/a.py::t[-param] PASSED")

    def test_a_colour_coded_pytest_log_names_its_tests_and_does_not_become_missing_coverage(self):
        def coloured(log):
            return (log.replace(" PASSED ", " \x1b[32mPASSED\x1b[0m ").replace(" FAILED [", " \x1b[31mFAILED\x1b[0m [")
                    .replace("\nFAILED ", "\n\x1b[31mFAILED\x1b[0m ").replace("short test summary info", "\x1b[1mshort test summary info\x1b[0m")
                    .replace("===== test", "\x1b]0;pytest\x07===== test"))

        w = world()
        for run in w["runs"].values():
            run["jobs"] = [(n, st, c, coloured(log)) for n, st, c, log in run["jobs"]]
        self.assertIn("\x1b[", w["runs"][101]["jobs"][-1][3])
        gh = FakeGh(w)
        facts = lv.collect(gh, POLICY, REPO, 7)
        with tempfile.TemporaryDirectory() as cache:
            ev = lv.evaluate(gh, POLICY, facts, cache)
        self.assertEqual(ev["verdict_reason"], "ok", ev["blockers"])
        self.assertEqual(ev["comparison"]["unit shard (ubuntu-latest)"]["already_failing"], ["t::bad"])


class FailingGh(FakeGh):
    def api(self, path):
        if "/pulls/8" in path:
            raise cc.GhError("HTTP 500 for pull request 8")
        return super().api(path)


class Sweep(unittest.TestCase):
    """Stale results are replaced without anyone dispatching: every open landing pull request is re-evaluated on a schedule,
    a changed answer supersedes the newest check run on the same head, an unchanged one is not posted again."""

    def setUp(self):
        self.sweeper = load("sweep_landing_verdicts", HERE / "sweep_landing_verdicts.py")
        self.policy = copy.deepcopy(POLICY)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def run_sweep(self, api, w=None, *, policy=None, shadow=False, gh=None):
        with tempfile.TemporaryDirectory() as cache:  # logs are cached by run and job: never across scenarios
            return self.sweeper.sweep(gh or FakeGh(w or world()), api, policy or self.policy, cache, shadow=shadow,
                                      app_id=5, policy_source=("banodoco/astrid-dev", "main"))

    def latest(self, api):
        return pub.latest_published(api, REPO, H, app_id=5)

    def test_a_clean_pull_request_is_published_once_and_an_unchanged_answer_is_not_posted_again(self):
        api = FakePublisherApi(B, H)
        first, = self.run_sweep(api)
        self.assertEqual((first["action"], first["conclusion"], first["verdict_reason"]), ("posted", "success", "ok"))
        again, = self.run_sweep(api)
        self.assertEqual((again["action"], len(api.posts)), ("unchanged", 1))
        self.assertEqual(self.latest(api)["output"]["summary"].splitlines()[0], "verdict_reason=ok")

    def test_a_published_success_is_withdrawn_by_a_failure_on_the_same_head_when_it_is_invalidated(self):
        api = FakePublisherApi(B, H)
        self.run_sweep(api)
        self.assertEqual(self.latest(api)["conclusion"], "success")
        moved = world(tip="e" * 40, compare={"status": "diverged", "behind_by": 2, "files": []})
        cases = {
            "a new run of the head fails a test": (world(candidate=candidate_jobs(failed=("t::bad", "t::fresh"))), False,
                                                    None, "new_failure"),
            "the policy gained a hard gate the head does not satisfy": (None, True, None, "missing_coverage"),
            "the base moved": (moved, False, "e" * 40, "stale_base"),
        }
        for name, (w, gate, tip, reason) in cases.items():
            with self.subTest(name):
                api = FakePublisherApi(B, H)
                self.run_sweep(api)
                self.assertEqual(self.latest(api)["conclusion"], "success")
                policy = copy.deepcopy(self.policy)
                if gate:
                    protected = copy.deepcopy(POLICY)
                    for pol in (policy, protected):
                        pol["repositories"][REPO]["checks"].append({"class": "hard", "workflow_file": "ci.yml", "job": "new gate"})
                    api.policy = protected
                if tip:
                    api.tip = tip
                before = len(api.posts)
                record, = self.run_sweep(api, w, policy=policy)
                self.assertEqual((record["action"], record["verdict_reason"]), ("posted", reason), record)
                withdrawn = self.latest(api)
                self.assertEqual((withdrawn["conclusion"], withdrawn["head_sha"]), ("failure", H))
                self.assertEqual(withdrawn["output"]["summary"].splitlines()[0], f"verdict_reason={reason}")
                self.assertEqual(len(api.posts), before + 1)  # the success stays in history; the newest run is the failure
                self.assertEqual(self.run_sweep(api, w, policy=policy)[0]["action"], "unchanged")

    def test_a_changed_protected_policy_withdraws_a_success_as_authority_even_before_the_local_copy_is_updated(self):
        api = FakePublisherApi(B, H)
        self.run_sweep(api)
        changed = copy.deepcopy(POLICY)
        changed["repositories"][REPO]["checks"].append({"class": "hard", "workflow_file": "ci.yml", "job": "new gate"})
        api.policy = changed
        record, = self.run_sweep(api)
        self.assertEqual((record["action"], record["verdict_reason"]), ("posted", "authority"))
        self.assertEqual(self.latest(api)["conclusion"], "failure")

    def test_a_pull_request_that_merges_during_the_sweep_is_not_answered_by_a_refusal(self):
        api = FakePublisherApi(B, H)
        self.assertEqual(self.run_sweep(api)[0]["action"], "posted")  # open and green: the merge broker may merge it
        api.state = "closed"  # merged after the sweep listed it; the base tip has moved with the merge
        api.tip = "e" * 40
        record, = self.run_sweep(api)
        self.assertTrue(record["action"].startswith("skipped:"), record)
        self.assertEqual((len(api.posts), self.latest(api)["conclusion"]), (1, "success"))
        # A refusal while it is still open does supersede the green.
        api = FakePublisherApi(B, H)
        self.run_sweep(api)
        record, = self.run_sweep(api, world(candidate=candidate_jobs(failed=("t::bad", "t::fresh"))))
        self.assertEqual((record["action"], self.latest(api)["conclusion"]), ("posted", "failure"))

    def test_a_policy_withdrawn_after_the_sweep_read_it_publishes_a_refusal_not_a_stale_success(self):
        for how in ("changed", "unreadable"):
            with self.subTest(how):
                api = FakePublisherApi(B, H)
                get, reads = api.get, []
                revoked = copy.deepcopy(POLICY)
                revoked["repositories"][REPO]["checks"].append({"class": "hard", "workflow_file": "ci.yml", "job": "new gate"})

                def racing(path):
                    if "required-checks" in path:
                        reads.append(path)
                        if len(reads) > 1:
                            if how == "unreadable":
                                raise lv.cc.GhError("HTTP 502")
                            api.policy = revoked
                    return get(path)
                api.get = racing
                record, = self.run_sweep(api)
                self.assertEqual((record["action"], record["verdict_reason"]), ("posted", "authority"))
                self.assertEqual(self.latest(api)["conclusion"], "failure")

    def test_a_malformed_protected_policy_withdraws_a_success_as_authority_in_a_sweep(self):
        for policy in Publish.MALFORMED_POLICIES:
            with self.subTest(policy):
                api = FakePublisherApi(B, H)
                self.run_sweep(api)
                self.assertEqual(self.latest(api)["conclusion"], "success")
                api.policy = policy
                record, = self.run_sweep(api)
                self.assertEqual((record["action"], record["verdict_reason"]), ("posted", "authority"), record)
                self.assertEqual(self.latest(api)["conclusion"], "failure")
        # Malformed between the sweep's drift read and its last read before the post.
        api = FakePublisherApi(B, H)
        get, reads = api.get, []

        def racing(path):
            if "required-checks" in path:
                reads.append(path)
                if len(reads) > 1:
                    api.policy = Publish.MALFORMED_POLICIES[0]
            return get(path)
        api.get = racing
        record, = self.run_sweep(api)
        self.assertEqual((record["action"], record["verdict_reason"]), ("posted", "authority"))
        self.assertEqual(self.latest(api)["conclusion"], "failure")

    def test_a_refusal_is_published_and_a_later_pass_replaces_it(self):
        api = FakePublisherApi(B, H)
        bad = world(candidate=candidate_jobs(failed=("t::bad", "t::fresh")))
        self.assertEqual(self.run_sweep(api, bad)[0]["verdict_reason"], "new_failure")
        self.assertEqual(self.latest(api)["conclusion"], "failure")
        self.assertEqual(self.run_sweep(api)[0]["action"], "posted")
        self.assertEqual(self.latest(api)["conclusion"], "success")

    def test_shadow_posts_nothing_and_a_foreign_apps_check_run_is_not_the_published_result(self):
        api = FakePublisherApi(B, H)
        self.assertEqual(self.run_sweep(api, shadow=True)[0]["action"], "would-post")
        self.assertEqual(api.posts, [])
        api.checks.append({"id": 99, "name": lv.CHECK_NAME, "head_sha": H, "conclusion": "success", "app": {"id": 999},
                           "external_id": "forged", "output": {"summary": "verdict_reason=ok"}})
        self.assertIsNone(self.latest(api))
        self.assertEqual(self.run_sweep(api)[0]["action"], "posted")

    def test_the_scripts_share_one_module_family_so_one_scripts_errors_are_the_others(self):
        self.assertIs(self.sweeper.lv, lv)
        self.assertIs(self.sweeper.pub, pub)
        self.assertIs(pub.lv, lv)
        self.assertIs(self.sweeper.pub.lv.cc.GhError, self.sweeper.lv.cc.GhError)
        import subprocess  # a fresh process loading the script alone, as the workflow runs it
        code = ("import importlib.util, sys; sys.path.insert(0, %r)\n"
                "spec = importlib.util.spec_from_file_location('sweep', %r); m = importlib.util.module_from_spec(spec)\n"
                "spec.loader.exec_module(m)\n"
                "assert m.pub.lv is m.lv and m.pub.lv.cc.GhError is m.lv.cc.GhError, 'dual module copies'\n"
                % (str(HERE), str(HERE / "sweep_landing_verdicts.py")))
        done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_failed_publisher_read_on_one_pull_request_does_not_stop_a_stale_success_on_another_being_withdrawn(self):
        api = FakePublisherApi(B, H)
        api.listing = [{"number": 7, "draft": False, "head": {"sha": H}, "base": {"ref": "release/19/main"}}]
        self.assertEqual(self.run_sweep(api)[0]["action"], "posted")
        self.assertEqual(self.latest(api)["conclusion"], "success")
        # pull request 8 is read first and the publisher's own read of it fails; 7's success is now stale
        api.listing = [{"number": 8, "draft": False, "head": {"sha": H}, "base": {"ref": "release/19/main"}},
                       {"number": 7, "draft": False, "head": {"sha": H}, "base": {"ref": "release/19/main"}}]
        get = api.get

        def failing(path):
            if path == f"repos/{REPO}/pulls/8":
                raise self.sweeper.pub.lv.cc.GhError("HTTP 502 reading pull request 8 (publisher side)")
            return get(path)
        api.get = failing
        records = self.run_sweep(api, world(candidate=candidate_jobs(failed=("t::bad", "t::fresh"))))
        by_pr = {r["pr"]: r for r in records}
        self.assertIn("HTTP 502", by_pr[8]["action"])
        self.assertEqual((by_pr[7]["action"], by_pr[7]["verdict_reason"]), ("posted", "new_failure"))
        self.assertEqual(self.latest(api)["conclusion"], "failure")  # the stale success is withdrawn
        api.get = get
        # anything else that goes wrong with one pull request is also that pull request's error, not the sweep's
        api.get = lambda path: (_ for _ in ()).throw(RuntimeError("boom")) if path == f"repos/{REPO}/pulls/8" else get(path)
        records = self.run_sweep(api, world(candidate=candidate_jobs(failed=("t::bad", "t::fresh"))))
        self.assertEqual([(r["pr"], r["action"].split(":")[0]) for r in records], [(8, "error"), (7, "unchanged")])
        self.assertIn("RuntimeError: boom", records[0]["action"])

    def test_one_repositorys_failed_pull_request_listing_does_not_hide_the_others(self):
        self.policy["repositories"]["o/other"] = copy.deepcopy(self.policy["repositories"][REPO])
        api = FakePublisherApi(B, H)
        get = api.get
        api.get = lambda path: (_ for _ in ()).throw(lv.cc.GhError("HTTP 500 listing o/other")) \
            if path.startswith("repos/o/other/pulls?") else get(path)
        records = self.run_sweep(api)
        self.assertEqual([(r["repo"], r["action"].split(":")[0]) for r in records], [("o/other", "error"), (REPO, "posted")])

    def test_only_open_non_draft_pull_requests_into_a_landing_branch_are_swept_and_one_failure_does_not_stop_the_rest(self):
        api = FakePublisherApi(B, H)
        api.listing = [
            {"number": 7, "draft": False, "head": {"sha": H}, "base": {"ref": "release/19/main"}},
            {"number": 8, "draft": False, "head": {"sha": OLD}, "base": {"ref": "release/19/main"}},
            {"number": 9, "draft": True, "head": {"sha": OLD}, "base": {"ref": "release/19/main"}},
            {"number": 10, "draft": False, "head": {"sha": OLD}, "base": {"ref": "main"}},
        ]
        records = self.run_sweep(api, gh=FailingGh(world()))
        self.assertEqual([(r["pr"], r["action"].split(":")[0]) for r in records], [(7, "posted"), (8, "error")])
        self.assertIn("HTTP 500", records[1]["action"])

    def test_the_cli_reports_each_pull_request_and_exits_nonzero_when_one_could_not_be_read(self):
        policy = Path(self.tmp.name) / "policy.json"
        policy.write_text(json.dumps(self.policy))
        api = FakePublisherApi(B, H)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.sweeper.main(["--policy", str(policy), "--shadow"], gh=FakeGh(world()), api=api, cache_root=self.tmp.name)
        self.assertEqual((code, json.loads(out.getvalue())["action"]), (0, "would-post"))
        api.listing = [{"number": 8, "draft": False, "head": {"sha": OLD}, "base": {"ref": "release/19/main"}}]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(self.sweeper.main(["--policy", str(policy)], gh=FailingGh(world()), api=api,
                                               cache_root=self.tmp.name), 1)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(self.sweeper.main(["--policy", str(policy) + ".missing"]), 2)


class SameRunBaseAndCandidateJobs(unittest.TestCase):
    """VibeComfy#267: one pull-request run whose four hard jobs test two revisions, the base B and the candidate H."""

    MATRIX = r"matrix \((ubuntu|windows)-latest, (base|candidate)\)"

    def setUp(self):
        self.policy = copy.deepcopy(POLICY)
        self.policy["repositories"][REPO]["checks"].append(
            {"class": "hard", "workflow_file": "ci.yml", "job": self.MATRIX, "scope": "candidate", "expect": 4,
             "base_revision_jobs": r"matrix \((ubuntu|windows)-latest, base\)"})

    def matrix(self, **overrides):
        """The four jobs: each logs the checkout of the revision its name says, unless `overrides` names another."""
        out = []
        for os_ in ("ubuntu", "windows"):
            for rev, sha in (("base", B), ("candidate", H)):
                name = f"matrix ({os_}-latest, {rev})"
                conclusion, log_sha = overrides.get(name, ("success", sha))
                out.append(job(name, conclusion, plain_log(push=log_sha)))
        return out

    def verdict(self, jobs):
        w = world(candidate=candidate_jobs(failed=("t::bad",)) + jobs)
        gh = FakeGh(w)
        facts = lv.collect(gh, self.policy, REPO, 7)
        with tempfile.TemporaryDirectory() as cache:
            return lv.evaluate(gh, self.policy, facts, cache)

    def refused(self, ev, reason, text):
        self.assertEqual(ev["verdict_reason"], reason, ev["blockers"])
        self.assertEqual(ev["conclusion"], "failure")
        self.assertTrue(any(text in b["detail"] for b in ev["blockers"]), ev["blockers"])

    def test_base_jobs_on_the_base_and_candidate_jobs_on_the_head_are_accepted(self):
        ev = self.verdict(self.matrix())
        self.assertEqual(ev["verdict_reason"], "ok", ev["blockers"])

    def test_a_base_job_that_checked_out_the_head_is_refused(self):
        ev = self.verdict(self.matrix(**{"matrix (ubuntu-latest, base)": ("success", H)}))
        self.refused(ev, "missing_coverage", "'matrix (ubuntu-latest, base)'")

    def test_a_base_job_that_tested_a_merge_of_the_head_is_refused(self):
        jobs = [job(n, c, plain_log(merge=(H, B)) if n == "matrix (windows-latest, base)" else l)
                for n, _, c, l in self.matrix()]
        self.refused(self.verdict(jobs), "missing_coverage", "tested a merge of the head")

    def test_a_candidate_job_that_checked_out_the_base_is_refused(self):
        ev = self.verdict(self.matrix(**{"matrix (windows-latest, candidate)": ("success", B)}))
        self.refused(ev, "missing_coverage", "'matrix (windows-latest, candidate)'")

    def test_a_base_job_on_another_commit_is_refused(self):
        ev = self.verdict(self.matrix(**{"matrix (windows-latest, base)": ("success", OLD)}))
        self.refused(ev, "missing_coverage", "tested")

    def test_a_red_base_job_still_blocks_while_the_candidate_jobs_are_green(self):
        ev = self.verdict(self.matrix(**{"matrix (ubuntu-latest, base)": ("failure", B)}))
        self.refused(ev, "hard_gate", "'matrix (ubuntu-latest, base)' concluded 'failure'")

    def test_a_missing_base_job_still_blocks(self):
        jobs = [j for j in self.matrix() if j[0] != "matrix (windows-latest, base)"]
        self.refused(self.verdict(jobs), "missing_coverage", "3 jobs on pull_request, expected 4")

    def test_the_shipped_vibecomfy_entry_pins_exactly_the_two_base_jobs_to_the_base(self):
        rp = lv.repo_policy(lv.load_policy(), "banodoco/VibeComfy")
        entry = next(e for e in rp["checks"] if e["job"].startswith("workflow loading compatibility"))
        names = {(o, r): f"workflow loading compatibility ({o}-latest, {r})"
                 for o in ("ubuntu", "windows") for r in ("base", "candidate")}
        for (o, r), name in names.items():
            self.assertTrue(lv._match(entry, name), name)
            self.assertEqual(lv.pinned_revision(entry, name), r, name)


class Policy(unittest.TestCase):
    """The shipped inventory: four repositories, three classes, every release branch."""

    @classmethod
    def setUpClass(cls):
        cls.policy = lv.load_policy()

    def test_all_four_product_repositories_are_classified_into_the_three_landing_classes(self):
        self.assertEqual(sorted(self.policy["repositories"]), [
            "banodoco/VibeComfy", "banodoco/astrid-agent", "banodoco/astrid-app", "banodoco/astrid-runtime"])
        for repo, rp in self.policy["repositories"].items():
            classes = {e["class"] for e in rp["checks"]}
            self.assertLessEqual(classes, {"hard", "comparable", "aggregate", "qualification_only"}, repo)
            self.assertTrue({"hard", "comparable", "qualification_only"} <= classes, repo)
            for e in rp["checks"]:
                re.compile(e["job"])
                if e["class"] == "comparable":
                    self.assertTrue(e.get("family"), (repo, e))
                    self.assertIn(e.get("evidence", "auto"), ("pytest", "auto"))  # there is no job-conclusion stand-in
                self.assertRegex(e["workflow_file"], r"^[\w.-]+\.yml$", (repo, e))
                for key in ("candidate_events", "base_events"):
                    self.assertLessEqual(set(e.get(key, ())), {"pull_request", "push", "workflow_dispatch", "schedule"}, (repo, e))
                if e.get("path_filtered"):
                    self.assertIn(e["class"], ("hard", "comparable"), (repo, e))
            self.assertTrue(any(e["job"] == "landing reference" and e["class"] == "hard" for e in rp["checks"]), repo)
            self.assertTrue(rp["ceiling"].startswith("ci/") and rp["ceiling"].endswith("-ceiling.tsv"), repo)

    def test_agent_inventory_matches_the_release_19_runs_not_the_stale_eight_shard_list(self):
        rp = lv.repo_policy(self.policy, "banodoco/astrid-agent")
        shard = next(e for e in rp["checks"] if e.get("family") == "unit")
        names = [f"unit shard {i} / 32 (ubuntu-latest)" for i in range(1, 33)]
        self.assertTrue(all(lv._match(shard, n) for n in names))
        self.assertFalse(lv._match(shard, "unit shard 1 / 8 (ubuntu-latest)"))
        self.assertEqual(shard["expect"], 32)
        for name, cls in (("unit", "aggregate"), ("unit test durations (merged)", "aggregate"),
                          ("darwin native", "qualification_only"), ("windows-native-and-installer", "qualification_only"),
                          ("release wheel / Python 3.11", "qualification_only"), ("fast checks", "hard"),
                          ("landing reference", "hard"), ("boundary", "hard"), ("engine deps", "hard")):
            self.assertEqual(lv.classify_job(rp, "ci.yml", name)["class"], cls, name)

    def test_every_release_branch_inherits_the_policy_and_nothing_else_does(self):
        for ref in ("release/19/main", "release/20/main", "release/21/main", "release/100/main"):
            self.assertTrue(lv.landing_branch(self.policy, ref), ref)
        for ref in ("main", "release/19/plan-91", "release/19/main/x", "release/x/main", "feature/release/19/main"):
            self.assertFalse(lv.landing_branch(self.policy, ref), ref)

    def test_the_policy_revision_changes_with_the_inventory_and_only_the_named_repository(self):
        agent = lv.policy_sha(self.policy, "banodoco/astrid-agent")
        other = copy.deepcopy(self.policy)
        other["repositories"]["banodoco/astrid-runtime"]["checks"].append({"class": "qualification_only", "job": "x"})
        self.assertEqual(lv.policy_sha(other, "banodoco/astrid-agent"), agent)
        self.assertNotEqual(lv.policy_sha(other, "banodoco/astrid-runtime"), lv.policy_sha(self.policy, "banodoco/astrid-runtime"))

    def test_the_policy_names_the_wire_contract_the_evaluator_and_broker_share(self):
        landing = self.policy["landing"]
        self.assertEqual(set(landing["reasons"]), set(lv.REASONS))
        self.assertEqual((landing["check"], landing["wire"]), (lv.CHECK_NAME, lv.SCHEMA))

    def test_the_path_filtered_workflows_of_the_four_products_are_marked_and_the_real_pinning_ones_are_not(self):
        marked = {(repo, e["workflow_file"]) for repo, rp in self.policy["repositories"].items() for e in rp["checks"]
                  if e.get("path_filtered")}
        self.assertEqual(marked, {("banodoco/astrid-agent", "windows-install-guard.yml"),
                                  ("banodoco/astrid-agent", "windows-runtime-retention.yml"),
                                  ("banodoco/astrid-app", "p61-workflow-pins.yml"), ("banodoco/astrid-app", "public-vision.yml"),
                                  ("banodoco/astrid-app", "p61-startup.yml"), ("banodoco/astrid-app", "installer-windows.yml"),
                                  ("banodoco/astrid-app", "direct-journey.yml")})
        app = lv.repo_policy(self.policy, "banodoco/astrid-app")
        self.assertEqual({e["workflow_file"] for e in app["checks"] if e["job"] in ("three-products", "direct-journey")},
                         {"direct-journey.yml"})  # three-products lives in direct-journey.yml, never test.yml or e2e.yml
        for repo, rp in self.policy["repositories"].items():
            for e in rp["checks"]:
                if e["job"] == "landing reference":
                    self.assertIs(e.get("checkout"), False, repo)  # it reads pull request metadata and checks out nothing
        for e in lv.repo_policy(self.policy, "banodoco/astrid-agent")["checks"]:
            if e["workflow_file"] == "windows-runtime-retention.yml":
                self.assertIn("workflow_dispatch", e["base_events"])  # a base run can be dispatched when the path filter skipped it

    def test_the_shipped_policy_records_the_owners_release_19_decision_for_exactly_the_four_repositories(self):
        decision = self.policy["landing"]["inherited_red"]["decision"]
        self.assertEqual([(e["repository"], e["base_ref"], e["scope"]) for e in decision],
                         [(r, "release/19/main", "completed_base_failure") for r in (
                             "banodoco/astrid-agent", "banodoco/astrid-runtime", "banodoco/astrid-app", "banodoco/VibeComfy")])
        for e in decision:  # each cites the owner's recorded ruling on the Release 19 Lead board
            self.assertRegex(e["authority"], r"^https://github\.com/banodoco/astrid-dev/issues/5140#issuecomment-\d+$")
        for repo in self.policy["repositories"]:
            self.assertEqual(lv.inherited_red_covers(self.policy, repo, "release/19/main"), (True, None), repo)
            # only release/19/main: the next release, a feature branch and any other repository stay an authority refusal
            for ref in ("release/20/main", "release/19/plan-91", "main"):
                self.assertFalse(lv.inherited_red_covers(self.policy, repo, ref)[0], (repo, ref))
        self.assertFalse(lv.inherited_red_covers(self.policy, "banodoco/astrid-dev", "release/19/main")[0])
        self.assertEqual(self.policy["landing"]["check"], "landing / no-regressions")


class MergeWhenGreen(unittest.TestCase):
    """The legacy waiter keeps no way to land a release branch: for a landing branch it only evaluates."""

    def run_script(self, base, verdict_code, *, head="abc123"):
        import os
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "env").mkdir()
            (root / "scripts").mkdir()
            (root / "env" / "merge-when-green.sh").write_text((HERE.parent / "env" / "merge-when-green.sh").read_text())
            (root / "env" / "merge-when-green.sh").chmod(0o755)
            evidence = {"tuple": {"head_sha": head}, "verdict_reason": "ok" if verdict_code == 0 else "new_failure",
                        "blockers": [{"reason": "new_failure", "detail": "1 new failing id"}]}
            (root / "scripts" / "landing_verdict.py").write_text(f"""import json, sys
args = sys.argv[1:]
if "--match-only" in args:
    sys.exit(0 if args[args.index("--base-ref") + 1].startswith("release/") else 1)
out = args[args.index("--out") + 1]
open(out, "w").write(json.dumps({evidence!r}))
sys.exit({verdict_code})
""")
            calls = root / "calls"
            gh = root / "gh"
            gh.write_text(f"""#!{sys.executable}
import sys
from pathlib import Path
Path({str(calls)!r}).open("a").write(" ".join(sys.argv[1:]) + "\\n")
if "-X" in sys.argv:
    print("merged " + "x" * 6)
elif sys.argv[2].startswith("repos/example/project/pulls/7"):
    print("false"); print("{head}"); print("{base}")
else:
    print("1\\t0\\t")
""")
            gh.chmod(0o755)
            sleep = root / "sleep"
            sleep.write_text("#!/bin/sh\nexit 0\n")
            sleep.chmod(0o755)
            env = dict(os.environ, PATH=f"{root}:{os.environ['PATH']}")
            result = subprocess.run([str(root / "env" / "merge-when-green.sh"), "example/project", "7"], capture_output=True,
                                    text=True, env=env, timeout=20)
            return result, calls.read_text() if calls.exists() else ""

    def test_a_landing_branch_is_evaluated_and_never_merged_by_this_script(self):
        ok, calls = self.run_script("release/19/main", 0)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("landing verdict ok", ok.stdout)
        self.assertIn("not merged here", ok.stdout)
        self.assertNotIn("-X", calls)
        self.assertEqual(calls.splitlines(), ["api repos/example/project/pulls/7 --jq .merged, .head.sha, .base.ref"])  # one read
        refused, calls = self.run_script("release/19/main", 1)
        self.assertEqual(refused.returncode, 1)
        self.assertIn("verdict_reason=new_failure", refused.stdout)
        self.assertNotIn("-X", calls)

    def test_a_base_that_is_not_a_landing_branch_keeps_the_ordinary_all_green_rule(self):
        done, calls = self.run_script("main", 0)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("-X PUT", calls)

    def test_the_only_merge_in_the_script_is_unreachable_from_the_landing_branch_path(self):
        text = (HERE.parent / "env" / "merge-when-green.sh").read_text()
        self.assertIn("scripts/landing_verdict.py", text)
        self.assertIn("--match-only", text)
        landing = text.split("--match-only", 1)[1].split("fi\n  if ! out=", 1)[0]
        self.assertNotIn("break", landing)  # the landing path leaves the loop only by exiting
        self.assertNotIn("-X PUT", landing)


if __name__ == "__main__":
    unittest.main()
