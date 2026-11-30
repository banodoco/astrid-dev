#!/usr/bin/env python3
"""Fail-closed preparation for Release 16 qualification row 2e.

The current Agent does not expose an account-wide pod census via astrid
machines. No paid or provider operation can be safely performed by this file.
"""
import argparse
import os
import sys


PLAN = """BLOCKED: the current Agent's `astrid machines --json` is a local lease
journal, not an account-wide pod census. It cannot establish that foreign pods
are absent, or verify the post-release account census. Generation also needs a
separate paid machine claim; the Release 15 generate flags are no longer valid.
No run is implemented. See scripts/qualification/generate_runpod.md.

At the freeze, after this blocker is resolved and the wrapper is implemented:
  astrid generate defaults --json
  astrid generate image --help
  astrid machines --json  # local lease journal only, NOT an account census
  astrid machines claim ... --consent paid  # requires a separately verified census
  astrid generate image ... --entry z-image --placement runpod --json
  astrid machines release <owned-machine-id> --json
  # independently verify a complete account census and record the receipt
These are illustrative steps, not executable commands or authorization.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--go', action='store_true', help='Required for any future paid run; currently blocked.')
    parser.add_argument('--dry-run', action='store_true', help='Print the offline, non-executable plan.')
    args = parser.parse_args()
    if args.dry_run:
        print(PLAN)
        return 0
    if not args.go:
        print('Refused: --go is required; the run is also blocked.', file=sys.stderr)
        return 2
    if not os.environ.get('RUNPOD_API_KEY'):
        print('Refused: RUNPOD_API_KEY is required; the run is also blocked.', file=sys.stderr)
        return 2
    print(PLAN, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main())
