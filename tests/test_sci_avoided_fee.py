"""Known-answer tests for the SCI avoided-fee illustration.

This figure is shown to a customer, so the arithmetic behind it is pinned.

OWNER pricing-strategist · DATE 2026-11-28
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from sci_avoided_fee_illustration import (
    DAYS_IN_YEAR,
    HEADLINE_AIR_SHARE,
    HEADLINE_FEE_RATE,
    annualise,
    load_revenue,
    window_revenue,
)

REVENUE = {2022: 100.0, 2023: 200.0, 2024: 300.0}


def test_window_revenue_sums_inclusively() -> None:
    assert window_revenue(REVENUE, 2022, 2024) == pytest.approx(600.0)
    assert window_revenue(REVENUE, 2023, 2023) == pytest.approx(200.0)


def test_window_revenue_raises_on_a_missing_year() -> None:
    # Silently skipping a year would understate the figure with no sign of it.
    with pytest.raises(ValueError, match="missing years"):
        window_revenue(REVENUE, 2021, 2024)


def test_annualise_scales_pro_rata_by_days() -> None:
    assert annualise(100.0, days=DAYS_IN_YEAR) == pytest.approx(100.0)
    assert annualise(100.0, days=182) == pytest.approx(100.0 * 365 / 182)


@pytest.mark.parametrize("days", [0, -1, 366])
def test_annualise_rejects_impossible_day_counts(days: int) -> None:
    with pytest.raises(ValueError, match="days elapsed"):
        annualise(100.0, days=days)


def test_headline_figure_matches_the_published_deck() -> None:
    # The 2 December deck states roughly $410,000 for 2022-2026. If the revenue file
    # changes, this fails and the deck must be corrected before it is shown.
    revenue = load_revenue()
    five = window_revenue(revenue, 2022, 2026)
    headline = five * HEADLINE_AIR_SHARE * HEADLINE_FEE_RATE
    assert five == pytest.approx(4_558_782.10, abs=0.01)
    assert headline == pytest.approx(410_290.39, abs=0.5)
