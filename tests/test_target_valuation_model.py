"""Tests for scripts/target_valuation_model.py.

The known-answer test that matters most is `test_platform_share_matches_contract_example`:
the FreightFlow agreement states its own worked example ($2,800,000 of portal
revenue -> $73,000 owed), so the tier arithmetic is checkable against the contract
rather than against our own reading of it.
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import target_valuation_model as m

# --------------------------------------------------------------------------
# Platform revenue share — known answer from the contract itself
# --------------------------------------------------------------------------


def test_platform_share_matches_contract_example() -> None:
    """Ex. C 5.1(b) states: $2,800,000 of Annual Shipment Revenue -> $73,000."""
    assert m.platform_revenue_share(2_800_000.0) == pytest.approx(73_000.0)


@pytest.mark.parametrize(
    ("revenue", "expected"),
    [
        (0.0, 0.0),
        (500_000.0, 7_500.0),
        (1_000_000.0, 17_500.0),
        (1_500_000.0, 30_000.0),
        (2_000_000.0, 45_000.0),
    ],
)
def test_platform_share_tier_boundaries(revenue: float, expected: float) -> None:
    assert m.platform_revenue_share(revenue) == pytest.approx(expected)


def test_platform_share_is_monotonic() -> None:
    values = [m.platform_revenue_share(r) for r in range(0, 4_000_000, 250_000)]
    assert all(b >= a for a, b in itertools.pairwise(values))


def test_platform_share_rejects_negative() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        m.platform_revenue_share(-1.0)


def test_incremental_platform_cost_uses_top_marginal_rate() -> None:
    """An acquired book is charged at 3.5% on the portal-migrated share only."""
    assert m.incremental_platform_cost(1_000_000.0, 1.0) == pytest.approx(35_000.0)
    assert m.incremental_platform_cost(1_000_000.0, 0.5) == pytest.approx(17_500.0)
    assert m.incremental_platform_cost(1_000_000.0, 0.0) == pytest.approx(0.0)


def test_incremental_platform_cost_rejects_bad_migration() -> None:
    with pytest.raises(ValueError, match=r"\[0,1\]"):
        m.incremental_platform_cost(1_000_000.0, 1.5)


# --------------------------------------------------------------------------
# Gross margin blend
# --------------------------------------------------------------------------


def test_blended_gross_margin_endpoints() -> None:
    assert m.blended_gross_margin(0.0) == pytest.approx(m.CSI_GROSS_MARGIN_DOMESTIC)
    assert m.blended_gross_margin(1.0) == pytest.approx(m.CSI_GROSS_MARGIN_INTL)
    assert m.blended_gross_margin(0.5) == pytest.approx(0.38)


def test_blended_gross_margin_rejects_out_of_range() -> None:
    with pytest.raises(ValueError, match=r"\[0,1\]"):
        m.blended_gross_margin(1.2)


# --------------------------------------------------------------------------
# Synergy build
# --------------------------------------------------------------------------


def test_synergy_components_sum_to_gross() -> None:
    t = m.TARGETS[0]
    s = m.synergy_components(t, t.volume_base)
    parts = (
        s["carrier_rerate"]
        + s["desk_saving"]
        + s["crosssell"]
        + s["overhead_elimination"]
    )
    assert s["gross_run_rate"] == pytest.approx(parts)
    assert s["net_of_haircut"] == pytest.approx(
        s["gross_run_rate"] * m.SYNERGY_REALIZATION_HAIRCUT
    )


def test_synergy_scales_with_volume() -> None:
    t = m.TARGETS[0]
    low = m.synergy_components(t, 500)["gross_run_rate"]
    high = m.synergy_components(t, 2_000)["gross_run_rate"]
    assert high > low
    # Only the fixed overhead piece is volume-independent.
    assert high - low == pytest.approx(
        1_500 * (t.carrier_rerate_per_shipment + t.desk_saving_per_shipment)
    )


# --------------------------------------------------------------------------
# The three prices and their ordering — this is the document's whole argument
# --------------------------------------------------------------------------


@pytest.mark.parametrize("t", m.TARGETS, ids=[t.key for t in m.TARGETS])
def test_price_ordering_holds_for_every_target(t: m.Target) -> None:
    p = m.price_target(t)
    assert p["standalone_value"] <= p["target_price"] <= p["walk_away_ceiling"]
    assert p["economic_cost"] > p["target_price"]
    assert p["cash_at_close"] > 0.0


def test_target_price_equals_standalone_plus_seller_share() -> None:
    t = m.TARGETS[0]
    p = m.price_target(t)
    assert p["target_price"] == pytest.approx(
        p["standalone_value"] + p["synergy_value"] * m.SELLER_SHARE_OF_SYNERGY
    )


def test_overpayment_if_synergy_fails_is_the_premium_paid() -> None:
    t = m.TARGETS[0]
    p = m.price_target(t)
    assert p["overpay_if_synergy_fails"] == pytest.approx(
        p["target_price"] - p["standalone_value"]
    )


def test_economic_cost_excludes_holdback_and_working_capital() -> None:
    """The holdback is deferred price and working capital is recoverable.

    Counting either as a cost to acquire overstates it. This test pins the
    treatment, because it changes whether a small deal clears its own costs.
    """
    t = m.TARGETS[0]
    p = m.price_target(t)
    assert p["economic_cost"] == pytest.approx(
        p["target_price"] + p["transaction_costs"] + p["integration_cost"]
    )
    assert p["cash_at_close"] == pytest.approx(
        p["target_price"]
        - p["retention_holdback_part_of_price"]
        + p["transaction_costs"]
        + p["integration_cost"]
        + p["working_capital_funded_recoverable"]
    )
    assert p["headroom_at_target_price"] == pytest.approx(
        p["walk_away_ceiling"] - p["economic_cost"]
    )


def test_fixed_deal_costs_are_material_on_a_small_deal() -> None:
    """Transaction and integration costs have floors, so they bite hardest when small."""
    t = m.TARGETS[0]
    small = m.price_target(t, volume=t.volume_low)
    large = m.price_target(t, volume=t.volume_high)
    assert small["deal_costs_pct_of_price"] > large["deal_costs_pct_of_price"]


def test_known_answer_standalone_value() -> None:
    """Hand-computed: 1,100 shipments x $1,650 x 12% x 5.0x = $1,089,000."""
    t = next(t for t in m.TARGETS if t.key == "above")
    p = m.price_target(t, volume=1100, ebitda_margin=0.12, multiple=5.0)
    assert p["revenue"] == pytest.approx(1_815_000.0)
    assert p["standalone_ebitda"] == pytest.approx(217_800.0)
    assert p["standalone_value"] == pytest.approx(1_089_000.0)


def test_portal_migration_reduces_what_csi_can_pay() -> None:
    """More portal migration means more revenue share owed, so less headroom."""
    t = m.TARGETS[0]
    none_on_portal = m.price_target(t, portal_migration=0.0)["target_price"]
    all_on_portal = m.price_target(t, portal_migration=1.0)["target_price"]
    assert all_on_portal < none_on_portal


# --------------------------------------------------------------------------
# Scorecard
# --------------------------------------------------------------------------


def test_scorecard_weights_sum_to_100() -> None:
    assert sum(m.SCORE_WEIGHTS.values()) == 100


def test_scorecard_labels_cover_every_weight() -> None:
    assert set(m.SCORE_LABELS) == set(m.SCORE_WEIGHTS)


def test_scorecard_full_marks_is_100() -> None:
    t = m.TARGETS[0]
    perfect = m.replace(t, scores={k: 5 for k in m.SCORE_WEIGHTS})
    assert m.scorecard(perfect)["score"] == pytest.approx(100.0)
    assert m.scorecard(perfect)["coverage"] == pytest.approx(1.0)


def test_unscored_target_reports_zero_coverage_not_a_low_score() -> None:
    t = next(t for t in m.TARGETS if t.key == "domain_d1")
    card = m.scorecard(t)
    assert card["coverage"] == 0.0
    assert card["score"] != card["score"]  # NaN, i.e. "not scored", not "scored badly"


# --------------------------------------------------------------------------
# Sensitivity
# --------------------------------------------------------------------------


@pytest.mark.parametrize("t", m.TARGETS, ids=[t.key for t in m.TARGETS])
def test_sensitivity_covers_five_drivers_and_swings_are_positive(t: m.Target) -> None:
    rows = m.sensitivity(t)
    assert len(rows) == 5
    assert all(float(r["swing_abs"]) > 0 for r in rows)


def test_volume_is_the_dominant_driver_for_every_target() -> None:
    """Stated as a finding in the dossier, so it is pinned by a test."""
    for t in m.TARGETS:
        rows = sorted(
            m.sensitivity(t), key=lambda r: float(r["swing_abs"]), reverse=True
        )
        assert rows[0]["driver"] == "shipment volume"


# --------------------------------------------------------------------------
# WACC and the one CSI-level DCF
# --------------------------------------------------------------------------


def test_wacc_build_up_is_internally_consistent() -> None:
    w = m.WACC_BASE
    assert w.cost_of_equity == pytest.approx(0.050 + 1.10 * 0.055 + 0.055 + 0.040)
    assert w.cost_of_debt_after_tax == pytest.approx(0.095 * 0.74)
    assert w.wacc == pytest.approx(
        0.65 * w.cost_of_equity + 0.35 * w.cost_of_debt_after_tax
    )


def test_wacc_ordering() -> None:
    assert m.WACC_LOW.wacc < m.WACC_BASE.wacc < m.WACC_HIGH.wacc


def test_csi_dcf_has_the_forecast_length_and_discounts_correctly() -> None:
    rows = m.csi_level_dcf(m.WACC_BASE)
    assert len(rows) == m.CSI_FORECAST_YEARS
    for r in rows:
        assert r["pv"] == pytest.approx(r["fcf"] * r["discount_factor"])
    assert rows[0]["discount_factor"] > rows[-1]["discount_factor"]


def test_csi_dcf_value_falls_as_wacc_rises() -> None:
    lo = m.csi_level_valuation(m.WACC_LOW)["ev_perpetuity"]
    base = m.csi_level_valuation(m.WACC_BASE)["ev_perpetuity"]
    hi = m.csi_level_valuation(m.WACC_HIGH)["ev_perpetuity"]
    assert lo > base > hi


def test_csi_dcf_rejects_wacc_below_terminal_growth() -> None:
    broken = m.WaccInputs(
        risk_free_rate=0.0,
        equity_risk_premium=0.0,
        beta=0.0,
        size_premium=0.0,
        company_specific_premium=0.0,
        cost_of_debt_pretax=0.0,
    )
    with pytest.raises(ValueError, match="must exceed terminal growth"):
        m.csi_level_dcf(broken)


# --------------------------------------------------------------------------
# Build cases
# --------------------------------------------------------------------------


@pytest.mark.parametrize("b", m.BUILD_CASES, ids=[b.key for b in m.BUILD_CASES])
def test_build_case_values_increase_across_scenarios(b: m.BuildCase) -> None:
    v = m.build_case_value(b)
    assert float(v["ebitda_low"]) <= float(v["ebitda_base"]) <= float(v["ebitda_high"])
    assert float(v["setup_cost"]) >= 0.0


# --------------------------------------------------------------------------
# Idempotence
# --------------------------------------------------------------------------


def test_pricing_is_deterministic() -> None:
    t = m.TARGETS[0]
    assert m.price_target(t) == m.price_target(t)
    assert m.summarize(t) == m.summarize(t)
