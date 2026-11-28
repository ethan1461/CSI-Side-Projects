"""Illustrate the booking fees Dignity locations did not pay, 2022 to date.

PURPOSE
    CSI charges no booking fee. Competitors do. This script turns that into a figure
    that can be shown to SCI with its method attached, and a sensitivity grid so nobody
    has to take the headline on trust.

    It exists because the number is going in front of a customer. `CLAUDE.md` §7.3: a
    figure shown externally is traceable to a source, and an estimate is labelled with
    its method. The headline is an ILLUSTRATION, not a measurement.

THE ARITHMETIC, AND WHERE EACH INPUT COMES FROM
    avoided_fee = sci_revenue x air_rate_share x competitor_fee_rate

    sci_revenue            data/derived/sci-revenue-by-year.csv, produced by
                           scripts/sci_relationship_evidence.py from QuickBooks.
                           ESTABLISHED.
    air_rate_share         the fraction of a CSI invoice that is the carrier air rate,
                           the base a competitor's percentage fee would be charged on.
                           The rest is CSI's secondary services. NOT MEASURED - CSI has
                           no invoice line-item split. Default 0.90, swept 0.60-1.00.
    competitor_fee_rate    `CLAUDE.md` §4.2: Eagle's Wings charges ~10% of published
                           rate, from FOUR observed 2026 quotes (JFK-MIA $714,
                           LGA-MIA $785, EWR-FLL $640.31, EWR-SJU $1,052.62).
                           ASSUMPTION. Default 0.10, swept 0.05-0.125.

WHAT THIS IS NOT
    - Not a competitor's rate card. CSI does not hold one.
    - Not money SCI would otherwise have spent: a negotiated corporate rate with any
      carrier could be lower than the four quotes we happened to see.
    - Not a savings claim about service, routing or anything other than the fee line.

    The unassailable half of the story needs no model at all: CSI has never charged a
    booking fee. The model only puts a scale on it.

INPUTS   data/derived/sci-revenue-by-year.csv
OUTPUTS  data/derived/sci-avoided-fee-illustration.csv  (+ .meta.json)
         one row per (window, air_rate_share, competitor_fee_rate)

USAGE    python3 scripts/sci_avoided_fee_illustration.py

OWNER    pricing-strategist · DATE 2026-11-28 · VERSION 1.0.0
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_VERSION = "1.0.0"
REPO = Path(__file__).resolve().parent.parent
SOURCE = REPO / "data" / "derived" / "sci-revenue-by-year.csv"
OUT = REPO / "data" / "derived" / "sci-avoided-fee-illustration.csv"

# The five-year window shown in the 2 December deck, and the all-time window for context.
WINDOWS: dict[str, tuple[int, int]] = {
    "2022-2026 (2026 partial)": (2022, 2026),
    "2016-2026 all time (2026 partial)": (2016, 2026),
}

AIR_RATE_SHARES = (0.60, 0.75, 0.90, 1.00)
FEE_RATES = (0.050, 0.075, 0.100, 0.125)

# The combination quoted as the headline. 0.90 leaves a tenth of the invoice as CSI's
# secondary services; 0.10 is the CLAUDE.md 4.2 observed rate.
HEADLINE_AIR_SHARE = 0.90
HEADLINE_FEE_RATE = 0.100

# 2026 is partial. The source's own meta records the cut at 2026-11-10, day 314.
PARTIAL_YEAR = 2026
PARTIAL_DAYS = 314
DAYS_IN_YEAR = 365


def load_revenue() -> dict[int, float]:
    """Year to SCI revenue, from the published evidence file."""
    if not SOURCE.is_file():
        raise FileNotFoundError(
            f"{SOURCE} not found. Run scripts/sci_relationship_evidence.py first."
        )
    revenue: dict[int, float] = {}
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        for column in ("year", "sci_revenue"):
            if column not in (reader.fieldnames or []):
                raise ValueError(f"{SOURCE.name} has no {column!r} column")
        for row in reader:
            revenue[int(row["year"])] = float(row["sci_revenue"])
    if not revenue:
        raise ValueError(f"{SOURCE.name} holds no rows")
    return revenue


def window_revenue(revenue: dict[int, float], first: int, last: int) -> float:
    """Total revenue across an inclusive year range."""
    missing = [y for y in range(first, last + 1) if y not in revenue]
    if missing:
        raise ValueError(f"{SOURCE.name} is missing years {missing}")
    return sum(revenue[y] for y in range(first, last + 1))


def annualise(partial: float, days: int = PARTIAL_DAYS) -> float:
    """Scale a part-year figure to a full year, pro rata by days elapsed."""
    if not 0 < days <= DAYS_IN_YEAR:
        raise ValueError(f"days elapsed must be in 1..{DAYS_IN_YEAR}, got {days}")
    return partial * DAYS_IN_YEAR / days


def main() -> int:
    """Build the grid, write it with its meta, print the headline."""
    revenue = load_revenue()
    rows: list[dict[str, object]] = []

    for label, (first, last) in WINDOWS.items():
        total = window_revenue(revenue, first, last)
        for air_share in AIR_RATE_SHARES:
            for fee in FEE_RATES:
                rows.append(
                    {
                        "window": label,
                        "first_year": first,
                        "last_year": last,
                        "sci_revenue": round(total, 2),
                        "assumption_air_rate_share": air_share,
                        "assumption_competitor_fee_rate": fee,
                        "avoided_fee": round(total * air_share * fee, 2),
                        "is_headline": (
                            air_share == HEADLINE_AIR_SHARE and fee == HEADLINE_FEE_RATE
                        ),
                    }
                )

    expected = len(WINDOWS) * len(AIR_RATE_SHARES) * len(FEE_RATES)
    if len(rows) != expected:
        raise RuntimeError(f"built {len(rows)} rows, expected {expected}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    five = window_revenue(revenue, 2022, 2026)
    headline = five * HEADLINE_AIR_SHARE * HEADLINE_FEE_RATE
    low = five * min(AIR_RATE_SHARES) * min(FEE_RATES)
    high = five * max(AIR_RATE_SHARES) * max(FEE_RATES)

    meta = {
        "script": Path(__file__).name,
        "script_version": SCRIPT_VERSION,
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sources": [str(SOURCE.relative_to(REPO))],
        "rows_in": len(revenue),
        "rows_out": len(rows),
        "label": "[ILLUSTRATION]",
        "headline": {
            "window": "2022-2026 (2026 partial to 2026-11-10)",
            "sci_revenue": round(five, 2),
            "air_rate_share": HEADLINE_AIR_SHARE,
            "competitor_fee_rate": HEADLINE_FEE_RATE,
            "avoided_fee": round(headline, 2),
        },
        "assumptions": {
            "air_rate_share": (
                "share of a CSI invoice that is the carrier air rate. NOT MEASURED; "
                "CSI holds no invoice line-item split."
            ),
            "competitor_fee_rate": (
                "CLAUDE.md 4.2 ASSUMPTION: ~10% of published rate, from four observed "
                "2026 Eagle's Wings quotes. Not a rate card. Flag staleness before use."
            ),
            "diversion": (
                "Every booking is assumed to have gone to a fee-charging competitor "
                "instead. Ethan's framing for the 2 December deck."
            ),
        },
        "external_use": (
            "Approval-gated under CLAUDE.md 7.1 (savings figure and competitive "
            "comparison shown externally). Never quote without the method attached."
        ),
    }
    OUT.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2) + "\n")

    print(f"SCI revenue 2022-2026 (2026 partial): ${five:,.2f}")
    print(
        f"2026 annualised:                      ${annualise(revenue[PARTIAL_YEAR]):,.2f}"
    )
    print(
        f"HEADLINE avoided fee at air_share="
        f"{HEADLINE_AIR_SHARE:.2f}, fee={HEADLINE_FEE_RATE:.1%}: ${headline:,.0f}"
    )
    print(f"full sensitivity range:               ${low:,.0f} to ${high:,.0f}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
