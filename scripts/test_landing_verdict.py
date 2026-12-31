"""landing / no-regressions: the evaluator, the trusted publisher and the policy they share.

Every scenario is a fake GitHub (pull request, base tip, runs, jobs, logs); no network, no candidate code runs."""
import base64
import contextlib
import copy
import importlib.util
import io
import json
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


lv = load("landing_verdict", HERE / "landing_verdict.py")
la = lv.la
FIXTURES = HERE / "fixtures" / "landing"
pub = load("publish_landing_verdict", HERE / "publish_landing_verdict.py")
cc = lv.cc

REPO = "o/r"
B, H, T, OLD = "b" * 40, "a" * 40, "c" * 40, "d" * 40
STAMP = "2026-12-31T10:00:00.0000000Z "
POLICY = {
    "version": 2,
    "landing": {"check": lv.CHECK_NAME, "wire": lv.SCHEMA, "branches": ["^release/[0-9]+/main$"],
                "candidate_events": ["pull_request", "push", "workflow_dispatch"], "base_events": ["push"],
                "inherited_red": {"allowed_classes": ["completed_base_failure"], "decision": "R19 Step 0"}},
    "repositories": {REPO: {"ceiling": "ci/ceiling.tsv", "explained_missing": [], "checks": [
        {"class": "hard", "job": "fast checks"},
        {"class": "hard", "job": "landing reference", "scope": "candidate"},
        {"class": "comparable", "job": r"unit shard [0-9]+ / 2 \(ubuntu-latest\)", "family": "unit", "expect": 2,
         "evidence": "pytest"},
        {"class": "comparable", "job": "chat", "family": "chat", "expect": 1, "evidence": "auto"},
        {"class": "aggregate", "job": "unit"},
        {"class": "qualification_only", "job": "darwin native"}]}},
}


def pytest_log(passed=(), failed=(), *, merge=None, push=None, final=True, collection=False):
    """A GitHub job log: its checkout (`merge=(head, base)` for a PR merge, `push=sha` otherwise) and a pytest -rA run."""
    rows = ["Syncing repository: " + REPO, "##[group]Checking out the ref"]
    if merge:
        rows.append(f"HEAD is now at {'e' * 7} Merge {merge[0]} into {merge[1]}")
    elif push:
        rows += ["[command]/usr/bin/git log -1 --format=%H", push]
    rows += ["##[group]Run pytest", "============================= test session starts =============================="]
    if collection:
        rows.append("ERROR collecting tests/test_x.py")
    rows += [f"{t} PASSED [ 50%]" for t in passed] + [f"{t} FAILED [100%]" for t in failed]
    rows.append("=========================== short test summary info ============================")
    rows += [f"FAILED {t} - assert" for t in failed]
    if final:
        rows.append(f"= {len(failed)} failed, {len(passed)} passed in 1.00s =")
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
        if bare == f"repos/{REPO}/pulls/7":
            return {"state": w.get("state", "open"), "draft": False, "base": {"ref": "release/19/main", "sha": OLD},
                    "head": {"sha": H}}
        if bare == f"repos/{REPO}/git/ref/heads/release/19/main":
            return {"object": {"sha": w.get("tip", B)}}
        if bare == f"repos/{REPO}/git/commits/{H}":
            return {"tree": {"sha": T}}
        if parts[3] == "compare":
            return w.get("compare", {"status": "ahead", "behind_by": 0})
        if parts[3] == "contents":
            key = (parts[4] + "/" + parts[5], q["ref"])
            if key not in w.get("contents", {}):
                raise cc.GhError("gh api: HTTP 404 Not Found")
            return {"content": base64.b64encode(w["contents"][key].encode()).decode()}
        if bare == f"repos/{REPO}/actions/runs":
            return {"workflow_runs": [self.run(i) for i, r in w["runs"].items() if r["sha"] == q["head_sha"]
                                      and (not q.get("branch") or r.get("branch") == q["branch"])]}
        if parts[3:5] == ["actions", "runs"] and parts[-1] == "artifacts":
            rid = int(parts[5])
            return {"artifacts": [{"id": rid * 1000 + i, "name": n, "expired": False}
                                  for i, (n, _) in enumerate(w.get("artifacts", {}).get(rid, ()))]}
        if parts[3:5] == ["actions", "runs"] and len(parts) == 6:
            return self.run(int(parts[5]))
        if parts[3:5] == ["actions", "runs"] and parts[-1] == "jobs":
            rid = int(parts[5])
            return {"jobs": [{"id": rid * 100 + i, "name": n, "status": s, "conclusion": c}
                             for i, (n, s, c, _) in enumerate(w["runs"][rid]["jobs"])]}
        raise AssertionError(path)

    def run(self, rid):
        r = self.w["runs"][rid]
        return {"id": rid, "name": "CI", "workflow_id": r.get("workflow", rid), "head_sha": r["sha"],
                "status": r.get("status", "completed"), "conclusion": r.get("conclusion", "failure"),
                "created_at": r.get("created", "2026-12-31T09:00:00Z"), "event": r["event"],
                "head_branch": r.get("branch"), "run_attempt": r.get("attempt", 1)}

    def job_log(self, repo, job_id):
        rid, i = divmod(job_id, 100)
        return self.w["runs"][rid]["jobs"][i][3]

    def artifact_zip(self, repo, artifact_id):
        rid, i = divmod(artifact_id, 1000)
        blob = self.w["artifacts"][rid][i][1]
        if isinstance(blob, Exception):
            raise blob
        return blob


