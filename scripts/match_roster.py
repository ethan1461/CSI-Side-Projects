"""Match a roster of funeral home names against the DB-built funeral-home master.

    python3 scripts/match_roster.py ROSTER fh_master.csv OUT.csv

Roster: one home per line, `Name` or `Name,City,ST`. Blank lines, `#` lines and a
leading header are skipped. **Give city and state wherever you have them** — 1,271
distinct normalised names in the master are held by more than one record, so a
bare-name roster comes back largely `ambiguous`.

Master: produced by `scripts/db/build_master.py`, which runs against the OMS database
read-only on Ethan's machine.

PROVENANCE
    The scoring in this file came from the database-backed version built and tested
    outside the repo on 2026-11-28. It replaces
    `scripts/check_roster_against_bookings.py` v1.0.0, which this fixed on four counts:

      - Tokens are weighted by rarity across the master, so a shared common surname
        ("johnson") counts for little and a shared rare one ("altmeyer") for a lot.
        v1.0.0 scored every shared token alike and returned one arbitrary "Smith
        Funeral Home" at `high` confidence.
      - No "containment = 1.0" rule. v1.0.0 scored "Hines" against "Hines Memorial
        Chapel" as a perfect match.
      - A given state is a hard filter, not v1.0.0's -0.15 nudge. An out-of-state name
        match is reported in `note`, never as the match.
      - City is used: it adds to the score and separates locations of one group.
      - Every candidate close to the best is reported; more than one distinct home
        makes the row `ambiguous` instead of silently picking the busiest.

    Changed on adoption into the repo:
      - `USA Agent` records are excluded as candidates alongside `Carrier Agent`.
        There are 12 of them and none has ever had a booking; they are transport and
        logistics firms (Casket Carriers LLC, Cargo Express International, SFLA
        Transport), not funeral homes, so they could only ever produce a false
        `in_system` row.
      - funeral_home_id 8652, the ALREADY PAID placeholder, is excluded as a
        candidate. It sits in the master typed `Funeral Home` with 560 bookings
        (`CLAUDE.md`: exclude it by default everywhere).
      - A zero-weight guard on the overlap denominator, type hints, and a `ruff`-clean
        function in place of the weighting lambda.

OUTPUT   business names, ids, city, state, group and counts only. No emails, phones,
         addresses or decedent data (`CLAUDE.md` §7.2).
         **Send `scripts/ROSTER-MATCH-CAVEATS.md` with every output.**

OWNER    data-analyst · DATE 2026-11-28 · VERSION 2.0.0
"""

from __future__ import annotations

import csv
import math
import re
import sys
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

SCRIPT_VERSION = "2.0.0"

NOISE = frozenset(
    [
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
        "cremation's",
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
        "at",
        "by",
    ]
)

FLOOR, HIGH, MEDIUM = 0.60, 0.85, 0.72
TIE_BAND = 0.05

# Record types that are not funeral homes and can never be a legitimate match.
EXCLUDED_TYPES = frozenset({"carrier agent", "usa agent"})

# The ALREADY PAID pseudo-customer. Not a funeral home; carries 560 bookings.
NOT_A_CUSTOMER = "8652"

STATES: dict[str, str] = {  # name -> code, for rosters that spell the state out
    "alabama": "AL",
    "alaska": "AK",
    "arizona": "AZ",
    "arkansas": "AR",
    "california": "CA",
    "colorado": "CO",
    "connecticut": "CT",
    "delaware": "DE",
    "florida": "FL",
    "georgia": "GA",
    "hawaii": "HI",
    "idaho": "ID",
    "illinois": "IL",
    "indiana": "IN",
    "iowa": "IA",
    "kansas": "KS",
    "kentucky": "KY",
    "louisiana": "LA",
    "maine": "ME",
    "maryland": "MD",
    "massachusetts": "MA",
    "michigan": "MI",
    "minnesota": "MN",
    "mississippi": "MS",
    "missouri": "MO",
    "montana": "MT",
    "nebraska": "NE",
    "nevada": "NV",
    "new hampshire": "NH",
    "new jersey": "NJ",
    "new mexico": "NM",
    "new york": "NY",
    "north carolina": "NC",
    "north dakota": "ND",
    "ohio": "OH",
    "oklahoma": "OK",
    "oregon": "OR",
    "pennsylvania": "PA",
    "rhode island": "RI",
    "south carolina": "SC",
    "south dakota": "SD",
    "tennessee": "TN",
    "texas": "TX",
    "utah": "UT",
    "vermont": "VT",
    "virginia": "VA",
    "washington": "WA",
    "west virginia": "WV",
    "wisconsin": "WI",
    "wyoming": "WY",
    "district of columbia": "DC",
    "puerto rico": "PR",
}

