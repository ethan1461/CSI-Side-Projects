"""Known-answer tests for the standalone health-metrics exporter.

This script runs in a session that cannot ask questions, against a database this
session cannot see. Everything that does not need the database is pinned here, so
the only thing left to go wrong over there is the SQL.

OWNER data-analyst · DATE 2026-11-28
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from export_health_metrics import (
    Q_ACTIVE_SHIPPERS,
    Q_NEW_SHIPPERS,
    Q_REVENUE,
    Q_SHIPMENTS,
    SAFE,
    SCHEMA_VERSION,
    delta,
    emit,
    money,
    same_day_last_year,
    whole,
)


@pytest.mark.parametrize(
    ("amount", "expected"),
    [(4_558_782.1, "$4.56M"), (974_160.59, "$974K"), (8_412.0, "$8,412"), (0.0, "$0")],
)
def test_money_formatting(amount: float, expected: str) -> None:
    assert money(amount) == expected


def test_whole_formatting() -> None:
    assert whole(7451) == "7,451"
    assert whole(7450.6) == "7,451"


def test_delta_carries_its_own_sign_and_tone() -> None:
    assert delta(110, 100, "last year") == ("+10.0% vs last year", "up")
    assert delta(90, 100, "last year") == ("-10.0% vs last year", "down")
    assert delta(100, 100, "last year") == ("+0.0% vs last year", "flat")


def test_delta_says_so_rather_than_dividing_by_zero() -> None:
    text, tone = delta(50, 0, "last year")
    assert "no last year baseline" == text
    assert tone == "none"


def test_every_shipped_query_is_a_select() -> None:
    # The connection should be read-only, but this file may outlive that.
    for sql in (Q_SHIPMENTS, Q_REVENUE, Q_NEW_SHIPPERS, Q_ACTIVE_SHIPPERS):
        assert SAFE.match(sql), sql[:60]


def test_the_runner_refuses_a_write() -> None:
    assert not SAFE.match("UPDATE csi_bookings SET hidden = 1")
    assert not SAFE.match("  delete from csi_bookings")


def fake_runner(rows: dict[str, dict[str, float]]) -> Any:
    """Stand in for the database.

    v1.1.0 formats each query's window bounds in and returns ONE aggregate row, so
    the runner dispatches on a distinctive fragment of the formatted SQL rather than
    on object identity.
    """

    def run(sql: str, _params: dict[str, Any]) -> list[dict[str, Any]]:
        if "csi_booking_shipper_information" in sql and "MIN(dt)" in sql:
            return [rows["new"]]
        if "csi_booking_shipper_information" in sql:
            return [rows["active"]]
        if "csi_invoiced_bookings" in sql and "csi_booking_deceased_information" in sql:
            return [rows["yield"]]
        if "csi_invoiced_bookings" in sql:
            return [rows["revenue"]]
        return [rows["shipments"]]

    return run


SAMPLE = {
    "shipments": {"mtd_now": 100, "mtd_prev": 80, "ytd_now": 1200, "ytd_prev": 1000},
    "revenue": {
        "mtd_now": 150_000,
        "mtd_prev": 120_000,
        "ytd_now": 1_800_000,
        "ytd_prev": 1_500_000,
    },
    "yield": {
        "amt_now": 1_800_000,
        "n_now": 1200,
        "amt_prev": 1_500_000,
        "n_prev": 1000,
    },
    "active": {"ytd_now": 212, "ytd_prev": 190},
    "new": {"mtd_now": 9, "mtd_prev": 6, "ytd_now": 40, "ytd_prev": 30},
}

TODAY = date(2027, 1, 20)


def test_emit_builds_the_contract_the_dashboard_reads() -> None:
    doc = emit(fake_runner(SAMPLE), "a stand-in", today=TODAY)

    assert doc["schema"] == SCHEMA_VERSION
    assert doc["as_of"] == "2027-01-20"
    assert doc["source"] == "a stand-in"
    assert [g["title"] for g in doc["groups"]] == ["Volume", "Revenue", "Shippers"]

    tiles = {m["label"]: m for g in doc["groups"] for m in g["metrics"]}
    assert tiles["Shipments · YTD"]["value"] == "1,200"
    assert tiles["Shipments · YTD"]["delta"] == "+20.0% vs YTD to Jan 20, 2026"
    assert tiles["Shipments · YTD"]["tone"] == "up"
    assert tiles["Invoiced · YTD"]["value"] == "$1.80M"
    assert tiles["Yield per shipment · YTD"]["value"] == "$1,500"
    assert tiles["Active shippers · YTD"]["value"] == "212"
    assert tiles["New shippers · YTD"]["value"] == "40"


def test_comparisons_run_to_the_same_day_last_year() -> None:
    # The whole point of the v1.1.0 port: "to date" must compare like with like.
    doc = emit(fake_runner(SAMPLE), "a stand-in", today=TODAY)
    tiles = {m["label"]: m for g in doc["groups"] for m in g["metrics"]}
    assert "Jan 1–20, 2026" in tiles["Shipments · Jan to date"]["delta"]
    assert "YTD to Jan 20, 2026" in tiles["Shipments · YTD"]["delta"]


def test_leap_day_falls_back_rather_than_raising() -> None:
    assert same_day_last_year(date(2028, 2, 29)) == date(2027, 2, 28)
    assert same_day_last_year(date(2027, 3, 1)) == date(2026, 3, 1)


def test_every_tile_carries_the_contract_fields() -> None:
    # The dashboard renders these as given. A missing field would render blank
    # rather than loudly, so the shape is pinned here instead.
    doc = emit(fake_runner(SAMPLE), "a stand-in", today=TODAY)
    for group in doc["groups"]:
        for metric in group["metrics"]:
            assert {"label", "value", "delta", "tone", "note"} <= set(metric)
            assert metric["tone"] in {"up", "down", "flat", "none"}
            assert isinstance(metric["value"], str) and metric["value"] != ""


def test_yield_says_unknown_rather_than_dividing_by_zero() -> None:
    empty = {k: dict.fromkeys(v, 0.0) for k, v in SAMPLE.items()}
    doc = emit(fake_runner(empty), "a stand-in", today=TODAY)
    tiles = {m["label"]: m for g in doc["groups"] for m in g["metrics"]}
    assert tiles["Yield per shipment · YTD"]["value"] == "unknown"
    assert tiles["Shipments · YTD"]["delta"] == "no YTD to Jan 20, 2026 baseline"
