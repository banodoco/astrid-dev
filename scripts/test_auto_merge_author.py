"""Tests for visibility-independent author authorization."""
import os
import unittest
from unittest.mock import patch

from auto_merge_author import with_verified_author
from auto_merge import eligibility_reason


class AuthorTests(unittest.TestCase):
    def setUp(self):
        self.pr = {"user": {"id": 123, "login": "trusted"}, "author_association": "CONTRIBUTOR"}
        self.permission = {"user": {"id": 123, "login": "trusted"}, "permission": "admin"}

    def test_write_and_admin_allow_private_membership(self):
        for role in ("admin", "write"):
            with self.subTest(role=role):
                result = with_verified_author(self.pr, {**self.permission, "permission": role})
                self.assertIsNone(eligibility_reason(False, result["author_association"], [], "", ["docs/x.md"]))

    def test_public_read_and_none_never_grant_trust(self):
        for role in ("read", "none"):
            with self.subTest(role=role):
                pr = {**self.pr, "author_association": "OWNER"}
                result = with_verified_author(pr, {**self.permission, "permission": role})
                self.assertIsNotNone(eligibility_reason(False, result["author_association"], [], "", ["docs/x.md"]))

    def test_missing_or_mismatched_identity_and_unknown_role_fail_closed(self):
        for permission in ({}, {**self.permission, "permission": "triage"},
                           {**self.permission, "user": {"id": 999, "login": "trusted"}},
                           {**self.permission, "user": {"id": 123, "login": "other"}}):
            with self.subTest(permission=permission), self.assertRaises(ValueError):
                with_verified_author(self.pr, permission)
        with self.assertRaises(ValueError):
            with_verified_author({"user": {}}, self.permission)

    def test_other_holds_remain_enforced(self):
        result = with_verified_author(self.pr, self.permission)
        a = result["author_association"]
        self.assertEqual(eligibility_reason(True, a, [], "", ["docs/x.md"]), "draft pull request")
        self.assertEqual(eligibility_reason(False, a, ["hold"], "", ["docs/x.md"]), "hold label")
        self.assertEqual(eligibility_reason(False, a, [], "Owner decision needed", ["docs/x.md"]), "Owner decision needed in body")
        self.assertEqual(eligibility_reason(False, a, [], "", ["scripts/x.py"]), "changed path outside planning content")


