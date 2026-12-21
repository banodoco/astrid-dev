"""Network-free regressions for the historical N and X campaigns."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import campaign as c


class CampaignTest(unittest.TestCase):
    def test_inventory_and_no_solution_in_brief(self):
        for route in ("N", "X"):
            catalog = c.cases(route)
            self.assertEqual(len(catalog), 10)
            for case in catalog.values():
                prompt = c.brief(case)
                self.assertNotIn(case["reference"], prompt)
                self.assertNotIn(case["evidence"], prompt)
                self.assertIn("test_replay_", prompt)
                self.assertTrue(
                    all(Path(p).name.startswith("test_") for p in case["overlay"])
                )

    def test_clean_controls_repair_and_freeze(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        out = root / "case"
        base = root / "before"
        base.mkdir()
        out.mkdir()
        case = dict(
            brief="Implement a return value.",
            writable=["app.py", "test_app.py"],
            context=["app.py"],
            overlay=["test_app.py"],
            reference="absent",
            visible=["python3", "-B", "-m", "unittest", "test_app"],
            hidden=["python3", "-B", "-m", "unittest", "test_hidden"],
        )
        (base / "app.py").write_text("wrong")
        (base / "test_app.py").write_text("public")

        def provider(arm, source, prompt, folder, timeout, live):
            self.assertNotIn("secret assertion", prompt)
            self.assertEqual((source / "test_app.py").read_text(), "public")
            if (source / "app.py").read_text() == "wrong":
                (source / "app.py").write_text("partial")
            else:
                self.assertIn("visible failure", prompt)
                (source / "app.py").write_text("fixed")
            return dict(
                timeout=False,
                completed=True,
                reply="Done",
                tokens={},
                observed=["fixture"],
            )

        def tests(tree, pin, command, log, timeout=1):
            code = (tree / "app.py").read_text()
            if "test_hidden" in command:
                self.assertEqual((tree / "test_app.py").read_text(), "secret assertion")
                log.write_text("FAIL: test_behavior")
                return int(code != "fixed")
            log.write_text("visible failure")
            return int(code == "partial")

        def overlay(repo, spec, tree, paths):
            (tree / "test_app.py").write_text("secret assertion")
            if "app.py" in paths:
                (tree / "app.py").write_text("fixed")

        with (
            patch.object(c.providers, "run", provider),
            patch.object(c, "test_on_copy", tests),
            patch.object(c, "overlay", overlay),
        ):
            c.calibrate(case, None, base, None, out)
            self.assertEqual(json.loads((out / "controls.json").read_text())["red"], 1)
            result = c.run_worker(case, "fixture", base, None, out / "fixture")
            self.assertEqual(result["stop"], "submitted")
            scores = c.grade(case, None, base, None, out / "fixture", result)
            self.assertFalse(scores["1"]["hidden"])
            self.assertTrue(scores["2"]["hidden"])
            self.assertEqual((base / "app.py").read_text(), "wrong")

    def test_green_baseline_rejects_uninformative_regression(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        base = root / "base"
        base.mkdir()
        with (
            patch.object(c, "test_on_copy", return_value=0),
            patch.object(c, "overlay"),
        ):
            (root / "red.log").write_text("OK")
            with self.assertRaisesRegex(RuntimeError, "Expected a failing regression"):
                c.calibrate(next(iter(c.cases("X").values())), None, base, None, root)
