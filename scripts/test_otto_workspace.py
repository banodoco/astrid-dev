"""Check that the actual repository declares a loadable Otto workspace."""
from pathlib import Path
import subprocess
import sys
import unittest

from otto.config import load_workspace


class OttoWorkspaceTests(unittest.TestCase):
    def test_repository_workspace_loads(self):
        root = Path(__file__).resolve().parent.parent
        workspace = load_workspace(root)
        self.assertEqual(workspace.root, root)
        self.assertEqual(workspace.name, "astrid-dev")
        self.assertEqual(workspace.skill_namespace, "astrid-dev-")

    def test_relationships_and_views_share_declaration_and_marker(self):
        # Fresh process avoids a cached declaration masking a second reader.
        root = Path(__file__).resolve().parent.parent
        result = subprocess.run([sys.executable, "-c", """
import sys
from dataclasses import replace
from unittest.mock import patch
sys.path.insert(0, 'scripts')
import otto.config

with patch('otto.config.read_declaration', wraps=otto.config.read_declaration) as read:
    from workspace import get_workspace
    settings = get_workspace()
    import relationships
    from agent_documents import AGENT_SOURCE_ROOT
    assert relationships.RecordRef('project', '01').id == '01'
    assert read.call_count == 1, read.call_count
    for marker in ('<!-- Alternate marker: ', None, ''):
        changed = replace(settings, config=replace(settings.config,
            views=replace(settings.config.views, marker_prefix=marker)))
        # Load the Dev constructor with the alternate declaration.
        sys.modules.pop('views', None)
        with patch('workspace.get_workspace', return_value=changed):
            from views import View
            assert View('test', ('source.md',), 'target.md',
                        lambda root: '').marker_prefix == marker
    assert read.call_count == 1, read.call_count
"""], cwd=root, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