def candidate_jobs(**kw):
    return [job("fast checks"), job("landing reference"), job("unit"),
            job("darwin native", "skipped"), job("chat", "success", pytest_log(["c::1"], merge=(H, B)))] + \
        shards(base_side=False, **kw)


def base_jobs(**kw):
    return [job("fast checks"), job("landing reference", "skipped"), job("unit", "failure"),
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
        ev = self.verdict(world(candidate=candidate_jobs(failed=("t::ok",), passed=("t::fine",)), base=base))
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
                       pytest_log(["t2::only"], [], merge=(H, B), collection=True))
        self.refused(self.verdict(world(candidate=cand)), "missing_coverage", "collection error")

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
        self.refused(self.verdict(world(candidate=cand)), "missing_coverage", "family 'chat'")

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
                     "missing_coverage", "no job on the candidate")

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

    def test_junit_skips_have_no_identity_and_a_suite_error_with_no_failing_case_is_a_failure(self):
        ids, _, _ = la.parse_junit("x", junit_xml(passed=["a"], failed=["b"], skipped=["c"]).encode())
        self.assertEqual(ids, {"tests.t::a": "passed", "tests.t::b": "failed"})
        broken = ('<testsuites><testsuite name="pytest" errors="1" failures="0" tests="1">'
                  '<testcase classname="t" name="a"/></testsuite></testsuites>')
        self.assertEqual(la.parse_junit("x", broken.encode())[0], {"t::a": "passed", "pytest::suite-error": "failed"})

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
        self.assertEqual(la.parse_vitest("v.json", json.dumps(report).encode())[0], {"src/a.test.ts::t": "passed",
                                                                                      "src/a.test.ts::suite": "failed"})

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


ART_ENTRY = {"class": "comparable", "job": r"host-spawn \((ubuntu|macos)-latest\)", "family": "host-spawn", "expect": 2,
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
        self.assertTrue(any("host-spawn (ubuntu-latest)" in b["detail"] and "junit" in b["detail"] for b in ev["blockers"]),
                        ev["blockers"])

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
            {"class": "comparable", "job": "three-products", "family": "three-products", "expect": 1, "evidence": "auto",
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


class FakePublisherApi:
    def __init__(self, tip, head, state="open", base_ref="release/19/main"):
        self.tip, self.head, self.state, self.base_ref, self.posts = tip, head, state, base_ref, []

    def get(self, path):
        if path.startswith(f"repos/{REPO}/pulls/"):
            return {"state": self.state, "head": {"sha": self.head}, "base": {"ref": self.base_ref}}
        if "/git/ref/heads/" in path:
            return {"object": {"sha": self.tip}}
        raise AssertionError(path)

    def post(self, path, body):
        self.posts.append((path, body))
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
                 "hard_gate": world(candidate=[job("fast checks", "failure")] + candidate_jobs(failed=("t::bad",))[1:])}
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

    def test_a_moved_head_base_or_closed_pull_request_never_publishes_the_recorded_success(self):
        for api in (FakePublisherApi(B, OLD), FakePublisherApi(OLD, H), FakePublisherApi(B, H, state="closed"),
                    FakePublisherApi(B, H, base_ref="main")):
            with self.subTest(vars(api)):
                body = pub.publish(api, self.evidence())
                self.assertEqual(body["conclusion"], "failure")
                self.assertEqual(body["head_sha"], H)
                self.assertEqual(body["output"]["summary"].splitlines()[0], "verdict_reason=stale_base")
                self.assertEqual(len(api.posts), 1)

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
                    self.assertIn(e.get("evidence", "auto"), ("pytest", "auto", "job"))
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
            self.assertEqual(lv.classify_job(rp, name)["class"], cls, name)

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

    def test_the_shipped_policy_records_no_inherited_red_decision_so_a_shared_red_is_an_authority_refusal(self):
        self.assertIsNone(self.policy["landing"]["inherited_red"]["decision"])
        self.assertEqual(self.policy["landing"]["check"], "landing / no-regressions")


class MergeWhenGreen(unittest.TestCase):
    def test_the_script_defers_a_landing_branch_to_the_one_evaluator_and_keeps_no_second_predicate_for_it(self):
        text = (HERE.parent / "env" / "merge-when-green.sh").read_text()
        self.assertIn("scripts/landing_verdict.py", text)
        self.assertIn("--match-only", text)
        self.assertRegex(text, r"merge_method=.\$method")


if __name__ == "__main__":
    unittest.main()
