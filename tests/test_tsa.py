from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import pytest

from syntrop import oracle, tsa


SAMPLE_DIGEST = "c271a8442c2c1b5732f28e0c06d6df6d005975e1c1a80dca10697cf458b7ecaf"
OTHER_DIGEST = "f" * 64

SAMPLE_TSR_TEXT = """Status info:
Status: Granted.
Status description: unspecified
Failure info: unspecified

TST info:
Version: 1
Policy OID: tsa_policy1
Hash Algorithm: sha256
Message data:
    0000 - c2 71 a8 44 2c 2c 1b 57-32 f2 8e 0c 06 d6 df 6d   .q.D,,.W2......m
    0010 - 00 59 75 e1 c1 a8 0d ca-10 69 7c f4 58 b7 ec af   .Yu......i|.X...
Serial number: 0x0AFF7D41
Time stamp: Dec 20 18:50:00.619 2026 GMT
Accuracy: unspecified seconds, 0x01F4 millis, unspecified micros
Ordering: no
Nonce: unspecified
TSA: DirName:/O=Free TSA/CN=www.freetsa.org
Extensions:
"""


def test_build_tsq_generates_valid_rfc3161_request(tmp_path: Path) -> None:
    tsq_path = tsa.build_tsq(SAMPLE_DIGEST, tmp_path / "req.tsq")
    assert tsq_path.exists() and tsq_path.stat().st_size > 32
    proc = subprocess.run(
        ["openssl", "ts", "-query", "-in", str(tsq_path), "-text"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Hash Algorithm: sha256" in proc.stdout
    assert "c2 71 a8 44" in proc.stdout


def test_build_tsq_rejects_bad_digest(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        tsa.build_tsq("not-a-sha256", tmp_path / "bad.tsq")


def test_parse_tsr_text_extracts_fields() -> None:
    parsed = tsa.parse_tsr_text(SAMPLE_TSR_TEXT)
    assert parsed["status_granted"] is True
    assert parsed["hash_algorithm"] == "sha256"
    assert parsed["message_digest"] == SAMPLE_DIGEST
    assert parsed["tsa_gen_time_utc"] == "2026-12-20T18:50:00.619Z"
    assert parsed["serial_number"] == "0x0AFF7D41"


def test_verify_rfc3161_token_pass_and_tamper_detection(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fake_tsr = tmp_path / "sample.tsr"
    fake_tsr.write_bytes(b"DER-TSR-BYTES")

    def fake_run(cmd, **kwargs):
        return subprocess.CompletedProcess(cmd, 0, stdout=SAMPLE_TSR_TEXT, stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)

    ok, info = tsa.verify_rfc3161_token(fake_tsr, SAMPLE_DIGEST)
    assert ok is True
    assert info["digest_match"] is True
    assert info["tsa_gen_time_utc"] == "2026-12-20T18:50:00.619Z"
    assert info["tsr_sha256"] == hashlib.sha256(b"DER-TSR-BYTES").hexdigest()

    # Tamper detection: wrong expected digest MUST fail
    ok_bad, info_bad = tsa.verify_rfc3161_token(fake_tsr, OTHER_DIGEST)
    assert ok_bad is False
    assert info_bad["digest_match"] is False
    assert any("Digest mismatch" in e for e in info_bad["errors"])


def test_verify_rfc3161_token_rejects_rejected_status(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fake_tsr = tmp_path / "rejected.tsr"
    fake_tsr.write_bytes(b"DER-REJECTED")
    rejected_text = SAMPLE_TSR_TEXT.replace("Status: Granted.", "Status: Rejection.")

    monkeypatch.setattr(
        subprocess,
        "run",
        lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, stdout=rejected_text, stderr=""),
    )
    ok, info = tsa.verify_rfc3161_token(fake_tsr, SAMPLE_DIGEST)
    assert ok is False
    assert any("not Granted" in e for e in info["errors"])


def test_request_rfc3161_timestamp_falls_back_to_second_provider(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[str] = []

    def fake_post(url: str, tsq_bytes: bytes, timeout: float) -> bytes:
        calls.append(url)
        if "first" in url:
            raise TimeoutError("simulated timeout")
        return b"VALID-TSR-FROM-SECOND"

    def fake_verify(path: Path | str, expected: str) -> tuple[bool, dict]:
        return True, {
            "tsr_sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
            "tsa_gen_time_utc": "2026-12-20T18:50:00Z",
            "tsa_gen_time_raw": "Dec 20 18:50:00 2026 GMT",
            "serial_number": "0x1234",
            "errors": [],
        }

    monkeypatch.setattr(tsa, "_post_tsq", fake_post)
    monkeypatch.setattr(tsa, "verify_rfc3161_token", fake_verify)

    out_tsr = tmp_path / "proof.tsr"
    res = tsa.request_rfc3161_timestamp(
        SAMPLE_DIGEST,
        out_tsr,
        providers=[("p1", "https://first.example/tsr"), ("p2", "https://second.example/tsr")],
    )
    assert calls == ["https://first.example/tsr", "https://second.example/tsr"]
    assert res["provider"] == "p2"
    assert res["status"] == "granted"
    assert out_tsr.read_bytes() == b"VALID-TSR-FROM-SECOND"


def test_oracle_cycle_anchors_existing_head_and_fail_open(tmp_path: Path) -> None:
    led = str(tmp_path / "live_ledger.jsonl")
    st = str(tmp_path / "live_status.json")
    tsa_dir = str(tmp_path / "tsa")
    tsa_idx = str(tmp_path / "live_tsa_index.jsonl")
    now = datetime(2026, 12, 20, 18, 0, tzinfo=timezone.utc)

    def obs_fn(ts: str, tec: float):
        return lambda: {
            "observed_utc": ts, "source_url": "test", "cell_requested": [2.5, 43.75],
            "cell_used": [2.5, 43.75], "cell_exact": True, "tec_tecu": tec,
            "global": {"mean_tecu": 10.0, "p95_tecu": 20.0, "max_tecu": 30.0, "valid_points": 100},
        }

    # Cycle 1 without TSA (simulates pre-existing P00001)
    r1 = oracle.run_cycle(led, st, fetch_obs=obs_fn("2026-12-20T17:15:00Z", 8.75), fetch_kp_fn=lambda: None, now=now)
    p1_hash = r1["new_prediction"]["entry_hash"]

    anchored: list[str] = []

    def fake_request_tsa(digest_hex: str, out_path: Path) -> dict:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(b"MOCK-TSR-" + digest_hex.encode("ascii"))
        anchored.append(digest_hex)
        return {
            "provider": "freetsa",
            "tsa_url": "https://freetsa.org/tsr",
            "entry_hash": digest_hex,
            "tsr_path": str(out_path),
            "tsr_sha256": hashlib.sha256(out_path.read_bytes()).hexdigest(),
            "tsa_gen_time_utc": "2026-12-20T18:50:00Z",
            "status": "granted",
        }

    # Same observation, now with TSA enabled -> must anchor existing unanchored P00001!
    r2 = oracle.run_cycle(
        led, st,
        fetch_obs=obs_fn("2026-12-20T17:15:00Z", 8.75),
        fetch_kp_fn=lambda: None,
        now=now,
        tsa_dir=tsa_dir,
        tsa_index_path=tsa_idx,
        enable_tsa=True,
        request_tsa_fn=fake_request_tsa,
    )
    assert anchored == [p1_hash]
    assert r2["tsa_status"] == "granted"
    assert r2["status"]["tsa_anchored_count"] == 1
    assert r2["status"]["latest_tsa_proof"]["entry_hash"] == p1_hash

    # Fail-open when TSA endpoints are unreachable on a new prediction
    def broken_tsa(digest_hex: str, out_path: Path) -> dict:
        raise RuntimeError("network unreachable")

    r3 = oracle.run_cycle(
        led, st,
        fetch_obs=obs_fn("2026-12-20T20:15:00Z", 9.25),
        fetch_kp_fn=lambda: None,
        now=now,
        tsa_dir=tsa_dir,
        tsa_index_path=tsa_idx,
        enable_tsa=True,
        request_tsa_fn=broken_tsa,
    )
    assert len(r3["appended"]) == 2  # verification + new prediction still appended
    assert r3["tsa_status"] == "unavailable"
    status_data = json.loads(Path(st).read_text(encoding="utf-8"))
    assert status_data["tsa_status"] == "unavailable"
    assert status_data["tsa_anchored_count"] == 1
