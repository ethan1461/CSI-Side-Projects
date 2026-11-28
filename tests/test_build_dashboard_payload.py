"""Known-answer tests for the dashboard payload builder.

The three cautions are the point of v2.0.0: they replace warnings a human wrote by
hand, which go stale the moment the numbers move. Each test below pins both halves —
it fires on the real November figures, and it goes quiet when the condition clears.

OWNER data-analyst · DATE 2026-11-28
"""

from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from build_dashboard_payload import (
    Q_ACTIVE_SHIPPERS,
    Q_NEW_SHIPPERS,
    Q_REVENUE,
    Q_SERIES_REVENUE,
    Q_SERIES_SHIPMENTS,
    Q_SHIPMENTS,
    Q_YIELD,
    SAFE,
    build_series,
    emit,
    lag_caution,
    money,
    months_back,
    one_and_done_caution,
    same_day_last_year,
    turn_caution,
    whole,
)

BOUNDS = {
    "t0": "2026-11-28",
    "t1": "2025-11-28",
    "m0": "2026-11-01",
    "m1": "2025-11-01",
    "y0": "2026-01-01",
    "y1": "2025-01-01",
    "r0": "2026-08-01",
    "r1": "2025-08-01",
}
EVERY_QUERY = [
    Q_SHIPMENTS,
    Q_REVENUE,
    Q_YIELD,
    Q_ACTIVE_SHIPPERS,
    Q_NEW_SHIPPERS,
    Q_SERIES_SHIPMENTS,
    Q_SERIES_REVENUE,
]


# ------------------------------------------------------------------ queries


@pytest.mark.parametrize("sql", EVERY_QUERY)
def test_every_query_is_read_only(sql: str) -> None:
    assert SAFE.match(sql)


@pytest.mark.parametrize("sql", EVERY_QUERY)
def test_every_query_formats_with_no_placeholder_left(sql: str) -> None:
    # The date-parse regex carries a literal {4}; only NAMED placeholders must go.
    assert not re.findall(r"\{[A-Za-z_]\w*\}", sql.format(**BOUNDS))


@pytest.mark.parametrize("sql", EVERY_QUERY)
def test_no_query_selects_a_decedent_or_family_column(sql: str) -> None:
    # CLAUDE.md §7.2. Counts, sums and dates only.
    for column in (
        "deceased_name",
        "shipper_email",
        "shipper_phone",
        "consignee_email",
        "important_remarks",
    ):
        assert column not in sql


def test_the_runner_refuses_a_write() -> None:
    assert not SAFE.match("UPDATE csi_bookings SET hidden = 1")
    assert not SAFE.match("  delete from csi_bookings")


# ------------------------------------------------------------------- dates


def test_months_back_crosses_a_year_boundary() -> None:
    assert months_back(date(2026, 11, 28), 3) == date(2026, 8, 1)
    assert months_back(date(2026, 2, 14), 3) == date(2025, 11, 1)
    assert months_back(date(2026, 1, 1), 1) == date(2025, 12, 1)


def test_leap_day_falls_back_rather_than_raising() -> None:
    assert same_day_last_year(date(2028, 2, 29)) == date(2027, 2, 28)
    assert same_day_last_year(date(2027, 3, 1)) == date(2026, 3, 1)


# --------------------------------------------------- the computed cautions


def test_turn_caution_fires_on_a_flat_year_that_hides_a_fall() -> None:
    # The real figures: YTD flat, but Jan-Aug +1.3% and Sep-Nov -3.4%.
    text = turn_caution("softness", 10094, 10094, 2643, 2735, "Aug 2026", whole)
    assert "+1.3%" in text and "-3.4%" in text
    assert "7,451 vs 7,359" in text


def test_turn_caution_is_silent_when_the_year_is_of_one_piece() -> None:
    assert turn_caution("x", 100, 100, 25, 25, "Aug", whole) == ""


def test_turn_caution_is_silent_without_a_baseline() -> None:
    assert turn_caution("x", 100, 0, 25, 0, "Aug", whole) == ""


def test_lag_caution_fires_when_invoicing_trails_shipments_and_yield() -> None:
    text = lag_caution(1_260_000, 1_415_000, 2.3, 2.2)
    assert "+4.6%" in text and "-11.0%" in text
    assert "incomplete invoicing, not a fall" in text


def test_lag_caution_is_silent_when_revenue_keeps_up() -> None:
    assert lag_caution(110, 100, 5.0, 4.0) == ""


def test_lag_caution_is_silent_when_it_cannot_be_judged() -> None:
    assert lag_caution(110, 100, None, 4.0) == ""
    assert lag_caution(110, 0, 5.0, 4.0) == ""


def test_one_and_done_caution_fires_when_the_rise_is_one_off_records() -> None:
    text = one_and_done_caution(394, 274, 288, 145)
    assert "288 of the 394" in text and "73%" in text and "53%" in text
    assert "106 this year vs 129 last" in text


def test_one_and_done_caution_is_silent_when_retention_improved() -> None:
    assert one_and_done_caution(394, 274, 100, 145) == ""


def test_one_and_done_caution_is_silent_with_no_prior_year() -> None:
    assert one_and_done_caution(394, 0, 288, 0) == ""


# ------------------------------------------------------------------ series


def test_build_series_stops_at_the_last_closed_month() -> None:
    rows = [{"yr": 2026, "mo": m, "n": 100 + m} for m in range(1, 12)]
    rows += [{"yr": 2025, "mo": m, "n": 90 + m} for m in range(1, 13)]
    s = build_series(rows, "n", 2026, 10, "Shipments by month", "int", "src")
    assert s["current"]["values"][9] == 110  # October present
    assert s["current"]["values"][10] is None  # November in progress, withheld
    assert s["prior"]["values"][11] == 102  # prior year complete
    assert "last closed month" in s["caution"]


