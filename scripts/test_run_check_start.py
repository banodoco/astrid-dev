from pathlib import Path
import shutil
import subprocess


import contextlib
import io
import tempfile
import unittest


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
        tmp_path = Path(self._temporary_directory.name) / "case"
        tmp_path.mkdir()
        capsys = _CaptureOutput()
        self._stdout_redirect = contextlib.redirect_stdout(capsys)
        self._stdout_redirect.__enter__()

    def tearDown(self):
        self._stdout_redirect.__exit__(None, None, None)
        self._temporary_directory.cleanup()


import astrid_dev


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout.strip()


def commit_fixture(root):
    git(root, "add", "-A")
    git(root, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
        "commit", "--allow-empty", "-m", "fixture")
    git(root, "update-ref", "refs/remotes/origin/main", "HEAD")


def put_plan(root, name, run_start):
    if not (root / ".git").exists():
        git(root, "init", "-b", "main")
        git(root, "remote", "add", "origin", "https://github.com/banodoco/astrid-dev.git")
    folder = root / "plans" / name
    folder.mkdir(parents=True)
    (folder / "plan.md").write_text("**Status:** active\n", encoding="utf-8")
    (folder / "inputs.md").write_text(run_start, encoding="utf-8")
    (folder / "tasks.md").write_text("Tasks\n", encoding="utf-8")
    commit_fixture(root)
    return folder


def update_inputs(root, folder, text):
    (folder / "inputs.md").write_text(text, encoding="utf-8")
    commit_fixture(root)


def invoke(root, number, capsys):
    if not (root / ".git").exists():
        git(root, "init", "-b", "main")
        git(root, "remote", "add", "origin", "https://github.com/banodoco/astrid-dev.git")
        commit_fixture(root)
    result = astrid_dev.main(["run", "check-start", str(number)], root=root)
    return result, capsys.readouterr().out










def lane_brief(state="prepared", go="Pending — no run is authorized."):
    return f"""# Lane brief — sample

**Lane:** sample
**Releases:** 99
**State:** {state}
**Go:** {go}
**Orchestrator:** session `session_1234567890`
**Reviewer:** reviewer session
**Board:** board: lane sample

## Outcome
Outcome.

## Plans and order
| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [111 Example](../../../plans/111-example/plan.md) | 99 | Now | astrid-dev main |

## Queue
[tasks](../../../plans/111-example/tasks.md)

## How it runs
**Option:** hosted
- **Start.** Start.
- **Dispatch.** Dispatch.
- **Proof.** Proof.
- **Reviews.** Reviews.
- **Merges.** Merges.
- **Check-ins.** Check-ins.

## Roles
Roles.

## Standing rulings
Rulings.

## Context
Context.

## Cut line and coordination
Coordination.

## Owner only
Owner only.

## Launch
```text
Follow astrid-dev-orchestrator with releases/99/briefs/sample.md on main.
```

## Status
Status.
"""

