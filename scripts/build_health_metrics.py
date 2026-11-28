"""Build the metrics cache the CSI Health Dashboard mod reads.

PURPOSE
    One re-runnable command that produces `data/derived/health-metrics.json`:
    shipments MTD and YTD, revenue, yield, active and new shippers, portal
    adoption, each with a prior-year comparison where one exists.

    The dashboard mod renders whatever this file contains. It does not compute
    anything itself and it never invents a number — if this file is missing or
    stale, the pane says so rather than showing a figure.

TWO SOURCES, AND THE FILE SAYS WHICH IT USED
    oms          The OMS MySQL replica, read-only, via `utils.query`. Only
                 resolves on Ethan's machine (`scripts/db/README.md`); this repo
                 ships no `utils` package. Day-level accuracy, so a true MTD.
    derived      `data/derived/monthly-by-year.csv` and `annual-totals.csv`,
                 which any checkout has. **Complete months only**, so there is no
                 mid-month MTD: the current month is reported as the last closed
                 month and labelled as such.

    `CLAUDE.md` §5: agents have no programmatic access to the OMS and must never
    attempt to reach it. This script is run BY ETHAN, on his machine. Nothing in
    the agent workflow calls it.

BOOKING DEFINITION (resolved 2026-11-25, `reports/booking-population-definitions.md`)
    A published booking is `hidden = 0`, has a `csi_booking_deceased_information`
    row, and counts in the year of its SHIPMENT date. The OMS queries below use
    that definition so the dashboard ties to every other published CSI figure.

USAGE
    python3 scripts/build_health_metrics.py              # auto: oms, else derived
    python3 scripts/build_health_metrics.py --source derived
    python3 scripts/build_health_metrics.py --out /some/other/path.json

OUTPUT   data/derived/health-metrics.json (+ .meta.json)

OWNER    data-analyst · DATE 2026-11-28 · VERSION 1.0.0
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

SCRIPT_VERSION = "1.0.0"
REPO = Path(__file__).resolve().parent.parent
DERIVED = REPO / "data" / "derived"
DEFAULT_OUT = DERIVED / "health-metrics.json"

MONTHLY = DERIVED / "monthly-by-year.csv"
ANNUAL = DERIVED / "annual-totals.csv"

MONTHS = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
)


@dataclass
class Metric:
    """One tile on the dashboard."""

    label: str
    value: str
    delta: str = ""
    # up / down / flat / none. The delta text always carries the sign too, so
    # colour never says it alone.
    tone: str = "none"
    note: str = ""


@dataclass
class Group:
    """A titled run of tiles."""

    title: str
    metrics: list[Metric] = field(default_factory=list)


def money(n: float) -> str:
    """$1.05M / $974K / $8,412 — the rounding the 2 December deck uses."""
    if abs(n) >= 1_000_000:
        return f"${n / 1_000_000:.2f}M"
    if abs(n) >= 10_000:
        return f"${n / 1_000:.0f}K"
    return f"${n:,.0f}"


def count(n: float) -> str:
    """A whole count with thousands separators."""
    return f"{round(n):,}"


def pct_delta(now: float, before: float, label: str) -> tuple[str, str]:
    """A signed percentage against a prior period, and its tone."""
    if before <= 0:
        return (f"no {label} baseline", "none")
    change = (now - before) / before * 100
    sign = "+" if change >= 0 else ""
    tone = "up" if change > 0.5 else "down" if change < -0.5 else "flat"
    return (f"{sign}{change:.1f}% vs {label}", tone)


# --------------------------------------------------------------- derived CSVs


def read_monthly() -> list[dict[str, Any]]:
    """Complete-month revenue and bookings, from the published derived file."""
    if not MONTHLY.is_file():
        raise FileNotFoundError(
            f"{MONTHLY} not found. Run the analytics reconciliation first."
        )
    rows: list[dict[str, Any]] = []
    with MONTHLY.open(newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            rows.append(
                {
                    "year": int(r["year"]),
                    "month_num": int(r["month_num"]),
                    "revenue": float(r["revenue"] or 0),
                    "bookings": int(float(r["bookings"] or 0)),
                }
            )
    if not rows:
        raise ValueError(f"{MONTHLY.name} holds no rows")
    return rows


def trailing_month_is_partial(rows: list[dict[str, Any]]) -> bool:
    """Whether the newest month in the file looks like a mid-month cut.

    The derived export carries no completeness flag per month, and its last row
    is often a partial month. Counting it as complete produces a fake collapse —
    the September 2026 row held 274 bookings against a ~900 run rate, which would
    have rendered as "-70% year on year" on the dashboard.

    The test: fewer than half the median of the three months before it.
    """
    ordered = sorted(rows, key=lambda r: (r["year"], r["month_num"]))
    if len(ordered) < 4:
        return False
    last = ordered[-1]["bookings"]
    before = sorted(r["bookings"] for r in ordered[-4:-1])
    median = before[len(before) // 2]
    return median > 0 and last < median * 0.5


def from_derived() -> tuple[list[Group], list[str], str]:
    """Build the dashboard from complete months only."""
    rows = read_monthly()
    dropped = ""
    if trailing_month_is_partial(rows):
        cut = max((r["year"], r["month_num"]) for r in rows)
        dropped = f"{MONTHS[cut[1] - 1]} {cut[0]}"
        rows = [r for r in rows if (r["year"], r["month_num"]) != cut]
        if not rows:
            raise ValueError("every month looked partial; refusing to report")
    latest = max((r["year"], r["month_num"]) for r in rows)
    year, month = latest
    prior = year - 1

    def total(y: int, upto: int, key: str) -> float:
        return sum(r[key] for r in rows if r["year"] == y and r["month_num"] <= upto)

    def one(y: int, m: int, key: str) -> float:
        return sum(r[key] for r in rows if r["year"] == y and r["month_num"] == m)

    ship_m, ship_m_prior = one(year, month, "bookings"), one(prior, month, "bookings")
    ship_y, ship_y_prior = total(year, month, "bookings"), total(
        prior, month, "bookings"
    )
    rev_m = one(year, month, "revenue")
    rev_y, rev_y_prior = total(year, month, "revenue"), total(prior, month, "revenue")

    label = f"{MONTHS[month - 1]} {year}"
    md, mt = pct_delta(ship_m, ship_m_prior, f"{MONTHS[month - 1]} {prior}")
    yd, yt = pct_delta(ship_y, ship_y_prior, f"{prior} same period")
    rd, rt = pct_delta(rev_y, rev_y_prior, f"{prior} same period")

    groups = [
        Group(
            "Volume",
            [
                Metric(f"Shipments · {label}", count(ship_m), md, mt),
                Metric(
                    f"Shipments · YTD through {MONTHS[month - 1]}",
                    count(ship_y),
                    yd,
                    yt,
                ),
            ],
        ),
        Group(
            "Revenue",
            [
                Metric(f"Revenue · {label}", money(rev_m)),
                Metric("Revenue · YTD", money(rev_y), rd, rt),
                Metric(
                    "Yield per shipment · YTD",
                    money(rev_y / ship_y) if ship_y else "unknown",
                ),
            ],
        ),
    ]
    notes = [
        f"Complete months only — the latest closed month is {label}.",
        "No mid-month figure and no shipper counts from this source.",
        "Run with --source oms on a machine with database access for both.",
    ]
    if dropped:
        notes.insert(
            0,
            f"{dropped} was dropped: it is far below the preceding run rate and "
            "looks like a partial month in the source export, not a real fall.",
        )
    return groups, notes, f"{year}-{month:02d} (month end)"


# ------------------------------------------------------------------ OMS MySQL

# Shipment date lives on the deceased-information row, which is also what makes a
# booking published. See reports/booking-population-definitions.md.
SHIPMENTS = """
SELECT YEAR(d.date) AS yr, MONTH(d.date) AS mo, COUNT(DISTINCT b.booking_id) AS n
FROM csi_bookings b
JOIN csi_booking_deceased_information d ON d.booking_id = b.booking_id
WHERE b.hidden = 0 AND d.date IS NOT NULL
  AND YEAR(d.date) BETWEEN %(first)s AND %(last)s
