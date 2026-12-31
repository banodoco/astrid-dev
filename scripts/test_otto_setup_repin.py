"""#6823: env/otto-setup.sh must not let a stale sibling checkout re-pin the shared Otto venv.

The venv is shared by every checkout on the host ($workspace/astrid-dev.env/otto-pinned,
created by env/install.sh) while the pin is read from the calling checkout, so the last
writer used to win. These two checkouts, one venv and a local pip stub are all real: no
network, no shared interpreter.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import venv

ROOT = Path(__file__).resolve().parent.parent
SETUP = ROOT / "env" / "otto-setup.sh"
PIN = "c" * 40  # the workspace checkout's committed pin
OLD = "d" * 40  # the commit a stale sibling checkout still pins
# `python -m pip` reads this from the checkout root, so the real pip and the network stay out of it.
FAKE_PIP = '''
import json
import sys
import sysconfig
from pathlib import Path

if sys.argv[1:2] != ["install"]:
    raise SystemExit(51)
commit = next(a for a in sys.argv if a.startswith("banodoco-otto @ git+")).rsplit("@", 1)[1]
metadata = Path(sysconfig.get_path("purelib")) / "banodoco_otto-1.dist-info"
metadata.mkdir(exist_ok=True)
(metadata / "METADATA").write_text("Name: banodoco-otto\\nVersion: 1\\n")
(metadata / "direct_url.json").write_text(json.dumps({"vcs_info": {"commit_id": commit}}))
with (Path(sys.prefix) / "installs").open("a") as log:
    log.write(commit + "\\n")
'''


def pin(checkout: Path, commit: str) -> None:
    (checkout / "otto.toml").write_text(f'version = 1\n\n[otto]\ncommit = "{commit}"\n')


def installed(shared: Path) -> str:
    """The commit the shared venv's own metadata holds, as env/otto-setup.sh reads it."""
    for path in shared.glob("**/banodoco_otto-1.dist-info/direct_url.json"):
        return json.loads(path.read_text())["vcs_info"]["commit_id"]
    return ""


class OttoSetupRepinGuardTests(unittest.TestCase):
    def test_a_stale_checkout_cannot_move_the_shared_venv_off_the_workspace_pin(self):
        with tempfile.TemporaryDirectory(prefix="otto repin ") as tmp:
            base = Path(tmp)
            owner = base / "astrid-dev"  # the workspace checkout that owns the venv
            stale = base / "wt" / "dev-main-dispatch"  # a stale sibling checkout
            shared = base / "astrid-dev.env" / "otto-pinned"  # $workspace/astrid-dev.env/otto-pinned
            shared.parent.mkdir()
            venv.EnvBuilder(with_pip=False, symlinks=True).create(shared)
            python = str(shared / "bin" / "python")
            env = {"PATH": f"{shared / 'bin'}{os.pathsep}{os.defpath}", "HOME": tmp,
                   "PYTHONDONTWRITEBYTECODE": "1", "PIP_NO_INDEX": "1"}
            for checkout, commit in ((owner, PIN), (stale, OLD)):
                (checkout / "env").mkdir(parents=True)
                shutil.copyfile(SETUP, checkout / "env" / "otto-setup.sh")
                (checkout / "pip.py").write_text(FAKE_PIP)
                pin(checkout, commit)

            def setup(checkout: Path, *args):
                return subprocess.run(["bash", str(checkout / "env" / "otto-setup.sh"), *args],
                                      cwd=checkout, env=env, capture_output=True, text=True, timeout=120)

            first = setup(owner, "--python", python)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(installed(shared), PIN)

            # A checkout whose pin already matches is a no-op, not a refusal.
            pin(stale, PIN)
            noop = setup(stale, "--python", python)
            self.assertEqual(noop.returncode, 0, noop.stderr)
            self.assertEqual(installed(shared), PIN)

            # The stale checkout's older pin must not move the shared venv.
            pin(stale, OLD)
            refused = setup(stale, "--python", python)
            self.assertNotEqual(refused.returncode, 0, refused.stdout)
            self.assertIn("refusing to re-pin", refused.stderr)
            self.assertIn("--allow-repin", refused.stderr)
            self.assertEqual(installed(shared), PIN)

            # A deliberate move still works, in either argument order.
            allowed = setup(stale, "--python", python, "--allow-repin")
            self.assertEqual(allowed.returncode, 0, allowed.stderr)
            self.assertEqual(installed(shared), OLD)

            # The workspace checkout that owns the venv converges back without the flag.
            converged = setup(owner)
            self.assertEqual(converged.returncode, 0, converged.stderr)
            self.assertEqual(installed(shared), PIN)
            self.assertEqual((shared / "installs").read_text(), f"{PIN}\n{PIN}\n{OLD}\n{PIN}\n")


if __name__ == "__main__":
    unittest.main()
