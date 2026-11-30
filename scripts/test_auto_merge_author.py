"""Tests for visibility-independent author authorization."""
import unittest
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
