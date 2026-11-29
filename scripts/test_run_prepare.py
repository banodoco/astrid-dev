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
    (['main', 'release/16/plan-123'], 'poms_packs: required landing release/17/main missing', True),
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
    if not any(head.startswith('release/') for head in heads):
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
