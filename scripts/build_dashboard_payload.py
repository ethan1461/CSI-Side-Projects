"""Build the WHOLE CSI Health Dashboard payload from the live database, in one run.

RUN THIS IN THE SESSION THAT HAS DATABASE ACCESS. Then make one tool call to push
it to the dashboard — the two-step at the bottom of this header. Nothing is emailed,
synced or shuttled through a file; the session that can see the data writes straight
to the page, so a refresh is one command and every open dashboard updates live.

    python3 build_dashboard_payload.py --emit --out payload.json

Then, in that same session:

    ArtifactData  action: "set"
                  url: "https://claude.ai/artifact/D9xMTvsoCuz6KsHGgYvZrd"
                  collection: "dashboard"
                  doc_id: "current"
                  file_path: "<absolute path to payload.json>"
                  if_version: <the version the last read reported>

    (Read it first with action "get" on the same collection and doc_id to learn
    `version`. Omit `if_version` only when creating the document for the first time.)

    Re-run both whenever you want the dashboard current. Every browser with the page
    open updates within a second, with no reload and nobody pressing anything.

WHAT IT PRODUCES — the complete document, not a fragment
    {"schema": 1, "generated_at", "as_of", "source", "script",
     "groups": [{"title", "metrics": [{"label","value","delta","tone","note","caution"}]}],
     "series": [{"id","title","fmt","months","current","prior","source","caution"}],
     "notes": [...]}

    `value` and `delta` are PRE-FORMATTED STRINGS. The page renders them as given and
    computes nothing, so this script owns every number on screen. Adding a metric is
    adding a tile here; the page picks it up with no change.

WHAT v2.0.0 ADDS OVER v1.1.0
    1. A MONTHLY SERIES through the current month, for the two trend charts. v1.1.0
       emitted tiles only, so the charts were running on a stale CSV that stopped at
       August. The database has every month; this reads it.
    2. COMPUTED CAUTIONS. Three figures in the first real snapshot misled at face
       value, and a human wrote the warnings by hand. Hand-written warnings go stale
       the moment the numbers move, so each is now derived every run:
         - a year-to-date rate that hides a recent turn
         - an invoice-dated measure lagging behind shipments and yield
         - a new-shipper count inflated by one-and-done records
       If a condition stops being true, its caution disappears by itself.
    3. ONE-AND-DONE SPLIT on new shippers, which is what makes caution 3 measurable
       rather than a suspicion.

SAFETY
    Read-only: every statement is a SELECT and the runner refuses anything else.
    Counts, sums and dates only — no decedent or family column is selected
    (`CLAUDE.md` §7.2). If you add a query that needs a name to join, aggregate it
    away before it leaves the database.

DEFINITIONS THAT MUST NOT DRIFT
    A published booking is `hidden = 0`, has a `csi_booking_deceased_information`
    row, and counts in the year of its SHIPMENT date. That reproduces the published
    10,571 / 10,867 / 10,985 for 2023 / 2024 / 2025 and is what the Dignity deck
    uses. ALREADY PAID (funeral_home_id 8652) is a billing placeholder, not a
    customer, and is excluded from every shipper count.

OWNER   data-analyst · DATE 2026-11-28 · VERSION 2.0.0
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections.abc import Callable
from datetime import date, datetime, timezone
from typing import Any

SCHEMA_VERSION = 1
SCRIPT_VERSION = "2.1.0"
DASHBOARD_URL = "https://claude.ai/artifact/D9xMTvsoCuz6KsHGgYvZrd"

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

SAFE = re.compile(r"^\s*(select|with)\b", re.IGNORECASE)

# A year-to-date rate is called out when the recent stretch diverges from it by more
# than this many percentage points — the "flat year hiding a turn" case.
TURN_POINTS = 2.0
# An invoice-dated measure is called out when it falls this far short of what
# shipments and yield imply, which is the signature of invoice lag rather than a fall.
LAG_POINTS = 5.0


# --------------------------------------------------------------- connecting


def make_runner(dsn: str | None) -> tuple[Callable[..., Any], str]:
    """Return (run, description). `run(sql)` gives a list of dicts."""
    if dsn is None:
        try:
            from utils.query import query as _q  # type: ignore[import-not-found]

            def run_helper(sql: str) -> list[dict[str, Any]]:
                if not SAFE.match(sql):
                    raise ValueError("refusing a non-SELECT statement")
                return list(_q(sql, {}, as_dataframe=False))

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
            "(pymysql for MySQL)."
        ) from exc

    engine = create_engine(dsn)

    def run_dsn(sql: str) -> list[dict[str, Any]]:
        if not SAFE.match(sql):
            raise ValueError("refusing a non-SELECT statement")
        with engine.connect() as conn:
            rows = conn.execute(text(sql)).mappings().all()
        return [dict(r) for r in rows]

    return run_dsn, f"database at {re.sub(r'//[^@]*@', '//***@', dsn)}"


# ---------------------------------------------------- the metric queries

# Every date column involved is TEXT, not DATE. `csi_booking_deceased_information.date`
# is mostly MM/DD/YYYY with some ISO; `csi_invoiced_bookings.invoiced_date` is
# MM/DD/YYYY; `invoiced_amount` is TEXT. YEAR()/MONTH() over that text returns NULL,
# so the parse below is load-bearing — it is the one the backend analytics module
# uses, and it reproduces the published annual totals exactly.
SHIP_DATE = """COALESCE(
    STR_TO_DATE(d.date, '%m/%d/%Y'),
    STR_TO_DATE(d.date, '%Y-%m-%d'),
    CASE WHEN d.date REGEXP '^[0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}}' THEN CAST(d.date AS DATE) END)"""

INV_DATE = "STR_TO_DATE(i.invoiced_date, '%m/%d/%Y')"

WINDOWS = """
SUM(dt BETWEEN '{m0}' AND '{t0}') AS mtd_now,
SUM(dt BETWEEN '{m1}' AND '{t1}') AS mtd_prev,
SUM(dt BETWEEN '{y0}' AND '{t0}') AS ytd_now,
SUM(dt BETWEEN '{y1}' AND '{t1}') AS ytd_prev,
SUM(dt BETWEEN '{r0}' AND '{t0}') AS recent_now,
SUM(dt BETWEEN '{r1}' AND '{t1}') AS recent_prev"""

SHIP_ROWS = "SELECT " + SHIP_DATE + """ AS dt
       FROM csi_bookings b
       JOIN csi_booking_deceased_information d ON d.booking_id = b.booking_id
      WHERE b.hidden = 0"""

Q_SHIPMENTS = (
    "SELECT"
    + WINDOWS
    + """
