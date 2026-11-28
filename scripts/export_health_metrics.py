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

OWNER   data-analyst · DATE 2026-11-28 · VERSION 1.1.0 (ported to the live text-date schema)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import date, datetime, timezone
from typing import Any

SCHEMA_VERSION = 1
SCRIPT_VERSION = "1.1.0"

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

# v1.1.0 port to the live OMS schema (erp_production). What changed and why:
#   - Every date column here is TEXT, not DATE. `csi_booking_deceased_information.date`
#     is mostly MM/DD/YYYY with some YYYY-MM-DD; `csi_invoiced_bookings.invoiced_date`
#     is MM/DD/YYYY; `invoiced_amount` is TEXT (all numeric). YEAR()/MONTH() on that
#     text returns NULL, so v1.0.0 would have reported zero everywhere. SHIP_DATE below
#     is the parse the backend analytics module uses (analytics_dates._shipment_date_sql),
#     which reproduces the published 10,571 / 10,867 / 10,985 exactly.
#   - utils.query takes %(name)s parameters, not :name. Window bounds are now Python
#     `date` objects rendered as ISO literals, so no driver-specific placeholders.
#   - Windows are bounded to TODAY and to the same calendar day last year, so "to date"
#     compares like with like and future-dated shipments booked ahead are not counted.
SHIP_DATE = """COALESCE(
    STR_TO_DATE(d.date, '%m/%d/%Y'),
    STR_TO_DATE(d.date, '%Y-%m-%d'),
    CASE WHEN d.date REGEXP '^[0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}}' THEN CAST(d.date AS DATE) END)"""

INV_DATE = "STR_TO_DATE(i.invoiced_date, '%m/%d/%Y')"

# Four windows: month to date and year to date, this year and the same span last year.
WINDOWS = """
SUM(dt BETWEEN '{m0}' AND '{t0}') AS mtd_now,
SUM(dt BETWEEN '{m1}' AND '{t1}') AS mtd_prev,
SUM(dt BETWEEN '{y0}' AND '{t0}') AS ytd_now,
SUM(dt BETWEEN '{y1}' AND '{t1}') AS ytd_prev"""

# Published booking: hidden = 0, a deceased-information row, dated by shipment date.
# Only the date column is read from that table; nothing else leaves the database.
Q_SHIPMENTS = (
    """
SELECT"""
    + WINDOWS
    + """
FROM (SELECT """
    + SHIP_DATE
    + """ AS dt
      FROM csi_bookings b
      JOIN csi_booking_deceased_information d ON d.booking_id = b.booking_id
      WHERE b.hidden = 0) x
WHERE dt BETWEEN '{y1}' AND '{t0}'
"""
)

Q_REVENUE = (
    """
SELECT
  SUM(CASE WHEN dt BETWEEN '{m0}' AND '{t0}' THEN amt END) AS mtd_now,
  SUM(CASE WHEN dt BETWEEN '{m1}' AND '{t1}' THEN amt END) AS mtd_prev,
  SUM(CASE WHEN dt BETWEEN '{y0}' AND '{t0}' THEN amt END) AS ytd_now,
  SUM(CASE WHEN dt BETWEEN '{y1}' AND '{t1}' THEN amt END) AS ytd_prev
FROM (SELECT """
    + INV_DATE
    + """ AS dt, CAST(i.invoiced_amount AS DECIMAL(12,2)) AS amt
      FROM csi_invoiced_bookings i
      JOIN csi_bookings b ON b.booking_id = i.booking_id AND b.hidden = 0) x
WHERE dt BETWEEN '{y1}' AND '{t0}'
"""
)

# Yield: invoiced amount per shipment, over the bookings SHIPPED in the window that
# have an invoice. Same population top and bottom, unlike revenue-by-invoice-date
# divided by shipments-by-ship-date.
Q_YIELD = (
    """
SELECT
  SUM(CASE WHEN dt BETWEEN '{y0}' AND '{t0}' THEN amt END) AS amt_now,
  SUM(dt BETWEEN '{y0}' AND '{t0}') AS n_now,
  SUM(CASE WHEN dt BETWEEN '{y1}' AND '{t1}' THEN amt END) AS amt_prev,
  SUM(dt BETWEEN '{y1}' AND '{t1}') AS n_prev
FROM (SELECT """
    + SHIP_DATE
    + """ AS dt, CAST(i.invoiced_amount AS DECIMAL(12,2)) AS amt
      FROM csi_bookings b
      JOIN csi_booking_deceased_information d ON d.booking_id = b.booking_id
      JOIN csi_invoiced_bookings i ON i.booking_id = b.booking_id
      WHERE b.hidden = 0) x
WHERE dt BETWEEN '{y1}' AND '{t0}'
"""
)

# Shipper = the shipping funeral home on the booking. 8652 (ALREADY PAID) and 0 are
# placeholders, not customers. "New" = first-ever shipment with CSI falls in the window.
SHIPPER_ROWS = (
    """
SELECT s.shipper_funeral_home_id AS fh, """
    + SHIP_DATE
    + """ AS dt
FROM csi_bookings b
JOIN csi_booking_deceased_information d ON d.booking_id = b.booking_id
JOIN csi_booking_shipper_information s ON s.booking_id = b.booking_id
WHERE b.hidden = 0
  AND s.shipper_funeral_home_id IS NOT NULL
  AND s.shipper_funeral_home_id NOT IN (0, 8652)
"""
)