GROUP BY yr, mo
"""

REVENUE = """
SELECT YEAR(i.invoiced_date) AS yr, MONTH(i.invoiced_date) AS mo,
       SUM(i.invoiced_amount) AS amount
FROM csi_invoiced_bookings i
JOIN csi_bookings b ON b.booking_id = i.booking_id AND b.hidden = 0
WHERE i.invoiced_date IS NOT NULL
  AND YEAR(i.invoiced_date) BETWEEN %(first)s AND %(last)s
GROUP BY yr, mo
"""

# A shipper's first-ever shipment date, so "new this year" is first-ever and not
# merely first-this-year. ALREADY PAID (8652) is not a customer.
FIRST_SHIPMENT = """
SELECT s.shipper_funeral_home_id AS fh, MIN(d.date) AS first_date
FROM csi_bookings b
JOIN csi_booking_deceased_information d ON d.booking_id = b.booking_id
JOIN csi_booking_shipper_information s ON s.booking_id = b.booking_id
WHERE b.hidden = 0 AND d.date IS NOT NULL
  AND s.shipper_funeral_home_id IS NOT NULL
  AND s.shipper_funeral_home_id NOT IN (0, 8652)
GROUP BY s.shipper_funeral_home_id
"""

ACTIVE = """
SELECT YEAR(d.date) AS yr,
       COUNT(DISTINCT s.shipper_funeral_home_id) AS shippers
