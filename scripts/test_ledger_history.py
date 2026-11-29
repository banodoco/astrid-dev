"""Exercise archive comparisons against actual Git revisions."""
import contextlib
import io
from pathlib import Path
import subprocess
import tempfile
import unittest

import astrid_dev
from check_docs import ledger_history_errors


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
            git('add', '.')
            git('-c', 'user.name=Test', '-c', 'user.email=test@example.com', 'commit', '-qm', 'resolve')
            entry.write_text(original)
            self.assertTrue(any('only filling' in e for e in ledger_history_errors(root, 'HEAD')))
            entry.write_text(original.replace('Text.', 'Changed.'))
            self.assertTrue(ledger_history_errors(root, base))
            snapshot.write_text('rewritten\n')
            self.assertTrue(any('snapshot changed' in e for e in ledger_history_errors(root, base)))
            self.assertTrue(any('cannot compare' in e for e in ledger_history_errors(root, 'missing-revision')))

    def test_history_free_check_reports_limitation(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stderr(io.StringIO()) as output:
            self.assertEqual(astrid_dev.main(['check'], root=Path(directory), registry=()), 0)
            self.assertIn('reversal protection is unavailable', output.getvalue())


if __name__ == '__main__':
    unittest.main()
