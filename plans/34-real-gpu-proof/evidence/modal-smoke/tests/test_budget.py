"""Offline tests of the budget guard and ledger. No Modal, no network."""
import json

import pytest

import budget
from budget import BudgetRefused, Ledger, LedgerError, Resources, Stage
import smoke


def plan():
    return smoke.attempt_plan("L40S")


def test_price_table_is_the_published_one():
    assert budget.GPU_USD_PER_SECOND["L40S"] == 0.000553
    assert budget.CPU_USD_PER_CORE_SECOND == 0.0000131
    assert budget.RAM_USD_PER_GIB_SECOND == 0.00000222
    assert budget.PRICE_SOURCE == "https://modal.com/pricing" and budget.PRICE_READ_ON == "2026-12-13"
    assert budget.HARD_CAP_USD == 20.0 and budget.STOP_USD == 15.0


def test_l40s_is_cheapest_priced_gpu_with_at_least_32_gb():
    at_least_32gb = ("L40S", "A100-40GB", "A100-80GB", "RTX-PRO-6000", "H100", "H200", "B200", "B300")
    assert min(at_least_32gb, key=budget.GPU_USD_PER_SECOND.__getitem__) == "L40S"


def test_worst_case_is_sum_of_capped_stages_times_safety():
    p = plan()
    run = p.stage("run")
    assert run.cap_seconds == smoke.STARTUP_TIMEOUT + smoke.RUN_TIMEOUT + smoke.SCALEDOWN_WINDOW
    expected_rate = 0.000553 + 8 * 0.0000131 + 96 * 0.00000222
    assert run.rate_usd_per_second == pytest.approx(expected_rate)
    assert run.worst_case_usd == pytest.approx(run.cap_seconds * expected_rate * 1.25, abs=1e-6)
    assert p.worst_case_usd == pytest.approx(sum(s.worst_case_usd for s in p.stages) + p.fixed_usd)
    assert 3.0 < p.worst_case_usd < 5.0


def test_unknown_gpu_price_refused():
    with pytest.raises(BudgetRefused):
        Resources(gpu="MI300X").usd_per_second()


def test_first_attempt_admitted_and_reserved(tmp_path):
    ledger = Ledger(tmp_path / "l.json")
    row = ledger.reserve("a1", plan(), gpu="L40S", app_name="x")
    assert row["reserved_usd"] == plan().worst_case_usd and not row["closed"]
    # An open row counts at its worst case.
    assert ledger.total_usd() == pytest.approx(plan().worst_case_usd)


def test_open_attempt_blocks_a_new_one(tmp_path):
    ledger = Ledger(tmp_path / "l.json")
    ledger.reserve("a1", plan(), gpu="L40S", app_name="x")
    with pytest.raises(BudgetRefused, match="still open"):
        ledger.reserve("a2", plan(), gpu="L40S", app_name="y")


def _seed(ledger, usd, attempt_id="old"):
    with ledger.locked() as data:
        data["attempts"].append({"attempt_id": attempt_id, "closed": True, "estimated_usd": usd,
                                 "actual_usd": None, "reserved_usd": 0.0})


def test_refuses_when_total_plus_worst_case_exceeds_stop(tmp_path):
    ledger = Ledger(tmp_path / "l.json")
    _seed(ledger, 15.0 - plan().worst_case_usd + 0.01)
    with pytest.raises(BudgetRefused, match="would exceed"):
        ledger.reserve("a1", plan(), gpu="L40S", app_name="x")
    assert len(ledger.load()["attempts"]) == 1  # nothing written for the refused attempt


def test_admits_exactly_at_the_line(tmp_path):
    ledger = Ledger(tmp_path / "l.json")
    _seed(ledger, round(15.0 - plan().worst_case_usd, 6))
    ledger.reserve("a1", plan(), gpu="L40S", app_name="x")