FROM ("""
    + SHIP_ROWS
    + """) x
WHERE dt BETWEEN '{y1}' AND '{t0}'
"""
)

INV_ROWS = (
    "SELECT " + INV_DATE + """ AS dt, CAST(i.invoiced_amount AS DECIMAL(12,2)) AS amt
       FROM csi_invoiced_bookings i
       JOIN csi_bookings b ON b.booking_id = i.booking_id AND b.hidden = 0"""
)

Q_REVENUE = (
    """
SELECT
  SUM(CASE WHEN dt BETWEEN '{m0}' AND '{t0}' THEN amt END) AS mtd_now,
  SUM(CASE WHEN dt BETWEEN '{m1}' AND '{t1}' THEN amt END) AS mtd_prev,
  SUM(CASE WHEN dt BETWEEN '{y0}' AND '{t0}' THEN amt END) AS ytd_now,
  SUM(CASE WHEN dt BETWEEN '{y1}' AND '{t1}' THEN amt END) AS ytd_prev,
  SUM(CASE WHEN dt BETWEEN '{r0}' AND '{t0}' THEN amt END) AS recent_now,
  SUM(CASE WHEN dt BETWEEN '{r1}' AND '{t1}' THEN amt END) AS recent_prev
FROM ("""
    + INV_ROWS
    + """) x