class WorkerBotTests(unittest.TestCase):
    """The pinned worker App is trusted by identity, never by a bare login."""
    REPO = "banodoco/astrid-dev"
    LOGIN = "astrid-worker-c954b8f9[bot]"
    ID = 370383414

    def pr(self, user=None, head=None):
        return {"user": user or {"id": self.ID, "login": self.LOGIN, "type": "Bot"},
                "author_association": "CONTRIBUTOR",
                "head": {"repo": {"full_name": self.REPO if head is None else head}},
                "base": {"repo": {"full_name": self.REPO}}}

    def trusted(self, pr):
        author = pr["user"]
        permission = {"user": {"id": author["id"], "login": author["login"]}, "permission": "none"}
        return with_verified_author(pr, permission)["author_association"]

    def test_pinned_bot_same_repo_planning_pr_is_eligible(self):
        self.assertEqual(self.trusted(self.pr()), "COLLABORATOR")
        self.assertIsNone(eligibility_reason(False, "COLLABORATOR", [], "", ["docs/x.md"]))

    def test_exact_login_and_id_and_same_repo_are_required(self):
        cases = {
            "wrong numeric id": self.pr(user={"id": 999, "login": self.LOGIN, "type": "Bot"}),
            "missing bot suffix": self.pr(user={"id": self.ID, "login": "astrid-worker-c954b8f9", "type": "Bot"}),
            "lookalike login": self.pr(user={"id": self.ID, "login": "astrid-worker-deadbeef[bot]", "type": "Bot"}),
            "not a bot account": self.pr(user={"id": self.ID, "login": self.LOGIN, "type": "User"}),
            "fork of the repository": self.pr(head="mallory/astrid-dev"),
            "no head repository": {"user": {"id": self.ID, "login": self.LOGIN, "type": "Bot"},
                                   "author_association": "CONTRIBUTOR",
                                   "base": {"repo": {"full_name": self.REPO}}},
        }
        for case, pr in cases.items():
            with self.subTest(case=case):
                self.assertEqual(self.trusted(pr), "NONE")
                self.assertIsNotNone(eligibility_reason(False, "NONE", [], "", ["docs/x.md"]))

    def test_trusted_bot_still_obeys_every_other_guard(self):
        association = self.trusted(self.pr())
        self.assertEqual(association, "COLLABORATOR")
        self.assertEqual(eligibility_reason(True, association, [], "", ["docs/x.md"]), "draft pull request")
        self.assertEqual(eligibility_reason(False, association, ["hold"], "", ["docs/x.md"]), "hold label")
        self.assertEqual(eligibility_reason(False, association, [], "Owner decision needed", ["docs/x.md"]),
                         "Owner decision needed in body")
        self.assertEqual(eligibility_reason(False, association, [], "", ["scripts/x.py"]),
                         "changed path outside planning content")
        self.assertEqual(eligibility_reason(False, association, [], "", ["releases/13.md"]),
                         "release brief patch unavailable")

    def test_pin_is_configurable_with_compiled_defaults(self):
        permission = {"user": {"id": self.ID, "login": self.LOGIN}, "permission": "none"}
        with patch.dict(os.environ, {"WORKER_APP_BOT_LOGIN": "other-worker[bot]", "WORKER_APP_BOT_ID": "4242"}):
            other = {"user": {"id": 4242, "login": "other-worker[bot]", "type": "Bot"},
                     "head": {"repo": {"full_name": self.REPO}}, "base": {"repo": {"full_name": self.REPO}}}
            self.assertEqual(with_verified_author(
                other, {"user": {"id": 4242, "login": "other-worker[bot]"}, "permission": "none"})["author_association"],
                "COLLABORATOR")
            self.assertEqual(with_verified_author(self.pr(), permission)["author_association"], "NONE")
        # An unset/empty variable falls back to the pin; a non-numeric id is refused.
        for value, expected in (("", "COLLABORATOR"), ("not-a-number", "NONE")):
            with self.subTest(worker_app_bot_id=value), patch.dict(os.environ, {"WORKER_APP_BOT_ID": value}):
                self.assertEqual(with_verified_author(self.pr(), permission)["author_association"], expected)


class ReconcileFailureTests(unittest.TestCase):
    def test_permission_error_cancels_only_own_request(self):
        import json
        import os
        from pathlib import Path
        import subprocess
        import tempfile
        import textwrap

        workflow = Path('.github/workflows/auto-merge.yml').read_text()
        script = textwrap.dedent(workflow.split('        run: |\n', 1)[1])
        for actor, cancelled in [('astrid-dev-planning-automerge[bot]', True), ('someone-else[bot]', False)]:
            with self.subTest(actor=actor), tempfile.TemporaryDirectory() as temp:
                directory = Path(temp)
                pr = {"user": {"id": 123, "login": "trusted"}, "state": "open", "node_id": "PR_TEST",
                      "auto_merge": {"enabled_by": {"type": "Bot", "login": actor}}}
                (directory / 'pr.json').write_text(json.dumps(pr))
                stub = directory / 'gh'
                stub.write_text('''#!/bin/sh
case "$*" in
  *collaborators*) exit 1 ;;
  *graphql*) touch "$RUNNER_TEMP/cancelled" ;;
  *pulls/*/files*) printf '[[]]' ;;
  *pulls/*) cat "$RUNNER_TEMP/pr.json" ;;
  *) exit 2 ;;
esac
''')
                stub.chmod(0o755)
                env = {**os.environ, 'PATH': temp + os.pathsep + os.environ['PATH'], 'RUNNER_TEMP': temp,
                       'PR_NUMBER': '1', 'GITHUB_REPOSITORY': 'org/repo', 'APP_SLUG': 'astrid-dev-planning-automerge'}
                result = subprocess.run(['bash', '-c', script], env=env, text=True, capture_output=True)
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual((directory / 'cancelled').exists(), cancelled, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
