"""Offline tests for the blocked qualification entrypoint."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('generate_runpod.py')


class FailClosedTest(unittest.TestCase):
    def test_no_case_invokes_astrid_or_exposes_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            marker = path / 'invoked'
            fake = path / 'astrid'
            fake.write_text('#!/bin/sh\ntouch "$MARKER"\nexit 0\n')
            fake.chmod(0o755)
            env = dict(os.environ, PATH=tmp, MARKER=str(marker), RUNPOD_API_KEY='q23-secret-test-value')
            for args, has_key, expected in [
                (['--dry-run'], True, 0),
                ([], True, 2),
                (['--go'], False, 2),
                (['--go'], True, 2),
            ]:
                with self.subTest(args=args, has_key=has_key):
                    child_env = env.copy()
                    if not has_key:
                        child_env.pop('RUNPOD_API_KEY')
                    result = subprocess.run([sys.executable, str(SCRIPT), *args], env=child_env,
                                            text=True, capture_output=True, cwd=path)
                    self.assertEqual(expected, result.returncode)
                    self.assertNotIn('q23-secret-test-value', result.stdout + result.stderr)
                    self.assertFalse(marker.exists())
                    self.assertEqual({'astrid'}, {item.name for item in path.iterdir()})


if __name__ == '__main__':
    unittest.main()
