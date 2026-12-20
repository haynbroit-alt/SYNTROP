import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from syntrop import oracle
from syntrop.cli import main


def obs(ts, tec, kp=None):
    return lambda: {
        "observed_utc": ts, "source_url": "test", "cell_requested": [2.5, 43.75], "cell_used": [2.5, 43.75],
        "cell_exact": True, "tec_tecu": tec,
        "global": {"mean_tecu": 10.0, "p95_tecu": 20.0, "max_tecu": 30.0, "valid_points": 100},
    }


def kp(v):
    return lambda: None if v is None else {"kp_index": v, "kp_time_tag": "t", "kp_source": "test"}


NOW = datetime(2026, 12, 20, 18, 0, tzinfo=timezone.utc)


def cycle(tmp_path, ts, tec, k=2.0):
    return oracle.run_cycle(str(tmp_path / "l.jsonl"), str(tmp_path / "s.json"),
                            fetch_obs=obs(ts, tec), fetch_kp_fn=kp(k), now=NOW)


def test_bootstrap_cycle(tmp_path):
    res = cycle(tmp_path, "2026-12-20T12:00:00Z", 10.0)
    p = res["new_prediction"]
    assert p["slope_basis"]["bootstrap"] is True
    assert p["dtec_dt_per_hr"] == 0.0
    assert p["predicted_tec_tecu"] == 10.0
    assert p["target_utc"] == "2026-12-20T15:00:00Z"
    assert p["uncertainty_band_tecu"] == 2.54
    assert p["prev_hash"] == oracle.GENESIS_HASH
    st = json.loads((tmp_path / "s.json").read_text())
    assert st["rolling_metrics"]["total_predictions"] == 1
    assert st["rolling_metrics"]["verified_count"] == 0
    assert st["rolling_metrics"]["chain_valid"] is True


def test_auto_scoring_and_slope(tmp_path):
    cycle(tmp_path, "2026-12-20T12:00:00Z", 10.0)
    res = cycle(tmp_path, "2026-12-20T15:05:00Z", 13.1)
    v = [e for e in res["appended"] if e["type"] == "verification"][0]
    assert v["signed_error_tecu"] == pytest.approx(3.1)
    assert v["abs_error_tecu"] == pytest.approx(3.1)
    assert v["within_band"] is False
    assert v["prediction_id"].startswith("P00001")
    p = res["new_prediction"]
    assert p["slope_basis"]["bootstrap"] is False
    assert p["dtec_dt_per_hr"] == pytest.approx(round(3.1 / (3 + 5 / 60), 4))
    assert p["predicted_tec_tecu"] == pytest.approx(round(13.1 + 0.5 * p["dtec_dt_per_hr"] * 3, 4))
    m = res["status"]["rolling_metrics"]
    assert m["verified_count"] == 1 and m["rolling_mae_tecu"] == pytest.approx(3.1) and m["band_hit_rate"] == 0.0


def test_not_due_and_idempotent(tmp_path):
    cycle(tmp_path, "2026-12-20T12:00:00Z", 10.0)
    res = cycle(tmp_path, "2026-12-20T12:00:00Z", 10.0)
    assert res["appended"] == []
    res = cycle(tmp_path, "2026-12-20T13:00:00Z", 11.0)
    assert all(e["type"] == "prediction" for e in res["appended"])


def test_chain_integrity_and_tamper(tmp_path):
    for ts, t in [("2026-12-20T12:00:00Z", 10.0), ("2026-12-20T15:00:00Z", 11.0), ("2026-12-20T18:00:00Z", 9.0)]:
        cycle(tmp_path, ts, t)
    path = tmp_path / "l.jsonl"
    ok, count, head, errors = oracle.verify_chain(str(path))
    assert ok and count == 5 and errors == [] and len(head) == 64
    raw = path.read_text()
    tampered = raw.replace('"observed_tec_tecu": 11.0', '"observed_tec_tecu": 12.0', 1)
    assert tampered != raw
    path.write_text(tampered)
    ok, _, _, errors = oracle.verify_chain(str(path))
    assert not ok and errors
    with pytest.raises(RuntimeError):
        cycle(tmp_path, "2026-12-20T21:00:00Z", 9.0)


def test_one_byte_flip_detected(tmp_path):
    cycle(tmp_path, "2026-12-20T12:00:00Z", 10.0)
    path = tmp_path / "l.jsonl"
    b = bytearray(path.read_bytes())
    i = b.index(b"10.0")
    b[i] = ord("7")
    path.write_bytes(bytes(b))
    assert oracle.verify_chain(str(path))[0] is False


