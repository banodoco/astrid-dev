Changed: tests/packs/timeline/test_parent_clips.py — added autouse _motion_pack fixture mirroring tests/conftest.py:97-107 and the Path import.
Why: env — editing a-rocket (am-sprite) needs the installed astrid_motion fixture pack, but tests/conftest.py only sets ASTRID_PACKS_PATH for listed files and this file was not listed, so the edit was refused with element_pack_not_installed.
Ids now passing: tests/packs/timeline/test_parent_clips.py::test_edit_on_a_mixed_timeline_edits_whichever_matched
Still failing: none
Proof: bash scripts/worker-env/agent-pytest.sh -v -rA 'tests/packs/timeline/test_parent_clips.py::test_edit_on_a_mixed_timeline_edits_whichever_matched' before fix: 1 failed (assert 2 == 0 at line 224, [element_pack_not_installed] am-sprite), proving refusal with the env absent.
Proof: same command after fix: 1 passed.
Proof: bash scripts/worker-env/agent-pytest.sh -v -rA tests/packs/timeline/test_parent_clips.py: 33 passed.
Proof: bash scripts/worker-env/agent-pytest.sh -v -rA tests/packs/rendering/test_add_text_readers.py tests/sdk/test_timeline_element_schema_resolution.py (files importing this module): 32 passed.