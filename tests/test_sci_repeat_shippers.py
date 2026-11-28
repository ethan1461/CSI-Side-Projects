"""Known-answer tests for the SCI repeat-shipping figures.

These go in front of a customer, so the arithmetic and the published values are pinned.

OWNER data-analyst · DATE 2026-11-28
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from sci_repeat_shippers import count, load_locations, summarise


def row(all_years: int, **years: int) -> dict[str, str]:
    """One trajectory row, with any per-year counts given by column suffix."""
    r = {
        "funeral_home_id": "1",
        "bookings_all_years": str(all_years),
        "bookings_2023": "0",
        "bookings_2024": "0",
        "bookings_2025": "0",
        "bookings_2026_to_cut": "0",
    }
    for k, v in years.items():
        r[f"bookings_{k}"] = str(v)
    return r


@pytest.mark.parametrize(
    ("value", "expected"), [("", 0), ("0", 0), ("7", 7), ("142.0", 142)]
)
def test_count_tolerates_blanks_and_float_formatting(value: str, expected: int) -> None:
    assert count({"c": value}, "c") == expected
    assert count({}, "missing") == 0


def test_summarise_known_answers() -> None:
    rows = [
        row(1, **{"2023": 1}),  # one-and-done
        row(1, **{"2026_to_cut": 1}),  # one-and-done
        row(4, **{"2023": 2, "2024": 2}),  # repeat, two years
        row(60, **{"2025": 30, "2026_to_cut": 30}),  # repeat, heavy
        row(0),  # never shipped: excluded from every denominator
    ]
    m = summarise(rows)
    assert m["locations_ever_shipped"] == 4
    assert m["locations_shipped_exactly_once"] == 2
    assert m["locations_shipped_more_than_once"] == 2
    assert m["pct_of_locations_that_repeated"] == pytest.approx(50.0)
    assert m["total_bookings"] == 66
    assert m["bookings_from_repeat_locations"] == 64
    assert m["pct_of_bookings_from_repeat_locations"] == pytest.approx(100 * 64 / 66)
    assert m["mean_bookings_at_a_repeat_location"] == pytest.approx(32.0)
    assert m["locations_past_50_shipments"] == 1
    assert m["locations_shipping_in_2_or_more_years_2023_2026"] == 2
    assert m["locations_active_2023"] == 2
    assert m["of_those_still_active_2026"] == 0


def test_a_location_that_never_shipped_is_not_a_one_and_done() -> None:
    # Counting the 0-booking rows as "shipped exactly once" would overstate churn.
    m = summarise([row(0), row(0), row(3, **{"2024": 3})])
    assert m["locations_ever_shipped"] == 1
    assert m["locations_shipped_exactly_once"] == 0


def test_summarise_raises_when_nothing_has_shipped() -> None:
    with pytest.raises(ValueError, match="no location has any bookings"):
        summarise([row(0), row(0)])


def test_published_figures_match_the_deck() -> None:
    # The 2 December deck states 152, 98%, 30 and 21. If the trajectory file moves,
    # this fails and the deck must be corrected before it is shown.
    m = summarise(load_locations())
    assert m["locations_ever_shipped"] == 248
    assert m["locations_shipped_more_than_once"] == 152
    assert m["locations_shipped_exactly_once"] == 96
    assert m["pct_of_bookings_from_repeat_locations"] == pytest.approx(97.9, abs=0.05)
    assert round(m["mean_bookings_at_a_repeat_location"]) == 30
    assert m["locations_past_50_shipments"] == 21
