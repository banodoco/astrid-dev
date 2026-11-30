from pathlib import Path
import subprocess


import contextlib
import io
import tempfile
import unittest
from unittest.mock import patch


class _CaptureOutput:
    def __init__(self):
        self.output = io.StringIO()

    def write(self, value):
        return self.output.write(value)

    def flush(self):
        return self.output.flush()

    def readouterr(self):
        captured = self.output.getvalue()
        self.output = io.StringIO()
        return type("CapturedOutput", (), {"out": captured, "err": ""})()


def parametrize(names, values):
    names = [name.strip() for name in names.split(",")] if isinstance(names, str) else list(names)
    def decorate(test):
        def run_cases(self):
            for value in values:
                arguments = value if isinstance(value, tuple) else (value,)
                self.tearDown()
                self.setUp()
                with self.subTest(**dict(zip(names, arguments))):
                    test(self, *arguments)
        run_cases.__name__ = test.__name__
        run_cases.__doc__ = test.__doc__
        return run_cases
    return decorate


class _TestCase(unittest.TestCase):
    def setUp(self):
        global tmp_path, capsys
        self._temporary_directory = tempfile.TemporaryDirectory()
        tmp_path = Path(self._temporary_directory.name)
        capsys = _CaptureOutput()
        self._stdout_redirect = contextlib.redirect_stdout(capsys)
        self._stdout_redirect.__enter__()

    def tearDown(self):
        self._stdout_redirect.__exit__(None, None, None)
        self._temporary_directory.cleanup()



from run_prepare import Probe, release_membership, run, scopes


BRANCH_OID = 'a' * 40
REVIEW_SOURCE = '[critique](./evidence/critique.md)'


def git(root, *args):
    return subprocess.run(['git', *args], cwd=root, check=True, capture_output=True, text=True).stdout.strip()


