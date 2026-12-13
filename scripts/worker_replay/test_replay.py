"""Network-free regressions. Use real patch transport and stand-ins for inference."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import grading, providers, runner
from .snapshots import CASES, digest


class ReplayTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.base = self.root / "before"
        (self.base / "tests").mkdir(parents=True)
        (self.base / "tests/test_example.py").write_text("baseline")
        (self.base / "product.py").write_text("original")
        self.out = self.root / "output"
        self.out.mkdir()

    def test_schedule_and_materials(self):
        tasks = list(CASES)
        pairs = runner.schedule(tasks, 42)
        self.assertEqual(len(pairs), 10)
        self.assertEqual(pairs, runner.schedule(tasks, 42))
        self.assertEqual(sum(a[0] == "kimi" for t, a in pairs), 5)
        self.assertEqual(
            sum(a[0] == "kimi" and runner.coding(t) and t != "R1.3" for t, a in pairs),
            3,
        )
        for t, arms in pairs:
            self.assertEqual(set(arms), set(providers.MODELS))
            prompt = runner.brief(t)
            if "reference" in CASES[t]:
                self.assertNotIn(CASES[t]["reference"], prompt)
            self.assertNotIn(CASES[t]["proof"], prompt)

    def test_fallback_or_bad_tool_invalidates_audit(self):
        file = self.root / "events"

        def event(arm):
            provider, model = providers.MODELS[arm]
            return dict(
                type="message_end",
                message=dict(
                    role="assistant",
                    provider=provider,
                    model=model,
                    stopReason="stop",
                    content=[dict(type="text", text="done")],
                ),
            )

        file.write_text(json.dumps(event("kimi")) + "\n")
        self.assertTrue(providers.audit(file, "kimi", [])["model_ok"])
        with file.open("a") as stream:
            for entry in [
                event("astra"),
                dict(type="tool_execution_start", toolName="edit"),
                event("kimi"),
            ]:
                print(json.dumps(entry), file=stream)
        record = providers.audit(file, "kimi", ["read"])
        self.assertFalse(record["model_ok"])
        self.assertEqual(record["unexpected_tools"], ["edit"])

    def test_clean_pair_repair_and_hidden_overlay(self):
        starts = []
        before = digest(self.base)

        def model(arm, source, prompt, *args):
            product = source / "product.py"
            self.assertNotIn("private", prompt)
            if product.read_text() == "original":
                starts.append((prompt, digest(source)))
                product.write_text("partial")
                (source / "tests/test_example.py").write_text("candidate")
                (source / "tests/test_new.py").write_text("new")
            else:
                self.assertIn("failure detail", prompt)
                self.assertIn("last reply", prompt)
                product.write_text("complete")
            return dict(completed=True, timeout=False, reply="last reply")

        def check(task, source, out, env, hidden, timeout, extra):
            if hidden:
                self.assertEqual(len(starts), 2)
                self.assertEqual(
                    (source / "tests/test_example.py").read_text(), "private"
                )
                self.assertFalse((source / "tests/test_new.py").exists())
            good = (source / "product.py").read_text() == "complete"
            return dict(
                rc=0 if good else 1,
                cases={"case": "pass" if good else "failure"},
                auxiliary={},
                selectors=[],
                feedback="failure detail",
            )

        with (
            patch.object(providers, "run", model),
            patch.object(grading.checks, "check", check),
            patch.object(
                grading.tempfile, "TemporaryDirectory", side_effect=self.local_tmp
            ),
        ):
            runner.pair(
                "R18-1",
                ["kimi", "astra"],
                self.base,
                self.out,
                None,
                {"tests/test_example.py": b"private"},
                {"cases": {"case": "pass"}},
                [],
            )
        self.assertEqual(starts[0], starts[1])
        self.assertEqual(digest(self.base), before)
        self.assertFalse((self.root / "after").exists())
        for data in json.loads((self.out / "pair.json").read_text()).values():
            self.assertEqual(
                [x["historical_match"] for x in data["attempts"]], [False, True]
            )

    # The real checks use macOS's /private/var/tmp. Let CI exercise the loop on Linux.
    @staticmethod
    def local_tmp(*, dir, _tmp=tempfile.TemporaryDirectory):
        return _tmp(dir=None if dir == "/private/var/tmp" else dir)

    def test_same_failure_and_bad_controls(self):
        result = dict(
            rc=1, feedback="fail", cases={"case": "failure"}, selectors=[], auxiliary={}
        )
        with (
            patch.object(
                providers,
                "run",
                return_value=dict(completed=True, timeout=False, reply="fix"),
            ),
            patch.object(runner, "assay", return_value=result),
        ):
            summary = runner.attempt("R18-1", "astra", self.base, self.out, None)
        self.assertEqual(summary["stop"], "repeat_limit")
        self.assertEqual(len(summary["attempts"]), 3)
        with patch.object(grading, "assay", return_value=result):
            with self.assertRaises(RuntimeError):
                grading.controls("R18-1", self.base, self.out, None, {})
