from pathlib import Path
import subprocess

import pytest

from run_prepare import Probe, run, scopes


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


def test_scope_expansion_and_uncertainty():
    found, unknown = scopes('| Task | Scope |\n| --- | --- |\n| A | pack `a/{b,c}.ts`, `$FX/x`, `src/a.ts:fn` |')
    assert found == [('A', 'a/b.ts'), ('A', 'a/c.ts'), ('A', 'src/a.ts')]
    assert unknown == ['A: $FX/x']


def test_blockers_are_reported_and_no_files_changed(tmp_path, capsys):
    fixture(tmp_path)
    before = git(tmp_path, 'status', '--porcelain')
    assert run(tmp_path, 123) == 1
    out = capsys.readouterr().out
    assert 'owner decision open or ambiguous: D1' in out
    assert 'Challenge pending' in out
    assert 'no unpublished release placement' in out
    assert 'remote identity unavailable' in out
    assert git(tmp_path, 'status', '--porcelain') == before


def test_missing_and_unmerged_plan(tmp_path, capsys):
    folder = fixture(tmp_path)
    assert run(tmp_path, 99) == 1
    (folder / 'plan.md').write_text('changed')
    assert run(tmp_path, 123) == 1
    assert 'plan records differ' in capsys.readouterr().out


def test_live_probes_report_missing_landing(tmp_path, capsys):
    folder = fixture(tmp_path)
    (folder / 'inputs.md').write_text('**Challenge:** Accepted — independent review completed.\n\n## Owner decisions\n\n- D1 — yes. **Decided 1 January 2026:** yes.\n')
    releases = tmp_path / 'releases'
    releases.mkdir()
    (releases / '17.md').write_text('# Release 17 — Test\n\n**Release:** 17\n**State:** Draft\n\n## Included plans\n\n- [Plan 123](../plans/123-example/plan.md) — Test.\n')
    # A reference supplies the remote identity without relying on a donor as a base.
    with (folder / 'inputs.md').open('a') as f:
        f.write('\nhttps://github.com/example/astrid-app/tree/main/src/a.ts\n')
    class Fake(Probe):
        def git(self, root, *args):
            if args[0] == 'ls-remote':
                return subprocess.CompletedProcess(args, 0, 'abc\trefs/heads/main\ndef\trefs/heads/release/16/main\n', '')
            return super().git(root, *args)
    assert run(tmp_path, 123, probe=Fake()) == 1
    out = capsys.readouterr().out
    assert 'required landing release/17/main missing' in out
    assert 'plan branches are to be created' in out


def test_unreachable_remote_is_a_blocker(tmp_path, capsys):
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


def test_decision_ambiguity_is_not_silently_accepted(tmp_path, capsys):
    folder = fixture(tmp_path)
    (folder / 'inputs.md').write_text('**Challenge:** Partial — no independent review yet.\n\n## Owner decisions\n\nThe decisions are not in a recognized format.\n')
    assert run(tmp_path, 123) == 1
    out = capsys.readouterr().out
    assert 'owner decisions cannot be parsed' in out
    assert 'Challenge pending' in out


