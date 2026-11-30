"""CLI coverage for locally running the PR planning gate."""
import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path

import astrid_dev
import checks


class CheckCommandTests(unittest.TestCase):
    def test_base_alone_runs_project_planning_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

            git("init", "-q")
            git("config", "user.name", "Test")
            git("config", "user.email", "test@example.com")
            git("commit", "--allow-empty", "-qm", "base")
            base = git("rev-parse", "HEAD")

            inputs = root / "plans/53-example/inputs.md"
            inputs.parent.mkdir(parents=True)
            inputs.write_text("""# Inputs

## Planning evidence

**Scope decision:** Accepted — Owner chose a bounded outcome in https://github.com/banodoco/astrid-dev/issues/99.
**Prior art:** https://github.com/banodoco/astrid-app/tree/main documents the existing behavior.
**Approach:** Reuse the established extension path instead of a new host.
**Challenge:** Reviewed — I asked another agent.
**Proof and limits:** Test the actual exported artifact at the intended size.
""")
            planning = next(item for item in checks.REGISTRY if item.id == "project-planning-evidence")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = astrid_dev.main(["check", "--base", base], root=root, registry=[planning])

            self.assertEqual(code, 1)
            self.assertIn("ERROR project-planning-evidence:", output.getvalue())


if __name__ == "__main__":
    unittest.main()
