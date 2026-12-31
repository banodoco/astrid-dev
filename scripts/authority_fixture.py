"""Test double for the lane's live assignment, shared by the dispatcher test modules.

Production reads no permit file: `task_dispatch.pass_grant` derives the pass's in-memory grant from the
lane's verified assignment, and `task_dispatch.check_live` re-verifies it before every protected effect.
A dispatcher test that exercises what a pass does with a grant (queueing, claiming, proof, acceptance) does
not need GitHub, a board or an EC2 host, so it keeps writing the grant it wants as JSON and this fixture
serves it as the verified grant, with an admitted assignment tuple attached. The live check is a recorder
a test can make fail at a chosen moment. The assignment itself is proved in `test_lane_authority`.
"""
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch

import task_dispatch as d

AUTHORITY = dict(lane="test", board="banodoco/astrid-dev#1", release="19", principal="ec2:i-0123456789abcdef0",
                 session="test-orchestrator", generation=1, digest="a" * 64, brief_path="briefs/test.md",
                 main="b" * 40)


class Live:
    """What the fixture records and can refuse: every `check_live` call, and the failure the next one raises."""

    def __init__(self, source):
        self.source = source
        self.checks = []
        self.failure = None

    def path(self, args):
        """Where the grant under test is written: a path on the namespace a test passes straight to a function,
        or the value a legacy command line carries (the CLI drops it unread; only this fixture looks)."""
        for name in ("execute", "preflight", "permit"):
            if isinstance(getattr(args, name, None), Path):
                return getattr(args, name)
        argv = sys.argv
        for flag in ("--execute", "--preflight", "--permit"):
            if flag in argv and argv.index(flag) + 1 < len(argv) and not argv[argv.index(flag) + 1].startswith("--"):
                return Path(argv[argv.index(flag) + 1])
        return Path(self.source)

    def grant(self, args):
        if self.failure is not None:
            raise self.failure  # The real `pass_grant` verifies live, so a refusing assignment yields no grant.
        text = self.path(args).read_text()
        return dict(json.loads(text), authority=dict(AUTHORITY, digest=hashlib.sha256(text.encode()).hexdigest()))

    def local(self, args, permit):
        """The network-free check of a pass that waits: the grant it was admitted on is still the one served."""
        if self.grant(args)["authority"]["digest"] != permit["authority"]["digest"]:
            raise ValueError("the lane's assignment changed while this pass waited")

    def validate(self, permit, report):
        """`validate_grant` without the lane comparison, which a fixture lane name cannot satisfy: the session."""
        if permit.get("session") != report.get("session"):
            raise ValueError("need the lane's current approved assignment")
        d.permit_cards(permit)

    def verify(self, admitted, **kwargs):
        """`verify_live_authority` for a native taker: the same recorder and the same failure."""
        return self.check(None, dict(authority=admitted))

    def native(self, state_dir, row):
        """`_authorize_native` for an offer a test built without going through a launch: the same recorder."""
        return self.check(None, dict(authority=AUTHORITY))

    def check(self, args, permit, spec=None, *, lane=None, action=None):
        self.checks.append(dict(spec=spec, lane=lane, action=action))
        if action is not None:
            d.require_actions(permit, action)
        if self.failure is not None:
            raise self.failure
        return dict(stopped_plans=[])


def install(case, source):
    """Serve the grant JSON at `source` as the pass's verified grant for the length of `case`."""
    live = Live(source)
    for name, value in (("pass_grant", live.grant), ("check_live", live.check), ("check_local", live.local), ("verify_live_authority", live.verify), ("_authorize_native", live.native),
                        ("validate_grant", live.validate)):
        patcher = patch.object(d, name, value)
        patcher.start()
        case.addCleanup(patcher.stop)
    return live


def serve():
    """For a test that runs the real CLI in a child interpreter: serve the grant a legacy `--execute PATH` still
    names and refuse every live check once a file called `revoked` exists in the working directory."""
    live = Live(None)
    plain = live.check

    def check(args, permit, spec=None, *, lane=None, action=None):
        if Path("revoked").exists():
            raise d.AuthorityRefused("stop", "a RULING stops this lane")
        return plain(args, permit, spec, lane=lane, action=action)

    d.pass_grant, d.check_live, d.check_local, d.validate_grant = live.grant, check, live.local, live.validate
    d._authorize_native = live.native
    return live
