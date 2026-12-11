import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class MergeWhenGreenTests(unittest.TestCase):
    def test_transient_api_failures_retry_without_merging_early(self):
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            calls = temp / "calls"
            state = temp / "state"
            gh = temp / "gh"
            gh.write_text(f"""#!{sys.executable}
import os
import sys
from pathlib import Path

state = Path({str(state)!r})
count = int(state.read_text()) if state.exists() else 0
state.write_text(str(count + 1))
with Path({str(calls)!r}).open("a") as log:
    log.write(" ".join(sys.argv[1:]) + "\\n")
if count in (0, 2):
    print("rate limited", file=sys.stderr)
    raise SystemExit(1)
args = sys.argv[2:]
if args[0].startswith("repos/example/project/pulls/7") and "-X" not in args:
    print("false")
    print("abc123")
elif args[0].startswith("repos/example/project/commits/abc123/check-runs"):
    print("1\\t0\\t")
elif args[:2] == ["-X", "PUT"]:
    print("merged abc123")
else:
    print("unexpected request: " + " ".join(sys.argv), file=sys.stderr)
    raise SystemExit(2)
""")
            gh.chmod(0o755)
            sleep = temp / "sleep"
            sleep.write_text("#!/bin/sh\nexit 0\n")
            sleep.chmod(0o755)
            env = os.environ.copy()
            env["PATH"] = f"{temp}:{env['PATH']}"
            try:
                result = subprocess.run(
                    [str(ROOT / "env" / "merge-when-green.sh"), "example/project", "7"],
                    capture_output=True,
                    text=True,
                    env=env,
                    timeout=5,
                    check=False,
                )
            except subprocess.TimeoutExpired as exc:
                self.fail(f"timed out: stdout={exc.stdout!r} stderr={exc.stderr!r} calls={calls.read_text()}")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("merged abc123", result.stdout)
            request_log = calls.read_text()
            self.assertEqual(request_log.count("pulls/7 --jq"), 3)
            self.assertEqual(request_log.count("commits/abc123/check-runs"), 2)
            self.assertEqual(request_log.count("-X PUT"), 1)
            self.assertNotIn("commits/rate", request_log)


if __name__ == "__main__":
    unittest.main()
