"""The single authorized Plan 38 bridge must not loosen ordinary closes."""
import copy
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import otto_dev as dev

MERGE = "191964bda47172a838d2667d90ec9b53a0da727c"
FIXTURE = "ba859cb55f81c5f08164b6cab92376c2fba40bc2"
ROUND_D = "da775a2c5d934f4d3335a445d9f6400e1f2b9763"
MARKER = f"<!-- otto:plan:38:task:38-01:merge:{MERGE} -->"


def envelope(run, sender, session, kind, body):
    return (f"run: {run}\nmessage_id: b63052a9-64db-4956-b00a-a2b54450032a\n"
            f"from: {sender}\nfrom_session: {session}\nto: all\nto_session: all\n"
            f"type: {kind}\nreply_to: none\n\n{body}")


def item(identity, body, login):
    return {"id": identity, "body": body, "user": {"login": login}}


class Legacy38DependencyTests(unittest.TestCase):
    def setUp(self):
        self.ctx = SimpleNamespace(repository="banodoco/astrid-dev", number=38, release=17)
        self.row = SimpleNamespace(task_id="38-01", progress="[x] historical evidence")
        self.board = {"number": 2693}
        self.bridge = item(7396169925, envelope(
            "r17-core", "core-orchestrator", "01a2397d-e5d5-7033-837b-d56364fa266f",
            "MERGED", f"MERGED 38-01 {MERGE}\n{MARKER}\nlegacy evidence bridge (Lead, 3 Dec) "
            f"{FIXTURE} {ROUND_D} 7250408228 7262750595 7263351095"), "peteromallet")
        self.approval = item(7396111856, envelope(
            "r17-lead", "release-17-lead", "session_011EzfVzwqZJRctZ5jAQnQc9", "DECISION",
            "Plan 38-01 gets a legacy evidence bridge 7393641116 7250408228 7262750595 "
            "7263351095 191964bd ba859cb5 da775a2c"), "AstridPseudon")
        self.history = [
            item(7250408228, f"MERGED 38-01 {MERGE} 85 passed 40 passed", "peteromallet"),
            item(7262750595, f"ACCEPT {FIXTURE} 46309111694 82 passed", "peteromallet"),
            item(7263351095, f"MERGED 38-01 mocked-broker fixture {FIXTURE} "
                 "46309111694 closed: claims left:", "peteromallet"),
        ]
        for receipt in self.history:
            receipt["issue_url"] = "https://api.github.com/repos/banodoco/astrid-dev/issues/2086"
        self.bridges = [self.bridge]
        self.approvals = [self.approval]
        self.ancestors = True

    def verify(self):
        def pages(endpoint):
            if endpoint.endswith("/2696/comments"):
                return self.approvals
            raise AssertionError(endpoint)
        def api(method, endpoint):
            identity = int(endpoint.rsplit("/", 1)[-1])
            return next((item for item in self.history if item["id"] == identity), {})
        with patch.object(dev, "_dev_comments", return_value=self.bridges), \
             patch.object(dev, "_dev_pages", side_effect=pages), \
             patch.object(dev, "_dev_api", side_effect=api), \
             patch.object(dev, "_dev_dependency_ancestor", return_value=self.ancestors) as ancestry:
            dev._dev_legacy_38_01(self.ctx, self.row, self.board, "r17-core")
            self.assertEqual(ancestry.call_count, 2)
            ancestry.assert_any_call("banodoco/astrid-runtime", MERGE, ROUND_D)
            ancestry.assert_any_call("banodoco/astrid-runtime", FIXTURE, ROUND_D)

    def test_exact_authorized_bridge(self):
        self.verify()

    def test_wrong_and_duplicate_marker_fail(self):
        self.bridge["body"] = self.bridge["body"].replace(MARKER, "wrong marker")
        with self.assertRaisesRegex(ValueError, "bridge marker"):
            self.verify()
        self.setUp()
        self.bridges.append(item(123, self.bridge["body"], "peteromallet"))
        with self.assertRaisesRegex(ValueError, "bridge marker"):
            self.verify()

    def test_duplicate_marker_within_one_comment_fails(self):
        self.bridge["body"] += " embedded " + MARKER
        with self.assertRaisesRegex(ValueError, "bridge marker"):
            self.verify()

    def test_duplicate_authorization_within_one_comment_fails(self):
        self.approval["body"] += "\nPlan 38-01 gets a legacy evidence bridge"
        with self.assertRaisesRegex(ValueError, "authorization"):
            self.verify()

    def test_wrong_and_duplicate_authorization_fail(self):
        self.approval["id"] = 1
        with self.assertRaisesRegex(ValueError, "authorization"):
            self.verify()
        self.setUp()
        self.approvals.append(item(123, self.approval["body"], "AstridPseudon"))
        with self.assertRaisesRegex(ValueError, "authorization"):
            self.verify()

    def test_each_missing_or_altered_historical_receipt_fails(self):
        for index in range(3):
            with self.subTest(index=index):
                original = self.history
                self.history = [item for i, item in enumerate(original) if i != index]
                with self.assertRaisesRegex(ValueError, "receipt"):
                    self.verify()
                self.history = copy.deepcopy(original)
                self.history[index]["body"] = "altered"
                with self.assertRaisesRegex(ValueError, "receipt"):
                    self.verify()
                self.history = original

    def test_bad_ancestry_fails(self):
        self.ancestors = False
        with self.assertRaisesRegex(ValueError, "ancestors"):
            self.verify()

    def test_second_ancestry_must_also_hold(self):
        def api(method, endpoint):
            identity = int(endpoint.rsplit("/", 1)[-1])
            return next(item for item in self.history if item["id"] == identity)
        with patch.object(dev, "_dev_comments", return_value=self.bridges), \
             patch.object(dev, "_dev_pages", return_value=self.approvals), \
             patch.object(dev, "_dev_api", side_effect=api), \
             patch.object(dev, "_dev_dependency_ancestor", side_effect=[True, False]):
            with self.assertRaisesRegex(ValueError, "ancestors"):
                dev._dev_legacy_38_01(self.ctx, self.row, self.board, "r17-core")

    def test_tampered_approval_or_bridge_contents_fail(self):
        self.approval["body"] = self.approval["body"].replace("7262750595", "wrong")
        with self.assertRaisesRegex(ValueError, "authorization differs"):
            self.verify()
        self.setUp()
        self.bridge["body"] = self.bridge["body"].replace(ROUND_D, "0" * 40)
        with self.assertRaisesRegex(ValueError, "bridge differs"):
            self.verify()

    def test_ordinary_dependency_still_uses_normal_reader(self):
        dependency = SimpleNamespace(task_id="ordinary", progress="[x] merged normal")
        row = SimpleNamespace(task_id="other")
        with patch.object(dev, "_dev_dependencies", return_value=(dependency,)), \
             patch.object(dev, "_dev_board", return_value={"body": "x"}), \
             patch.object(dev, "_dev_dependency_message", return_value=SimpleNamespace(run="r17-core")), \
             patch.object(dev, "_dev_dependency_merge") as normal, \
             patch.object(dev, "_dev_legacy_38_01") as legacy:
            dev._dev_check_dependencies(self.ctx, row)
            normal.assert_called_once()
            legacy.assert_not_called()

    def test_bridge_never_accepts_another_plan_or_row(self):
        for ctx, row in ((SimpleNamespace(repository="banodoco/astrid-dev", number=39, release=17), self.row),
                         (self.ctx, SimpleNamespace(task_id="38-02", progress="[x] closed")),
                         (self.ctx, SimpleNamespace(task_id="38-01", progress="[ ]"))):
            with self.subTest(ctx=ctx, row=row), self.assertRaisesRegex(ValueError, "does not apply"):
                dev._dev_legacy_38_01(ctx, row, self.board, "r17-core")


if __name__ == "__main__":
    unittest.main()
