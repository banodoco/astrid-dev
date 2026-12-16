"""astrid_dev.py names the fix when the installed Otto is not the commit otto.toml pins."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import astrid_dev  # noqa: E402

PIN = "b" * 40


class _Dist:
    def __init__(self, direct):
        self.direct = direct

    def read_text(self, name):
        return json.dumps(self.direct) if name == "direct_url.json" and self.direct is not None else None


class OttoPinTests(unittest.TestCase):
    def check(self, direct):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "otto.toml").write_text(f'version = 1\n\n[otto]\ncommit = "{PIN}"\n')
            with mock.patch("importlib.metadata.distribution", return_value=_Dist(direct)):
                return astrid_dev.otto_pin_problem(root)

    def test_a_git_install_of_another_commit_names_the_setup_script(self):
        problem = self.check({"url": "https://github.com/banodoco/otto", "vcs_info": {"commit_id": "a" * 40}})
        self.assertIn("bash env/otto-setup.sh", problem)
        self.assertIn("a" * 12, problem)
        self.assertIn(PIN[:12], problem)

    def test_the_pinned_commit_passes(self):
        self.assertIsNone(self.check({"vcs_info": {"commit_id": PIN}}))

    def test_editable_and_non_git_installs_are_left_alone(self):
        self.assertIsNone(self.check({"url": "file:///src/otto", "dir_info": {"editable": True}}))
        self.assertIsNone(self.check(None))


if __name__ == "__main__":
    unittest.main()