class TestRunCases(_TestCase):
    def test_check_start_requires_exactly_one_selected_plan(self):
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "no plan folder found for 111" in output

        put_plan(tmp_path, "111-first", "**Run start:** Pending\n")
        put_plan(tmp_path, "111-second", "**Run start:** Pending\n")
        shutil.rmtree(tmp_path / "plans/111-second")  # Local hiding cannot change origin/main selection.
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "expected exactly one plan for 111 in fetched origin/main, found 2" in output
        assert "111-first" in output and "111-second" in output
    def test_check_start_accepts_zero_padded_plan_number(self):
        put_plan(tmp_path, "01-example", "**Run start:** Pending\n")
        result, output = invoke(tmp_path, 1, capsys)
        assert result == 1
        assert "plans/01-example/inputs.md: **Run start:** is Pending" in output
    def test_check_start_rejects_noncanonical_folder_and_orphan_inputs(self):
        put_plan(tmp_path, "111-", "**Run start:** Pending\n")
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "invalid plan folder plans/111-" in output

        (tmp_path / "plans/111-/plan.md").unlink()
        (tmp_path / "plans/111-/inputs.md").unlink()
        (tmp_path / "plans/111-/tasks.md").unlink()
        (tmp_path / "plans/111-").rmdir()
        commit_fixture(tmp_path)
        folder = tmp_path / "plans/111-example"
        folder.mkdir()
        (folder / "inputs.md").write_text("**Run start:** Pending\n", encoding="utf-8")
        commit_fixture(tmp_path)
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "plans/111-example/plan.md is missing from fetched origin/main" in output
    def test_check_start_rejects_external_plan_and_inputs_symlinks(self):
        external = tmp_path.parent / f"{tmp_path.name}-external"
        external.mkdir()
        (external / "plan.md").write_text("**Status:** active\n", encoding="utf-8")
        (external / "inputs.md").write_text("**Run start:** Pending\n", encoding="utf-8")
        folder = put_plan(tmp_path, "111-example", "**Run start:** Pending\n")
        plans = tmp_path / "plans"
        shutil.rmtree(folder)
        (plans / "111-example").symlink_to(external, target_is_directory=True)
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "plan folder plans/111-example must be a normal directory" in output

        (plans / "111-example").unlink()
        folder = plans / "111-example"
        folder.mkdir()
        (folder / "plan.md").write_text("**Status:** active\n", encoding="utf-8")
        (folder / "inputs.md").write_text("**Run start:** Pending\n", encoding="utf-8")
        (folder / "inputs.md").unlink()
        (folder / "inputs.md").symlink_to(external / "inputs.md")
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "inputs.md must be a normal file" in output
    def test_check_start_uses_pinned_lane_brief_not_local_override(self):
        target = tmp_path / "releases/99/briefs/sample.md"
        target.parent.mkdir(parents=True)
        target.write_text(lane_brief(), encoding="utf-8")
        folder = put_plan(tmp_path, "111-example", "**Run start:** Lane [sample](../../releases/99/briefs/sample.md): the brief records the owner's go, authority and limits.\n")
        (folder / "tasks.md").write_text("Tasks\n", encoding="utf-8")
        commit_fixture(tmp_path)

        target.write_text(lane_brief("running", "owner authorized 29 November 2026"), encoding="utf-8")
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "pointed lane brief must be running to launch; it is prepared" in output

        target.unlink()
        external = tmp_path.parent / f"{tmp_path.name}-lane-external.md"
        external.write_text(lane_brief("running", "owner authorized 29 November 2026"), encoding="utf-8")
        target.symlink_to(external)
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "pointed lane brief must be running to launch; it is prepared" in output
    def test_check_start_rejects_missing_pending_and_malformed_declarations(self):
        folder = put_plan(tmp_path, "111-example", "# Inputs\n")
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "Run start:** is missing" in output

        update_inputs(tmp_path, folder, "**Run start:** Pending — no run is authorized.\n")
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "is Pending" in output

        update_inputs(tmp_path, folder, "**Run start:** owner-authorized\n")
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "needs exactly one **Go:** field" in output
    def test_check_start_accepts_valid_selected_plan_read_only(self):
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
    def test_check_start_rejects_each_current_template_instruction(self):
        """Current field instructions cannot pass as a populated run declaration."""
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
        placeholders = {
            "Go": "the owner's words, date and link to where they were given",
            "Covers": "phase or task IDs",
            "Plan SHA": "the astrid-dev commit the run starts from",
            "Accountable": "session ID, manager route, permission mode and a one-line reason",
            "Workers": "Codex or Claude, and the account check from",
            "Release and landing": "per repository, the release branch and plan branch, or the landing rule",
            "May do alone": "what the run may do without asking",
            "Needs the owner": "what still needs the owner's go",
            "Advisor": "session ID or none",
            "Check-ins": "cadence and end condition",
        }
        folder = put_plan(tmp_path, "111-example", declaration)
        for label, placeholder in placeholders.items():
            with self.subTest(label=label):
                start, rest = declaration.split(f"- **{label}:** ", 1)
                _, suffix = rest.split("\n", 1)
                candidate = start + f"- **{label}:** {placeholder}\n" + suffix
                update_inputs(tmp_path, folder, candidate)
                result, output = invoke(tmp_path, 111, capsys)
                assert result == 1
                assert f"**{label}:**" in output
    def test_check_start_rejects_accountable_template_in_real_plan_110_record(self):
        inputs = (Path(__file__).resolve().parents[1] /
                  "plans/110-app-demo-primitive/inputs.md").read_text(encoding="utf-8")
        before, rest = inputs.split("Accountable: ", 1)
        _, after = rest.split(" Workers:", 1)
        declaration = (before + "Accountable: session ID, manager route, permission mode and a one-line reason"
                       " Workers:" + after)
        put_plan(tmp_path, "110-example", declaration)
        result, output = invoke(tmp_path, 110, capsys)
        assert result == 1
        assert "**Accountable:** still holds template instructions" in output
    def test_check_start_allows_owner_restriction_explicitly_about_another_plan(self):
        declaration = """**Run start:** owner-authorized
- **Go:** Owner, 29 November 2026 ([decision](https://example.org/110)): “Start Plan 110. Do not start Plan 111.”
- **Covers:** T1.
- **Plan SHA:** astrid-dev main at commit `abcdef1234567890`.
- **Accountable:** session `session_1234567890`, manager route X, for the implementation scope.
- **Workers:** Codex workers after checking the account in the execution environment.
- **Release and landing:** astrid-dev-only; branch `project/110-example` from the named Plan SHA.
- **May do alone:** edit the declared checks and documentation.
- **Needs the owner:** merge to main or any scope change.
- **Advisor:** none.
- **Check-ins:** hourly until the project PR is ready.
"""
        put_plan(tmp_path, "110-example", declaration)
        result, output = invoke(tmp_path, 110, capsys)
        assert result == 0, output
        assert "Selected Run start structure passes" in output
        update_inputs(tmp_path, tmp_path / "plans/110-example",
                      declaration.replace("Do not start Plan 111", "Do not start Plan 110"))
        result, output = invoke(tmp_path, 110, capsys)
        assert result == 1
        assert "must record the owner's affirmative authorization" in output
        for refusal in ("Do not start Plan 0110.",
                        "Do not start Plan 111 or Plan 110.",
                        "Do not start Plan 111 or 110.",
                        "Do not start Plan 111; or 110.",
                        "Do not start Plan 111 and do not start this run.",
                        "Do not start this run."):
            with self.subTest(refusal=refusal):
                update_inputs(tmp_path, tmp_path / "plans/110-example",
                              declaration.replace("Do not start Plan 111", refusal.rstrip(".")))
                result, output = invoke(tmp_path, 110, capsys)
                assert result == 1
                assert "must record the owner's affirmative authorization" in output
        adversarial = declaration.replace(
            "“Start Plan 110. Do not start Plan 111.”",
            "“Start Plan 110. Do not start Plan 111 and do not start this run.”")
        update_inputs(tmp_path, tmp_path / "plans/110-example", adversarial)
        result, output = invoke(tmp_path, 110, capsys)
        assert result == 1
        assert "must record the owner's affirmative authorization" in output
    def test_check_start_enforces_historical_unchanged_declaration(self):
        """The launch check validates the chosen record even though global checks skip old lines."""
        folder = put_plan(tmp_path, "111-example", "**Run start:** old unstructured record\n")
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "needs exactly one **Go:** field" in output
        # The input is unchanged in the fixture; launch validation still rejects it.
        assert (folder / "inputs.md").read_text(encoding="utf-8") == "**Run start:** old unstructured record\n"
    def test_check_start_rejects_uncommitted_local_authorization(self):
        folder = put_plan(tmp_path, "111-example", "**Run start:** Pending\n")
        (folder / "inputs.md").write_text("**Run start:** owner-authorized\n", encoding="utf-8")
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "plans/111-example/inputs.md differs from fetched origin/main" in output
    def test_check_start_pins_tasks_record(self):
        folder = put_plan(tmp_path, "111-example", "**Run start:** Pending\n")

        (folder / "tasks.md").unlink()
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "plans/111-example/tasks.md must be a normal file" in output

        (folder / "tasks.md").write_text("Uncommitted task changes\n", encoding="utf-8")
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "plans/111-example/tasks.md differs from fetched origin/main" in output

        (folder / "tasks.md").unlink()
        external = tmp_path.parent / f"{tmp_path.name}-tasks.md"
        external.write_text("Tasks\n", encoding="utf-8")
        (folder / "tasks.md").symlink_to(external)
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "plans/111-example/tasks.md must be a normal file" in output

        (folder / "tasks.md").unlink()
        (folder / "tasks.md").write_text("Tasks\n", encoding="utf-8")
        (folder / "inputs.md").write_text("""**Run start:** owner-authorized
- **Go:** The owner authorized this run on 28 November 2026 (https://example.invalid/go).
- **Covers:** T1.
- **Plan SHA:** astrid-dev main at commit `abcdef1234567890`.
- **Accountable:** session `session_1234567890`, manager route X, for the implementation scope.
- **Workers:** Codex workers after checking the account in the execution environment.
- **Release and landing:** astrid-dev-only; branch `project/111-example` from the named Plan SHA.
- **May do alone:** edit the declared checks and documentation.
- **Needs the owner:** merge to main or any scope change.
- **Advisor:** none.
- **Check-ins:** hourly until the project PR is ready.
""", encoding="utf-8")
        commit_fixture(tmp_path)
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 0
        assert "tasks.md differs from fetched origin/main" not in output
    def test_check_start_rejects_pinned_tasks_symlink_mode(self):
        folder = put_plan(tmp_path, "111-example", "**Run start:** Pending\n")
        task_blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=tmp_path,
                                   input="Tasks\n", check=True, capture_output=True, text=True).stdout.strip()
        git(tmp_path, "update-index", "--cacheinfo", f"120000,{task_blob},plans/111-example/tasks.md")
        git(tmp_path, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
            "commit", "-m", "symlink tasks")
        git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
        git(tmp_path, "config", "core.symlinks", "false")

        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "plans/111-example/tasks.md must be a regular file in fetched origin/main" in output
    def test_check_start_rejects_missing_or_fork_origin(self):
        put_plan(tmp_path, "111-example", "**Run start:** Pending\n")
        git(tmp_path, "remote", "remove", "origin")
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "checkout has no origin for banodoco/astrid-dev" in output

        git(tmp_path, "remote", "add", "origin", "https://github.com/someone/astrid-dev.git")
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "origin does not match banodoco/astrid-dev" in output
    def test_check_start_pins_lane_with_whitespace_after_label(self):
        target = tmp_path / "releases/99/briefs/sample.md"
        target.parent.mkdir(parents=True)
        target.write_text(lane_brief(), encoding="utf-8")
        pointer = "**Run start:**{}Lane [sample](../../releases/99/briefs/sample.md): the brief records the owner's go, authority and limits.\n"
        folder = put_plan(tmp_path, "111-example", pointer.format("  "))
        (folder / "tasks.md").write_text("Tasks\n", encoding="utf-8")
        for whitespace in ("  ", "\t", "\u00a0"):
            target.write_text(lane_brief(), encoding="utf-8")
            update_inputs(tmp_path, folder, pointer.format(whitespace))
            target.write_text(lane_brief("running", "owner authorized 29 November 2026"), encoding="utf-8")
            result, output = invoke(tmp_path, 111, capsys)
            assert result == 1
            assert "pointed lane brief must be running to launch; it is prepared" in output
            assert "structure passes" not in output
    def test_check_start_ignores_shadowing_local_origin_main_branch(self):
        target = tmp_path / "releases/99/briefs/sample.md"
        target.parent.mkdir(parents=True)
        target.write_text(lane_brief("running", "owner authorized 29 November 2026"), encoding="utf-8")
        folder = put_plan(tmp_path, "111-example", "**Run start:** Pending\n")
        (folder / "tasks.md").write_text("Tasks\n", encoding="utf-8")
        commit_fixture(tmp_path)
        (folder / "inputs.md").write_text("**Run start:** Lane [sample](../../releases/99/briefs/sample.md): the brief records the owner's go, authority and limits.\n", encoding="utf-8")
        git(tmp_path, "add", "-A")
        git(tmp_path, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-m", "local override")
        git(tmp_path, "branch", "origin/main")
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "inputs.md differs from fetched origin/main" in output
        assert "structure passes" not in output
    def test_check_start_rejects_external_plans_directory_symlink(self):
        target = tmp_path / "releases/99/briefs/sample.md"
        target.parent.mkdir(parents=True)
        target.write_text(lane_brief("running", "owner authorized 29 November 2026"), encoding="utf-8")
        folder = put_plan(tmp_path, "111-example", "**Run start:** Lane [sample](../../releases/99/briefs/sample.md): the brief records the owner's go, authority and limits.\n")
        (folder / "tasks.md").write_text("Tasks\n", encoding="utf-8")
        commit_fixture(tmp_path)
        external = tmp_path.parent / f"{tmp_path.name}-external-plans"
        shutil.move(str(tmp_path / "plans"), external)
        (tmp_path / "plans").symlink_to(external, target_is_directory=True)
        result, output = invoke(tmp_path, 111, capsys)
        assert result == 1
        assert "plans/ must be a normal directory" in output
        assert "structure passes" not in output
