"""Match a roster of funeral home names against CSI's booking history.

PURPOSE
    A sales rep hands over a list of homes in a group or association (the Legacy roster,
    a state association member list, a corporate group's locations). The question is
    always the same: which of these already ship with CSI, which are in the system with
    no bookings, and which CSI has never seen. This answers it without an OMS query.

    No database access needed. The OMS funeral-home export already carries
    `booking_count`, `first_booking_date` and `last_booking_date` per home.

INPUTS
    1. A roster file: one home per line. Either a plain name, or
       `Name,City,ST` (extra columns ignored). Blank lines and lines starting with
       `#` are skipped. A header line containing "name" is skipped.
    2. The OMS funeral-home master export in `data/raw/`
       (default: the newest `oms-funeral-homes-*.csv`).

OUTPUT
    `data/derived/roster-match-<label>.csv` plus a companion `.meta.json`.
    Columns: roster_name, roster_city, roster_state, verdict, confidence,
    match_name, funeral_home_id, city, state, funeral_home_group, booking_count,
    first_booking_date, last_booking_date, score.

    Verdicts:
      customer      matched a home with booking_count > 0
      in_system     matched a home with no bookings
      not_found     no candidate above the score floor

USAGE
    python3 scripts/check_roster_against_bookings.py legacy-roster.txt legacy
    python3 scripts/check_roster_against_bookings.py roster.csv legacy \
        --master data/raw/oms-funeral-homes-20261109.csv

NOTES
    - `data/raw/` holds contact PII and is gitignored. This script reads it and writes
      only business names, ids, cities, states and counts to `data/derived/`. No email,
      phone or address reaches the output (`CLAUDE.md` §7.2).
    - Name matching is fuzzy and a `medium` or `low` confidence row is a candidate, not
      a fact. Spot-check those before acting on them.

OWNER   data-analyst · DATE 2026-11-28 · VERSION 1.0.0
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path

SCRIPT_VERSION = "1.0.0"
REPO = Path(__file__).resolve().parent.parent
RAW = REPO / "data" / "raw"
DERIVED = REPO / "data" / "derived"

# Words that carry no identifying information in a funeral home name. Stripped before
# comparison so "Smith Funeral Home, Inc." and "Smith Funeral Homes" collapse together.
# "memorial" is deliberately NOT here: it distinguishes "Hines Memorial" from "Hines".
NOISE = frozenset(
    {
        "funeral",
        "funerals",
        "home",
        "homes",
        "mortuary",
        "mortuaries",
        "chapel",
        "chapels",
        "service",
        "services",
        "cremation",
        "cremations",
        "crematory",
        "crematorium",
        "inc",
        "llc",
        "lp",
        "llp",
        "co",
        "company",
        "corp",
        "the",
        "and",
        "of",
        "a",
        "an",
    }
)

# Below this, no match is reported. Chosen so a one-word difference in a three-word name
# still matches but two unrelated names do not; verified against the spot checks in
# reports/ when this script was first run.
SCORE_FLOOR = 0.80
HIGH = 0.95
MEDIUM = 0.87

# Columns from the master export that may be written out. Anything not here stays in
# data/raw/ (CLAUDE.md 7.2 - strip at the source, not afterwards).
SAFE_COLUMNS = (
    "funeral_home_id",
    "name",
    "city",
    "state",
    "funeral_home_group",
    "booking_count",
    "first_booking_date",
    "last_booking_date",
)


@dataclass(frozen=True)
class Home:
    """One row of the OMS funeral-home master, reduced to the safe columns."""

    funeral_home_id: str
    name: str
    city: str
    state: str
    group: str
    booking_count: int
    first_booking_date: str
    last_booking_date: str
    key: str
    tokens: frozenset[str]


@dataclass(frozen=True)
class RosterEntry:
    """One line of the supplied roster."""

    name: str
    city: str
    state: str
    key: str
    tokens: frozenset[str]


def normalise(name: str) -> str:
    """Lowercase, strip accents and punctuation, collapse whitespace."""
    folded = unicodedata.normalize("NFKD", name)
    folded = "".join(ch for ch in folded if not unicodedata.combining(ch))
    folded = folded.lower().replace("&", " and ")
    folded = re.sub(r"[^a-z0-9 ]+", " ", folded)
    return re.sub(r"\s+", " ", folded).strip()


def tokenise(name: str) -> frozenset[str]:
    """Identifying tokens only: normalised words with the industry noise removed."""
    words = [w for w in normalise(name).split() if w not in NOISE]
    return frozenset(words or normalise(name).split())


def comparison_key(name: str) -> str:
    """A stable string for sequence comparison: sorted identifying tokens."""
    return " ".join(sorted(tokenise(name)))


def score(a: RosterEntry, b: Home) -> float:
    """Similarity in [0, 1]. Token overlap dominates; sequence ratio breaks ties."""
    if not a.tokens or not b.tokens:
        return 0.0
    overlap = len(a.tokens & b.tokens) / len(a.tokens | b.tokens)
    ratio = SequenceMatcher(None, a.key, b.key).ratio()
    contained = a.tokens <= b.tokens or b.tokens <= a.tokens
    best = max(overlap, ratio, 1.0 if contained else 0.0)
    # A state disagreement is strong evidence against a name match.
    if a.state and b.state and a.state.upper() != b.state.upper():
        best -= 0.15
    return max(0.0, min(1.0, best))


def confidence(value: float) -> str:
    """Bucket a score so a reader knows which rows need a human."""
    if value >= HIGH:
        return "high"
    if value >= MEDIUM:
        return "medium"
    return "low"


def newest_master() -> Path:
    """The most recent OMS funeral-home export in data/raw/."""
    candidates = sorted(RAW.glob("oms-funeral-homes-*.csv"))
    if not candidates:
        raise FileNotFoundError(
            f"No oms-funeral-homes-*.csv in {RAW}. Pass one with --master."
        )
    return candidates[-1]


def load_master(path: Path) -> list[Home]:
    """Read the funeral-home master, keeping only the safe columns."""
    homes: list[Home] = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = [c for c in SAFE_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{path.name} is missing expected columns: {missing}")
        for row in reader:
            name = (row["name"] or "").strip()
            if not name:
                continue
            raw_count = (row["booking_count"] or "").strip()
            try:
                count = int(float(raw_count)) if raw_count else 0
            except ValueError as exc:
                raise ValueError(
                    f"{path.name}: funeral_home_id "
                    f"{row['funeral_home_id']!r} has non-numeric "
                    f"booking_count {raw_count!r}"
                ) from exc
            homes.append(
                Home(
                    funeral_home_id=(row["funeral_home_id"] or "").strip(),
                    name=name,
                    city=(row["city"] or "").strip(),
                    state=(row["state"] or "").strip(),
                    group=(row["funeral_home_group"] or "").strip(),
                    booking_count=count,
                    first_booking_date=(row["first_booking_date"] or "").strip(),
                    last_booking_date=(row["last_booking_date"] or "").strip(),
                    key=comparison_key(name),
                    tokens=tokenise(name),
                )
            )
    return homes


def load_roster(path: Path) -> list[RosterEntry]:
    """Read the roster file: one home per line, optionally `Name,City,ST`."""
    entries: list[RosterEntry] = []
    seen: set[str] = set()
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for line in handle:
            text = line.strip()
            if not text or text.startswith("#"):
                continue
            parts = next(csv.reader([text]))
            name = parts[0].strip()
            if not name:
                continue
            if len(entries) == 0 and normalise(name) in {
                "name",
                "funeral home",
                "home",
            }:
                continue  # header row
            city = parts[1].strip() if len(parts) > 1 else ""
            state = parts[2].strip() if len(parts) > 2 else ""
            dedup = f"{normalise(name)}|{normalise(city)}|{state.upper()}"
            if dedup in seen:
                continue
            seen.add(dedup)
            entries.append(
                RosterEntry(
                    name=name,
                    city=city,
                    state=state,
                    key=comparison_key(name),
                    tokens=tokenise(name),
                )
            )
    return entries


def best_match(entry: RosterEntry, homes: list[Home]) -> tuple[Home | None, float]:
    """The highest-scoring home for one roster entry, or (None, 0.0)."""
    best: Home | None = None
    best_score = 0.0
    for home in homes:
        value = score(entry, home)
        if value > best_score or (
            value == best_score
            and best is not None
            and home.booking_count > best.booking_count
        ):
            best, best_score = home, value
    if best is None or best_score < SCORE_FLOOR:
        return None, best_score
    return best, best_score


def main() -> int:
    """Match the roster, write the CSV and its meta, print the summary."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("roster", type=Path, help="roster file, one home per line")
    parser.add_argument("label", help="short slug for the output filename, e.g. legacy")
    parser.add_argument(
        "--master", type=Path, default=None, help="OMS funeral-home export to match in"
    )
    args = parser.parse_args()

    if not args.roster.is_file():
        print(f"error: roster file not found: {args.roster}", file=sys.stderr)
        return 2
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args.label):
        print(
            "error: label must be lowercase letters, digits and hyphens",
            file=sys.stderr,
        )
        return 2

    master_path = args.master if args.master is not None else newest_master()
    homes = load_master(master_path)
    roster = load_roster(args.roster)
    print(f"read {len(homes)} homes from {master_path.name}")
    print(f"read {len(roster)} roster entries from {args.roster.name}")
    if not roster:
        print("error: roster is empty", file=sys.stderr)
        return 1

    rows: list[dict[str, object]] = []
    for entry in roster:
        home, value = best_match(entry, homes)
        if home is None:
            rows.append(
                {
                    "roster_name": entry.name,
                    "roster_city": entry.city,
                    "roster_state": entry.state,
                    "verdict": "not_found",
                    "confidence": "",
                    "match_name": "",
                    "funeral_home_id": "",
                    "city": "",
                    "state": "",
                    "funeral_home_group": "",
                    "booking_count": "",
                    "first_booking_date": "",
                    "last_booking_date": "",
                    "score": round(value, 3),
                }
            )
            continue
        rows.append(
            {
                "roster_name": entry.name,
                "roster_city": entry.city,
                "roster_state": entry.state,
                "verdict": "customer" if home.booking_count > 0 else "in_system",
                "confidence": confidence(value),
                "match_name": home.name,
                "funeral_home_id": home.funeral_home_id,
                "city": home.city,
                "state": home.state,
                "funeral_home_group": home.group,
                "booking_count": home.booking_count,
                "first_booking_date": home.first_booking_date,
                "last_booking_date": home.last_booking_date,
                "score": round(value, 3),
            }
        )

    if len(rows) != len(roster):
        raise RuntimeError(
            f"row count {len(rows)} does not match roster count {len(roster)}"
        )

    DERIVED.mkdir(parents=True, exist_ok=True)
    out = DERIVED / f"roster-match-{args.label}.csv"
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    customers = [r for r in rows if r["verdict"] == "customer"]
    in_system = [r for r in rows if r["verdict"] == "in_system"]
    not_found = [r for r in rows if r["verdict"] == "not_found"]
    low_conf = [r for r in rows if r["confidence"] in {"medium", "low"}]
    bookings = sum(int(r["booking_count"] or 0) for r in customers)

    meta = {
        "script": Path(__file__).name,
        "script_version": SCRIPT_VERSION,
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "inputs": {"roster": str(args.roster), "master": str(master_path)},
        "rows_in": {"roster": len(roster), "master": len(homes)},
        "rows_out": len(rows),
        "verdicts": {
            "customer": len(customers),
            "in_system": len(in_system),
            "not_found": len(not_found),
        },
        "needs_human_check": len(low_conf),
        "total_bookings_across_matched_customers": bookings,
        "score_floor": SCORE_FLOOR,
        "pii_columns_dropped_at_load": [
            "address",
            "zip",
            "phone",
            "email",
            "created_by",
            "updated_by",
        ],
    }
    (out.with_suffix(".meta.json")).write_text(json.dumps(meta, indent=2) + "\n")

    print()
    print(f"customer   {len(customers):4d}  ({bookings} bookings between them)")
    print(f"in_system  {len(in_system):4d}  (record exists, never booked)")
    print(f"not_found  {len(not_found):4d}")
    print(f"medium/low confidence rows needing a look: {len(low_conf)}")
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
