"""Known-answer tests for the standalone health-metrics exporter.

This script runs in a session that cannot ask questions, against a database this
session cannot see. Everything that does not need the database is pinned here, so
the only thing left to go wrong over there is the SQL.

OWNER data-analyst · DATE 2026-11-28
"""

from __future__ import annotations

import sys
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


def fake_runner(year: int) -> Any:
    """Stand in for the database with one known month of each measure."""
    rows = {
        Q_SHIPMENTS: [
            {"yr": year, "mo": 1, "n": 100},
            {"yr": year - 1, "mo": 1, "n": 80},
        ],
        Q_REVENUE: [
            {"yr": year, "mo": 1, "amount": 150_000},
            {"yr": year - 1, "mo": 1, "amount": 120_000},
        ],
        Q_NEW_SHIPPERS: [
            {"yr": year, "mo": 1, "n": 9},
            {"yr": year - 1, "mo": 1, "n": 6},
        ],
        Q_ACTIVE_SHIPPERS: [{"yr": year, "n": 212}],
    }

    def run(sql: str, _params: dict[str, Any]) -> list[dict[str, Any]]:
        return rows[sql]

    return run


def test_emit_builds_the_contract_the_dashboard_reads(monkeypatch: Any) -> None:
    import export_health_metrics as mod

    class FixedDate:
        @staticmethod
        def now(tz: Any = None) -> Any:
            import datetime as real

            return real.datetime(2027, 1, 20, 12, 0, tzinfo=real.timezone.utc)

    monkeypatch.setattr(mod, "datetime", FixedDate)
    doc = emit(fake_runner(2027), "a stand-in")

    assert doc["schema"] == SCHEMA_VERSION
    assert doc["as_of"] == "2027-01-20"
    assert doc["source"] == "a stand-in"
    assert [g["title"] for g in doc["groups"]] == ["Volume", "Revenue", "Shippers"]

    tiles = {m["label"]: m for g in doc["groups"] for m in g["metrics"]}
    assert tiles["Shipments · YTD"]["value"] == "100"
    assert tiles["Shipments · YTD"]["delta"] == "+25.0% vs 2026 same period"
    assert tiles["Shipments · YTD"]["tone"] == "up"
    assert tiles["Invoiced · YTD"]["value"] == "$150K"
    assert tiles["Yield per shipment · YTD"]["value"] == "$1,500"
    assert tiles["Active shippers · YTD"]["value"] == "212"
    assert tiles["New shippers · YTD"]["value"] == "9"


def test_every_tile_carries_the_five_contract_fields(monkeypatch: Any) -> None:
    # The dashboard renders these as given. A missing field would render blank
    # rather than loudly, so the shape is pinned here instead.
    import export_health_metrics as mod

    class FixedDate:
        @staticmethod
        def now(tz: Any = None) -> Any:
            import datetime as real

            return real.datetime(2027, 1, 20, 12, 0, tzinfo=real.timezone.utc)

    monkeypatch.setattr(mod, "datetime", FixedDate)
    doc = emit(fake_runner(2027), "a stand-in")

    for group in doc["groups"]:
        for metric in group["metrics"]:
            assert set(metric) == {"label", "value", "delta", "tone", "note"}
            assert metric["tone"] in {"up", "down", "flat", "none"}
            assert isinstance(metric["value"], str) and metric["value"] != ""


def test_yield_says_unknown_rather_than_dividing_by_zero(monkeypatch: Any) -> None:
    import export_health_metrics as mod

    class FixedDate:
        @staticmethod
        def now(tz: Any = None) -> Any:
            import datetime as real

            return real.datetime(2027, 1, 20, 12, 0, tzinfo=real.timezone.utc)

    monkeypatch.setattr(mod, "datetime", FixedDate)

    def empty(sql: str, _params: dict[str, Any]) -> list[dict[str, Any]]:
        return [{"yr": 2027, "n": 0}] if sql is Q_ACTIVE_SHIPPERS else []

    doc = emit(empty, "a stand-in")
    tiles = {m["label"]: m for g in doc["groups"] for m in g["metrics"]}
    assert tiles["Yield per shipment · YTD"]["value"] == "unknown"