@pytest.mark.parametrize("k,d,lvl", [
    (None, 0.0, "LOW"), (3.67, 0.5, "LOW"), (4.0, 0.0, "MODERATE"), (1.0, 0.75, "MODERATE"),
    (5.0, 0.0, "ELEVATED"), (1.0, -1.5, "ELEVATED"), (7.0, 0.0, "HIGH"), (0.0, 3.0, "HIGH"),
])
def test_risk_levels(k, d, lvl):
    assert oracle.risk_level(k, d) == lvl


def test_parse_kp_both_schemas():
    assert oracle.parse_kp([{"time_tag": "a", "Kp": 0.67}, {"time_tag": "b", "Kp": 2.33}])["kp_index"] == 2.33
    assert oracle.parse_kp([["time_tag", "Kp"], ["a", "1.00"]])["kp_index"] == 1.0
    assert oracle.parse_kp([]) is None


def test_extract_observation_nearest_cell():
    gj = {"features": [
        {"geometry": {"coordinates": [2.5, 43.75]}, "properties": {"tec": None}},
        {"geometry": {"coordinates": [5.0, 43.75]}, "properties": {"tec": 12.5}},
        {"geometry": {"coordinates": [100.0, 0.0]}, "properties": {"tec": 40.0}},
    ]}
    o = oracle.extract_observation(gj, "2026-12-20T17:15:00Z", "u")
    assert o["cell_used"] == [5.0, 43.75] and o["cell_exact"] is False and o["tec_tecu"] == 12.5
    assert o["global"]["valid_points"] == 2


def test_cli_smoke(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(oracle, "fetch_observation", obs("2026-12-20T12:00:00Z", 10.0))
    monkeypatch.setattr(oracle, "fetch_kp", kp(None))
    monkeypatch.setattr(oracle.run_cycle, "__kwdefaults__",
                        {**oracle.run_cycle.__kwdefaults__, "fetch_obs": oracle.fetch_observation, "fetch_kp_fn": oracle.fetch_kp})
    led, st = str(tmp_path / "l.jsonl"), str(tmp_path / "s.json")
    assert main(["oracle-cycle", "--ledger", led, "--status", st, "--no-tsa"]) == 0
    assert main(["oracle-verify", "--ledger", led, "--no-tsa"]) == 0
    out = capsys.readouterr().out
    assert '"chain_valid": true' in out


def test_cli_smoke_with_mocked_tsa(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(oracle, "fetch_observation", obs("2026-12-20T12:00:00Z", 10.0))
    monkeypatch.setattr(oracle, "fetch_kp", kp(None))

    def fake_tsa(digest_hex: str, out_path: Path) -> dict:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(b"MOCK-TSR-" + digest_hex.encode("ascii"))
        return {
            "provider": "freetsa",
            "tsa_url": "https://freetsa.org/tsr",
            "entry_hash": digest_hex,
            "tsr_path": str(out_path),
            "tsr_sha256": hashlib.sha256(out_path.read_bytes()).hexdigest(),
            "tsa_gen_time_utc": "2026-12-20T18:50:00Z",
            "status": "granted",
        }

    def fake_verify(tsr_path: Path, expected_digest: str) -> tuple[bool, dict]:
        raw = Path(tsr_path).read_bytes()
        ok = raw == (b"MOCK-TSR-" + expected_digest.encode("ascii"))
        return ok, {"tsr_sha256": hashlib.sha256(raw).hexdigest(), "errors": [] if ok else ["mismatch"]}

    monkeypatch.setattr(oracle, "verify_rfc3161_token", fake_verify)
    monkeypatch.setattr(
        oracle.run_cycle,
        "__kwdefaults__",
        {
            **oracle.run_cycle.__kwdefaults__,
            "fetch_obs": oracle.fetch_observation,
            "fetch_kp_fn": oracle.fetch_kp,
            "request_tsa_fn": fake_tsa,
        },
    )

    led, st = str(tmp_path / "l.jsonl"), str(tmp_path / "s.json")
    tdir, tidx = str(tmp_path / "tsa"), str(tmp_path / "tsa_index.jsonl")
    assert main(["oracle-cycle", "--ledger", led, "--status", st, "--tsa-dir", tdir, "--tsa-index", tidx]) == 0
    assert main(["oracle-verify", "--ledger", led, "--tsa-dir", tdir, "--tsa-index", tidx]) == 0
    out = capsys.readouterr().out
    assert '"chain_valid": true' in out
    assert '"tsa_valid": true' in out
    assert '"tsa_verified_count": 1' in out
