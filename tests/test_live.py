from __future__ import annotations

import json
from pathlib import Path

import pytest

from syntrop.live import parse_live_status, verify_ledger_hash

FIXTURE = Path(__file__).parent / "fixtures" / "status_snapshot.json"


def test_parse_real_status_fixture() -> None:
    payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
    summary = parse_live_status(payload)

    assert summary.generated == "2026-12-20"
    assert summary.system == "SYNTROP réel v1"
    assert summary.data_rows == 168
    assert summary.ledger_hash_valid is True
    assert summary.next_prediction.tec_tecu_predicted == pytest.approx(12.477)
    assert summary.next_prediction.sigma_tecu == pytest.approx(2.54)

    by_name = {m.name: m for m in summary.test_unseen}
    assert by_name["ridge_direct"].mae_tecu < by_name["jepa"].mae_tecu < by_name["persistence"].mae_tecu
    assert summary.free_energy.test_anomalies == 4
    assert summary.free_energy.test_n == 32
    assert summary.evolution_data_rows == 248
    assert len(summary.evolution_horizons) == 4


def test_verify_ledger_hash() -> None:
    assert verify_ledger_hash("fdca0139822b3877f03277effe4713b1144994fdd85232678fd7299c3f641789") is True
    assert verify_ledger_hash("not-a-hash") is False
    assert verify_ledger_hash("FDCA" + "0" * 60) is False
    assert verify_ledger_hash("") is False
