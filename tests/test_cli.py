from __future__ import annotations

import json

from syntrop.cli import main


def test_cli_economics_json(capsys) -> None:
    rc = main(["economics", "--profile", "syntrop-1", "--afrr-discount", "0.4", "--json"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["profile_key"] == "syntrop-1"
    assert out["afrr_discount"] == 0.4
    assert "MODELED PROJECTION" in out["caveat"]


def test_cli_economics_text(capsys) -> None:
    rc = main(["economics", "--profile", "android-mesh"])
    assert rc == 0
    text = capsys.readouterr().out
    assert "SYNTROP-Mobile" in text
    assert "EBITDA" in text
