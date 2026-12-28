import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import release_gate
import release_record


FIXTURE = Path(__file__).parent / "fixtures/release-gate/responses.json"


class ManifestEqualityTests(unittest.TestCase):
    def test_equivalent_numeric_spellings(self):
        expected = {"release": 1, "nested": [0.0, {"number": 2, "flag": True}]}
        for raw in (
            '{"nested":[-0,{"flag":true,"number":2e0}],"release":1.0}',
            '{"release":1e0,"nested":[0,{"number":2.00,"flag":true}]}',
        ):
            with self.subTest(raw=raw):
                release_record._require_manifest(raw, expected, "App")

    def test_boolean_substitution_and_unequal_numbers(self):
        for raw, expected in (
            ('{"nested":[true]}', {"nested": [1]}),
            ('{"nested":[1.0]}', {"nested": [True]}),
            ('{"nested":{"flag":false}}', {"nested": {"flag": 0}}),
            ('{"nested":{"flag":0}}', {"nested": {"flag": False}}),
            ('{"release":1.5}', {"release": 1}),
            ('{"nested":[2]}', {"nested": [1.0]}),
            ('{"nested":[1,2]}', {"nested": [1]}),
            ('{"release":"1"}', {"release": 1}),
            ('{"release":1,"extra":null}', {"release": 1}),
        ):
            with self.subTest(raw=raw, expected=expected):
                with self.assertRaisesRegex(ValueError, "App manifest differs from render"):
                    release_record._require_manifest(raw, expected, "App")

    def test_duplicate_keys_are_refused_even_when_values_match(self):
        for raw, expected in (
            ('{"release":1,"release":1.0}', {"release": 1}),
            ('{"nested":{"number":2,"number":2}}', {"nested": {"number": 2}}),
        ):
            with self.subTest(raw=raw):
                with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                    release_record._require_manifest(raw, expected, "App")


class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(FIXTURE.read_text())["good"]
        self.head = self.data["pr"]["head"]["sha"]
        self.merge = self.data["pr"]["merge_commit_sha"]
        self.parent = self.data["commit"]["parents"][0]["sha"]

    def run_gate(self, expected, message, pr=42):
        root = "repos/banodoco/astrid-dev"
        pull = f"{root}/pulls/{pr}"
        responses = {pull: self.data["pr"], f"{pull}/files?per_page=100": self.data["files"]}
        if pr == 42:
            responses.update({
                f"{root}/commits/{self.merge}": self.data["commit"],
                f"{root}/contents/releases/16.md?ref={self.parent}": self.data["before"],
                f"{root}/contents/releases/16.md?ref={self.merge}": self.data["after"],
                f"{root}/contents/releases/16.md?ref={self.head}": self.data.get("approved", self.data["after"]),
                f"{pull}/reviews?per_page=100": self.data["reviews"],
            })

        def run(command, **kwargs):
            self.assertEqual(command[:4], ["gh", "api", "-X", "GET"])
            endpoint = command[4]
            value = responses[endpoint]
            self.assertEqual(kwargs, {"check": True, "capture_output": True, "text": not isinstance(value, str)})
            if isinstance(value, list):
                self.assertEqual(command[5:], ["--paginate"])
            elif isinstance(value, str):
                self.assertEqual(command[5:], ["-H", "Accept: application/vnd.github.raw+json"])
            else:
                self.assertEqual(command[5:], [])
            # `gh api --paginate` (no `--slurp` on the fleet's gh 2.45) writes
            # each page's JSON array back to back.
            if isinstance(value, str):
                rendered = value.encode("utf-8")
            elif isinstance(value, list):
                rendered = "".join(json.dumps(page) for page in value)
            else:
                rendered = json.dumps(value)
            return subprocess.CompletedProcess(command, 0, rendered)

        out, err = io.StringIO(), io.StringIO()
        with (patch("release_gate.subprocess.run", side_effect=run),
              patch("release_gate._unresolved_contributions", return_value=[]),
              contextlib.redirect_stdout(out), contextlib.redirect_stderr(err)):
            result = release_gate.main(["approval", "--repo", "banodoco/astrid-dev", "--pr", str(pr), "--release", "16", "--owner", "peteromallet"])
        self.assertEqual(result, expected)
        if expected:
            self.assertEqual(out.getvalue(), "")
            self.assertIn(message, err.getvalue())
        else:
            self.assertEqual(out.getvalue(), message + "\n")
            self.assertEqual(err.getvalue(), "")

    def test_good(self):
        self.run_gate(0, self.merge)

    def test_equivalent_header_whitespace(self):
        for name in ("before", "after"):
            self.data[name] = self.data[name].replace("**Release:** 16", "**Release :**\t16  ")
            self.data[name] = self.data[name].replace("**State:** ", "**State :**\t").replace(
                "Draft\n", "Draft  \n").replace("Final\n", "Final  \n")
        patch = self.data["files"][0][0]["patch"]
        self.data["files"][0][0]["patch"] = patch.replace("**Release:** 16", "**Release :**\t16  ").replace(
            "**State:** Draft", "**State :**\tDraft  ").replace("**State:** Final", "**State :**\tFinal  ")
        self.run_gate(0, self.merge)

    def test_identical_crlf_records(self):
        for name in ("before", "after"):
            self.data[name] = self.data[name].replace("\n", "\r\n")
        self.run_gate(0, self.merge)

    def test_raw_api_preserves_bytes(self):
        endpoint = "repos/banodoco/astrid-dev/contents/releases/16.md?ref=" + self.head
        payload = b"one\r\ntwo\r\nthree\n"
        run = subprocess.run

        def substitute(command, **kwargs):
            self.assertEqual(command, ["gh", "api", "-X", "GET", endpoint,
                                       "-H", "Accept: application/vnd.github.raw+json"])
            return run([sys.executable, "-c", f"import sys; sys.stdout.buffer.write({payload!r})"],
                       **kwargs)

        with patch("release_gate.subprocess.run", side_effect=substitute):
            self.assertEqual(release_gate.api(endpoint, raw=True), payload)

    def test_merge_differs_only_by_line_endings(self):
        self.data["approved"] = self.data["after"].replace("\n", "\r\n")
        self.run_gate(1, "does not finalize releases/16.md")

    def test_duplicate_header_fields(self):
        after = self.data["after"]
        for field in ("**State :** Final", "**Release :** 16"):
            with self.subTest(field=field):
                self.data["after"] = after.replace("**Kind:** minor", field + "\n**Kind:** minor")
                self.run_gate(1, "does not finalize releases/16.md")

    def test_section_state_does_not_finalize_header(self):
        self.data["after"] = self.data["after"].replace("**State:** Final\n", "").replace(
            "## Highlight\n", "## Highlight\n**State:** Final\n")
        self.run_gate(1, "does not finalize releases/16.md")

    def test_not_merged(self):
        self.data["pr"]["merged"] = False
        self.run_gate(1, "not merged into main")

    def test_wrong_base(self):
        self.data["pr"]["base"]["ref"] = "release/16/main"
        self.run_gate(1, "not merged into main")

    def test_unrelated_pr(self):
        self.data = json.loads(FIXTURE.read_text())["pr2099"]
        self.run_gate(1, "does not finalize releases/16.md", pr=2099)

    def test_missing_transition(self):
        self.data["files"][0][0]["patch"] = "+**State:** Final"
        self.run_gate(1, "does not finalize releases/16.md")

    def test_already_final(self):
        self.data["before"] = self.data["after"]
        self.run_gate(1, "does not finalize releases/16.md")

    def test_merge_differs_from_approved_head(self):
        self.data["approved"] = self.data["after"] + "unapproved merge change\n"
        self.run_gate(1, "does not finalize releases/16.md")

    def test_no_owner_approval(self):
        self.data["reviews"][0][0]["user"]["login"] = "someone-else"
        self.run_gate(1, "latest review is not APPROVED")

    def test_latest_review_on_next_page(self):
        for state in ("CHANGES_REQUESTED", "COMMENTED", "DISMISSED", "PENDING"):
            with self.subTest(state=state):
                self.data["reviews"] = [self.data["reviews"][0], [{"user": {"login": "peteromallet"}, "state": state, "commit_id": self.head}]]
                self.run_gate(1, "latest review is not APPROVED")

    def test_stale_approval(self):
        self.data["reviews"][0][0]["commit_id"] = self.parent
        self.run_gate(1, "not on the PR's final head")

    def test_incomplete_files(self):
        self.data["pr"]["changed_files"] = 2
        self.run_gate(1, "does not finalize releases/16.md")

    def test_api_failure(self):
        out, err = io.StringIO(), io.StringIO()
        with patch("release_gate.subprocess.run", side_effect=subprocess.CalledProcessError(1, "gh")), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            result = release_gate.main(["approval", "--repo", "banodoco/astrid-dev", "--pr", "42", "--release", "16", "--owner", "peteromallet"])
        self.assertEqual(result, 1)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("approval refused", err.getvalue())