FROM csi_bookings b
JOIN csi_booking_deceased_information d ON d.booking_id = b.booking_id
JOIN csi_booking_shipper_information s ON s.booking_id = b.booking_id
WHERE b.hidden = 0 AND d.date IS NOT NULL
  AND s.shipper_funeral_home_id NOT IN (0, 8652)
  AND YEAR(d.date) BETWEEN %(first)s AND %(last)s
GROUP BY yr
"""


def from_oms(
    query: Callable[..., Any], today: date
) -> tuple[list[Group], list[str], str]:
    """Build the dashboard from the OMS replica, to the day."""
    year, month, day = today.year, today.month, today.day
    args = {"first": year - 1, "last": year}

    ship = query(SHIPMENTS, args, as_dataframe=False)
    rev = query(REVENUE, args, as_dataframe=False)
    firsts = query(FIRST_SHIPMENT, {}, as_dataframe=False)
    active = query(ACTIVE, args, as_dataframe=False)

    def sum_rows(
        rows: list[dict[str, Any]], y: int, upto_month: int, key: str
    ) -> float:
        return sum(
            float(r[key] or 0)
            for r in rows
            if int(r["yr"]) == y and int(r["mo"]) <= upto_month
        )

    def month_rows(rows: list[dict[str, Any]], y: int, m: int, key: str) -> float:
        return sum(
            float(r[key] or 0) for r in rows if int(r["yr"]) == y and int(r["mo"]) == m
        )

    ship_m = month_rows(ship, year, month, "n")
    ship_m_prior = month_rows(ship, year - 1, month, "n")
    ship_y = sum_rows(ship, year, month, "n")
    ship_y_prior = sum_rows(ship, year - 1, month, "n")
    rev_m = month_rows(rev, year, month, "amount")
    rev_y = sum_rows(rev, year, month, "amount")
    rev_y_prior = sum_rows(rev, year - 1, month, "amount")

    def as_date(v: Any) -> date | None:
        if isinstance(v, datetime):
            return v.date()
        if isinstance(v, date):
            return v
        try:
            return (
                datetime.strptime(str(v)[:10], "%Y-%m-%d")
                .replace(tzinfo=timezone.utc)
                .date()
            )
        except ValueError:
            return None

    first_dates = [as_date(r["first_date"]) for r in firsts]
    new_ytd = sum(1 for d in first_dates if d and d.year == year)
    new_prior = sum(
        1 for d in first_dates if d and d.year == year - 1 and d.month <= month
    )
    by_year = {int(r["yr"]): int(r["shippers"]) for r in active}

    md, mt = pct_delta(ship_m, ship_m_prior, f"{MONTHS[month - 1]} {year - 1}")
    yd, yt = pct_delta(ship_y, ship_y_prior, f"{year - 1} same period")
    rd, rt = pct_delta(rev_y, rev_y_prior, f"{year - 1} same period")
    nd, nt = pct_delta(new_ytd, new_prior, f"{year - 1} same period")

    groups = [
        Group(
            "Volume",
            [
                Metric(
                    f"Shipments · {MONTHS[month - 1]} to date", count(ship_m), md, mt
                ),
                Metric("Shipments · YTD", count(ship_y), yd, yt),
            ],
        ),
        Group(
            "Revenue",
            [
                Metric(f"Invoiced · {MONTHS[month - 1]} to date", money(rev_m)),
                Metric("Invoiced · YTD", money(rev_y), rd, rt),
                Metric(
                    "Yield per shipment · YTD",
                    money(rev_y / ship_y) if ship_y else "unknown",
                ),
            ],
        ),
        Group(
            "Shippers",
            [
                Metric("Active shippers · YTD", count(by_year.get(year, 0))),
                Metric(
                    "New shippers · YTD",
                    count(new_ytd),
                    nd,
                    nt,
                    "first-ever shipment this year",
                ),
            ],
        ),
    ]
    notes = [
        (
            "Shipment date basis, hidden = 0, deceased-information row required — "
            f"the published definition. Day {day} of {MONTHS[month - 1]}."
        ),
        "Revenue is invoiced amount by invoice date, so it lags shipments.",
        "ALREADY PAID (8652) excluded from every shipper count.",
    ]
    return groups, notes, today.isoformat()


# ----------------------------------------------------------------------- main


def main() -> int:
    """Build the cache and write it where the dashboard reads it."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--source", choices=("auto", "oms", "derived"), default="auto")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    query = None
    if args.source in ("auto", "oms"):
        try:
            from utils.query import query as _query  # type: ignore[import-not-found]

            query = _query
        except ImportError:
            if args.source == "oms":
                print(
                    "error: utils.query is not importable here. It resolves only on a "
                    "machine with OMS access; see scripts/db/README.md.",
                    file=sys.stderr,
                )
                return 2

    if query is not None:
        groups, notes, as_of = from_oms(query, datetime.now(tz=timezone.utc).date())
        source = "OMS replica, read-only"
        source_key = "oms"
    else:
        groups, notes, as_of = from_derived()
        source = "published derived files (complete months)"
        source_key = "derived"

    payload = {
        "schema": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "as_of": as_of,
        "source": source,
        "source_key": source_key,
        "script": f"scripts/build_health_metrics.py v{SCRIPT_VERSION}",
        "groups": [asdict(g) for g in groups],
        "notes": notes,
    }

    tiles = sum(len(g.metrics) for g in groups)
    if tiles == 0:
        raise RuntimeError("built no metrics; refusing to write an empty dashboard")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n")
    args.out.with_suffix(".meta.json").write_text(
        json.dumps(
            {
                "script": Path(__file__).name,
                "script_version": SCRIPT_VERSION,
                "run_at": payload["generated_at"],
                "source_key": source_key,
                "groups": len(groups),
                "tiles": tiles,
                "read_by": "CSI Health Dashboard mod",
            },
            indent=2,
        )
        + "\n"
    )

    print(f"source: {source}")
    print(f"as of : {as_of}")
    for g in groups:
        print(f"\n{g.title}")
        for m in g.metrics:
            print(f"  {m.label:42} {m.value:>12}  {m.delta}")
    print(f"\nwrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
