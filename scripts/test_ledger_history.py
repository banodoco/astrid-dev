"""Exercise archive comparisons against actual Git revisions."""
import contextlib
import hashlib
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import astrid_dev
from check_docs import ledger_errors, ledger_history_errors


class LedgerHistoryTests(unittest.TestCase):
    def test_fill_only_and_snapshot_against_base(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / 'docs/ledger'
            folder.mkdir(parents=True)
            entry = folder / '2026-11-07-old.md'
            snapshot = folder / 'frozen-entries.sha256'
            original = 'Date: 2026-11-07\nKind: issue\nSource: run\nResolved by: —\n\nText.\n'
            entry.write_text(original)
            snapshot.write_text('snapshot\n')
            def git(*args):
                return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True)
            git('init', '-q')
            git('add', '.')
            git('-c', 'user.name=Test', '-c', 'user.email=test@example.com', 'commit', '-qm', 'archive')
            base = git('rev-parse', 'HEAD').stdout.decode().strip()
            entry.write_text(original.replace('Resolved by: —', 'Resolved by: 2026-11-08-fix'))
            self.assertEqual(ledger_history_errors(root, base), [])
            entry.write_text(original.replace('Resolved by: —', 'Resolved by:  — '))
            self.assertTrue(ledger_history_errors(root, base))
            entry.write_text(original.replace('Resolved by: —', 'Resolved by: 2026-11-08-fix'))
            git('add', '.')
            git('-c', 'user.name=Test', '-c', 'user.email=test@example.com', 'commit', '-qm', 'resolve')
            entry.write_text(original)
            self.assertTrue(any('only filling' in e for e in ledger_history_errors(root, 'HEAD')))
            entry.write_text(original.replace('Text.', 'Changed.'))
            self.assertTrue(ledger_history_errors(root, base))
            snapshot.write_text('rewritten\n')
            self.assertTrue(any('snapshot changed' in e for e in ledger_history_errors(root, base)))
            self.assertTrue(any('cannot compare' in e for e in ledger_history_errors(root, 'missing-revision')))

    def test_pre_snapshot_base_rejects_coordinated_addition_and_removal(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / 'docs/ledger'
            folder.mkdir(parents=True)
            old = folder / '2026-11-07-old.md'
            new = folder / '2026-11-08-new.md'
            old_text = 'Date: 2026-11-07\nKind: issue\nSource: run\nResolved by: —\n\nOld.\n'
            new_text = 'Date: 2026-11-08\nKind: issue\nSource: run\nResolved by: —\n\nNew.\n'
            old.write_text(old_text)
            def git(*args):
                return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True)
            git('init', '-q')
            git('add', '.')
            git('-c', 'user.name=Test', '-c', 'user.email=test@example.com', 'commit', '-qm', 'pre-snapshot')
            def snapshot(*entries):
                (folder / 'frozen-entries.sha256').write_text(''.join(
                    f'{hashlib.sha256(text.encode()).hexdigest()}  {name}\n' for name, text in entries))
            snapshot((old.name, old_text))
            self.assertEqual(ledger_errors(root), [])
            self.assertEqual(ledger_history_errors(root, 'HEAD'), [])
            new.write_text(new_text)
            snapshot((old.name, old_text), (new.name, new_text))
            self.assertEqual(ledger_errors(root), [])
            self.assertTrue(any('absent from base' in e for e in ledger_history_errors(root, 'HEAD')))
            new.unlink()
            old.unlink()
            snapshot()
            self.assertEqual(ledger_errors(root), [])
            self.assertTrue(any('missing from candidate' in e for e in ledger_history_errors(root, 'HEAD')))

    def test_gitlink_and_crlf_checkout(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / 'docs/ledger'
            folder.mkdir(parents=True)
            entry = folder / '2026-11-07-old.md'
            entry.write_bytes(b'Date: 2026-11-07\nKind: issue\nSource: run\nResolved by: \xe2\x80\x94\n\nText.\n')
            def git(*args):
                return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True)
            git('init', '-q')
            git('add', '.')
            git('-c', 'user.name=Test', '-c', 'user.email=test@example.com', 'commit', '-qm', 'archive')
            entry.write_bytes(entry.read_bytes().replace(b'\n', b'\r\n'))
            self.assertEqual(ledger_history_errors(root, 'HEAD'), [])
            revision = git('rev-parse', 'HEAD').stdout.decode().strip()
            git('update-index', '--add', '--cacheinfo', f'160000,{revision},docs/ledger/nested')
            self.assertTrue(any('non-regular' in e for e in ledger_history_errors(root, 'HEAD')))

    def test_portable_snapshot_pin_rejects_coordinated_rewrite(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / 'docs/ledger'
            folder.mkdir(parents=True)
            entry = folder / '2026-11-07-old.md'
            text = 'Date: 2026-11-07\nKind: issue\nSource: run\nResolved by: —\n\nOld.\n'
            entry.write_text(text)
            snapshot = folder / 'frozen-entries.sha256'
            def rewrite(value):
                entry.write_text(value)
                snapshot.write_text(f'{hashlib.sha256(value.encode()).hexdigest()}  {entry.name}\n')
            rewrite(text)
            pin = hashlib.sha256(snapshot.read_bytes()).hexdigest()
            with patch('check_docs.FROZEN_LEDGER_SNAPSHOT', pin):
                self.assertEqual(ledger_errors(root, pin_snapshot=True), [])
                rewrite(text.replace('Old.', 'Edited.'))
                self.assertTrue(any('pinned digest' in e for e in ledger_errors(root, pin_snapshot=True)))

    def test_archive_directory_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'docs').mkdir()
            (root / 'outside').mkdir()
            (root / 'docs/ledger').symlink_to(root / 'outside', target_is_directory=True)
            self.assertTrue(any('does not accept symlinks' in e for e in ledger_errors(root)))
            self.assertTrue(any('does not accept symlinks' in e for e in ledger_history_errors(root, 'HEAD')))

    def test_snapshot_symlink_to_invalid_bytes_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / 'docs/ledger'
            folder.mkdir(parents=True)
            target = root / 'invalid'
            target.write_bytes(b'\xff')
            (folder / 'frozen-entries.sha256').symlink_to(target)
            self.assertTrue(any('does not accept symlinks' in e for e in ledger_errors(root, pin_snapshot=True)))

    def test_history_free_check_reports_limitation(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stderr(io.StringIO()) as output:
            self.assertEqual(astrid_dev.main(['check'], root=Path(directory), registry=()), 0)
            self.assertIn('reversal protection is unavailable', output.getvalue())


if __name__ == '__main__':
    unittest.main()
