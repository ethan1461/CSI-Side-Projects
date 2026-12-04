"""Rank SCI locations for customer-portal activation by shipping volume.

Purpose : Answer "which SCI locations should we turn on next, and what share of
          SCI volume does that cover?" with a named, ranked list rather than a
          round number. Asked by Pam (SCI) on 2026-12-03; will be asked again.
Inputs  : data/derived/sci-location-trajectory.csv
Outputs : data/derived/sci-portal-activation-ranked.csv  (+ .meta.json)
Owner   : product / pm-orchestrator
Date    : 2026-12-04

Notes   : Carries no decedent or family data (CLAUDE.md §7.2) -- the source file
          is location-level aggregate only. Idempotent: same input, same output.
"""

from __future__ import annotations

import csv
import json
from datetime import UTC, datetime
from pathlib import Path

VERSION = "1.0.0"
REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "data" / "derived" / "sci-location-trajectory.csv"
OUT = REPO / "data" / "derived" / "sci-portal-activation-ranked.csv"

# Locations known to have transacted in the portal pilot, by OMS funeral_home_id.
# Source: reports/sci-portal-pilot-evidence.md §1 (verified 2026-11-18).
PILOT_IDS = {"2267", "2272", "2052", "12475"}

FIELDS = [
    "rank",
    "funeral_home_id",
    "funeral_home",
    "state",
    "sci_location_code",
    "bookings_2026_to_cut",
    "bookings_all_years",
    "trajectory",
    "cumulative_share_2026",
    "in_portal_pilot",
]


def _num(row: dict[str, str], key: str) -> float:
    """Parse a numeric cell, treating blanks and junk as zero."""
    raw = (row.get(key) or "").strip()
    if not raw:
        return 0.0
    try:
        return float(raw)
    except ValueError:
        return 0.0


def rank_locations(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    """Rank locations that shipped in 2026, descending by volume, with cumulative share.

    Locations with zero 2026 bookings are dropped: activating a location that has
    not shipped this year spends a training slot on no volume.
    """
    active = [r for r in rows if _num(r, "bookings_2026_to_cut") > 0]
    active.sort(key=lambda r: (-_num(r, "bookings_2026_to_cut"), r["funeral_home"]))

    total = sum(_num(r, "bookings_2026_to_cut") for r in active)
    if total <= 0:
        raise ValueError(
            "No 2026 bookings found in source; refusing to emit a ranking."
        )

    out: list[dict[str, object]] = []
    running = 0.0
    for i, r in enumerate(active, start=1):
        running += _num(r, "bookings_2026_to_cut")
        out.append(
            {
                "rank": i,
                "funeral_home_id": r["funeral_home_id"],
                "funeral_home": r["funeral_home"],
                "state": r["state"],
                "sci_location_code": r["sci_location_code"],
                "bookings_2026_to_cut": int(_num(r, "bookings_2026_to_cut")),
                "bookings_all_years": int(_num(r, "bookings_all_years")),
                "trajectory": r["trajectory"],
                "cumulative_share_2026": round(running / total, 4),
                "in_portal_pilot": "yes" if r["funeral_home_id"] in PILOT_IDS else "no",
            }
        )
    return out


def main() -> None:
    with SRC.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    print(f"read  {len(rows)} SCI locations from {SRC.name}")

    ranked = rank_locations(rows)
    print(
        f"wrote {len(ranked)} locations with 2026 volume (dropped {len(rows) - len(ranked)})"
    )

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(ranked)

    total = sum(r["bookings_2026_to_cut"] for r in ranked)
    meta = {
        "script": f"scripts/{Path(__file__).name}",
        "script_version": VERSION,
        "source_file": str(SRC.relative_to(REPO)),
        "source_rows": len(rows),
        "output_rows": len(ranked),
        "total_2026_bookings": total,
        "run_timestamp": datetime.now(UTC).isoformat(),
        "contains_pii": False,
        "notes": (
            "Locations with zero 2026 bookings excluded. cumulative_share_2026 is the "
            "running share of 2026-to-cut SCI bookings covered by ranks 1..n. "
            "in_portal_pilot from reports/sci-portal-pilot-evidence.md."
        ),
    }
    OUT.with_suffix(".meta.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8"
    )

    for n in (10, 20, 30):
        if n <= len(ranked):
            print(
                f"  top {n:>2}: {ranked[n - 1]['cumulative_share_2026']:.1%} of 2026 SCI volume"
            )


if __name__ == "__main__":
    main()
