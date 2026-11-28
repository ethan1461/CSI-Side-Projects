"""Standalone exporter for the CSI Health Dashboard. Run it in a session with DB access.

WHY THIS FILE IS SELF-CONTAINED
    It is meant to be handed to a different Claude session — one that can reach a
    database this session cannot. It imports nothing from this repo, hardcodes no
    credentials, and writes one JSON document whose shape the dashboard reads. Copy
    the file alone and it works.

WHAT IT PRODUCES
    A single JSON object on stdout (and to --out if given):

      {"schema": 1, "generated_at": "...", "as_of": "...", "source": "...",
       "groups": [{"title": "...", "metrics": [
          {"label": "...", "value": "...", "delta": "...", "tone": "up|down|flat|none",
           "note": "..."}]}],
       "notes": ["..."]}

    `value` and `delta` are PRE-FORMATTED STRINGS. The dashboard renders them as
    given and computes nothing, so this script owns every number and every
    comparison. Adding a metric means adding an entry here — no change to the page.

HOW TO CONNECT, in the order it tries
    1. `from utils.query import query` — the helper on Ethan's machine.
    2. `--dsn` or the `CSI_DB_DSN` environment variable, through SQLAlchemy:
         mysql+pymysql://user:pass@host:3306/erp_production
         postgresql+psycopg://user:pass@host:5432/app
       Pass it in the environment. Never paste a DSN into a chat.

RUN DISCOVERY FIRST
    The metric SQL below is written against the OMS MySQL schema. If the database
    you are pointed at is a different one (the Next.js app's own database, for
    instance), the table names will not match and the queries will fail loudly.

        python3 export_health_metrics.py --discover

    prints the tables and columns that look relevant. Send that output back and the
    queries get rewritten for that schema before anyone runs --emit.

        python3 export_health_metrics.py --emit            # the real thing
        python3 export_health_metrics.py --emit --out health-metrics.json

SAFETY
    Read-only. Every statement is a SELECT; the script refuses to run anything else.
    It selects no decedent or family column — counts and sums only (`CLAUDE.md` §7.2).
    If a query you add needs a name column to join, aggregate it away before it
    leaves the database.

OWNER   data-analyst · DATE 2026-11-28 · VERSION 1.0.0
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from typing import Any

SCHEMA_VERSION = 1
SCRIPT_VERSION = "1.0.0"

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

# Only a statement starting with SELECT or WITH may run. Belt and braces: the
# connection should be read-only too, but this file may outlive that assumption.
SAFE = re.compile(r"^\s*(select|with)\b", re.IGNORECASE)


# --------------------------------------------------------------- connecting


def make_runner(dsn: str | None) -> tuple[Any, str]:
    """Return (run, description). `run(sql, params)` gives a list of dicts."""
    if dsn is None:
        try:
            from utils.query import query as _q  # type: ignore[import-not-found]

            def run_helper(sql: str, params: dict[str, Any]) -> list[dict[str, Any]]:
                if not SAFE.match(sql):
                    raise ValueError("refusing a non-SELECT statement")
                return list(_q(sql, params, as_dataframe=False))

            return run_helper, "OMS replica via utils.query (read-only)"
        except ImportError:
            pass
        dsn = os.environ.get("CSI_DB_DSN")

    if not dsn:
        raise SystemExit(
            "No connection. Either `utils.query` must be importable, or pass --dsn, "
            "or set CSI_DB_DSN. See this file's header."
        )

    try:
        from sqlalchemy import create_engine, text  # type: ignore[import-not-found]
    except ImportError as exc:
        raise SystemExit(
            "SQLAlchemy is not installed here. pip install sqlalchemy, plus a driver "
            "(pymysql for MySQL, psycopg for Postgres)."
        ) from exc

    engine = create_engine(dsn)

    def run_dsn(sql: str, params: dict[str, Any]) -> list[dict[str, Any]]:
        if not SAFE.match(sql):
            raise ValueError("refusing a non-SELECT statement")
        with engine.connect() as conn:
            rows = conn.execute(text(sql), params).mappings().all()
        return [dict(r) for r in rows]

    scrubbed = re.sub(r"//[^@]*@", "//***@", dsn)
    return run_dsn, f"database at {scrubbed}"


# --------------------------------------------------------------- discovery

DISCOVER_HINTS = (
    "booking",
    "shipment",
    "invoice",
    "funeral",
    "shipper",
    "customer",
    "order",
    "deceased",
    "revenue",
)


def discover(run: Any) -> None:
    """Print the tables and columns a metric query might need."""
    rows: list[dict[str, Any]] = []
    for sql in (
        # MySQL / Postgres both expose information_schema.
        """SELECT table_schema AS sch, table_name AS tbl, column_name AS col,
                  data_type AS typ
           FROM information_schema.columns
           WHERE table_schema NOT IN
                 ('information_schema','mysql','performance_schema','sys','pg_catalog')
           ORDER BY table_schema, table_name, ordinal_position""",
    ):
        try:
            rows = run(sql, {})
            break
        except Exception as exc:  # noqa: BLE001 - report and stop, never swallow
            print(f"discovery query failed: {exc}", file=sys.stderr)
            return

    by_table: dict[str, list[str]] = {}
    for r in rows:
        key = f"{r['sch']}.{r['tbl']}"
        by_table.setdefault(key, []).append(f"{r['col']} {r['typ']}")

    hit = {
        t: cols
        for t, cols in by_table.items()
        if any(h in t.lower() for h in DISCOVER_HINTS)
    }
    print(f"{len(by_table)} tables total; {len(hit)} match the metric hints\n")
    for t in sorted(hit):
        print(f"{t}")
        for c in hit[t]:
            print(f"    {c}")
    print(
        "\nSend this back. The metric SQL is written against the OMS MySQL schema "
        "and will be rewritten to match whatever this shows."
    )


# ---------------------------------------------------- the metric queries

# Written against the OMS MySQL schema. The published booking definition
# (reports/booking-population-definitions.md): hidden = 0, a deceased-information
# row present, counted in the year of its SHIPMENT date. Keep that definition if
# you port these — it is what every other published CSI figure uses.
Q_SHIPMENTS = """
SELECT YEAR(d.date) AS yr, MONTH(d.date) AS mo, COUNT(DISTINCT b.booking_id) AS n
FROM csi_bookings b
JOIN csi_booking_deceased_information d ON d.booking_id = b.booking_id
WHERE b.hidden = 0 AND d.date IS NOT NULL
  AND YEAR(d.date) IN (:this_year, :last_year)
