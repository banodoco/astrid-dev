import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


@pytest.fixture(autouse=True)
def _isolated_env(monkeypatch, tmp_path):
    for name in ("MODAL_SMOKE_LEDGER", "MODAL_SMOKE_STOP_USD", "MODAL_TOKEN_ID", "MODAL_TOKEN_SECRET",
                 "MODAL_PROXY_TOKEN"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)
