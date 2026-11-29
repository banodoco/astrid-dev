from pathlib import Path

import astrid_dev


def put_plan(root, name, run_start):
    folder = root / "plans" / name
    folder.mkdir(parents=True)
    (folder / "plan.md").write_text("**Status:** active\n", encoding="utf-8")
    (folder / "inputs.md").write_text(run_start, encoding="utf-8")
    return folder


def invoke(root, number, capsys):
    result = astrid_dev.main(["run", "check-start", str(number)], root=root)
    return result, capsys.readouterr().out


def test_check_start_requires_exactly_one_selected_plan(tmp_path, capsys):
    result, output = invoke(tmp_path, 111, capsys)
    assert result == 1
    assert "no plan folder found for 111" in output

    put_plan(tmp_path, "111-first", "**Run start:** Pending\n")
    put_plan(tmp_path, "111-second", "**Run start:** Pending\n")
    result, output = invoke(tmp_path, 111, capsys)
    assert result == 1
    assert "expected exactly one plan for 111, found 2" in output
    assert "111-first" in output and "111-second" in output


def test_check_start_rejects_missing_pending_and_malformed_declarations(tmp_path, capsys):
    folder = put_plan(tmp_path, "111-example", "# Inputs\n")
    result, output = invoke(tmp_path, 111, capsys)
    assert result == 1
    assert "Run start:** is missing" in output

    (folder / "inputs.md").write_text("**Run start:** Pending — no run is authorized.\n", encoding="utf-8")
    result, output = invoke(tmp_path, 111, capsys)
    assert result == 1
    assert "is Pending" in output

    (folder / "inputs.md").write_text("**Run start:** owner-authorized\n", encoding="utf-8")
    result, output = invoke(tmp_path, 111, capsys)
    assert result == 1
    assert "needs exactly one **Go:** field" in output


def test_check_start_accepts_valid_selected_plan_read_only(tmp_path, capsys):
    declaration = """**Run start:** owner-authorized
- **Go:** The owner authorized this run on 28 November 2026 (https://example.invalid/go).
- **Covers:** T1 and T2.
- **Plan SHA:** astrid-dev main at commit `abcdef1234567890`.
- **Accountable:** session `session_1234567890`, manager route X, for the implementation scope.
- **Workers:** Codex workers after checking the account in the execution environment.
- **Release and landing:** astrid-dev-only; branch `project/111-example` from the named Plan SHA.
- **May do alone:** edit the declared checks and documentation.
- **Needs the owner:** merge to main or any scope change.
- **Advisor:** none.
- **Check-ins:** hourly until the project PR is ready.
"""
    folder = put_plan(tmp_path, "111-example", declaration)
    before = {path.relative_to(tmp_path): path.read_bytes() for path in folder.rglob("*") if path.is_file()}
    result, output = invoke(tmp_path, 111, capsys)
    assert result == 0
    assert "Selected Run start structure passes" in output
    assert before == {path.relative_to(tmp_path): path.read_bytes() for path in folder.rglob("*") if path.is_file()}


def test_check_start_enforces_historical_unchanged_declaration(tmp_path, capsys):
    """The launch check validates the chosen record even though global checks skip old lines."""
    folder = put_plan(tmp_path, "111-example", "**Run start:** old unstructured record\n")
    result, output = invoke(tmp_path, 111, capsys)
    assert result == 1
    assert "needs exactly one **Go:** field" in output
    # The input is unchanged in the fixture; launch validation still rejects it.
    assert (folder / "inputs.md").read_text(encoding="utf-8") == "**Run start:** old unstructured record\n"