def test_ready_plan_reports_local_scope_history(tmp_path, capsys):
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
    (folder / 'inputs.md').write_text(f'''**Challenge:** Accepted — independent review completed.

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
        def git(self, cwd, *args):
            if args[0] == 'ls-remote':
                if args[-1] == 'refs/heads/main':
                    return subprocess.CompletedProcess(args, 0, git(root, 'rev-parse', 'HEAD') + '\trefs/heads/main\n', '')
                return subprocess.CompletedProcess(args, 0, 'abc\trefs/heads/release/17/main\n', '')
            return super().git(cwd, *args)
    assert run(root, 123, probe=Reachable()) == 0
    out = capsys.readouterr().out
    assert 'landing release/17/main exists' in out
    assert '1 commits since' in out
    assert 'change' in out


@pytest.mark.parametrize(('heads', 'expected', 'missing'), [
    (['main'], 'poms_packs: landing main exists', False),
    (['other'], 'poms_packs: required landing main missing', True),
    (['main', 'release/16/main'], 'poms_packs: required landing release/17/main missing', True),
    (['main', 'release/16/plan-123'], 'poms_packs: landing main exists', False),
    (['main', 'release/17/main'], 'poms_packs: landing release/17/main exists', False),
])
def test_pack_landing_rules(tmp_path, capsys, heads, expected, missing):
    folder = fixture(tmp_path)
    (folder / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| A | N | - | pack `astrid_video/a.py` |\n')
    (folder / 'inputs.md').write_text('**Challenge:** Accepted — independent review completed.\n\n## Owner decisions\n\n- D1 — yes. **Decided 1 January 2026:** yes.\n\nhttps://github.com/example/poms_packs/tree/main/astrid_video/a.py\n')
    releases = tmp_path / 'releases'
    releases.mkdir()
    (releases / '17.md').write_text('# Release 17 — Test\n\n**Release:** 17\n**State:** Draft\n\n## Included plans\n\n- [Plan 123](../plans/123-example/plan.md) — Test.\n')
    git(tmp_path, 'add', '.')
    git(tmp_path, 'commit', '-m', 'ready')
    git(tmp_path, 'update-ref', 'refs/remotes/origin/main', 'HEAD')
    git(tmp_path, 'remote', 'add', 'origin', 'https://github.com/example/astrid-dev')
    class Reachable(Probe):
        def git(self, cwd, *args):
            if args[0] == 'ls-remote':
                if args[-1] == 'refs/heads/main':
                    return subprocess.CompletedProcess(args, 0, git(tmp_path, 'rev-parse', 'HEAD') + '\trefs/heads/main\n', '')
                return subprocess.CompletedProcess(args, 0, ''.join('abc\trefs/heads/' + head + '\n' for head in heads), '')
            return super().git(cwd, *args)
    assert run(tmp_path, 123, probe=Reachable()) == int(missing)
    out = capsys.readouterr().out
    assert expected in out
    if not any(head.startswith('release/') and head.endswith('/main') for head in heads):
        assert 'no release branches advertised' in out
        assert 'release pins the shipped commit' in out


def test_no_placement_reports_pack_has_no_release_branches(tmp_path, capsys):
    folder = fixture(tmp_path)
    (folder / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| A | N | - | pack `astrid_video/a.py` |\n')
    with (folder / 'inputs.md').open('a') as f:
        f.write('\nhttps://github.com/example/poms_packs/tree/main/astrid_video/a.py\n')
    class Reachable(Probe):
        def git(self, cwd, *args):
            if args[0] == 'ls-remote':
                return subprocess.CompletedProcess(args, 0, 'abc\trefs/heads/main\n', '')
            return super().git(cwd, *args)
    assert run(tmp_path, 123, probe=Reachable()) == 1
    assert 'poms_packs: no release branches advertised' in capsys.readouterr().out


def test_route_must_be_exact_header_not_prose(tmp_path, capsys):
    folder = fixture(tmp_path)
    (folder / 'plan.md').write_text('**Status:** queued\n\n## Notes\nRun route: astrid-dev-only\n')
    assert run(tmp_path, 123) == 1
    assert 'no unpublished release placement' in capsys.readouterr().out
    (folder / 'plan.md').write_text('**Status:** queued\n**Run route:** astrid-dev-only\n')
    run(tmp_path, 123)
    out = capsys.readouterr().out
    assert 'Run route: astrid-dev-only' in out
    assert 'no unpublished release placement' not in out


def test_unrecognized_challenge_blocks(tmp_path, capsys):
    folder = fixture(tmp_path)
    (folder / 'inputs.md').write_text('**Challenge:** Awaiting independent review\n\n## Owner decisions\n\nNone\n')
    assert run(tmp_path, 123) == 1
    assert 'Challenge pending or not established' in capsys.readouterr().out


def test_worktree_only_release_is_provisional(tmp_path, capsys):
    fixture(tmp_path)
    releases = tmp_path / 'releases'
    releases.mkdir()
    (releases / '17.md').write_text('# Release 17 — Test\n\n**Release:** 17\n**State:** Draft\n\n## Included plans\n\n- [Plan 123](../plans/123-example/plan.md) — Test.\n')
    assert run(tmp_path, 123) == 1
    assert 'working-tree placement is provisional' in capsys.readouterr().out


def test_ambiguous_release_state_and_identity_block(tmp_path, capsys):
    fixture(tmp_path)
    releases = tmp_path / 'releases'
    releases.mkdir()
    (releases / '17.md').write_text('# Release 17 — Test\n\n**Release:** 17\n**State:** Unknown\n\n## Included plans\n\n- [Plan 123](../plans/123-other/plan.md) — Test.\n')
    assert run(tmp_path, 123) == 1
    assert 'release placement or plan identity is ambiguous' in capsys.readouterr().out


def test_ambiguous_repository_and_root_file_are_reported(tmp_path, capsys):
    folder = fixture(tmp_path)
    (folder / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| A | N | - | App and astrid-runtime `src/x.py`, `README.md` |\n')
    assert run(tmp_path, 123) == 1
    out = capsys.readouterr().out
    assert 'scope repository uncheckable: A: src/x.py' in out
    assert 'scope repository uncheckable: A: README.md' in out


def test_queued_lane_member_overlap_is_reported(tmp_path, capsys):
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


def test_dev_only_and_task_outcome_repository_context(tmp_path, capsys):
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


def test_path_does_not_imply_app_and_marketing_is_explicit(tmp_path, capsys):
    folder = fixture(tmp_path)
    (folder / 'tasks.md').write_text('| Task | Route | Depends on | Scope |\n| --- | --- | --- | --- |\n| A | N | - | `src/app/campaign.ts` |\n| B | N | - | astrid-marketing `src/app/campaign.ts` |\n')
    run(tmp_path, 123)
    out = capsys.readouterr().out
    assert 'scope repository uncheckable: A: src/app/campaign.ts' in out
    assert 'astrid-marketing: remote identity unavailable' in out
    assert 'astrid-app: remote identity unavailable' not in out


def test_wildcard_repository_is_probed_even_without_concrete_paths(tmp_path, capsys):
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


def test_deleted_main_release_placement_is_reported(tmp_path, capsys):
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


def test_self_review_does_not_complete_challenge(tmp_path, capsys):
    folder = fixture(tmp_path)
    (folder / 'inputs.md').write_text('**Challenge:** Reviewed — self-review only, independent critique still required.\n\n## Owner decisions\n\nNone\n')
    assert run(tmp_path, 123) == 1
    assert 'Challenge status ambiguous' in capsys.readouterr().out