WHERE dt BETWEEN '{y1}' AND '{t0}'
"""
)

# Yield over the same population top and bottom: bookings SHIPPED in the window that
# carry an invoice. Not revenue-by-invoice-date over shipments-by-ship-date.
Q_YIELD = (
    """
SELECT
  SUM(CASE WHEN dt BETWEEN '{y0}' AND '{t0}' THEN amt END) AS amt_now,
  SUM(dt BETWEEN '{y0}' AND '{t0}') AS n_now,
  SUM(CASE WHEN dt BETWEEN '{y1}' AND '{t1}' THEN amt END) AS amt_prev,
  SUM(dt BETWEEN '{y1}' AND '{t1}') AS n_prev,
  SUM(CASE WHEN dt BETWEEN '{m0}' AND '{t0}' THEN amt END) AS amt_m_now,
  SUM(dt BETWEEN '{m0}' AND '{t0}') AS n_m_now
FROM (SELECT """
    + SHIP_DATE
    + """ AS dt,
             CAST(i.invoiced_amount AS DECIMAL(12,2)) AS amt
      FROM csi_bookings b
      JOIN csi_booking_deceased_information d ON d.booking_id = b.booking_id
      JOIN csi_invoiced_bookings i ON i.booking_id = b.booking_id
      WHERE b.hidden = 0) x
WHERE dt BETWEEN '{y1}' AND '{t0}'
"""
)

SHIPPER_ROWS = "SELECT s.shipper_funeral_home_id AS fh, " + SHIP_DATE + """ AS dt
       FROM csi_bookings b
       JOIN csi_booking_deceased_information d ON d.booking_id = b.booking_id
       JOIN csi_booking_shipper_information s ON s.booking_id = b.booking_id
      WHERE b.hidden = 0
        AND s.shipper_funeral_home_id IS NOT NULL
        AND s.shipper_funeral_home_id NOT IN (0, 8652)"""

Q_ACTIVE_SHIPPERS = (
    """
SELECT COUNT(DISTINCT CASE WHEN dt BETWEEN '{y0}' AND '{t0}' THEN fh END) AS ytd_now,
       COUNT(DISTINCT CASE WHEN dt BETWEEN '{y1}' AND '{t1}' THEN fh END) AS ytd_prev
FROM ("""
    + SHIPPER_ROWS
    + """) x
"""
)

# New shippers, split by whether that home has shipped once ever or come back. The
# split is what makes "the rise is one-off records" measurable instead of a hunch.
Q_NEW_SHIPPERS = (
    """
SELECT
  SUM(first_dt BETWEEN '{y0}' AND '{t0}') AS ytd_now,
  SUM(first_dt BETWEEN '{y1}' AND '{t1}') AS ytd_prev,
  SUM(first_dt BETWEEN '{m0}' AND '{t0}') AS mtd_now,
  SUM(first_dt BETWEEN '{m1}' AND '{t1}') AS mtd_prev,
  SUM(first_dt BETWEEN '{y0}' AND '{t0}' AND shipments = 1) AS once_now,
  SUM(first_dt BETWEEN '{y1}' AND '{t1}' AND shipments = 1) AS once_prev
FROM (SELECT fh, MIN(dt) AS first_dt, COUNT(dt) AS shipments
      FROM ("""
    + SHIPPER_ROWS
    + """) x
      WHERE dt IS NOT NULL GROUP BY fh) firsts
"""
)

# The monthly series behind the two trend charts: every month of this year and last,
# through today. This is what the stale CSV could not provide.
Q_SERIES_SHIPMENTS = (
    """
SELECT YEAR(dt) AS yr, MONTH(dt) AS mo, COUNT(*) AS n
FROM ("""
    + SHIP_ROWS
    + """) x
