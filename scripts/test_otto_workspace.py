"""Check that the actual repository declares a loadable Otto workspace."""
from pathlib import Path
import os
import re
import shutil
import tempfile
import subprocess
import sys
import unittest

from otto.config import load_workspace


class AdapterWorkspaceInteropTests(unittest.TestCase):
    """Importing Dev's adapter loads no config; its loader reuses Otto's workspace.

    Otto resolves a workspace once and hands it to the adapter entrypoints. The
    adapter must read the declaration lazily from that workspace and never
    re-read ``otto.toml``, which would refuse a read-only catalogue skew Otto
    already verified.
    """

    @property
    def declaration(self) -> str:
        return (Path(__file__).resolve().parents[1] / "otto.toml").read_text(encoding="utf-8")

    def drifted_checkout(self, directory: Path) -> Path:
        """A scratch checkout whose ``[organisation]`` pin is drifted from the catalogue."""
        checkout = Path(directory)
        shutil.copytree(Path(__file__).resolve().parent, checkout / "scripts",
                        ignore=shutil.ignore_patterns("__pycache__"))
        drifted = re.sub(r'sha256 = "[0-9a-f]{64}"', f'sha256 = "{"f" * 64}"', self.declaration)
        self.assertNotEqual(drifted, self.declaration, "the fixture pin did not drift")
        (checkout / "otto.toml").write_text(drifted, encoding="utf-8")
        return checkout

    def probe(self, checkout: Path, script: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-c", script], cwd=checkout, text=True,
                              capture_output=True,
                              env=dict(os.environ, ASTRID_DEV_REPOSITORY="banodoco/astrid-dev"))

    def test_importing_the_adapter_performs_no_config_read(self):
        # A drifted on-disk pin must not stop the adapter module from importing,
        # which proves no strict config load happens at import time.
        with tempfile.TemporaryDirectory() as directory:
            checkout = self.drifted_checkout(Path(directory))
            result = self.probe(checkout, """
import sys
sys.path.insert(0, 'scripts')
import workspace, records, relationships, gap_relationships, project_contract, otto_dev
""")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_standalone_strict_loader_still_refuses_a_stale_pin(self):
        # Without a pre-validated workspace, the loader keeps its exact strict
        # behaviour: a drifted pin is still refused with the catalogue mismatch.
        with tempfile.TemporaryDirectory() as directory:
            checkout = self.drifted_checkout(Path(directory))
            result = self.probe(checkout, """
import sys
sys.path.insert(0, 'scripts')
import workspace
workspace.get_workspace()
""")
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn("does not match the installed catalogue", result.stderr)

    def test_load_dev_records_reuses_the_validated_workspace(self):
        # A stale pin makes any strict read of otto.toml fail exactly as Otto's
        # read-only skew verification tolerates. Importing the adapter and
        # loading records must then perform no such read: the loader reuses the
        # workspace Otto validated and still returns the repository's records.
        root = Path(__file__).resolve().parents[1]
        result = self.probe(root, """
import sys
sys.path.insert(0, 'scripts')
from unittest.mock import patch
from otto.ids import LocatedError, SourceLocation

def refuse(*args, **kwargs):
    raise LocatedError(SourceLocation("otto.toml", 13),
                       "organisation 'software' sha256 does not match the installed catalogue")

import workspace
with patch("workspace._read_validator", side_effect=refuse):
    import records, relationships, gap_relationships, project_contract, otto_dev
    from otto.config import load_workspace
    validated = load_workspace(workspace.ROOT)
    batch = otto_dev.load_dev_records(validated)

kinds = {record.ref.kind for record in batch.records}
assert {"project", "release"} <= kinds, sorted(kinds)
assert batch.records
""")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class OttoWorkspaceTests(unittest.TestCase):
    def test_equivalent_declared_ids_preserve_delivery_source_rows(self):
        from test_workspace import assert_id_probe
        assert_id_probe(self, r"""
from pathlib import Path
from tempfile import TemporaryDirectory
from otto_dev import _collect_delivery, GAP_FILE
from relationships import RecordRef
from release_issues import render
assert GAP_FILE.fullmatch("CA-001-alpha.md").group(1) == "CA-001"
assert not GAP_FILE.fullmatch("CA-0001-alpha.md")
with TemporaryDirectory() as directory:
    root = Path(directory)
    project = root / "plans/40-alpha/plan.md"
    project.parent.mkdir(parents=True)
    project.write_text("# Alpha\n**Project:** Alpha\n**Goal:** A result\n**Status:** queued\n"
                       "**Owner:** Unassigned\n**Estimate:** TBD\n**Waiting on:** —\n"
                       "**Vision role:** Foundational enabler\n", encoding="utf-8")
    release = root / "releases/0.md"
    release.parent.mkdir()
    ledger = render([{"number": 23, "type": "bug", "state": "open",
                      "via": ["plan:40", "release:0"]}], "2026-11-20", True, repository="fork/workspace")
    release.write_text("# Release 0 — Example title\n**Release:** 0\n**State:** Draft\n"
                       "## Included plans\n\n- [Plan 40](../plans/40-alpha/plan.md) — A result.\n"
                       "## Issues\n\n" + ledger + "\n", encoding="utf-8")
    records, links, _ = _collect_delivery(root)
    assert any(r.ref == RecordRef("release", "0") and r.title == "Example title" for r in records)
    assert any(e.source == RecordRef("release", "0") and e.target == RecordRef("project", "40") for e in links)
    assert any(e.source == RecordRef("issue", "23") and e.target == RecordRef("release", "0") for e in links)
""")

    def test_repository_workspace_loads(self):
        root = Path(__file__).resolve().parent.parent
        workspace = load_workspace(root)
        self.assertEqual(workspace.root, root)
        self.assertEqual(workspace.name, "astrid-dev")
        self.assertEqual(workspace.skill_namespace, "astrid-dev-")

    def test_repository_selects_installed_software_template(self):
        from otto.skills.documents import discover_documents
        from otto.templates import compose_selections, organisation_selection

        root = Path(__file__).resolve().parent.parent
        workspace = load_workspace(root)
        composed = compose_selections(root, workspace.config.packs)
        delivery = next(pack for pack in workspace.config.packs if pack.id == "delivery")
        self.assertEqual((delivery.origin, delivery.select), ("wheel", ("software",)))
        self.assertEqual(workspace.config.organisation,
                         organisation_selection("software", packs=composed))
        documents = {doc.canonical_id: doc for doc in
                     discover_documents(root, workspace.config.skills, composed=composed)}
        inherited = documents["otto:workstreams/sync-guidance"]
        self.assertTrue(inherited.active and inherited.effective)
        self.assertEqual(inherited.skill_name, "otto-sync-guidance")

    def test_handover_adds_astrid_receipts_to_the_effective_otto_procedure(self):
        from otto.packs.guidance.workstreams import render_guidance
        from otto.skills.builder import _LINK, _real_anchors
        from otto.skills.documents import discover_documents, qualified_source_target
        from otto.templates import compose_selections

        root = Path(__file__).resolve().parent.parent
        config = load_workspace(root).config
        composed = compose_selections(root, config.packs)
        inventory = discover_documents(root, config.skills, composed=composed, include_replaced=True)
        doc = next(d for d in inventory if d.canonical_id == "otto:workstreams/hand-over")
        self.assertTrue(doc.active and doc.effective)
        self.assertFalse((root / config.skills.source_root / "shared/workstreams/hand-over.md").exists())
        body = render_guidance(doc, inventory, root, config.skills, portable=True, composed=composed)
        core, overlay = body.split("## Overlay: astrid-handover")
        self.assertIn("Require sole custody", core)
        for case in ("hand-over-a-lane", "manager-find-by-number"):
            self.assertIn(f"Agent test [{case}]", core)
        for rule in ("continue <branch> <sha>", "claims left:", "never mid-card",
                     "Never repeat a project claim", "orchestrator decides",
                     "Never replay a spent push", "owner-directed transfer"):
            self.assertIn(rule, overlay)

        # Otto appends fragments after rewriting links, so check their targets here.
        for _, link in _LINK.findall(overlay):
            with self.subTest(link=link):
                self.assertTrue(link.startswith(("workspace:", "otto:")))
                identity, _, anchor = link.partition("#")
                path = qualified_source_target(inventory, identity)
                if anchor:
                    self.assertIn(anchor, _real_anchors(path.read_text(encoding="utf-8")))

    def test_software_selection_keeps_astrid_project_identity_and_writers(self):
        from otto.ids import RecordRef
        from otto.records import load_records
        from otto.transitions import workspace_registry

        root = Path(__file__).resolve().parent.parent
        workspace = load_workspace(root)
        self.assertEqual(workspace.paths["projects"], root / "plans")
        source = load_records(workspace).resolver().source_for(RecordRef("project", "125"))
        self.assertEqual(source.path, "plans/125-element-runtime-adapters/plan.md")

        registration = workspace.config.transitions
        self.assertIsNone(registration.directory)
        self.assertIsNone(registration.packaged)
        adapter = workspace.export(registration.register, declaration=("transitions", "register"))
        effective = {entry.name: entry for entry in workspace_registry(workspace)}
        for entry in adapter(workspace):
            with self.subTest(transition=entry.name):
                self.assertIs(effective[entry.name].effects, entry.effects)
                self.assertEqual([guard.name for guard in effective[entry.name].guards],
                                 [guard.name for guard in entry.guards])

    def test_relationships_and_views_share_declaration_and_marker(self):
        # Fresh process avoids a cached declaration masking a second reader.
        root = Path(__file__).resolve().parent.parent
        result = subprocess.run([sys.executable, "-c", """
import sys
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, 'scripts')
import otto.config

def workspace_reads(mock):
    declaration = Path.cwd() / 'otto.toml'
    return [call for call in mock.call_args_list if call.args[0] == declaration]

with patch('otto.config.read_declaration', wraps=otto.config.read_declaration) as read:
    from workspace import get_workspace
    settings = get_workspace()
    import relationships
    from agent_documents import AGENT_SOURCE_ROOT
    assert relationships.RecordRef('project', '01').id == '01'
    assert len(workspace_reads(read)) == 1, read.call_args_list
    for marker in ('<!-- Alternate marker: ', None, ''):
        changed = replace(settings, config=replace(settings.config,
            views=replace(settings.config.views, marker_prefix=marker)))
        # Load the Dev constructor with the alternate declaration.
        sys.modules.pop('views', None)
        with patch('workspace.get_workspace', return_value=changed):
            from views import View
            assert View('test', ('source.md',), 'target.md',
                        lambda root: '').marker_prefix == marker
    assert len(workspace_reads(read)) == 1, read.call_args_list
"""], cwd=root, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_renamed_nested_paths_and_release_zero_on_partial_tree(self):
        # Exercise the actual readers from a separately declared checkout;
        # the selected data tree intentionally has no declaration of its own.
        source = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            checkout = root / "checkout"
            checkout.mkdir()
            shutil.copytree(source / "scripts", checkout / "scripts",
                            ignore=shutil.ignore_patterns("__pycache__"))
            from test_workspace import copy_declared_overlays
            copy_declared_overlays(checkout)
            declaration = (source / "otto.toml").read_text(encoding="utf-8")
            replacements = {
                "agent": ("agent", "docs-new/agents"),
                "skills_output": (".generated/skills", "derived/packages"),
                "pipelines": ("pipelines", "config/pipelines"),
                "templates": ("templates/project", "author/templates"),
                "pack_templates": ("templates/project", "author/packs"),
                "projects": ("plans", "work/projects"),
                "vision": ("vision", "design/vision"),
                "gaps": ("vision/gaps", "design/gaps"),
                "releases": ("releases", "ship/releases"),
            }
            for key, (old, new) in replacements.items():
                self.assertIn(f'{key} = "{old}"', declaration)
                declaration = declaration.replace(f'{key} = "{old}"', f'{key} = "{new}"', 1)
                (checkout / new).mkdir(parents=True, exist_ok=True)
            declaration = declaration.replace("<!-- Generated by Astrid Dev view: ", "<!-- Alternate marker: ")
            (checkout / "otto.toml").write_text(declaration, encoding="utf-8")
            env = dict(os.environ, ASTRID_DEV_REPOSITORY="fork/workspace")
            result = subprocess.run([sys.executable, "-c", """
import subprocess
import sys
from pathlib import Path
sys.path.insert(0, 'scripts')
from records import projects, release_brief
from project_contract import plan_gap_ids
from otto_dev import _collect_delivery
from checks import _catalog, _release_documents, _link_anchors, _markdown_links, Context
from check_docs import release_errors, obsolete_template_paths
from unittest.mock import patch
from check_project_planning import changed_projects
from pack_shape import new_packs
from views import VIEWS, block_views
from relationships import RecordRef
from workspace import get_workspace

root = Path(sys.argv[1])
root.mkdir()
settings = get_workspace()
def write(path, text):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding='utf-8')

project = settings.relative_path('projects') / '114-demo' / 'plan.md'
release = settings.relative_path('releases') / '0.md'
plan = (
    '# Example project\\n\\n**Project:** Example project\\n**Goal:** One result\\n'
    '**Status:** queued\\n**Owner:** Unassigned\\n**Estimate:** TBD\\n**Waiting on:** —\\n'
    '**Vision role:** Foundational enabler\\n'
)
brief = (
    '# Release 0 — Example release\\n\\n**Release:** 0\\n**State:** Draft\\n'
    '## Highlight\\nOne useful result is delivered.\\n\\n## Intent\\nA purpose.\\n'
    '## Included plans\\n- [Plan 114](../../work/projects/114-demo/plan.md) — Include the project.\\n'
    '## Issues\\n\\n<!-- release-issues:start -->\\nFrozen on 2026-11-20.\\n\\n'
    '| Issue | Type | State | Via |\\n| --- | --- | --- | --- |\\n'
    '| [#23](https://github.com/fork/workspace/issues/23) | bug | open | plan:114, release:0 |\\n'
    '<!-- release-issues:end -->\\n\\n## Publication\\nNot pinned.\\n'
)
write(project, plan)
write(release, brief)
write('plans/99-decoy/plan.md', plan)
assert not (root / 'otto.toml').exists()
assert projects(root)[0][6] == '[Plan 114](114-demo/plan.md)'
assert len(projects(root)) == 1
assert _catalog(Context(root)) == []
# The moved release template belongs beside the configured project-template
# directory. Neither the old release root nor the default library may satisfy it.
write(release.parent / 'TEMPLATE.md', '# Retired template\\n')
write('templates/release/release.md', '# Unconfigured library\\n')
assert _release_documents(Context(root)) == [
    'author/release/release.md: missing canonical release template']
write('author/release/release.md', '# Release template\\n')
assert _release_documents(Context(root)) == []
# Template-wide checks still cover sibling release/product-PR templates.
write('author/release/anchors.md', '## Present\\n\\n[bad](#absent)\\n')
assert _link_anchors(Context(root)) == [
    'author/release/anchors.md: link to author/release/anchors.md#absent matches no heading in that file; point the link at a heading that exists']
write('author/release/anchors.md', '## Present\\n\\n[good](#present)\\n')
assert _link_anchors(Context(root)) == []
write('author/bug-pr.md', '# Obsolete duplicate\\n')
assert obsolete_template_paths(root) == ['author/bug-pr.md: obsolete duplicate or ungrouped template']
with patch('check_docs.local_links_batch', return_value=[]) as links:
    assert _markdown_links(Context(root)) == []
    links.assert_called_once()
    mandatory = set(links.call_args.args[1])
    assert Path('author/product-pr/review.md') in mandatory
    assert Path('author/templates/product-pr/review.md') not in mandatory
assert release_errors('0.md', brief, root=root) == []
assert release_brief(brief, root=root)['title_number'] == '0'
assert plan_gap_ids('**Vision gaps:** [CA-001](../../../design/gaps/CA-001-demo.md) (primary)') == ['CA-001']
records, links, _ = _collect_delivery(root)
assert any(record.ref == RecordRef('release', '0') for record in records)
assert any(edge.source == RecordRef('issue', '23') and edge.target == RecordRef('release', '0') for edge in links)
# The independently declared gap root must carry real aspiration edges too.
from gap_relationships import gap_metadata, parse_gap_aspirations
from project_delivery import load_delivery
source = Path(sys.argv[2])
for relative in ('pillars/shared-endeavour.md', 'principles/open-by-design.md'):
    write(settings.relative_path('vision') / relative,
          (source / 'vision' / relative).read_text(encoding='utf-8'))
gap_name = 'CA-005-parallel-contribution.md'
gap_path = settings.relative_path('gaps') / gap_name
gap = (source / 'vision/gaps' / gap_name).read_text(encoding='utf-8')
gap = (gap.replace('](../pillars/', '](../vision/pillars/')
          .replace('](../principles/', '](../vision/principles/')
          .replace('](../../plans/', '](../../work/projects/'))
write(gap_path, gap)
ids = ['pillar:shared-endeavour/many-hands-one-clear-way-in',
       'principle:open-by-design/open-decisions-and-working-knowledge']
assert parse_gap_aspirations(gap_metadata(gap), root / settings.relative_path('vision')) == (ids, ids[0])
records, links, _ = _collect_delivery(root)
gap_ref = RecordRef('gap', 'CA-005')
edges = [edge for edge in links if edge.source == gap_ref and edge.kind == 'measures']
assert [(edge.target, edge.role) for edge in edges] == [
    (RecordRef('goal', ids[0]), 'primary'), (RecordRef('goal', ids[1]), 'supporting')]
assert all(edge.source_path == gap_path.as_posix() and edge.source_line == 3 for edge in edges)
graph = load_delivery(root)
assert all(edge in graph.relationships for edge in edges)
assert not (root / 'vision/gaps').exists()
catalog = next(view for view in VIEWS if view.name == 'plan-catalog')
assert catalog.target == 'work/projects/index.md'
assert catalog.marker.startswith('<!-- Alternate marker: ')
assert 'work/projects/*/plan.md' in catalog.sources
def git(*args):
    return subprocess.check_output(['git', *args], cwd=root, text=True).strip()
git('init', '-q')
git('config', 'user.name', 'Test')
git('config', 'user.email', 'test@example.invalid')
write('docs/owner.md', '## Rule\\n\\n<!-- block-source:probe:start -->\\nText.\\n<!-- block-source:probe:end -->\\n')
write('author/release/copy.md', '<!-- block:probe:start -->\\n<!-- block:probe:end -->\\n')
git('add', '.')
declared, errors = block_views(root)
assert not errors, errors
assert [view.target for view in declared] == ['author/release/copy.md']
git('commit', '-qm', 'base')
base = git('rev-parse', 'HEAD')
assert projects(root, base) == projects(root)
write('work/projects/115-new/plan.md', plan.replace('Example project', 'New project'))
write('work/projects/115-new/inputs.md', '## Planning evidence\\n')
assert new_packs(base, root) == ['115-new']
assert changed_projects(base, root) == {'115-new'}
""", str(root / "partial"), str(source)], cwd=checkout, env=env, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class AdapterDeclaresBoardStatusOwnerAndWaitTests(unittest.TestCase):
    """The records `otto pulse` reads a board, status, owner and wait from.

    A release or lane that names no board must declare none, every declared
    field must carry its authored location (`otto records` refuses one that does
    not), and a project's `Status` is exposed as the word its plan authors.
    """

    @classmethod
    def setUpClass(cls):
        from otto.records import load_records
        cls.batch = load_records(load_workspace(Path(__file__).resolve().parent.parent))
        cls.records = {str(record.ref): record for record in cls.batch.records}

    def record(self, ref):
        self.assertIn(ref, self.records)
        return self.records[ref]

    def test_active_release_declares_its_own_lead_board(self):
        fields = self.record("release:19").fields
        self.assertIn("#5140", fields["Board"])
        self.assertEqual(fields["Status"], "Active")
        self.assertEqual(fields["Owner"], "release-19-lead")

    def test_every_open_release_lane_declares_its_board(self):
        boards = {"timeline-integration": "#4076", "molten-workspace": "#5141",
                  "generation-speed": "#5142", "open-h3": "#5678"}
        for lane, board in boards.items():
            fields = self.record(f"lane:{lane}").fields
            self.assertIn(board, fields["Board"], lane)
            self.assertEqual(fields["Status"], "running", lane)

    def test_lane_names_its_orchestrator_as_its_owner(self):
        fields = self.record("lane:generation-speed").fields
        self.assertEqual(fields["Owner"], "generation-speed-orchestrator")
        self.assertIn("generation-speed-orchestrator", fields["Orchestrator"])

    def test_a_release_that_has_not_opened_a_board_declares_none(self):
        # Releases 12-15 have no Lanes table, so they declare no Board.
        for ref in ("release:12", "release:13", "release:14", "release:15"):
            self.assertNotIn("Board", self.record(ref).fields, ref)

    def test_scope_preparation_identifies_boards_without_starting_work(self):
        # Draft releases with live Lead boards declare them without opening the release.
        issues = "https://github.com/banodoco/astrid-dev/issues"
        for number, lead, lane, board in (
            (20, 5819, "rust-timeline-cutover", None),
            (21, 6896, "native-rust-runtime", 6898),
            (22, 6897, "cloud-activation", 6899),
        ):
            with self.subTest(release=number):
                release = self.record(f"release:{number}").fields
                brief = self.record(f"lane:{lane}").fields
                if release["Release lead"] == "not yet named":
                    self.assertNotIn("Board", release)
                else:
                    self.assertEqual(release["Owner"], f"release-{number}-lead")
                    self.assertEqual(release["Board"], f"[#{lead}]({issues}/{lead})")
                    if board is not None:
                        self.assertIn(f"]({issues}/{board})", brief["Board"])
                if release["Opened"] == "not yet set":
                    self.assertEqual(release["Status"], "Draft")
                    self.assertEqual(brief["Status"], "queued")

    def test_project_declares_status_owner_and_wait(self):
        fields = self.record("project:39").fields
        self.assertEqual(fields["Status"], "queued")
        self.assertEqual(fields["Owner"], "Unassigned")
        self.assertIn("Run start", fields["Waiting on"])
        self.assertEqual(self.record("project:148").fields["Status"], "active")

    def test_every_declared_field_carries_its_authored_location(self):
        for record in self.batch.records:
            self.assertEqual(set(record.fields) - set(record.field_locations), set(),
                             f"{record.ref} declares a field with no location")


if __name__ == "__main__":
    unittest.main()