class ContributionGateTests(unittest.TestCase):
    """Publication is refused while a miscellaneous release contribution is unresolved."""

    class Request:
        def __init__(self, sender, id, state):
            self.post = type("Post", (), {"sender": sender, "id": id})()
            self.state = state

    def test_a_release_with_nothing_owed_publication_proceeds(self):
        self.assertEqual(release_gate.refuse_unresolved_contributions(16, find=lambda release: []), None)

    def test_an_unresolved_contribution_refuses_publication(self):
        open_ones = [self.Request("fix-session", 5082, "pushed")]
        with self.assertRaisesRegex(release_gate.Refused,
                                    r"release 16 has 1 unresolved contribution\(s\): "
                                    r"fix-session REQUEST 5082 \(pushed\)"):
            release_gate.refuse_unresolved_contributions(16, find=lambda release: open_ones)

    def test_an_unknown_repository_is_named_in_the_refusal(self):
        open_ones = [self.Request("fix-session", 5082, "landed"), self.Request("app-intro-mockup", 5083, "placed")]
        with self.assertRaisesRegex(release_gate.Refused, r"2 unresolved contribution\(s\): .*app-intro-mockup REQUEST 5083"):
            release_gate.refuse_unresolved_contributions(16, find=lambda release: open_ones)

    def test_main_refuses_publication_when_a_contribution_is_unresolved(self):
        out, err = io.StringIO(), io.StringIO()
        open_ones = [self.Request("fix-session", 5082, "PR open")]
        with (patch("release_gate.approval", return_value="deadbeef"),
              patch("release_gate._unresolved_contributions", return_value=open_ones),
              contextlib.redirect_stdout(out), contextlib.redirect_stderr(err)):
            result = release_gate.main(["approval", "--repo", "banodoco/astrid-dev", "--pr", "42",
                                        "--release", "16", "--owner", "peteromallet"])
        self.assertEqual(result, 1)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("approval refused: release 16 has 1 unresolved contribution(s)", err.getvalue())
