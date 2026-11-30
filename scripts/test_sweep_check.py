import argparse
import contextlib
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import sweep_check as sc


class SweepCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.branch = self.root / "branch"
        self.branch.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "Test")
        self.write("astrid/value.py", "value = 0\n")
        self.write("tests/test_value.py", "from astrid.value import value\ndef test_value(): assert value == 0\n")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.release = self.root / "release"
        self.git("worktree", "add", "-q", "--detach", str(self.release), self.base)
        self.write("astrid/value.py", "value = 1\n")
        self.write("checks/test_check.py", "from astrid.value import value\ndef test_fix(): assert value == 1\n")
        self.write("tests/test_value.py", "from astrid.value import value\ndef test_value(): assert value == 1\n")
        self.git("add", ".")
        self.git("commit", "-qm", "fix")
        self.config = self.root / "settings.toml"
        self.config.write_text('[toy]\nrunner = "pytest"\nmapping = "python"\nboundary = []\n[toy.env]\nPYTHONPATH = "{checkout}"\n')
        self.args = argparse.Namespace(repo="toy", worktree=self.branch, base=self.base, release=self.release,
                                       check=["checks/test_check.py::test_fix"], runtime_for_worktree=None,
                                       runtime_for_release=None, out=None)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.branch, text=True)

    def write(self, name, text, root=None):
        path = (root or self.branch) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def run_check(self):
        with patch.object(sc, "CONFIG", self.config), contextlib.redirect_stdout(io.StringIO()) as out:
            code = sc.run(self.args)
        return code, out.getvalue()

    def test_red_then_green(self):
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("VERDICT: ready", out)

    def test_check_passing_on_base(self):
        self.write("checks/test_check.py", "def test_fix(): assert True\n")
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("check passed on base", out)

    def test_regression(self):
        self.write("tests/test_value.py", "def test_value(): assert False\n")
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("regressions found", out)

    def test_preexisting(self):
        self.write("tests/test_value.py", "def test_value(): assert False\n")
        self.write("tests/test_value.py", "def test_value(): assert False\n", self.release)
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("Pre-existing failures | tests/test_value.py", out)

    def test_worktree_removed_on_error(self):
        self.args.check = ["tests/missing.py"]
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertNotIn("sweep-check-", self.git("worktree", "list", "--porcelain"))


if __name__ == "__main__":
    unittest.main()
