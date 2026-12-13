"""Whole attempts through the fake Modal layer: guard, ledger and teardown on every path."""
import json
import shutil
import sys

import pytest

import smoke
from budget import Ledger
from fake_backend import FakeBackend, FakeClock

needs_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg not installed")


def attempt(tmp_path, scenario="pass", ledger=None, **opts):
    clock = FakeClock()
    backend = FakeBackend(clock, scenario=scenario)
    ledger = ledger or Ledger(tmp_path / "ledger.json")
    options = smoke.Options(out_dir=tmp_path / "out", install_signal_handlers=False, **opts)
    a = smoke.Attempt(backend, ledger, options, smoke.preflight_local(), clock=clock, wall=clock,
                      cli_stopper=lambda name: "fake-cli")
    return a, backend, ledger


def closed_row(ledger, attempt_id):
    row = next(r for r in ledger.load()["attempts"] if r["attempt_id"] == attempt_id)
    assert row["closed"], row
    return row


@needs_ffmpeg
def test_pass_records_everything_and_stops_the_app(tmp_path):
    a, backend, ledger = attempt(tmp_path)
    report = a.run()
    assert report["outcome"] == "pass"
    assert backend.stopped == [a.app_name]
    row = closed_row(ledger, a.attempt_id)
    assert [s["stage"] for s in row["stages"]] == ["build", "probe", "download", "run"]
    assert len(row["run_ids"]) == 3 and row["app_id"].startswith("ap-fake-")
    m = row["measurements"]
    for key in ("image_build_and_deploy_seconds", "gpu_type", "cold_start_seconds_run",
                "model_download_seconds", "run_stage_seconds"):
        assert m[key] is not None, key
    assert m["media_plays"] == [True]
    media = report["media"][0]
    assert media["duration_seconds"] > 0 and media["video_streams"] and media["audio_streams"]
    assert 0 < row["estimated_usd"] < row["reserved_usd"]
    assert "modal" not in sys.modules  # the dry run never imports the SDK


@pytest.mark.parametrize("scenario,outcome", [
    ("deploy-fail", "error:RuntimeError"),
    ("probe-fail", "error:RuntimeError"),
    ("run-fail", "run-failed"),
    ("bad-media", "media-failed"),
    ("interrupt", "interrupted"),
])
def test_failures_still_tear_down_and_close(tmp_path, scenario, outcome):
    a, backend, ledger = attempt(tmp_path, scenario)
    report = a.run()
    assert report["outcome"] == outcome
    assert backend.stopped == [a.app_name]
    row = closed_row(ledger, a.attempt_id)
    assert row["outcome"] == outcome and row["teardown"]["app"] == "stopped"
    if scenario == "probe-fail":
        assert not any(c["op"] == "spawn" and c["fn"] == "download_models" for c in backend.calls)
    if scenario == "interrupt":
        assert backend.cancelled, "the in-flight download must be cancelled"


def test_hang_is_cut_at_the_function_cap_and_cancelled(tmp_path):
    a, backend, ledger = attempt(tmp_path, "hang")
    report = a.run()
    assert report["outcome"] == "error:TimeoutError"
    assert backend.cancelled and backend.stopped == [a.app_name]
    run_stage = closed_row(ledger, a.attempt_id)["stages"][-1]
    assert run_stage["stage"] == "run" and run_stage["outcome"] == "error"
    assert run_stage["seconds"] == pytest.approx(smoke.STARTUP_TIMEOUT + smoke.RUN_TIMEOUT)


def test_wall_clock_cap_stops_the_attempt(tmp_path):
    a, backend, ledger = attempt(tmp_path, max_wall=1000)
    report = a.run()
    assert report["outcome"] == "wall-clock-cap"
    assert backend.stopped == [a.app_name]
    assert not any(c["op"] == "spawn" and c["fn"] == "run_h3" for c in backend.calls)