def fixture(tmp_path):
    git(tmp_path, 'init', '-b', 'main')
    git(tmp_path, 'config', 'user.email', 'test@example.invalid')
    git(tmp_path, 'config', 'user.name', 'Test')
    folder = tmp_path / 'plans/123-example'
    folder.mkdir(parents=True)
    (folder / 'plan.md').write_text('**Status:** queued\n')
    (folder / 'inputs.md').write_text('**Challenge:** Pending\n\n## Owner decisions\n\n- D1 — question\n\n## Source identities\n')
    (folder / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| A | N | - | App `src/a.ts` |\n')
    git(tmp_path, 'add', '.')
    git(tmp_path, 'commit', '-m', 'plan')
    git(tmp_path, 'update-ref', 'refs/remotes/origin/main', 'HEAD')
    return folder




































































def ready_plan(tmp_path, scope, references=''):
    folder = fixture(tmp_path)
    (folder / 'tasks.md').write_text(f'| Task | Scope | Route |\n| --- | --- | --- |\n| A | {scope} | N |\n')
    (folder / 'inputs.md').write_text(
        f'**Challenge:** Reviewed — an independent advisor completed the review. {REVIEW_SOURCE}\n\n'
        '## Owner decisions\n\nNone\n\n## References\n\n' + references
    )
    releases = tmp_path / 'releases'
    releases.mkdir()
    release = releases / '17.md'
    release.write_text('# Release 17 — Test\n\n**Release:** 17\n**State:** Draft\n\n'
                       '## Included plans\n\n- [Plan 123](../plans/123-example/plan.md) — Test.\n')
    git(tmp_path, 'add', '.')
    git(tmp_path, 'commit', '-m', 'ready')
    git(tmp_path, 'update-ref', 'refs/remotes/origin/main', 'HEAD')
    git(tmp_path, 'remote', 'add', 'origin', 'git@github.com:owned/astrid-dev.git')
    return folder, release














class RecordingRemote(Probe):
    planning_repository = 'owned/astrid-dev'

    def __init__(self, root):
        self.live_main = git(root, 'rev-parse', 'HEAD')
        self.urls = []

    def git(self, cwd, *args):
        if args[0] != 'ls-remote':
            return super().git(cwd, *args)
        self.urls.append(args[2])
        refs = (f'{self.live_main}\trefs/heads/main\n' if args[-1] == 'refs/heads/main'
                else f'{self.live_main}\trefs/heads/release/17/main\n')
        return subprocess.CompletedProcess(args, 0, refs, '')

class TestRunCases(_TestCase):
    def test_check_start_requires_origin_matching_workspace_identity_override(self):
        from astrid_dev import main

        folder = fixture(tmp_path)
        fields = ("Go", "Covers", "Plan SHA", "Accountable", "Workers",
                  "Release and landing", "May do alone", "Needs the owner",
                  "Advisor", "Check-ins")
        (folder / 'inputs.md').write_text(
            '**Run start:** Accepted by owner.\n' +
            ''.join(f'- **{label}:** approved value\n' for label in fields),
            encoding='utf-8',
        )
        git(tmp_path, 'add', '.')
        git(tmp_path, 'commit', '-m', 'authorize run')
        git(tmp_path, 'update-ref', 'refs/remotes/origin/main', 'HEAD')
        git(tmp_path, 'remote', 'add', 'origin', 'https://github.com/other-owner/workspace-dev.git')
        with patch.dict('os.environ', {'ASTRID_DEV_REPOSITORY': 'other-owner/workspace-dev'}):
            self.assertEqual(main(['run', 'check-start', '123'], root=tmp_path), 0)
            self.assertIn('Selected Run start structure passes', capsys.readouterr().out)
            git(tmp_path, 'remote', 'set-url', 'origin', 'https://github.com/other-owner/donor.git')
            self.assertEqual(main(['run', 'check-start', '123'], root=tmp_path), 1)
            self.assertIn('origin does not match other-owner/workspace-dev', capsys.readouterr().out)

    def test_scope_expansion_and_uncertainty(self):
        found, unknown = scopes('| Task | Scope |\n| --- | --- |\n| A | pack `a/{b,c}.ts`, `$FX/x`, `src/a.ts:fn` |')
        assert found == [('A', 'a/b.ts'), ('A', 'a/c.ts'), ('A', 'src/a.ts')]
        assert unknown == ['A: $FX/x']
    @parametrize('scope', ['pack `element.yaml` `sourceClosureSha256` regenerate each `element.yaml` `sourceClosureSha256` with the existing tool', 'pack update each `element.yaml`'])
    def test_repeated_root_manifest_is_unchecked_not_counted_as_concrete_path(self, scope):
        found, unknown = scopes(f'| Task | Scope |\n| --- | --- |\n| APD-3 | {scope} |')
        assert not any(path == 'element.yaml' for _, path in found)
        assert any(item.startswith('APD-3:') for item in unknown)
        assert any('element.yaml' in item for item in unknown)
    def test_release_membership_matches_zero_padded_plan_row(self):
        text = ('# Release 17 — Test\n\n**Release:** 17\n**State:** Draft\n\n'
            '## Included plans\n\n- [Plan 04](../plans/04-installer-consent/plan.md) — Consent.\n')
        assert release_membership(text, '17', 4, '04-installer-consent') == ('Draft', False)
    @parametrize('scope', ['App `src/a.ts`; regenerate each `element.yaml` sourceClosureSha256', 'App `src/a.ts`; shared timing code for the player-aligned contract'])
    def test_unspecified_scope_prose_is_reported_as_unchecked(self, scope):
        fixture(tmp_path)
        tasks = tmp_path / 'plans/123-example/tasks.md'
        tasks.write_text(f'| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| A | N | - | {scope} |\n')
        assert run(tmp_path, 123) == 1
        assert 'WARNING: scope not checkable: A:' in capsys.readouterr().out
    def test_blockers_are_reported_and_no_files_changed(self):
        fixture(tmp_path)
        before = git(tmp_path, 'status', '--porcelain')
        assert run(tmp_path, 123) == 1
        out = capsys.readouterr().out
        assert 'owner decision open or ambiguous: D1' in out
        assert 'Challenge pending' in out
        assert 'no unpublished release placement' in out
        assert 'remote identity unavailable' in out
        assert git(tmp_path, 'status', '--porcelain') == before
    def test_missing_and_unmerged_plan(self):
        folder = fixture(tmp_path)
        assert run(tmp_path, 99) == 1
        (folder / 'plan.md').write_text('changed')
        assert run(tmp_path, 123) == 1
        assert 'plan records differ' in capsys.readouterr().out
    def test_zero_padded_plan_number_matches_numeric_id(self):
        folder = fixture(tmp_path)
        padded = folder.with_name('001-installer-consent')
        folder.rename(padded)
        other = tmp_path / 'plans/10-unrelated'
        other.mkdir()
        (other / 'plan.md').write_text('unrelated')
        # Inject a missing record to prove the padded folder was selected.
        (padded / 'tasks.md').unlink()
        assert run(tmp_path, 1) == 1
        out = capsys.readouterr().out
        assert 'expected one plan 1' not in out
        assert 'cannot read plan records' in out
    def test_zero_padded_and_unpadded_duplicates_remain_ambiguous(self):
        folder = fixture(tmp_path)
        padded = folder.with_name('0123-duplicate')
        padded.mkdir()
        (padded / 'plan.md').write_text('duplicate')
        assert run(tmp_path, 123) == 1
        assert 'expected one plan 123, found 2' in capsys.readouterr().out
    def test_live_probes_report_missing_landing(self):
        folder = fixture(tmp_path)
        (folder / 'inputs.md').write_text(f'**Challenge:** Reviewed — independent review completed. {REVIEW_SOURCE}\n\n## Owner decisions\n\n- D1 — yes. **Decided 1 January 2026:** yes.\n')
        releases = tmp_path / 'releases'
        releases.mkdir()
        (releases / '17.md').write_text('# Release 17 — Test\n\n**Release:** 17\n**State:** Draft\n\n## Included plans\n\n- [Plan 123](../plans/123-example/plan.md) — Test.\n')
        # A reference supplies the remote identity without relying on a donor as a base.
        with (folder / 'inputs.md').open('a') as f:
            f.write('\nhttps://github.com/example/astrid-app/tree/main/src/a.ts\n')
        class Fake(Probe):
            def git(self, root, *args):
                if args[0] == 'ls-remote':
                    return subprocess.CompletedProcess(args, 0, f'{BRANCH_OID}\trefs/heads/main\n{BRANCH_OID}\trefs/heads/release/16/main\n', '')
                return super().git(root, *args)
        assert run(tmp_path, 123, probe=Fake()) == 1
        out = capsys.readouterr().out
        assert 'required landing release/17/main missing' in out
        assert 'plan branches are to be created' in out
    def test_unreachable_remote_is_a_blocker(self):
        folder = fixture(tmp_path)
        with (folder / 'inputs.md').open('a') as f:
            f.write('\nhttps://github.com/example/astrid-app/tree/main/src/a.ts\n')
        class Offline(Probe):
            def git(self, root, *args):
                if args[0] == 'ls-remote':
                    return subprocess.CompletedProcess(args, 1, '', 'offline')
                return super().git(root, *args)
        assert run(tmp_path, 123, probe=Offline()) == 1
        assert 'astrid-app: remote unreachable or uncheckable' in capsys.readouterr().out
    def test_decision_ambiguity_is_not_silently_accepted(self):
        folder = fixture(tmp_path)
        (folder / 'inputs.md').write_text('**Challenge:** Partial — no independent review yet.\n\n## Owner decisions\n\nThe decisions are not in a recognized format.\n')
        assert run(tmp_path, 123) == 1
        out = capsys.readouterr().out
        assert 'owner decisions cannot be parsed' in out
        assert 'Challenge pending' in out
    def test_ready_plan_reports_local_scope_history(self):
        root = tmp_path / 'dev'
        root.mkdir()
        folder = fixture(root)
        app = tmp_path / 'astrid-app'
        app.mkdir()
        git(app, 'init', '-b', 'main')
        git(app, 'config', 'user.email', 'test@example.invalid')
        git(app, 'config', 'user.name', 'Test')
        git(app, 'remote', 'add', 'origin', 'https://github.com/example/astrid-app')
        (app / 'src').mkdir()
        (app / 'src/a.ts').write_text('before')
        git(app, 'add', '.')
        git(app, 'commit', '-m', 'source')
        source = git(app, 'rev-parse', 'HEAD')
        (app / 'src/a.ts').write_text('after')
        git(app, 'commit', '-am', 'change')
        (folder / 'inputs.md').write_text(f'''**Challenge:** Reviewed — independent review completed. {REVIEW_SOURCE}

## Owner decisions

- D1 — yes. **Decided 1 January 2026:** yes.

## Source identities

| Repository / ref | Exact commit | Role |
| --- | --- | --- |
| astrid-app main | `{source}` | donor |

https://github.com/example/astrid-app/tree/main/src/a.ts
''')
        releases = root / 'releases'
        releases.mkdir()
        (releases / '17.md').write_text('# Release 17 — Test\n\n**Release:** 17\n**State:** Draft\n\n## Included plans\n\n- [Plan 123](../plans/123-example/plan.md) — Test.\n')
        git(root, 'add', '.')
        git(root, 'commit', '-m', 'ready')
        git(root, 'update-ref', 'refs/remotes/origin/main', 'HEAD')
        git(root, 'remote', 'add', 'origin', 'https://github.com/example/astrid-dev')
        class Reachable(Probe):
            planning_repository = 'example/astrid-dev'

            def git(self, cwd, *args):
                if args[0] == 'ls-remote':
                    if args[-1] == 'refs/heads/main':
                        return subprocess.CompletedProcess(args, 0, git(root, 'rev-parse', 'HEAD') + '\trefs/heads/main\n', '')
                    return subprocess.CompletedProcess(args, 0, f'{BRANCH_OID}\trefs/heads/release/17/main\n', '')
                return super().git(cwd, *args)
        assert run(root, 123, probe=Reachable()) == 0
        out = capsys.readouterr().out
        assert 'landing release/17/main exists' in out
        assert '1 commits since' in out
        assert 'change' in out
    @parametrize(('heads', 'expected', 'missing'), [(['main'], 'poms_packs: landing main exists', False), (['other'], 'poms_packs: required landing main missing', True), (['main', 'release/16/main'], 'poms_packs: required landing release/17/main missing', True), (['main', 'release/16/plan-123'], 'poms_packs: landing main exists', False), (['main', 'release/17/main'], 'poms_packs: landing release/17/main exists', False)])
    def test_pack_landing_rules(self, heads, expected, missing):
        folder = fixture(tmp_path)
        (folder / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| A | N | - | pack `astrid_video/a.py` |\n')
        (folder / 'inputs.md').write_text(f'**Challenge:** Reviewed — independent review completed. {REVIEW_SOURCE}\n\n## Owner decisions\n\n- D1 — yes. **Decided 1 January 2026:** yes.\n\nhttps://github.com/example/poms_packs/tree/main/astrid_video/a.py\n')
        releases = tmp_path / 'releases'
        releases.mkdir()
        (releases / '17.md').write_text('# Release 17 — Test\n\n**Release:** 17\n**State:** Draft\n\n## Included plans\n\n- [Plan 123](../plans/123-example/plan.md) — Test.\n')
        git(tmp_path, 'add', '.')
        git(tmp_path, 'commit', '-m', 'ready')
        git(tmp_path, 'update-ref', 'refs/remotes/origin/main', 'HEAD')
        git(tmp_path, 'remote', 'add', 'origin', 'https://github.com/example/astrid-dev')
        class Reachable(Probe):
            planning_repository = 'example/astrid-dev'

            def git(self, cwd, *args):
                if args[0] == 'ls-remote':
                    if args[-1] == 'refs/heads/main':
                        return subprocess.CompletedProcess(args, 0, git(tmp_path, 'rev-parse', 'HEAD') + '\trefs/heads/main\n', '')
                    return subprocess.CompletedProcess(args, 0, ''.join(f'{BRANCH_OID}\trefs/heads/{head}\n' for head in heads), '')
                return super().git(cwd, *args)
        assert run(tmp_path, 123, probe=Reachable()) == int(missing)
        out = capsys.readouterr().out
        assert expected in out
        if not any(head.startswith('release/') and head.endswith('/main') for head in heads):
            assert 'no release branches advertised' in out
            assert 'release pins the shipped commit' in out
    def test_no_placement_reports_pack_has_no_release_branches(self):
        folder = fixture(tmp_path)
        (folder / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| A | N | - | pack `astrid_video/a.py` |\n')
        with (folder / 'inputs.md').open('a') as f:
            f.write('\nhttps://github.com/example/poms_packs/tree/main/astrid_video/a.py\n')
        class Reachable(Probe):
            def git(self, cwd, *args):
                if args[0] == 'ls-remote':
                    return subprocess.CompletedProcess(args, 0, f'{BRANCH_OID}\trefs/heads/main\n', '')
                return super().git(cwd, *args)
        assert run(tmp_path, 123, probe=Reachable()) == 1
        assert 'poms_packs: no release branches advertised' in capsys.readouterr().out
    def test_route_must_be_exact_header_not_prose(self):
        folder = fixture(tmp_path)
        (folder / 'plan.md').write_text('**Status:** queued\n\n## Notes\nRun route: astrid-dev-only\n')
        assert run(tmp_path, 123) == 1
        assert 'no unpublished release placement' in capsys.readouterr().out
        (folder / 'plan.md').write_text('**Status:** queued\n**Run route:** astrid-dev-only\n')
        run(tmp_path, 123)
        out = capsys.readouterr().out
        assert 'Run route: astrid-dev-only' in out
        assert 'no unpublished release placement' not in out
    def test_unrecognized_challenge_blocks(self):
        folder = fixture(tmp_path)
        (folder / 'inputs.md').write_text('**Challenge:** Awaiting independent review\n\n## Owner decisions\n\nNone\n')
        assert run(tmp_path, 123) == 1
        assert 'Challenge pending or not established' in capsys.readouterr().out
    def test_worktree_only_release_is_provisional(self):
        fixture(tmp_path)
        releases = tmp_path / 'releases'
        releases.mkdir()
        (releases / '17.md').write_text('# Release 17 — Test\n\n**Release:** 17\n**State:** Draft\n\n## Included plans\n\n- [Plan 123](../plans/123-example/plan.md) — Test.\n')
        assert run(tmp_path, 123) == 1
        assert 'working-tree placement is provisional' in capsys.readouterr().out
    def test_ambiguous_release_state_and_identity_block(self):
        fixture(tmp_path)
        releases = tmp_path / 'releases'
        releases.mkdir()
        (releases / '17.md').write_text('# Release 17 — Test\n\n**Release:** 17\n**State:** Unknown\n\n## Included plans\n\n- [Plan 123](../plans/123-other/plan.md) — Test.\n')
        assert run(tmp_path, 123) == 1
        assert 'release placement or plan identity is ambiguous' in capsys.readouterr().out
    def test_ambiguous_repository_and_root_file_are_reported(self):
        folder = fixture(tmp_path)
        (folder / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| A | N | - | App and astrid-runtime `src/x.py`, `README.md` |\n')
        assert run(tmp_path, 123) == 1
        out = capsys.readouterr().out
        assert 'scope repository uncheckable: A: src/x.py' in out
        assert 'scope repository uncheckable: A: README.md' in out
    def test_queued_lane_member_overlap_is_reported(self):
        fixture(tmp_path)
        other = tmp_path / 'plans/124-other'
        other.mkdir()
        (other / 'plan.md').write_text('**Project:** Other\n**Goal:** Test\n**Status:** queued\n**Owner:** Test\n**Estimate:** 1 day\n**Waiting on:** None\n')
        (other / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| B | N | - | App `src/a.ts` |\n')
        briefs = tmp_path / 'releases/17/briefs'
        briefs.mkdir(parents=True)
        (briefs / 'lane.md').write_text('''# Lane

**Lane:** sample
**Releases:** 17
**State:** running
**Go:** given
**Orchestrator:** test
**Reviewer:** test
**Board:** test

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [Plan 124](../../../plans/124-other/plan.md) | 17 | queued | test |
''')
        run(tmp_path, 123)
        out = capsys.readouterr().out
        assert 'possible overlap 124-other' in out
        assert 'lane releases/17/briefs/lane.md includes overlapping' in out
    def test_selected_plan_in_active_lane_is_a_blocker(self):
        fixture(tmp_path)
        briefs = tmp_path / 'releases/17/briefs'
        briefs.mkdir(parents=True)
        (briefs / 'lane.md').write_text('''# Lane

**Lane:** sample
**Releases:** 17
**State:** running
**Go:** given
**Orchestrator:** test
**Reviewer:** test
**Board:** test

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [Plan 123](../../../plans/123-example/plan.md) | 17 | queued | test |
''')
        assert run(tmp_path, 123) == 1
        assert 'selected plan already belongs to active lane releases/17/briefs/lane.md' in capsys.readouterr().out
    def test_live_main_lane_blocks_plan_from_older_checkout(self):
        ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        before = git(tmp_path, 'rev-parse', 'HEAD')
        lane = tmp_path / 'releases/17/briefs/lane.md'
        lane.parent.mkdir(parents=True)
        lane.write_text('''# Lane

**Lane:** sample
**Releases:** 17
**State:** running
**Go:** given
**Orchestrator:** test
**Reviewer:** test
**Board:** test

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [Plan 123](../../../plans/123-example/plan.md) | 17 | queued | test |
''')
        git(tmp_path, 'add', '.')
        git(tmp_path, 'commit', '-m', 'add running lane')
        live_main = git(tmp_path, 'rev-parse', 'HEAD')
        git(tmp_path, 'update-ref', 'refs/remotes/origin/main', live_main)
        git(tmp_path, 'checkout', '--detach', before)
        probe = RecordingRemote(tmp_path)
        probe.live_main = live_main

        assert run(tmp_path, 123, probe=probe) == 1
        assert 'selected plan already belongs to active lane releases/17/briefs/lane.md' in capsys.readouterr().out
    def test_live_main_active_plan_and_lane_are_in_overlap_diagnostics(self):
        ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        before = git(tmp_path, 'rev-parse', 'HEAD')
        other = tmp_path / 'plans/124-other'
        other.mkdir(parents=True)
        (other / 'plan.md').write_text('**Project:** Other\n**Goal:** Test\n**Status:** queued\n**Owner:** Test\n**Estimate:** 1 day\n**Waiting on:** None\n')
        (other / 'tasks.md').write_text('| Task | Scope | Route |\n| --- | --- | --- |\n| B | App `src/a.ts` | N |\n')
        lane = tmp_path / 'releases/17/briefs/lane.md'
        lane.parent.mkdir(parents=True)
        lane.write_text('''# Lane

**Lane:** sample
**Releases:** 17
**State:** running
**Go:** given
**Orchestrator:** test
**Reviewer:** test
**Board:** test

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [Plan 124](../../../plans/124-other/plan.md) | 17 | queued | test |
''')
        git(tmp_path, 'add', '.')
        git(tmp_path, 'commit', '-m', 'add active plan and lane')
        live_main = git(tmp_path, 'rev-parse', 'HEAD')
        git(tmp_path, 'update-ref', 'refs/remotes/origin/main', live_main)
        git(tmp_path, 'checkout', '--detach', before)
        probe = RecordingRemote(tmp_path)
        probe.live_main = live_main

        assert run(tmp_path, 123, probe=probe) == 0
        out = capsys.readouterr().out
        assert 'possible overlap 124-other B: src/a.ts / src/a.ts' in out, out
        assert 'lane releases/17/briefs/lane.md includes overlapping [Plan 124]' in out, out
    def test_live_main_updates_to_existing_plan_and_lane_survive_stale_checkout(self):
        ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        other = tmp_path / 'plans/124-other'
        other.mkdir(parents=True)
        other_plan = other / 'plan.md'
        other_plan.write_text('**Project:** Other\n**Goal:** Test\n**Status:** queued\n**Owner:** Test\n**Estimate:** 1 day\n**Waiting on:** None\n')
        (other / 'tasks.md').write_text('| Task | Scope | Route |\n| --- | --- | --- |\n| B | App `src/a.ts` | N |\n')
        lane = tmp_path / 'releases/17/briefs/lane.md'
        lane.parent.mkdir(parents=True)
        lane.write_text('''# Lane

**Lane:** sample
**Releases:** 17
**State:** done
**Go:** given
**Orchestrator:** test
**Reviewer:** test
**Board:** test

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [Plan 124](../../../plans/124-other/plan.md) | 17 | queued | test |
''')
        git(tmp_path, 'add', '.')
        git(tmp_path, 'commit', '-m', 'record inactive plan and lane')
        before = git(tmp_path, 'rev-parse', 'HEAD')

        other_plan.write_text('**Project:** Other\n**Goal:** Test\n**Status:** active\n**Owner:** Test\n**Estimate:** 1 day\n**Waiting on:** None\n')
        lane.write_text(lane.read_text().replace('**State:** done', '**State:** running'))
        git(tmp_path, 'add', '.')
        git(tmp_path, 'commit', '-m', 'activate existing plan and lane')
        live_main = git(tmp_path, 'rev-parse', 'HEAD')
        git(tmp_path, 'update-ref', 'refs/remotes/origin/main', live_main)
        git(tmp_path, 'checkout', '--detach', before)
        probe = RecordingRemote(tmp_path)
        probe.live_main = live_main

        assert run(tmp_path, 123, probe=probe) == 0
        out = capsys.readouterr().out
        assert 'possible overlap 124-other B: src/a.ts / src/a.ts' in out
        assert 'lane releases/17/briefs/lane.md includes overlapping [Plan 124]' in out
    def test_live_main_active_plan_tasks_survive_local_task_deletion(self):
        ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        other = tmp_path / 'plans/124-other'
        other.mkdir(parents=True)
        (other / 'plan.md').write_text('**Project:** Other\n**Goal:** Test\n**Status:** active\n**Owner:** Test\n**Estimate:** 1 day\n**Waiting on:** None\n')
        tasks = other / 'tasks.md'
        tasks.write_text('| Task | Scope | Route |\n| --- | --- | --- |\n| B | App `src/a.ts` | N |\n')
        git(tmp_path, 'add', '.')
        git(tmp_path, 'commit', '-m', 'add active plan and tasks')
        git(tmp_path, 'update-ref', 'refs/remotes/origin/main', 'HEAD')
        tasks.unlink()

        assert run(tmp_path, 123, probe=RecordingRemote(tmp_path)) == 0
        assert 'possible overlap 124-other B: src/a.ts / src/a.ts' in capsys.readouterr().out
    def test_lane_main_source_failures_block_readiness(self):
        ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        lane = tmp_path / 'releases/17/briefs/lane.md'
        lane.parent.mkdir(parents=True)
        lane.write_text('''# Lane

**Lane:** sample
**Releases:** 17
**State:** running
**Go:** given
**Orchestrator:** test
**Reviewer:** test
**Board:** test

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [Plan 123](../../../plans/123-example/plan.md) | 17 | queued | test |
''')
        git(tmp_path, 'add', '.')
        git(tmp_path, 'commit', '-m', 'add running lane')
        live_main = git(tmp_path, 'rev-parse', 'HEAD')
        git(tmp_path, 'update-ref', 'refs/remotes/origin/main', live_main)

        class LaneSourceFailure(RecordingRemote):
            failure = 'listing'

            def git(self, cwd, *args):
                if self.failure == 'listing' and args[0] == 'ls-tree' and args[-1] == 'releases':
                    return subprocess.CompletedProcess(args, 1, '', 'injected ls-tree failure')
                if self.failure == 'show' and args[0] == 'show' and args[-1].endswith('/briefs/lane.md'):
                    return subprocess.CompletedProcess(args, 1, '', 'injected show failure')
                return super().git(cwd, *args)

        for failure in ('listing', 'show'):
            probe = LaneSourceFailure(tmp_path)
            probe.live_main = live_main
            probe.failure = failure
            assert run(tmp_path, 123, probe=probe) == 1
            assert 'origin/main lane membership cannot be verified' in capsys.readouterr().out
    def test_dev_only_and_task_outcome_repository_context(self):
        folder = fixture(tmp_path)
        (folder / 'plan.md').write_text('**Status:** queued\n**Run route:** astrid-dev-only\n')
        (folder / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| ORS-3 Check | N | - | `scripts/records.py`, `agent/shared/run.md` |\n')
        run(tmp_path, 123)
        out = capsys.readouterr().out
        assert 'scope repository uncheckable' not in out
        assert 'astrid-dev: remote identity unavailable' in out
        (folder / 'plan.md').write_text('**Status:** queued\n')
        (folder / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| APD-3 The pack\'s models | N | - | every import under `astrid_video/shared` |\n')
        run(tmp_path, 123)
        out = capsys.readouterr().out
        assert 'scope repository uncheckable' not in out
        assert 'poms_packs: remote identity unavailable' in out
    def test_path_does_not_imply_app_and_marketing_is_explicit(self):
        folder = fixture(tmp_path)
        (folder / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| A | N | - | `src/app/campaign.ts` |\n| B | N | - | astrid-marketing `src/app/campaign.ts` |\n')
        run(tmp_path, 123)
        out = capsys.readouterr().out
        assert 'scope repository uncheckable: A: src/app/campaign.ts' in out
        assert 'astrid-marketing: remote identity unavailable' in out
        assert 'astrid-app: remote identity unavailable' not in out
    def test_wildcard_repository_is_probed_even_without_concrete_paths(self):
        folder = fixture(tmp_path)
        (folder / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| A | N | - | App `src/a.ts` |\n| B | N | - | astrid-runtime `services/*` |\n')
        with (folder / 'inputs.md').open('a') as f:
            f.write('\nhttps://github.com/example/astrid-app/tree/main/src/a.ts\nhttps://github.com/example/astrid-runtime/tree/main/services/x\n')
        class OfflineRuntime(Probe):
            def git(self, cwd, *args):
                if args[0] == 'ls-remote':
                    return subprocess.CompletedProcess(args, int('astrid-runtime' in args[2]), '', '')
                return super().git(cwd, *args)
        assert run(tmp_path, 123, probe=OfflineRuntime()) == 1
        out = capsys.readouterr().out
        assert 'scope not checkable: B: services/*' in out
        assert 'astrid-runtime: remote unreachable or uncheckable' in out
    def test_deleted_main_release_placement_is_reported(self):
        fixture(tmp_path)
        releases = tmp_path / 'releases'
        releases.mkdir()
        content = '# Release {n} — Test\n\n**Release:** {n}\n**State:** Draft\n\n## Included plans\n\n- [Plan 123](../plans/123-example/plan.md) — Test.\n'
        for n in (17, 18):
            (releases / f'{n}.md').write_text(content.format(n=n))
        git(tmp_path, 'add', '.')
        git(tmp_path, 'commit', '-m', 'placements')
        git(tmp_path, 'update-ref', 'refs/remotes/origin/main', 'HEAD')
        (releases / '18.md').unlink()
        assert run(tmp_path, 123) == 1
        assert 'releases/18.md: main contains plan placement but working-tree record is missing' in capsys.readouterr().out
    def test_self_review_does_not_complete_challenge(self):
        folder = fixture(tmp_path)
        (folder / 'inputs.md').write_text(f'**Challenge:** Reviewed — self-review only, independent critique still required. {REVIEW_SOURCE}\n\n## Owner decisions\n\nNone\n')
        assert run(tmp_path, 123) == 1
        assert 'Challenge status ambiguous' in capsys.readouterr().out
    def test_explicit_negation_of_independent_critic_is_rejected(self):
        folder = fixture(tmp_path)
        (folder / 'inputs.md').write_text(
            f'**Challenge:** Reviewed — no independent critic reviewed this plan. {REVIEW_SOURCE}\n\n'
        '## Owner decisions\n\nNone\n'
        )
        assert run(tmp_path, 123) == 1
        assert 'Challenge status ambiguous' in capsys.readouterr().out
    def test_scope_owner_precedes_title_and_all_named_remotes_are_probed(self):
        folder = fixture(tmp_path)
        (folder / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| B App migration | N | - | `astrid-runtime` `src/svc.py` |\n| C App and pack | N | - | App and astrid-runtime `src/shared.py` |\n')
        with (folder / 'inputs.md').open('a') as f:
            f.write('\nhttps://github.com/example/astrid-app/tree/main/src/x\nhttps://github.com/example/astrid-runtime/tree/main/src/x\n')
        class OfflineRuntime(Probe):
            def git(self, cwd, *args):
                if args[0] == 'ls-remote':
                    return subprocess.CompletedProcess(args, int('astrid-runtime' in args[2]), '', '')
                return super().git(cwd, *args)
        assert run(tmp_path, 123, probe=OfflineRuntime()) == 1
        out = capsys.readouterr().out
        assert 'astrid-runtime: remote unreachable or uncheckable' in out
        assert 'scope repository uncheckable: B App migration' not in out
        assert 'scope repository uncheckable: C App and pack' in out
    def test_actual_plan_110_scope_and_non_scope_expressions(self):
        folder = fixture(tmp_path)
        original = (Path(__file__).resolve().parent / 'fixtures/plan-110-tasks-at-run-start.txt').read_text()  # Plan 110's tasks.md as of its run start; the live file keeps changing
        (folder / 'tasks.md').write_text(original)
        run(tmp_path, 123)
        out = capsys.readouterr().out
        assert 'scope repository uncheckable: APD-2' not in out
        assert 'scope repository uncheckable: APD-8' not in out
        assert 'scope not checkable: APD-6 Public example, negative fixtures and tests in the pack: $APP' not in out
        assert 'scope repository uncheckable: APD-7 Collaboration film written from the docs and schema alone: effects.tsx' not in out
        assert 'scope repository uncheckable: APD-7 Collaboration film written from the docs and schema alone: capture.mjs' not in out
        assert 'scope not checkable: APD-6 Public example, negative fixtures and tests in the pack: $FX/passing-shapes/' in out
    @parametrize('replacement', ['# Release 18 — Test\n\n**Release:** 18\n**State:** Draft\n\n## Included plans\n\nNone yet\n', '# Release 18 — Test\n\n**Release:** 18\n**State:** Final\n\n## Included plans\n\n- [Plan 123](../plans/123-example/plan.md) — Test.\n'])
    def test_changed_main_release_cannot_hide_membership(self, replacement):
        fixture(tmp_path)
        releases = tmp_path / 'releases'
        releases.mkdir()
        for n in (17, 18):
            (releases / f'{n}.md').write_text(f'# Release {n} — Test\n\n**Release:** {n}\n**State:** Draft\n\n## Included plans\n\n- [Plan 123](../plans/123-example/plan.md) — Test.\n')
        git(tmp_path, 'add', '.')
        git(tmp_path, 'commit', '-m', 'placements')
        git(tmp_path, 'update-ref', 'refs/remotes/origin/main', 'HEAD')
        (releases / '18.md').write_text(replacement)
        assert run(tmp_path, 123) == 1
        assert 'releases/18.md: main contains plan placement but working-tree record differs' in capsys.readouterr().out
    @parametrize('challenge', ['Reviewed — the independent critique has not happened.', 'Reviewed — a review was discussed.\n\nThe independent critique is outstanding.', 'Reviewed — independent critique was not checked.', 'Reviewed — independent critique has not been completed.', 'Reviewed — independent critique was not independently checked.', 'Reviewed — independent critique has not yet been fully completed.', 'Reviewed — independent critique on 28 November 2026 was not independently checked.', 'Reviewed — independent review was completed.\n\nThe independent critique has not yet been fully completed.', 'Reviewed — independent review was completed, but the independent critique is "pending".', 'Reviewed — independent review was completed, but the independent critique is “Pending”.'])
    def test_outstanding_challenge_anywhere_in_field_blocks(self, challenge):
        folder = fixture(tmp_path)
        challenge = challenge.replace('Reviewed — ', f'Reviewed — {REVIEW_SOURCE} ', 1)
        (folder / 'inputs.md').write_text(f'**Challenge:** {challenge}\n\n## Owner decisions\n\nNone\n')
        assert run(tmp_path, 123) == 1
        assert 'Challenge status ambiguous' in capsys.readouterr().out
    def test_conflicting_full_repository_identities_block(self):
        folder = fixture(tmp_path)
        with (folder / 'inputs.md').open('a') as f:
            f.write('\nhttps://github.com/owned/astrid-app/tree/main/src/a\nhttps://github.com/donor/astrid-app/tree/main/src/a\n')
        assert run(tmp_path, 123) == 1
        out = capsys.readouterr().out
        assert 'astrid-app: conflicting remote identities' in out
        assert 'https://github.com/owned/astrid-app' in out
        assert 'https://github.com/donor/astrid-app' in out
    def test_reviewed_without_documented_independent_review_blocks(self):
        folder = fixture(tmp_path)
        (folder / 'inputs.md').write_text('**Challenge:** Reviewed — review scheduled.\n\n## Owner decisions\n\nNone\n')
        assert run(tmp_path, 123) == 1
        assert 'independent review not documented' in capsys.readouterr().out
    def test_explicit_partial_review_status_blocks(self):
        folder, _ = ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        inputs = folder / 'inputs.md'
        _, rest = inputs.read_text().split('\n', 1)
        inputs.write_text('**Challenge:** Reviewed — see [critique](./critique.md). Current status: Partial.\n' + rest)
        git(tmp_path, 'commit', '-am', 'declare partial critique status')
        assert run(tmp_path, 123, probe=RecordingRemote(tmp_path)) == 1
        assert 'Challenge status ambiguous' in capsys.readouterr().out
    def test_not_needed_review_with_substantive_reason_passes(self):
        folder, _ = ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        inputs = folder / 'inputs.md'
        _, rest = inputs.read_text().split('\n', 1)
        challenge = 'Not needed — no independent review is required for this spelling-only correction.'
        inputs.write_text(f'**Challenge:** {challenge}\n' + rest)
        git(tmp_path, 'commit', '-am', 'record reason review is not needed')
        assert run(tmp_path, 123, probe=RecordingRemote(tmp_path)) == 0
        assert f'INFO: Challenge: {challenge}' in capsys.readouterr().out
    @parametrize('reason', ['reason pending.', 'decision pending.', 'Partial because only one reviewer responded.'])
    def test_not_needed_with_pending_or_partial_reason_blocks(self, reason):
        folder, _ = ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        inputs = folder / 'inputs.md'
        _, rest = inputs.read_text().split('\n', 1)
        inputs.write_text(f'**Challenge:** Not needed — {reason}\n' + rest)
        git(tmp_path, 'commit', '-am', 'record unresolved not-needed reason')
        assert run(tmp_path, 123, probe=RecordingRemote(tmp_path)) == 1
        assert 'Challenge status ambiguous' in capsys.readouterr().out
    def test_actual_plan_111_completed_challenge_with_quoted_pending_is_accepted(self):
        folder, _ = ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        inputs = folder / 'inputs.md'
        _, rest = inputs.read_text().split('\n\n## Owner decisions\n', 1)
        inputs.write_text('''**Challenge:** Reviewed — [independent critique](https://github.com/banodoco/astrid-dev/issues/2120#issuecomment-7247716033) on 28 November 2026 checked the field contract, preflight and ORS-4 scope. Findings and dispositions:
- Detect actual open owner decisions and incomplete critique, not only the literal word "Pending"; show live state rather than asserting a historical snapshot.
''' + '\n\n## Owner decisions\n' + rest)
        git(tmp_path, 'commit', '-am', 'record completed independent critique')
        assert run(tmp_path, 123, probe=RecordingRemote(tmp_path)) == 0
        assert 'Challenge:' in capsys.readouterr().out
    @parametrize(('challenge', 'diagnostic'), [('Reviewed — independent review completed.', 'independent review not documented with a source link'), ('Reviewed — independent review completed. `https://example.invalid/review`', 'independent review not documented with a source link'), ('Not needed —', 'Not needed requires a reason'), ('Not needed — TBD.', 'Not needed requires a reason'), (f'Accepted — independent review completed. {REVIEW_SOURCE}', 'independent Challenge pending or not established')])
    def test_challenge_declaration_requires_a_source_link_or_reason(self, challenge, diagnostic):
        folder, _ = ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        inputs = folder / 'inputs.md'
        _, rest = inputs.read_text().split('\n', 1)
        inputs.write_text(f'**Challenge:** {challenge}\n' + rest)
        git(tmp_path, 'commit', '-am', 'record an incomplete Challenge declaration')
        assert run(tmp_path, 123, probe=RecordingRemote(tmp_path)) == 1
        assert diagnostic in capsys.readouterr().out
    @parametrize(('challenge', 'review_declared'), [(f'Reviewed — see {REVIEW_SOURCE}.', True), ('Reviewed — https://example.invalid/review', True), ('Not needed — This mechanical check adds no architecture.', False)])
    def test_challenge_reports_declaration_and_flags_review_provenance(self, challenge, review_declared):
        folder, _ = ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        inputs = folder / 'inputs.md'
        _, rest = inputs.read_text().split('\n', 1)
        inputs.write_text(f'**Challenge:** {challenge}\n' + rest)
        git(tmp_path, 'commit', '-am', 'record a Challenge declaration')
        assert run(tmp_path, 123, probe=RecordingRemote(tmp_path)) == 0
        out = capsys.readouterr().out
        assert f'INFO: Challenge: {challenge}' in out
        warning = 'WARNING: Challenge free-text review provenance and reviewed version need human verification'
        assert (warning in out) == review_declared
    def test_donor_only_reference_cannot_prove_target_reachability(self):
        ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/donor/astrid-app/tree/main/src/a.ts\n')
        remote = RecordingRemote(tmp_path)
        assert run(tmp_path, 123, probe=remote) == 1
        out = capsys.readouterr().out
        assert 'donor/astrid-app does not establish the target repository' in out
        assert remote.urls == ['git@github.com:owned/astrid-dev.git']
    def test_short_scope_with_no_origin_owner_has_only_provisional_remote(self):
        ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/donor/astrid-app/tree/main/src/a.ts\n')
        git(tmp_path, 'remote', 'set-url', 'origin', str(tmp_path / 'mirror'))
        assert run(tmp_path, 123, probe=RecordingRemote(tmp_path)) == 1
        out = capsys.readouterr().out
        assert 'donor/astrid-app cannot be confirmed as the target' in out
        assert '(provisional target)' in out
    def test_qualified_scope_in_reordered_table_selects_exact_remote(self):
        ready_plan(tmp_path, '`other-owner/astrid-app` `src/a.ts`',
                   'https://github.com/owned/astrid-app/tree/main/src/a.ts\n')
        remote = RecordingRemote(tmp_path)
        assert run(tmp_path, 123, probe=remote) == 0
        out = capsys.readouterr().out
        assert 'astrid-app: reachable at other-owner/astrid-app' in out
        assert remote.urls == ['git@github.com:owned/astrid-dev.git', 'https://github.com/other-owner/astrid-app']
    def test_fork_checkout_with_same_basename_cannot_supply_history(self):
        dev = tmp_path / 'dev'
        dev.mkdir()
        donor = tmp_path / 'astrid-app'
        donor.mkdir()
        git(donor, 'init', '-b', 'main')
        git(donor, 'config', 'user.email', 'test@example.invalid')
        git(donor, 'config', 'user.name', 'Test')
        git(donor, 'remote', 'add', 'origin', 'git@github.com:donor/astrid-app.git')
        git(donor, 'commit', '--allow-empty', '-m', 'donor history')
        sha = git(donor, 'rev-parse', 'HEAD')
        ready_plan(dev, 'App `src/a.ts`',
                   '## Source identities\n\n| Repository / ref | Exact commit | Role |\n'
               '| --- | --- | --- |\n'
               f'| astrid-app main | `{sha}` | recorded source |\n\n'
               'https://github.com/owned/astrid-app/tree/main/src/a.ts\n')
        remote = RecordingRemote(dev)
        assert run(dev, 123, probe=remote) == 0
        out = capsys.readouterr().out
        assert 'WARNING: astrid-app: scope history not checked (checkout origin identity does not match)' in out
        assert '0 commits since' not in out
    def test_live_main_placement_is_checked_even_if_tracking_ref_is_older(self):
        _, release = ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        newer = release.with_name('18.md')
        newer.write_text(release.read_text().replace('Release 17', 'Release 18').replace('Release:** 17', 'Release:** 18'))
        git(tmp_path, 'add', str(newer))
        git(tmp_path, 'commit', '-m', 'add another release placement')
        remote = RecordingRemote(tmp_path)
        newer.write_text(newer.read_text().split('- [Plan')[0] + 'None yet\n')
        assert run(tmp_path, 123, probe=remote) == 1
        out = capsys.readouterr().out
        assert 'Release 18: Draft placement on live main' in out
        assert 'releases/18.md: main contains plan placement but working-tree record differs' in out
        assert 'multiple unpublished release placements' in out
    @parametrize('included', ['- [Plan 123](../plans/123-example/plan.md)\n', 'None yet\n\n## Included plans\n\n- [Plan 123](../plans/123-example/plan.md) — Test.\n'])
    def test_malformed_second_release_membership_blocks(self, included):
        _, release = ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        malformed = release.with_name('18.md')
        malformed.write_text('# Release 18 — Test\n\n**Release:** 18\n**State:** Draft\n\n'
                         '## Included plans\n\n' + included)
        git(tmp_path, 'add', str(malformed))
        git(tmp_path, 'commit', '-m', 'malformed release placement')
        assert run(tmp_path, 123, probe=RecordingRemote(tmp_path)) == 1
        assert 'releases/18.md: release placement or plan identity is ambiguous' in capsys.readouterr().out
    def test_scope_exclusions_do_not_hide_later_writes(self):
        paths, unknown = scopes('''| Task | Scope |
| --- | --- |
| A | pack `old/a.py`; no `old/untouched.py`; new `new/b.py` (requires `$APP`) |
| B | `$APP` |
''')
        assert paths == [('A', 'old/a.py'), ('A', 'new/b.py')]
        assert unknown == ['B: $APP']
    @parametrize('review', ['the independent review will be completed after dispatch.', 'an independent critic was requested in [the issue](https://github.com/owned/astrid-dev/issues/1).', 'the plan will be reviewed independently after dispatch.'])
    def test_future_or_requested_challenge_cannot_pass(self, review):
        folder, _ = ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        inputs = folder / 'inputs.md'
        inputs.write_text(inputs.read_text().replace('an independent advisor completed the review.', review))
        git(tmp_path, 'commit', '-am', 'describe an unfinished review')
        assert run(tmp_path, 123, probe=RecordingRemote(tmp_path)) == 1
        assert 'BLOCKER: Challenge status ambiguous' in capsys.readouterr().out
    def test_unbulleted_owner_decision_blocks_alongside_dated_decision(self):
        folder, _ = ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')
        inputs = folder / 'inputs.md'
        inputs.write_text(inputs.read_text().replace('None', '- D1 — scope. **Decided 1 January 2026:** yes.\n\nD2 — Pending: choose the landing.'))
        git(tmp_path, 'commit', '-am', 'record one incomplete decision')
        assert run(tmp_path, 123, probe=RecordingRemote(tmp_path)) == 1
        assert 'BLOCKER: owner decision entry unrecognized: D2' in capsys.readouterr().out
    @parametrize('oid', ['bogus', 'a' * 41, 'z' * 40, '0' * 40])
    def test_malformed_branch_oid_cannot_prove_landing(self, oid):
        ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/owned/astrid-app\n')

        class Malformed(RecordingRemote):
            def git(self, cwd, *args):
                if args[0] == 'ls-remote' and args[-1] != 'refs/heads/main':
                    return subprocess.CompletedProcess(args, 0, f'{oid}\trefs/heads/release/17/main\n', '')
                return super().git(cwd, *args)

        assert run(tmp_path, 123, probe=Malformed(tmp_path)) == 1
        out = capsys.readouterr().out
        assert 'BLOCKER: astrid-app: remote unreachable or uncheckable' in out
        assert 'landing release/17/main exists' not in out
    def test_named_repository_with_uncheckable_path_is_still_probed(self):
        ready_plan(tmp_path, 'App `src/*`', 'https://github.com/owned/astrid-app\n')
        remote = RecordingRemote(tmp_path)
        assert run(tmp_path, 123, probe=remote) == 0
        out = capsys.readouterr().out
        assert 'WARNING: scope not checkable: A: src/*' in out
        assert 'astrid-app: landing release/17/main exists' in out
        assert 'https://github.com/owned/astrid-app' in remote.urls
    def test_fork_main_cannot_establish_plan_merge(self):
        ready_plan(tmp_path, 'App `src/a.ts`', 'https://github.com/donor/astrid-app\n')
        git(tmp_path, 'remote', 'set-url', 'origin', 'https://github.com/donor/astrid-dev')
        git(tmp_path, 'remote', 'add', 'upstream', 'https://github.com/banodoco/astrid-dev')
        remote = RecordingRemote(tmp_path)
        remote.planning_repository = Probe.planning_repository
        assert run(tmp_path, 123, probe=remote) == 1
        out = capsys.readouterr().out
        assert 'BLOCKER: astrid-dev origin does not match the planning repository' in out
        assert 'https://github.com/donor/astrid-dev' not in remote.urls
        assert 'plan records match live origin/main' not in out
    def test_prepare_uses_overridden_planning_identity_not_basename(self):
        folder, _ = ready_plan(tmp_path, "`owned/workspace-dev` `scripts/a.py`")
        (folder / "plan.md").write_text("**Status:** queued\n**Run route:** astrid-dev-only\n")
        git(tmp_path, "remote", "set-url", "origin", "https://github.com/owned/workspace-dev.git")
        git(tmp_path, "add", ".")
        git(tmp_path, "commit", "-m", "dev-only scope")
        git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
        remote = RecordingRemote(tmp_path)
        remote.planning_repository = None
        with patch.dict("os.environ", {"ASTRID_DEV_REPOSITORY": "owned/workspace-dev"}):
            self.assertEqual(run(tmp_path, 123, probe=remote), 0)
        out = capsys.readouterr().out
        self.assertIn("astrid-dev: reachable at owned/workspace-dev", out)
        self.assertNotIn("route conflicts with product repository scopes", out)
        self.assertIn("https://github.com/owned/workspace-dev.git", remote.urls)

    def test_defined_scope_alias_maps_to_history_in_the_named_repository(self):
        dev = tmp_path / 'dev'
        dev.mkdir()
        pack = tmp_path / 'poms_packs'
        pack.mkdir()
        git(pack, 'init', '-b', 'main')
        git(pack, 'config', 'user.email', 'test@example.invalid')
        git(pack, 'config', 'user.name', 'Test')
        git(pack, 'remote', 'add', 'origin', 'https://github.com/owned/poms_packs')
        git(pack, 'commit', '--allow-empty', '-m', 'recorded source')
        sha = git(pack, 'rev-parse', 'HEAD')
        examples = pack / 'astrid_video/examples'
        examples.mkdir(parents=True)
        (examples / 'b.py').touch()
        git(pack, 'add', '.')
        git(pack, 'commit', '-m', 'add example b')
        folder, _ = ready_plan(
            dev, 'pack `$FX/a.py`',
            'https://github.com/owned/poms_packs\n\n## Source identities\n\n'
        '| Repository / ref | Exact commit | Role |\n| --- | --- | --- |\n'
        f'| poms_packs main | `{sha}` | recorded source |\n',
        )
        task_file = folder / 'tasks.md'
        task_file.write_text('`$FX` is `astrid_video/examples`.\n\n' + task_file.read_text() + '| B | `$FX/b.py` | N |\n')
        git(dev, 'commit', '-am', 'reuse a declared scope alias')
        assert run(dev, 123, probe=RecordingRemote(dev)) == 0
        out = capsys.readouterr().out
        assert f'poms_packs B astrid_video/examples/b.py: 1 commits since {sha}' in out
        assert 'add example b' in out