WHERE dt BETWEEN '{y1}' AND '{t0}'
GROUP BY yr, mo ORDER BY yr, mo
"""
)

Q_SERIES_REVENUE = (
    """
SELECT YEAR(dt) AS yr, MONTH(dt) AS mo, SUM(amt) AS amount
FROM ("""
    + INV_ROWS
    + """) x
WHERE dt BETWEEN '{y1}' AND '{t0}'
GROUP BY yr, mo ORDER BY yr, mo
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


def pct(now: float, before: float) -> float | None:
    """Percentage change, or None when there is no baseline to divide by."""
    return None if before <= 0 else (now - before) / before * 100


def delta(now: float, before: float, label: str) -> tuple[str, str]:
    """A signed percentage and its tone. The text carries the sign, so colour is
    never the only thing saying which way a number went."""
    change = pct(now, before)
    if change is None:
        return (f"no {label} baseline", "none")
    sign = "+" if change >= 0 else ""
    tone = "up" if change > 0.5 else "down" if change < -0.5 else "flat"
    return (f"{sign}{change:.1f}% vs {label}", tone)


def tile(
    label: str,
    value: str,
    d: tuple[str, str] | None = None,
    note: str = "",
    caution: str = "",
) -> dict[str, Any]:
    """One dashboard tile. `caution` renders as a marker and opens in the drawer."""
    out: dict[str, Any] = {
        "label": label,
        "value": value,
        "delta": d[0] if d else "",
        "tone": d[1] if d else "none",
        "note": note,
    }
    if caution:
        out["caution"] = caution
    return out


def same_day_last_year(d: date) -> date:
    """The same calendar day a year earlier; Feb 29 falls back to Feb 28."""
    try:
        return d.replace(year=d.year - 1)
    except ValueError:
        return d.replace(year=d.year - 1, day=28)