GROUP BY yr, mo
"""

Q_REVENUE = """
SELECT YEAR(i.invoiced_date) AS yr, MONTH(i.invoiced_date) AS mo,
       SUM(i.invoiced_amount) AS amount
FROM csi_invoiced_bookings i
JOIN csi_bookings b ON b.booking_id = i.booking_id AND b.hidden = 0
WHERE i.invoiced_date IS NOT NULL
  AND YEAR(i.invoiced_date) IN (:this_year, :last_year)
GROUP BY yr, mo
"""

# A shipper's first-ever shipment, so "new" means new to CSI, not new this year.
# 8652 is the ALREADY PAID placeholder and is not a customer.
Q_NEW_SHIPPERS = """
SELECT YEAR(first_date) AS yr, MONTH(first_date) AS mo, COUNT(*) AS n
FROM (
  SELECT s.shipper_funeral_home_id AS fh, MIN(d.date) AS first_date
  FROM csi_bookings b
  JOIN csi_booking_deceased_information d ON d.booking_id = b.booking_id
  JOIN csi_booking_shipper_information s ON s.booking_id = b.booking_id
  WHERE b.hidden = 0 AND d.date IS NOT NULL
    AND s.shipper_funeral_home_id NOT IN (0, 8652)
  GROUP BY s.shipper_funeral_home_id
) firsts
WHERE first_date IS NOT NULL
GROUP BY yr, mo
"""

Q_ACTIVE_SHIPPERS = """
SELECT YEAR(d.date) AS yr, COUNT(DISTINCT s.shipper_funeral_home_id) AS n
FROM csi_bookings b
JOIN csi_booking_deceased_information d ON d.booking_id = b.booking_id
JOIN csi_booking_shipper_information s ON s.booking_id = b.booking_id
WHERE b.hidden = 0 AND d.date IS NOT NULL
  AND s.shipper_funeral_home_id NOT IN (0, 8652)
  AND YEAR(d.date) IN (:this_year, :last_year)
GROUP BY yr
"""


# --------------------------------------------------------------- formatting


def money(n: float) -> str:
    """$1.05M / $974K / $8,412."""
    if abs(n) >= 1_000_000:
        return f"${n / 1_000_000:.2f}M"
    if abs(n) >= 10_000:
        return f"${n / 1_000:.0f}K"
    return f"${n:,.0f}"


def whole(n: float) -> str:
    """A count with thousands separators."""
    return f"{round(n):,}"


def delta(now: float, before: float, label: str) -> tuple[str, str]:
    """A signed percentage and its tone. The text carries the sign itself, so
    colour is never the only thing saying which way a number went."""
    if before <= 0:
        return (f"no {label} baseline", "none")
    change = (now - before) / before * 100
    sign = "+" if change >= 0 else ""
    tone = "up" if change > 0.5 else "down" if change < -0.5 else "flat"
    return (f"{sign}{change:.1f}% vs {label}", tone)


def tile(
    label: str, value: str, d: tuple[str, str] | None = None, note: str = ""
) -> dict[str, Any]:
    """One dashboard tile in the contract's shape."""
    return {
        "label": label,
        "value": value,
        "delta": d[0] if d else "",
        "tone": d[1] if d else "none",
        "note": note,
    }


