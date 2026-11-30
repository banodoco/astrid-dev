import argparse
import contextlib
import io
import hashlib
from pathlib import Path
import subprocess
import tempfile
import importlib.util
import unittest
from unittest.mock import patch

import sweep_check as sc


# These cases drive real pytest runs on toy repositories; CI's documentation job has no pytest.
@unittest.skipUnless(importlib.util.find_spec("pytest"), "pytest is not installed")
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
                                       check=["checks/test_check.py::test_fix"], keep="yes", runtime_for_worktree=None,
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

    def test_preexisting_setup_error_is_not_a_block(self):
        broken = "import astrid_sweep_check_missing_module\ndef test_value(): pass\n"
        self.write("tests/test_value.py", broken)
        self.write("tests/test_value.py", broken, self.release)
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("Pre-existing failures | tests/test_value.py", out)

    def test_fix_explains_collection_error(self):
        self.write("astrid/value.py", "value = 1\ndef added(): return 1\n")
        self.write("checks/test_check.py", "from astrid.value import added\ndef test_fix(): assert added() == 1\n")
        self.git("add", ".")
        self.git("commit", "-qm", "add function")
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("red (collection: ImportError: cannot import name 'added'", out)

    def test_unrelated_collection_error_is_gap(self):
        self.write("checks/test_check.py", "import astrid_sweep_check_missing_module\ndef test_fix(): pass\n")
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("ModuleNotFoundError", out)
        self.assertIn("Narrow on branch | not completed", out)

    def test_remove_new_proof_and_rerun_narrow(self):
        self.args.keep = "no"
        path = self.branch / "checks/test_check.py"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertFalse(path.exists())
        self.assertIn(digest, out)
        self.assertIn("deletion left uncommitted", out)
        self.assertIn("checks/test_check.py::test_fix: base fail; branch pass", out)
        self.assertIn("Narrow on branch | 1 passed", out)

    def test_existing_check_never_deleted(self):
        self.args.keep = "no"
        self.args.check = ["tests/test_value.py::test_value"]
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertTrue((self.branch / "tests/test_value.py").exists())
        self.assertIn("nothing to delete", out)

    def test_failed_proof_does_not_delete(self):
        self.args.keep = "no"
        self.write("checks/test_check.py", "def test_fix(): assert True\n")
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        self.assertTrue((self.branch / "checks/test_check.py").exists())

    def test_branch_only_narrow_test(self):
        self.write("tests/test_value_extra.py", "def test_extra(): assert False\n")
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        self.assertIn("regressions found", out)
        self.assertIn("1 absent", out)

    def test_worktree_removed_on_error(self):
        self.args.check = ["tests/missing.py"]
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertNotIn("sweep-check-", self.git("worktree", "list", "--porcelain"))


if __name__ == "__main__":
    unittest.main()