def test_refuses_once_stop_line_reached(tmp_path):
    ledger = Ledger(tmp_path / "l.json")
    _seed(ledger, 15.0)
    with pytest.raises(BudgetRefused, match="reached"):
        ledger.reserve("a1", plan(), gpu="L40S", app_name="x")


def test_env_may_lower_but_not_raise_stop(tmp_path, monkeypatch):
    monkeypatch.setenv("MODAL_SMOKE_STOP_USD", "2")
    with pytest.raises(BudgetRefused):
        Ledger(tmp_path / "l.json").reserve("a1", plan(), gpu="L40S", app_name="x")
    monkeypatch.setenv("MODAL_SMOKE_STOP_USD", "30")
    with pytest.raises(BudgetRefused, match="only lower"):
        budget.stop_usd()


def test_actual_from_dashboard_counts_when_higher(tmp_path):
    ledger = Ledger(tmp_path / "l.json")
    ledger.reserve("a1", plan(), gpu="L40S", app_name="x")
    ledger.record_stage("a1", plan().stage("run"), 100)
    est = ledger.load()["attempts"][0]["estimated_usd"]
    ledger.close("a1", "pass", actual_usd=est + 1)
    assert ledger.total_usd() == pytest.approx(est + 1)
    ledger2 = Ledger(tmp_path / "m.json")
    ledger2.reserve("b1", plan(), gpu="L40S", app_name="x")
    ledger2.record_stage("b1", plan().stage("run"), 100)
    ledger2.close("b1", "pass", actual_usd=0.0)
    assert ledger2.total_usd() == pytest.approx(ledger2.load()["attempts"][0]["estimated_usd"])


def test_stage_cost_and_mid_attempt_stop(tmp_path):
    ledger = Ledger(tmp_path / "l.json")
    p = plan()
    ledger.reserve("a1", p, gpu="L40S", app_name="x")
    running = ledger.record_stage("a1", p.stage("probe"), 60)
    assert running == pytest.approx(60 * p.stage("probe").rate_usd_per_second * 1.25, abs=1e-6)
    ledger.stage_allowed("a1", (p.stage("run"),), p.fixed_usd)
    _seed(ledger, 14.0, "external")
    with pytest.raises(BudgetRefused, match="stopping"):
        ledger.stage_allowed("a1", (p.stage("run"),), p.fixed_usd)


def test_corrupt_or_foreign_ledger_refuses(tmp_path):
    path = tmp_path / "l.json"
    path.write_text("{not json")
    with pytest.raises(LedgerError):
        Ledger(path).total_usd()
    path.write_text(json.dumps({"attempts": []}))
    with pytest.raises(LedgerError):
        Ledger(path).reserve("a", plan(), gpu="L40S", app_name="x")


def test_writes_are_atomic_and_leave_no_temp_files(tmp_path):
    ledger = Ledger(tmp_path / "l.json")
    ledger.reserve("a1", plan(), gpu="L40S", app_name="x")
    ledger.close("a1", "pass", plan=plan())
    names = sorted(p.name for p in tmp_path.iterdir())
    assert names == ["l.json", "l.json.lock"]
    row = json.loads((tmp_path / "l.json").read_text())["attempts"][0]
    assert row["closed"] and row["fixed_charged"] > 0
    assert row["price_table"]["source"] == "https://modal.com/pricing"


def test_default_ledger_path(monkeypatch, tmp_path):
    assert Ledger().path == tmp_path / "modal-smoke-ledger.json"
    monkeypatch.setenv("MODAL_SMOKE_LEDGER", str(tmp_path / "x.json"))
    assert Ledger().path == tmp_path / "x.json"


def test_attempt_count_estimate():
    p = plan()
    assert budget.max_attempts(p, p.worst_case_usd) == int(15.0 // p.worst_case_usd)
    assert budget.max_attempts(p, 1.25) >= 8


def test_stage_never_negative():
    assert Stage("s", 10, 1.0).usd(-5) == 0.0