# --------------------------------------------------------------------- emit


def emit(run: Any, source: str) -> dict[str, Any]:
    """Run every metric query and assemble the dashboard document."""
    today = datetime.now(tz=timezone.utc).date()
    year, month = today.year, today.month
    args = {"this_year": year, "last_year": year - 1}

    ship = run(Q_SHIPMENTS, args)
    rev = run(Q_REVENUE, args)
    new = run(Q_NEW_SHIPPERS, {})
    active = run(Q_ACTIVE_SHIPPERS, args)

    def ytd(rows: list[dict[str, Any]], y: int, key: str) -> float:
        return sum(
            float(r[key] or 0)
            for r in rows
            if int(r["yr"]) == y and int(r["mo"]) <= month
        )

    def mtd(rows: list[dict[str, Any]], y: int, key: str) -> float:
        return sum(
            float(r[key] or 0)
            for r in rows
            if int(r["yr"]) == y and int(r["mo"]) == month
        )

    this_month = MONTHS[month - 1]
    last = f"{year - 1} same period"

    ship_m, ship_m0 = mtd(ship, year, "n"), mtd(ship, year - 1, "n")
    ship_y, ship_y0 = ytd(ship, year, "n"), ytd(ship, year - 1, "n")
    rev_m = mtd(rev, year, "amount")
    rev_y, rev_y0 = ytd(rev, year, "amount"), ytd(rev, year - 1, "amount")
    new_y, new_y0 = ytd(new, year, "n"), ytd(new, year - 1, "n")
    active_now = next((int(r["n"]) for r in active if int(r["yr"]) == year), 0)

    groups = [
        {
            "title": "Volume",
            "metrics": [
                tile(
                    f"Shipments · {this_month} to date",
                    whole(ship_m),
                    delta(ship_m, ship_m0, f"{this_month} {year - 1}"),
                ),
                tile("Shipments · YTD", whole(ship_y), delta(ship_y, ship_y0, last)),
            ],
        },
        {
            "title": "Revenue",
            "metrics": [
                tile(f"Invoiced · {this_month} to date", money(rev_m)),
                tile("Invoiced · YTD", money(rev_y), delta(rev_y, rev_y0, last)),
                tile(
                    "Yield per shipment · YTD",
                    money(rev_y / ship_y) if ship_y else "unknown",
                ),
            ],
        },
        {
            "title": "Shippers",
            "metrics": [
                tile("Active shippers · YTD", whole(active_now)),
                tile(
                    "New shippers · YTD",
                    whole(new_y),
                    delta(new_y, new_y0, last),
                    "first-ever shipment with CSI",
                ),
            ],
        },
    ]

    return {
        "schema": SCHEMA_VERSION,
        "generated_at": datetime.now(tz=timezone.utc).isoformat(timespec="seconds"),
        "as_of": today.isoformat(),
        "source": source,
        "script": f"export_health_metrics.py v{SCRIPT_VERSION}",
        "groups": groups,
        "notes": [
            (
                "Shipments: hidden = 0, a deceased-information row present, counted "
                "by shipment date — the published CSI definition."
            ),
            "Revenue is invoiced amount by invoice date, so it lags shipments.",
            "ALREADY PAID (8652) is excluded from every shipper count.",
            (
                f"Month to date is day {today.day} of {this_month}; the prior-year "
                "comparison uses the whole of that month, so early in a month it "
                "reads low."
            ),
        ],
    }


def main() -> int:
    """Discover the schema, or emit the dashboard document."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument(
        "--discover",
        action="store_true",
        help="print candidate tables and columns, run nothing else",
    )
    p.add_argument("--emit", action="store_true", help="run the metric queries")
    p.add_argument("--dsn", default=None, help="SQLAlchemy URL; else CSI_DB_DSN")
    p.add_argument("--out", default=None, help="also write the JSON here")
    args = p.parse_args()

    if not args.discover and not args.emit:
        p.error("pass --discover first, then --emit")

    run, source = make_runner(args.dsn)
    print(f"connected: {source}", file=sys.stderr)

    if args.discover:
        discover(run)
        return 0

    doc = emit(run, source)
    text = json.dumps(doc, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        print(f"wrote {args.out}", file=sys.stderr)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
