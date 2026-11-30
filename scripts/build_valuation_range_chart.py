"""Build the valuation-range chart spec from the model's own output.

PURPOSE
    The single most useful picture in the acquisition dossier: what each business
    could be worth, how wide that range is, what CSI should aim to pay, and the
    ceiling above which a deal stops creating value.

    It reads `data/derived/target-valuation-summary.csv` rather than taking numbers
    by hand, so the chart cannot drift from the model. Re-run the model, re-run
    this, and the picture is current.

INPUT   data/derived/target-valuation-summary.csv
OUTPUT  assets/charts/specs/valuation-ranges.json
        then: node scripts/render_chart.js <that spec> assets/charts/valuation-ranges.png

OWNER   corpdev · DATE 2026-11-30 · VERSION 1.0.0
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SUMMARY = REPO / "data" / "derived" / "target-valuation-summary.csv"
SPEC = REPO / "assets" / "charts" / "specs" / "valuation-ranges.json"

# The companies nobody has identified are in the model but do not belong on a
# chart of what to pay: showing a price for a company we cannot name invites the
# reader to treat it as a candidate. They stay in the table, with their reason.
UNIDENTIFIED = {"Advertiser D1", "Advertiser D2"}


def main() -> int:
    """Write the chart spec."""
    if not SUMMARY.is_file():
        raise SystemExit(f"{SUMMARY} is missing; run scripts/target_valuation_model.py")

    with SUMMARY.open(newline="", encoding="utf-8") as handle:
        rows = [r for r in csv.DictReader(handle) if r["name"] not in UNIDENTIFIED]

    if not rows:
        raise SystemExit("no identified targets in the summary; nothing to chart")

    spec = {
        "form": "range",
        "money": True,
        "title": "What each business could be worth, and what we should pay",
        "subtitle": (
            "The width of each band is what we do not know. It narrows only after "
            "a conversation."
        ),
        "rows": [
            {
                "label": row["name"],
                "low": float(row["proxy_value_low"]),
                "base": float(row["proxy_value_base"]),
                "high": float(row["proxy_value_high"]),
                "markers": [
                    {"value": float(row["target_price_base"]), "style": "solid"},
                    {"value": float(row["walk_away_ceiling_base"]), "style": "hollow"},
                ],
            }
            for row in rows
        ],
    }

    SPEC.parent.mkdir(parents=True, exist_ok=True)
    SPEC.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {SPEC.relative_to(REPO)} ({len(rows)} identified targets)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