def months_back(d: date, n: int) -> date:
    """The first day of the month n months before d's month."""
    total = d.year * 12 + (d.month - 1) - n
    return date(total // 12, total % 12 + 1, 1)


# ------------------------------------------------------- computed cautions


def turn_caution(
    label: str,
    ytd_now: float,
    ytd_prev: float,
    rec_now: float,
    rec_prev: float,
    since: str,
    fmt: Callable[[float], str],
) -> str:
    """Flag a year-to-date rate that hides a different recent rate.

    A flat year built from a good start and a soft finish is the most misread shape
    on a dashboard. Rather than trust a human to notice, compare the two stretches
    every run and say so only when they genuinely diverge.
    """
    whole_year, recent = pct(ytd_now, ytd_prev), pct(rec_now, rec_prev)
    if whole_year is None or recent is None:
        return ""
    if abs(recent - whole_year) < TURN_POINTS:
        return ""
    early_now, early_prev = ytd_now - rec_now, ytd_prev - rec_prev
    early = pct(early_now, early_prev)
    early_txt = f"{early:+.1f}%" if early is not None else "no baseline"
    return (
        f"The year-to-date rate hides a split. Before {since}: {early_txt} "
        f"({fmt(early_now)} vs {fmt(early_prev)}). Since {since}: {recent:+.1f}% "
        f"({fmt(rec_now)} vs {fmt(rec_prev)}). The {label} is in the recent stretch, "
        "not the year."
    )


def lag_caution(
    rev_now: float, rev_prev: float, ship_pct: float | None, yield_pct: float | None
) -> str:
    """Flag an invoice-dated figure that is lagging rather than falling."""
    actual = pct(rev_now, rev_prev)
    if actual is None or ship_pct is None or yield_pct is None:
        return ""
    implied = ((1 + ship_pct / 100) * (1 + yield_pct / 100) - 1) * 100
    if actual >= implied - LAG_POINTS:
        return ""
    return (
        "Invoices are dated when raised, not when the shipment flew, so this month's "
        f"work is still landing. Shipments are {ship_pct:+.1f}% and yield "
        f"{yield_pct:+.1f}%, which implies about {implied:+.1f}% on revenue against "
        f"the {actual:+.1f}% shown — a {implied - actual:.0f} point gap. Read it as "
        "incomplete invoicing, not a fall."
    )


def one_and_done_caution(
    new_now: float, new_prev: float, once_now: float, once_prev: float
) -> str:
    """Flag a new-shipper rise that is mostly records which never came back."""
    if new_now <= 0 or new_prev <= 0:
        return ""
    share_now, share_prev = once_now / new_now * 100, once_prev / new_prev * 100
    if share_now <= share_prev + 1:
        return ""
    kept_now, kept_prev = new_now - once_now, new_prev - once_prev
    kept = pct(kept_now, kept_prev)
    kept_txt = f"{kept:+.1f}%" if kept is not None else "no baseline"
    return (
        f"{whole(once_now)} of the {whole(new_now)} have shipped exactly once "
        f"({share_now:.0f}%), against {whole(once_prev)} of {whole(new_prev)} "
        f"({share_prev:.0f}%) last year. New shippers that came back at least twice: "
        f"{whole(kept_now)} this year vs {whole(kept_prev)} last — {kept_txt}. The "
        "headline is mostly one-off or duplicate records, not new customers."
    )


# ------------------------------------------------------------------- series


def verdict(
    ytd_now: float,
    ytd_prev: float,
    rec_now: float,
    rec_prev: float,
    flagged: int,
    total: int,
) -> dict[str, str]:
    """The one answer at the top of the screen, stated as a condition.

    A dashboard of equally-sized tiles makes the reader find the story. This names
    it: which way the year is going, whether the recent stretch disagrees, and how
    many measures carry a caveat. It is derived from the same figures as the tiles,
    never written by hand, so it cannot drift away from them.

    When nothing is flagged and nothing is falling, it says so plainly — an
    uneventful month should look uneventful.
    """
    year, recent = pct(ytd_now, ytd_prev), pct(rec_now, rec_prev)
    if year is None:
        return {
            "headline": "No baseline to judge against",
            "detail": "",
            "tone": "none",
        }

    def way(v: float | None) -> str:
        if v is None:
            return "flat"
        return "up" if v > 1.0 else "down" if v < -1.0 else "flat"

    y, r = way(year), way(recent)
    phrase = {
        ("up", "up"): "Growing, and still growing",
        ("up", "flat"): "Up on the year, levelling off",
        ("up", "down"): "Up on the year, softening now",
        ("flat", "up"): "Flat year, picking up",
        ("flat", "flat"): "Holding steady",
        ("flat", "down"): "Flat year, softening quarter",
        ("down", "up"): "Down on the year, recovering",
        ("down", "flat"): "Down on the year",
        ("down", "down"): "Down on the year, and still falling",
    }[(y, r)]

    if flagged:
        detail = (
            f"{flagged} of {total} measures need a second look"
            if flagged > 1
            else f"1 of {total} measures needs a second look"
        )
    else:
        detail = "Nothing needs your attention"

    tone = (
        "down"
        if (y == "down" or r == "down" or flagged)
        else ("up" if y == "up" else "flat")
    )
    return {"headline": phrase, "detail": detail, "tone": tone}


def build_series(
    rows: list[dict[str, Any]],
    key: str,
    year: int,
    last_complete: int,
    title: str,
    fmt: str,
    source: str,
) -> dict[str, Any]:
    """Twelve months of this year and last, complete months only."""
    grid: dict[int, dict[int, float]] = {year: {}, year - 1: {}}
    for r in rows:
        y, m = int(r["yr"]), int(r["mo"])
        if y in grid:
            grid[y][m] = float(r[key] or 0)

    def vals(y: int, upto: int) -> list[float | None]:
        return [
            round(grid[y][m], 2) if m <= upto and m in grid[y] else None
            for m in range(1, 13)
        ]

    return {
        "id": title.split()[0].lower(),
        "title": title,
        "fmt": fmt,
        "months": list(MONTHS),
        "current": {"label": str(year), "values": vals(year, last_complete)},
        "prior": {"label": str(year - 1), "values": vals(year - 1, 12)},
        "source": source,
        "caution": (
            f"Complete months only — {MONTHS[last_complete - 1]} {year} is the last "
            "closed month. The month in progress is on the tiles above as "
            "month-to-date, not drawn here as a short bar."
        ),
    }


# --------------------------------------------------------------------- emit


def emit(
    run: Callable[[str], list[dict[str, Any]]], source: str, today: date | None = None
) -> dict[str, Any]:
    """Run every query and assemble the whole dashboard document."""
    today = today or datetime.now(tz=timezone.utc).date()
    prev = same_day_last_year(today)
    # "Recent" is the two whole months before this one plus the month in progress —
    # three months as a reader counts them. months_back(today, 3) would reach back
    # FOUR months, and the extra month dilutes exactly the turn this is meant to
    # catch: a strong August hid a -3.4% September-to-November in the first run.
    recent_from = months_back(today, 2)
    bounds = {
        "t0": today.isoformat(),
        "t1": prev.isoformat(),
        "m0": today.replace(day=1).isoformat(),
        "m1": prev.replace(day=1).isoformat(),
        "y0": today.replace(month=1, day=1).isoformat(),
        "y1": prev.replace(month=1, day=1).isoformat(),
        "r0": recent_from.isoformat(),
        "r1": same_day_last_year(recent_from).isoformat(),
    }

    def one(sql: str) -> dict[str, float]:
        rows = run(sql.format(**bounds))
        if not rows:
            raise RuntimeError("a metric query returned no rows; refusing to publish")
        return {k: float(v or 0) for k, v in rows[0].items()}

    ship = one(Q_SHIPMENTS)
    rev = one(Q_REVENUE)
    yld = one(Q_YIELD)
    active = one(Q_ACTIVE_SHIPPERS)
    new = one(Q_NEW_SHIPPERS)
    s_ship = run(Q_SERIES_SHIPMENTS.format(**bounds))
    s_rev = run(Q_SERIES_REVENUE.format(**bounds))

    mon = MONTHS[today.month - 1]
    vs_m = f"{mon} 1–{prev.day}, {prev.year}"
    vs_y = f"YTD to {mon} {prev.day}, {prev.year}"
    since = f"{MONTHS[recent_from.month - 1]} {recent_from.year}"

    def per(a: float, n: float) -> float | None:
        return a / n if n else None

    y_now, y_prev = per(yld["amt_now"], yld["n_now"]), per(
        yld["amt_prev"], yld["n_prev"]
    )
    y_m = per(yld["amt_m_now"], yld["n_m_now"])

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
                    "",
                    turn_caution(
                        (
                            "softness"
                            if (pct(ship["recent_now"], ship["recent_prev"]) or 0)
                            < (pct(ship["ytd_now"], ship["ytd_prev"]) or 0)
                            else "strength"
                        ),
                        ship["ytd_now"],
                        ship["ytd_prev"],
                        ship["recent_now"],
                        ship["recent_prev"],
                        since,
                        whole,
                    ),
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
                    lag_caution(
                        rev["mtd_now"],
                        rev["mtd_prev"],
                        pct(ship["mtd_now"], ship["mtd_prev"]),
                        pct(y_m, y_prev) if y_m is not None and y_prev else None,
                    ),
                ),
                tile(
                    "Invoiced · YTD",
                    money(rev["ytd_now"]),
                    delta(rev["ytd_now"], rev["ytd_prev"], vs_y),
                    "by invoice date",
                    turn_caution(
                        "change",
                        rev["ytd_now"],
                        rev["ytd_prev"],
                        rev["recent_now"],
                        rev["recent_prev"],
                        since,
                        money,
                    ),
                ),
                tile(
                    "Yield per shipment · YTD",
                    money(y_now) if y_now is not None else "unknown",
                    (
                        delta(y_now, y_prev, vs_y)
                        if y_now is not None and y_prev
                        else None
                    ),
                    f"invoiced amount ÷ invoiced shipments ({whole(yld['n_now'])} YTD)",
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
                    one_and_done_caution(
                        new["ytd_now"],
                        new["ytd_prev"],
                        new["once_now"],
                        new["once_prev"],
                    ),
                ),
            ],
        },
    ]

    # Charts show closed months only; the month in progress lives on the tiles.
    last_complete = today.month - 1
    series: list[dict[str, Any]] = []
    if last_complete >= 1:
        series = [
            build_series(
                s_ship,
                "n",
                today.year,
                last_complete,
                "Shipments by month",
                "int",
                "OMS, shipment date, published booking definition",
            ),
            build_series(
                s_rev,
                "amount",
                today.year,
                last_complete,
                "Revenue by month",
                "money",
                "OMS, invoiced amount by invoice date",
            ),
        ]

    cautions = sum(1 for g in groups for m in g["metrics"] if m.get("caution"))
    tile_count = sum(len(g["metrics"]) for g in groups)
    answer = verdict(
        ship["ytd_now"],
        ship["ytd_prev"],
        ship["recent_now"],
        ship["recent_prev"],
        cautions,
        tile_count,
    )
    notes = [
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
            "Yield divides invoiced amount by the count of shipments in the window "
            "that have an invoice, so numerator and denominator are the same bookings."
        ),
        (
            "Shipper = the shipping funeral home on the booking. ALREADY PAID (8652) "
            "is excluded from every shipper count."
        ),
        (
            "New and active shipper counts are by funeral-home record, not "
            "deduplicated business, so duplicate records inflate them."
        ),
        (
            "Bookings whose shipment date cannot be parsed, or is mistyped (a year "
            "of 2060, for instance), fall outside every window and are not counted."
        ),
    ]
    if cautions:
        notes.insert(
            0,
            'Every tile marked "read with care" has a caveat that changes '
            "how it should be read — open it. These are recomputed on "
            "every refresh and disappear when they stop being true.",
        )

    return {
        "schema": SCHEMA_VERSION,
        "generated_at": datetime.now(tz=timezone.utc).isoformat(timespec="seconds"),
        "as_of": today.isoformat(),
        "source": source,
        "script": f"build_dashboard_payload.py v{SCRIPT_VERSION}",
        "verdict": answer,
        "groups": groups,
        "series": series,
        "notes": notes,
    }


def main() -> int:
    """Emit the dashboard document."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--emit", action="store_true", help="run the queries")
    p.add_argument("--dsn", default=None, help="SQLAlchemy URL; else CSI_DB_DSN")
    p.add_argument("--out", default=None, help="write the JSON here as well")
    args = p.parse_args()
    if not args.emit:
        p.error("pass --emit")

    run, source = make_runner(args.dsn)
    print(f"connected: {source}", file=sys.stderr)

    doc = emit(run, source)
    body = json.dumps(doc, indent=2, ensure_ascii=False)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(body + "\n")
        print(f"wrote {args.out}", file=sys.stderr)

    tiles = sum(len(g["metrics"]) for g in doc["groups"])
    flagged = sum(1 for g in doc["groups"] for m in g["metrics"] if m.get("caution"))
    print(
        f"{tiles} tiles ({flagged} flagged), {len(doc['series'])} series, "
        f"as of {doc['as_of']}\nNow push it:\n"
        f"  ArtifactData set  url={DASHBOARD_URL}  collection=dashboard  "
        f"doc_id=current  file_path={args.out or '<path>'}  if_version=<last read>",
        file=sys.stderr,
    )
    print(body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
