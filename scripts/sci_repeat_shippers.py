"""Repeat-shipping behaviour across Dignity locations, for the 2 December deck.

PURPOSE
    Answers "once a location ships with us, does it keep shipping?" with counts rather
    than an impression. The figures go in front of SCI, so they are traceable and
    re-runnable (`CLAUDE.md` §7.3, §9.3).

THE CLAIM THIS SUPPORTS, AND THE ONE IT DOES NOT
    Supported: repeat locations account for essentially all of the volume, and a
    location that returns ships a lot.
    **Not supported: "it is rare that anyone goes back."** A large minority of
    locations shipped exactly once. The script prints that figure deliberately, because
    it is the first thing a sceptical reader will ask for.

INPUT    data/derived/sci-location-trajectory.csv (produced by
         scripts/sci_relationship_evidence.py; 248 Dignity locations, per-year counts)
OUTPUT   data/derived/sci-repeat-shippers.csv (+ .meta.json), one metric per row

USAGE    python3 scripts/sci_repeat_shippers.py

OWNER    data-analyst · DATE 2026-11-28 · VERSION 1.0.0
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_VERSION = "1.0.0"
REPO = Path(__file__).resolve().parent.parent
SOURCE = REPO / "data" / "derived" / "sci-location-trajectory.csv"
OUT = REPO / "data" / "derived" / "sci-repeat-shippers.csv"

YEAR_COLUMNS = (
    "bookings_2023",
    "bookings_2024",
    "bookings_2025",
    "bookings_2026_to_cut",
)
HEAVY_THRESHOLD = 50


def load_locations() -> list[dict[str, str]]:
    """Read the published per-location trajectory."""
    if not SOURCE.is_file():
        raise FileNotFoundError(
            f"{SOURCE} not found. Run scripts/sci_relationship_evidence.py first."
        )
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required = ("funeral_home_id", "bookings_all_years", *YEAR_COLUMNS)
        missing = [c for c in required if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{SOURCE.name} is missing expected columns: {missing}")
        rows = list(reader)
    if not rows:
        raise ValueError(f"{SOURCE.name} holds no rows")
    return rows


def count(row: dict[str, str], column: str) -> int:
    """One booking count from a row, tolerating blanks and float-formatted integers."""
    raw = (row.get(column) or "").strip()
    return int(float(raw)) if raw else 0


def summarise(rows: list[dict[str, str]]) -> dict[str, float]:
    """Every repeat-shipping metric the deck quotes, from one pass over the rows."""
    ever = [r for r in rows if count(r, "bookings_all_years") > 0]
    if not ever:
        raise ValueError("no location has any bookings; the source file is wrong")

    once = [r for r in ever if count(r, "bookings_all_years") == 1]
    repeat = [r for r in ever if count(r, "bookings_all_years") > 1]
    total_bookings = sum(count(r, "bookings_all_years") for r in ever)
    repeat_bookings = sum(count(r, "bookings_all_years") for r in repeat)
    multi_year = [
        r for r in ever if sum(1 for c in YEAR_COLUMNS if count(r, c) > 0) > 1
    ]
    active_2023 = [r for r in rows if count(r, "bookings_2023") > 0]
    still_2026 = [r for r in active_2023 if count(r, "bookings_2026_to_cut") > 0]

    if len(once) + len(repeat) != len(ever):
        raise RuntimeError("once and repeat do not partition the ever-shipped set")

    return {
        "locations_ever_shipped": len(ever),
        "locations_shipped_exactly_once": len(once),
        "locations_shipped_more_than_once": len(repeat),
        "pct_of_locations_that_repeated": 100 * len(repeat) / len(ever),
        "total_bookings": total_bookings,
        "bookings_from_repeat_locations": repeat_bookings,
        "pct_of_bookings_from_repeat_locations": 100 * repeat_bookings / total_bookings,
        "mean_bookings_at_a_repeat_location": repeat_bookings / len(repeat),
        "locations_past_50_shipments": sum(
            1 for r in ever if count(r, "bookings_all_years") >= HEAVY_THRESHOLD
        ),
        "locations_shipping_in_2_or_more_years_2023_2026": len(multi_year),
        "locations_active_2023": len(active_2023),
        "of_those_still_active_2026": len(still_2026),
        "pct_of_2023_cohort_still_active_2026": (
            100 * len(still_2026) / len(active_2023) if active_2023 else 0.0
        ),
    }


def main() -> int:
    """Compute, write with meta, print the figures the deck uses."""
    rows = load_locations()
    metrics = summarise(rows)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["metric", "value"])
        for key, value in metrics.items():
            writer.writerow([key, round(value, 2)])

    meta = {
        "script": Path(__file__).name,
        "script_version": SCRIPT_VERSION,
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sources": [str(SOURCE.relative_to(REPO))],
        "rows_in": len(rows),
        "rows_out": len(metrics),
        "limits": [
            "2026 is partial, to the source file's cut date",
            "per-year columns start at 2023; 2022 volume is only in bookings_all_years",
            (
                "a location may hold several OMS records, so a split account "
                "understates repeat behaviour at that location"
            ),
        ],
        "does_not_support": (
            "'it is rare that a location goes back'. See "
            "locations_shipped_exactly_once."
        ),
    }
    OUT.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2) + "\n")

    for key, value in metrics.items():
        print(f"{key:48} {value:,.1f}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