Q_ACTIVE_SHIPPERS = (
    """
SELECT COUNT(DISTINCT CASE WHEN dt BETWEEN '{y0}' AND '{t0}' THEN fh END) AS ytd_now,
       COUNT(DISTINCT CASE WHEN dt BETWEEN '{y1}' AND '{t1}' THEN fh END) AS ytd_prev
FROM ("""
    + SHIPPER_ROWS
    + """) x
"""
)

Q_NEW_SHIPPERS = (
    """
SELECT"""
    + WINDOWS
    + """
FROM (SELECT fh, MIN(dt) AS dt FROM ("""
    + SHIPPER_ROWS
    + """) x
      WHERE dt IS NOT NULL GROUP BY fh) firsts
"""
)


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


def same_day_last_year(d: date) -> date:
    """The same calendar day a year earlier; Feb 29 falls back to Feb 28."""
    try:
        return d.replace(year=d.year - 1)
    except ValueError:
        return d.replace(year=d.year - 1, day=28)


def emit(run: Any, source: str, today: date | None = None) -> dict[str, Any]:
    """Run every metric query and assemble the dashboard document."""
    today = today or datetime.now(tz=timezone.utc).date()
    prev = same_day_last_year(today)
    bounds = {
        "t0": today.isoformat(),
        "t1": prev.isoformat(),
        "m0": today.replace(day=1).isoformat(),
        "m1": prev.replace(day=1).isoformat(),
        "y0": today.replace(month=1, day=1).isoformat(),
        "y1": prev.replace(month=1, day=1).isoformat(),
    }

    def one(sql: str) -> dict[str, float]:
        row = run(sql.format(**bounds), {})[0]
        return {k: float(v or 0) for k, v in row.items()}

    ship = one(Q_SHIPMENTS)
    rev = one(Q_REVENUE)
    yld = one(Q_YIELD)
    active = one(Q_ACTIVE_SHIPPERS)
    new = one(Q_NEW_SHIPPERS)

    mon = MONTHS[today.month - 1]
    vs_m = f"{mon} 1–{prev.day}, {prev.year}"
    vs_y = f"YTD to {mon} {prev.day}, {prev.year}"

    def per(a: float, n: float) -> float | None:
        return a / n if n else None

    y_now, y_prev = per(yld["amt_now"], yld["n_now"]), per(
        yld["amt_prev"], yld["n_prev"]
    )

    groups = [
        {
            "title": "Volume",
            "metrics": [
                tile(
                    f"Shipments · {mon} to date",
                    whole(ship["mtd_now"]),
                    delta(ship["mtd_now"], ship["mtd_prev"], vs_m),
                ),
                tile(
                    "Shipments · YTD",
                    whole(ship["ytd_now"]),
                    delta(ship["ytd_now"], ship["ytd_prev"], vs_y),
                ),
            ],
        },
        {
            "title": "Revenue",
            "metrics": [
                tile(
                    f"Invoiced · {mon} to date",
                    money(rev["mtd_now"]),
                    delta(rev["mtd_now"], rev["mtd_prev"], vs_m),
                    "by invoice date",
                ),
                tile(
                    "Invoiced · YTD",
                    money(rev["ytd_now"]),
                    delta(rev["ytd_now"], rev["ytd_prev"], vs_y),
                    "by invoice date",
                ),
                tile(
                    "Yield per shipment · YTD",
                    money(y_now) if y_now is not None else "unknown",
                    (
                        delta(y_now, y_prev, vs_y)
                        if y_now is not None and y_prev
                        else None
                    ),
                    f"invoiced amount ÷ invoiced shipments ({whole(yld['n_now'])} shipped YTD)",
                ),
            ],
        },
        {
            "title": "Shippers",
            "metrics": [
                tile(
                    "Active shippers · YTD",
                    whole(active["ytd_now"]),
                    delta(active["ytd_now"], active["ytd_prev"], vs_y),
                    "funeral homes with ≥1 shipment",
                ),
                tile(
                    "New shippers · YTD",
                    whole(new["ytd_now"]),
                    delta(new["ytd_now"], new["ytd_prev"], vs_y),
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
                "Shipments: hidden = 0, a deceased-information row present, counted by "
                "shipment date — the published CSI definition."
            ),
            (
                f"Every comparison is to the same span last year: through {mon} "
                f"{prev.day}, {prev.year}. Shipments dated after today are not counted."
            ),
            "Revenue is invoiced amount by invoice date, so it lags shipments.",
            (
                "Yield divides invoiced amount by the count of shipments in the window that "
                "have an invoice, so numerator and denominator are the same bookings. "
                "Recent shipments not yet invoiced are left out, not counted as $0."
            ),
            (
                "Shipper = the shipping funeral home on the booking. ALREADY PAID (8652) "
                "is excluded from every shipper count."
            ),
            (
                "New and active shipper counts are by funeral-home record, not "
                "deduplicated business. Of 2026's new shippers so far, 288 of 394 have "
                "shipped once (145 of 274 in 2025), so part of the rise may be duplicate "
                "or one-off records rather than new customers. Check before quoting it."
            ),
            (
                "About 690 bookings have a shipment date that cannot be parsed or is "
                "mistyped (e.g. year 2060); they fall outside every window. 26 of them "
                "belong to 2026, so 2026 counts read slightly low."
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