COLUMNS = [
    "roster_name",
    "roster_city",
    "roster_state",
    "verdict",
    "confidence",
    "score",
    "match_name",
    "funeral_home_id",
    "city",
    "state",
    "funeral_home_group",
    "bookings",
    "shipped_as_shipper",
    "billed_as_third_party",
    "first_booking",
    "last_booking",
    "note",
]


def norm(s: str) -> str:
    """Lowercase, strip accents and punctuation, collapse whitespace."""
    s = unicodedata.normalize("NFKD", s or "")
    s = (
        "".join(c for c in s if not unicodedata.combining(c))
        .lower()
        .replace("&", " and ")
    )
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def tokens(s: str) -> set[str]:
    """Identifying tokens: normalised words, industry noise and single letters removed."""
    # A trailing "(NC)" is a location tag some records carry, not part of the name.
    s = re.sub(r"\(\s*[A-Za-z]{2}\s*\)\s*$", "", s or "")
    words = norm(s).split()
    core = {w for w in words if w not in NOISE and len(w) > 1}
    return core or set(words)


def state_code(s: str) -> str:
    """Two-letter code from a code or a spelled-out state name."""
    s = (s or "").strip()
    return s.upper() if len(s) == 2 else STATES.get(norm(s), s.upper())


def load_master(path: Path) -> tuple[list[dict[str, Any]], dict[str, float], float]:
    """Read the master, drop non-home records, and build inverse-document weights."""
    homes: list[dict[str, Any]] = []
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        required = ("funeral_home_id", "name", "type", "city", "state_code", "bookings")
        missing = [c for c in required if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{path.name} is missing expected columns: {missing}")
        for r in reader:
            if (r["type"] or "").strip().lower() in EXCLUDED_TYPES:
                continue
            if (r["funeral_home_id"] or "").strip() == NOT_A_CUSTOMER:
                continue
            if not (r["name"] or "").strip():
                continue
            r["name"] = " ".join(r["name"].split())
            r["_tok"] = tokens(r["name"])
            r["_norm"] = norm(r["name"])
            r["_state"] = (r["state_code"] or "").upper()
            r["_city"] = norm(r["city"])
            r["bookings"] = int(r["bookings"] or 0)
            homes.append(r)
    if not homes:
        raise ValueError(f"{path.name} yielded no candidate homes")
    df = Counter(t for h in homes for t in h["_tok"])
    n = len(homes)
    idf = {t: math.log(n / c) for t, c in df.items()}
    return homes, idf, math.log(n)


def load_roster(path: Path) -> list[dict[str, Any]]:
    """Read the roster: one home per line, optionally `Name,City,ST`."""
    out: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str]] = set()
    with path.open(newline="", encoding="utf-8-sig") as fh:
        for line in fh:
            t = line.strip()
            if not t or t.startswith("#"):
                continue
            p = [x.strip() for x in next(csv.reader([t]))]
            if not out and norm(p[0]) in {"name", "funeral home", "home"}:
                continue
            name = p[0]
            city = p[1] if len(p) > 1 else ""
            st = p[2] if len(p) > 2 else ""
            key = (norm(name), norm(city), state_code(st))
            if not name or key in seen:
                continue
            seen.add(key)
            out.append(
                {
                    "name": name,
                    "city": city,
                    "state": state_code(st),
                    "_tok": tokens(name),
                    "_norm": norm(name),
                    "_city": norm(city),
                }
            )
    return out


def score(
    e: dict[str, Any], h: dict[str, Any], idf: dict[str, float], maxidf: float
) -> float:
    """Similarity in [0, 1]: rarity-weighted token overlap, sequence ratio, city bonus."""
    common = e["_tok"] & h["_tok"]
    if not common:
        return 0.0

    def weight(ts: set[str]) -> float:
        return sum(idf.get(t, maxidf) for t in ts)

    ratio = SequenceMatcher(None, e["_norm"], h["_norm"]).ratio()
    denominator = weight(e["_tok"] | h["_tok"])
    if denominator > 0:
        overlap = weight(common) / denominator
    else:
        # Every shared token is held by every record, so overlap identifies nothing.
        # Fall back to the name ratio rather than discard an otherwise exact match.
        overlap = ratio
    s = 0.7 * overlap + 0.3 * ratio
    if e["_city"] and e["_city"] == h["_city"]:
        s += 0.10
    return min(1.0, s)


