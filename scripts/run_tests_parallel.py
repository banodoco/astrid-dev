"""Run `python3 -m unittest discover -s scripts -p "test_*.py"` split across processes.

Discovery is unittest's own, so the same tests run with the same import path;
only the wall time changes. Test ids are dealt round-robin to N shards
(TEST_SHARDS, default: CPU count), and each shard runs in its own process.
Exit status is nonzero if discovery or any shard fails.
"""
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START = "scripts"
PATTERN = "test_*.py"
SHARD = ("import sys, unittest; sys.path.insert(0, {start!r}); "
         "unittest.main(module=None, argv=['unittest', *sys.argv[1:]])")


def _ids(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from _ids(test)
        else:
            yield test


def main():
    os.chdir(ROOT)
    shards = max(1, int(os.environ.get("TEST_SHARDS") or os.cpu_count() or 1))
    suite = unittest.defaultTestLoader.discover(START, pattern=PATTERN)
    tests = list(_ids(suite))
    broken = [test for test in tests if test.__class__.__module__ == "unittest.loader"]
    if broken:
        # Import or discovery failures: run them in-process so the error shows as unittest prints it.
        unittest.TextTestRunner(verbosity=1).run(unittest.TestSuite(broken))
        return 1
    ids = [test.id() for test in tests]
    groups = [ids[index::shards] for index in range(shards)]
    command = SHARD.format(start=str(ROOT / START))
    started = time.monotonic()
    running = [(index, subprocess.Popen([sys.executable, "-c", command, *group], cwd=ROOT,
                                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
               for index, group in enumerate(groups) if group]
    failed = 0
    for index, process in running:
        output, _ = process.communicate()
        status = "ok" if process.returncode == 0 else f"FAILED (exit {process.returncode})"
        print(f"=== shard {index + 1}/{shards}: {len(groups[index])} tests, {status}")
        print(output if process.returncode else "\n".join(output.rstrip().splitlines()[-3:]))
        failed += process.returncode != 0
    print(f"=== {len(ids)} tests in {len(running)} shards, {time.monotonic() - started:.0f}s; "
          f"{'all passed' if not failed else f'{failed} shard(s) failed'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