def test_refused_attempt_makes_no_calls(tmp_path):
    ledger = Ledger(tmp_path / "ledger.json")
    with ledger.locked() as data:
        data["attempts"].append({"attempt_id": "old", "closed": True, "estimated_usd": 12.0})
    a, backend, _ = attempt(tmp_path, ledger=ledger)
    with pytest.raises(smoke.BudgetRefused):
        a.run()
    assert backend.calls == []


def test_budget_stop_mid_attempt_tears_down(tmp_path, monkeypatch):
    a, backend, ledger = attempt(tmp_path)
    original = backend.deploy

    def deploy_then_spend_elsewhere(name):
        value = original(name)
        with ledger.locked() as data:  # e.g. another attempt's dashboard figure arrives
            data["attempts"].append({"attempt_id": "late", "closed": True, "estimated_usd": 13.0})
        return value
    backend.deploy = deploy_then_spend_elsewhere
    report = a.run()
    assert report["outcome"] == "budget-stop"
    assert backend.stopped == [a.app_name]
    assert not any(c["op"] == "spawn" for c in backend.calls)


def test_delete_volume_flag(tmp_path):
    a, backend, _ = attempt(tmp_path, delete_volume=True)
    a.run()
    assert backend.deleted_volumes == [smoke.DEFAULT_VOLUME]


def test_repeated_attempts_stop_at_fifteen_dollars(tmp_path):
    ledger = Ledger(tmp_path / "ledger.json")
    outcomes = []
    for _ in range(30):
        a, backend, _ = attempt(tmp_path, "hang", ledger=ledger)
        try:
            outcomes.append(a.run()["outcome"])
        except smoke.BudgetRefused:
            break
    assert ledger.total_usd() <= 15.0
    assert 1 <= len(outcomes) < 30


def test_preflight_detects_drift(tmp_path, monkeypatch):
    copy = tmp_path / "copy"
    shutil.copytree(smoke.HERE / "fixture", copy / "fixture")
    shutil.copytree(smoke.HERE / "vendor", copy / "vendor")
    (copy / "fixture/api_prompt.json").write_text("{}")
    monkeypatch.setattr(smoke, "HERE", copy)
    monkeypatch.setattr(smoke, "M2_DIR", copy / "vendor/m2/astrid/packs/cloud_tools")
    with pytest.raises(SystemExit, match="digest drift in fixture/api_prompt.json"):
        smoke.preflight_local()


def test_preflight_passes_on_the_vendored_inputs():
    payload = smoke.preflight_local()
    prompt = json.loads(payload["prompt_text"])
    assert prompt["99"]["inputs"]["video"] == smoke.SOURCE_NAME
    assert prompt["120"]["inputs"]["noise_seed"] == 123456789


def test_credentials_refusal_names_only_variables(monkeypatch, capsys):
    monkeypatch.setenv("MODAL_TOKEN_ID", "secret-id-value")
    monkeypatch.setenv("MODAL_PROXY_TOKEN", "other-service-value")
    with pytest.raises(SystemExit) as exc:
        smoke.require_credentials()
    assert "MODAL_TOKEN_SECRET" in str(exc.value) and "secret-id-value" not in str(exc.value)
    monkeypatch.setenv("MODAL_TOKEN_SECRET", "secret-value")
    smoke.require_credentials()
    import os
    assert "MODAL_PROXY_TOKEN" not in os.environ
    out = capsys.readouterr()
    assert "secret" not in out.out + out.err


@needs_ffmpeg
def test_cli_dry_run_end_to_end(tmp_path, capsys):
    rc = smoke.main(["--ledger", str(tmp_path / "d.json"), "run", "--dry-run", "--out", str(tmp_path / "o")])
    out = json.loads(capsys.readouterr().out)
    assert rc == 0 and out["outcome"] == "pass" and out["teardown"]["app"] == "stopped"
    rc = smoke.main(["--ledger", str(tmp_path / "d.json"), "ledger"])
    shown = json.loads(capsys.readouterr().out)
    assert shown["next_attempt_allowed"] is True and shown["open_attempts"] == []