def rows_for_entry(
    e: dict[str, Any],
    homes: list[dict[str, Any]],
    idf: dict[str, float],
    maxidf: float,
) -> list[dict[str, Any]]:
    """Every output row for one roster entry: one match, several if ambiguous, or none."""
    cands = [(s, h) for h in homes if (s := score(e, h, idf, maxidf)) >= FLOOR]
    # Homes with no state on record stay eligible when a state was given, flagged in the
    # note, rather than being silently excluded.
    in_state = [
        c for c in cands if not e["state"] or c[1]["_state"] in (e["state"], "")
    ]
    other = sorted((c for c in cands if c not in in_state), key=lambda c: -c[0])

    note = ""
    if other and (
        not in_state
        or max(c[0] for c in in_state) < HIGH <= other[0][0]
        or other[0][0] - max(c[0] for c in in_state) > TIE_BAND
    ):
        o = other[0][1]
        note = (
            f"better name match out of state: {o['name']} "
            f"({o['city']}, {o['_state']}) id {o['funeral_home_id']}"
        )

    base = {
        "roster_name": e["name"],
        "roster_city": e["city"],
        "roster_state": e["state"],
    }
    if not in_state:
        return [{**base, "verdict": "not_found", "note": note}]

    in_state.sort(key=lambda c: (-c[0], -c[1]["bookings"]))
    best = in_state[0][0]
    close = [c for c in in_state if c[0] >= best - TIE_BAND]
    ambiguous = "ambiguous" if len(close) > 1 else None

    out: list[dict[str, Any]] = []
    for s, h in close:
        if s >= HIGH and not ambiguous:
            conf = "high"
        elif s >= MEDIUM:
            conf = "medium"
        else:
            conf = "low"
        out.append(
            {
                **base,
                "verdict": ambiguous or ("customer" if h["bookings"] else "in_system"),
                "confidence": conf,
                "score": round(s, 3),
                "match_name": h["name"],
                "funeral_home_id": h["funeral_home_id"],
                "city": h["city"],
                "state": h["_state"],
                "funeral_home_group": h["funeral_home_group"],
                "bookings": h["bookings"],
                "shipped_as_shipper": h["shipped_as_shipper"],
                "billed_as_third_party": h["billed_as_third_party"],
                "first_booking": h["first_booking"],
                "last_booking": h["last_booking"],
                "note": "; ".join(
                    x
                    for x in (
                        note,
                        (
                            f"{len(close)} candidates within {TIE_BAND}"
                            if ambiguous
                            else ""
                        ),
                        (
                            "no state on record for this home"
                            if e["state"] and not h["_state"]
                            else ""
                        ),
                        # An exact name match clamps at 1.0, so the city bonus cannot
                        # break a tie between two same-name locations of one group.
                        # Surface the agreement rather than guess for the reader.
                        (
                            "roster city matches this record"
                            if ambiguous and e["_city"] and e["_city"] == h["_city"]
                            else ""
                        ),
                    )
                    if x
                ),
            }
        )
    return out


def main() -> int:
    """Match the roster against the master and write the output CSV."""
    if len(sys.argv) < 4:
        print(__doc__.split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    roster_p, master_p, out_p = (Path(a) for a in sys.argv[1:4])
    for p in (roster_p, master_p):
        if not p.is_file():
            print(f"error: file not found: {p}", file=sys.stderr)
            return 2

    homes, idf, maxidf = load_master(master_p)
    roster = load_roster(roster_p)
    if not roster:
        print("error: roster is empty", file=sys.stderr)
        return 1

    rows: list[dict[str, Any]] = []
    for e in roster:
        rows.extend(rows_for_entry(e, homes, idf, maxidf))

    with out_p.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    per: dict[tuple[str, str, str], str] = {}
    for r in rows:
        per.setdefault(
            (r["roster_name"], r["roster_city"], r["roster_state"]), r["verdict"]
        )
    counts = Counter(per.values())
    print(f"{len(homes)} candidate homes from {master_p.name}")
    print(f"{len(roster)} roster entries -> {dict(counts)}; {len(rows)} output rows")
    print(f"wrote {out_p}")
    print("\nSend scripts/ROSTER-MATCH-CAVEATS.md with this output.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
