from __future__ import annotations

import pytest

from syntrop.economics import PROFILES, list_profiles, stress_test


def test_baseline_reproduction_pdf1_and_pdf2() -> None:
    assert len(list_profiles()) == len(PROFILES)

    s1 = stress_test("syntrop-1")
    assert s1.gross_revenue == pytest.approx(2075.0, abs=0.5)
    assert s1.total_opex == pytest.approx(109.0, abs=0.5)
    assert s1.ebitda == pytest.approx(1966.0, abs=0.5)
    assert s1.payback_years == pytest.approx(1.22, abs=0.02)
    assert s1.self_financing_ratio == pytest.approx(42.75, abs=0.1)

    mob = stress_test("android-mesh")
    assert mob.ebitda == pytest.approx(103.65, abs=0.1)
    assert mob.ebit == pytest.approx(75.65, abs=0.2)
    assert mob.payback_years == pytest.approx(1.22, abs=0.02)
    assert mob.self_financing_ratio == pytest.approx(2.32, abs=0.02)

    lan = stress_test("lan-pc")
    assert lan.ebitda == pytest.approx(460.93, abs=0.1)
    assert lan.ebit == pytest.approx(336.93, abs=0.2)
    assert lan.payback_years == pytest.approx(1.35, abs=0.02)

    edge = stress_test("edge-din")
    assert edge.ebitda == pytest.approx(2090.65, abs=0.2)
    assert edge.ebit == pytest.approx(1724.94, abs=0.5)
    assert edge.payback_years == pytest.approx(1.22, abs=0.02)

    flagship = stress_test("flagship-new")
    assert flagship.ebit < 0
    assert flagship.profitable_after_depreciation is False


def test_stress_scenarios_and_validation() -> None:
    # -80% token crash on SYNTROP-Mobile stays positive because of 75% fiat/USDC rule
    crash = stress_test("android-mesh", token_shock=0.8)
    assert crash.ebitda > 0
    assert crash.payback_years is not None and crash.payback_years < 2.0

    # Zero B2B utilization + 100% token shock -> negative EBITDA -> payback is None
    zero = stress_test("syntrop-1", b2b_utilization=0.0, token_shock=1.0)
    assert zero.ebitda < 0
    assert zero.payback_years is None

    # French aFRR cannibalization haircut lowers SYNTROP-1 EBITDA
    afrr = stress_test("syntrop-1", afrr_discount=0.5)
    base = stress_test("syntrop-1")
    assert afrr.ebitda < base.ebitda

    with pytest.raises(KeyError):
        stress_test("unknown-profile")
    with pytest.raises(ValueError):
        stress_test("syntrop-1", afrr_discount=1.5)