def test_build_series_leaves_a_missing_month_as_a_gap_not_a_zero() -> None:
    rows = [{"yr": 2026, "mo": m, "n": 100} for m in (1, 2, 4)]
    s = build_series(rows, "n", 2026, 4, "Shipments by month", "int", "src")
    assert s["current"]["values"][2] is None  # March absent, not 0
    assert s["current"]["values"][3] == 100


# -------------------------------------------------------------------- emit


def fake_runner(rows: dict[str, Any]) -> Any:
    """Dispatch on a fragment of the formatted SQL; v2 returns one aggregate row."""

    def run(sql: str) -> list[dict[str, Any]]:
        if "GROUP BY yr, mo" in sql:
            return (
                rows["series_rev"] if "invoiced_amount" in sql else rows["series_ship"]
            )
        if "COUNT(dt)" in sql:
            return [rows["new"]]
        if "COUNT(DISTINCT" in sql:
            return [rows["active"]]
        if "csi_invoiced_bookings" in sql and "csi_booking_deceased_information" in sql:
            return [rows["yield"]]
        if "csi_invoiced_bookings" in sql:
            return [rows["revenue"]]
        return [rows["shipments"]]

    return run


SAMPLE: dict[str, Any] = {
    "shipments": {
        "mtd_now": 843,
        "mtd_prev": 824,
        "ytd_now": 10094,
        "ytd_prev": 10094,
        "recent_now": 2643,
        "recent_prev": 2735,
    },
    "revenue": {
        "mtd_now": 1_260_000,
        "mtd_prev": 1_415_000,
        "ytd_now": 13_660_000,
        "ytd_prev": 13_249_000,
        "recent_now": 3_000_000,
        "recent_prev": 3_050_000,
    },
    "yield": {
        "amt_now": 13_516_000,
        "n_now": 9997,
        "amt_prev": 12_950_000,
        "n_prev": 9790,
        "amt_m_now": 1_140_000,
        "n_m_now": 843,
    },
    "active": {"ytd_now": 1060, "ytd_prev": 891},
    "new": {
        "ytd_now": 394,
        "ytd_prev": 274,
        "mtd_now": 20,
        "mtd_prev": 15,
        "once_now": 288,
        "once_prev": 145,
    },
    "series_ship": [{"yr": 2026, "mo": m, "n": 900} for m in range(1, 11)],
    "series_rev": [{"yr": 2026, "mo": m, "amount": 1_200_000} for m in range(1, 11)],
}
TODAY = date(2026, 11, 28)


def test_emit_builds_the_whole_document() -> None:
    doc = emit(fake_runner(SAMPLE), "a stand-in", today=TODAY)
    assert doc["schema"] == 1
    assert doc["as_of"] == "2026-11-28"
    assert [g["title"] for g in doc["groups"]] == ["Volume", "Revenue", "Shippers"]
    assert len(doc["series"]) == 2

    tiles = {m["label"]: m for g in doc["groups"] for m in g["metrics"]}
    assert tiles["Shipments · YTD"]["value"] == "10,094"
    assert tiles["Shipments · Nov to date"]["value"] == "843"
    assert tiles["Active shippers · YTD"]["value"] == "1,060"


def test_emit_attaches_the_three_cautions_to_the_right_tiles() -> None:
    doc = emit(fake_runner(SAMPLE), "a stand-in", today=TODAY)
    flagged = {
        m["label"] for g in doc["groups"] for m in g["metrics"] if m.get("caution")
    }
    assert "Shipments · YTD" in flagged
    assert "Invoiced · Nov to date" in flagged
    assert "New shippers · YTD" in flagged


def test_a_clean_month_produces_no_cautions_and_no_lead_note() -> None:
    clean = {k: dict(v) if isinstance(v, dict) else v for k, v in SAMPLE.items()}
    clean["shipments"] = {
        "mtd_now": 900,
        "mtd_prev": 850,
        "ytd_now": 11000,
        "ytd_prev": 10000,
        "recent_now": 2750,
        "recent_prev": 2500,
    }
    clean["revenue"] = {
        "mtd_now": 1_500_000,
        "mtd_prev": 1_300_000,
        "ytd_now": 14_000_000,
        "ytd_prev": 12_800_000,
        "recent_now": 3_200_000,
        "recent_prev": 2_950_000,
    }
    clean["new"] = {
        "ytd_now": 394,
        "ytd_prev": 274,
        "mtd_now": 20,
        "mtd_prev": 15,
        "once_now": 100,
        "once_prev": 145,
    }
    doc = emit(fake_runner(clean), "a stand-in", today=TODAY)
    assert not [m for g in doc["groups"] for m in g["metrics"] if m.get("caution")]
    assert "read with care" not in doc["notes"][0]


def test_every_tile_carries_the_contract_fields() -> None:
    doc = emit(fake_runner(SAMPLE), "a stand-in", today=TODAY)
    for group in doc["groups"]:
        for metric in group["metrics"]:
            assert {"label", "value", "delta", "tone", "note"} <= set(metric)
            assert metric["tone"] in {"up", "down", "flat", "none"}
            assert isinstance(metric["value"], str) and metric["value"] != ""


def test_january_emits_no_series_rather_than_an_empty_chart() -> None:
    doc = emit(fake_runner(SAMPLE), "a stand-in", today=date(2026, 1, 9))
    assert doc["series"] == []


def test_money_and_whole_formatting() -> None:
    assert money(13_660_000) == "$13.66M"
    assert money(974_161) == "$974K"
    assert money(1352) == "$1,352"
    assert whole(10094) == "10,094"
