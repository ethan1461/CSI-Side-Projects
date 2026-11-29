"""Export the country documentation checklists for Bergen to validate.

PURPOSE
    Bergen Funeral Service is CSI's established partner for international
    documentation processing (`CLAUDE.md` §5) and has built something that already
    holds these requirements. Ethan's proposal: send them a CSV, ask them to mark
    what is wrong and what is missing.

    That is worth far more than more web research. Our records are built from search
    extracts of consular pages — only 9 of 71 destinations reached `high` confidence,
    and 156 destinations have no record at all. Bergen does this work daily.

    So this writes two files designed to be marked up by a busy person, not admired:

      bergen-validation-requirements.csv
        One row per requirement we believe we know. Our claim, our confidence, our
        source — then three empty columns for them: is it right, what is the
        correction, what have we missed.

      bergen-validation-gaps.csv
        One row per destination where we have nothing or almost nothing, ordered by
        how much CSI actually ships there. This is the half with the most value in
        it, because a gap costs more than a wrong entry.

WHY THE COLUMNS ARE SHAPED THIS WAY
    A validator who has to retype our content will not finish. Every row states our
    claim in full so the answer can be "Y" and nothing else, and the destinations are
    ordered by CSI's own volume so that stopping early still covers the routes that
    matter.

INPUT   data/country-docs/*.json, data/country-regions.csv,
        data/raw/geo_4_intl_dest_by_year.tsv
OUTPUT  dist/bergen/*.csv  (+ a .meta.json recording what was exported)

USAGE   python3 scripts/export_docs_for_bergen.py

PRIVACY (`CLAUDE.md` §7.2)
    Before any file leaves CSI it is checked for decedent and family data. These
    files carry country names, document categories, who produces each document, and
    public source URLs. No shipment, no person, no funeral home. The only CSI figure
    in them is an aggregate count of bookings per country, which is the sort order.
    The export asserts this and fails if a record ever carries an unexpected field.

APPROVAL (`CLAUDE.md` §7.1)
    Sending this to Bergen is outbound communication to a partner. **Ethan sends it.**
    This script writes files and nothing else.

OWNER   compliance · DATE 2026-11-29 · VERSION 1.0.0
"""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DOCS = REPO / "data" / "country-docs"
REGIONS = REPO / "data" / "country-regions.csv"
GEO = REPO / "data" / "raw" / "geo_4_intl_dest_by_year.tsv"
OUT = REPO / "dist" / "bergen"

# Every field a record may carry. An unknown field means the schema changed and this
# export has not been re-checked for what it would leak (`CLAUDE.md` §7.2).
ALLOWED_FIELDS = {
    "slug",
    "country",
    "direction",
    "researched_on",
    "confidence",
    "summary",
    "checklist",
    "embalming",
    "container",
    "translation",
    "legalisation",
    "cremated_remains",
    "consulate_note",
    "conflicts",
    "unknowns",
    "sources",
}

CLAIM_BLOCKS = (
    ("embalming", "Preparation / embalming"),
    ("container", "Container"),
    ("translation", "Translation"),
    ("legalisation", "Legalisation"),
    ("cremated_remains", "Cremated remains"),
)

# The three columns Bergen fills in. Kept to three on purpose.
THEIR_COLUMNS = [
    "CORRECT? (Y / N)",
    "IF NOT, WHAT IS CORRECT",
    "ANYTHING MISSING ON THIS ROUTE",
]


def slugify(name: str) -> str:
    """Mirror of the page generator's slug."""
    text = name.lower().replace("&", "and").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def load_volumes() -> Counter[str]:
    """Bookings per destination slug, used only to order the rows."""
    if not REGIONS.is_file():
        raise FileNotFoundError(f"{REGIONS} is missing")
    canonical: dict[str, str] = {}
    with REGIONS.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            name = row["country"].strip()
            canonical[name.casefold()] = name
            for alias in (row.get("aliases") or "").split("|"):
                if alias.strip():
                    canonical[alias.strip().casefold()] = name

    totals: Counter[str] = Counter()
    if not GEO.is_file():
        print(
            f"warning: {GEO} is missing, so rows cannot be ordered by volume.",
            file=sys.stderr,
        )
        return totals
    with GEO.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            name = canonical.get((row.get("country_name") or "").strip().casefold())
            if name:
                totals[slugify(name)] += int(row.get("bookings") or 0)
    return totals


def load_records() -> list[dict[str, object]]:
    """Every researched record, with a schema check before anything is exported."""
    if not DOCS.is_dir():
        raise FileNotFoundError(f"{DOCS} does not exist")
    records: list[dict[str, object]] = []
    for path in sorted(DOCS.glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        unexpected = set(record) - ALLOWED_FIELDS
        if unexpected:
            raise SystemExit(
                f"{path.name} carries unexpected fields {sorted(unexpected)}. "
                "This file is going outside CSI, so the export stops until someone "
                "has checked what those fields contain (CLAUDE.md §7.2)."
            )
        records.append(record)
    return records


def confidence_note(record: dict[str, object]) -> str:
    """How sure we are, in words a validator can act on."""
    return {
        "high": "An official source states this for shipments from the US",
        "medium": "Official source is partial, dated, or not US-specific",
        "low": "Secondary sources only — please treat as unverified",
    }.get(str(record.get("confidence")), "unknown")


def source_summary(record: dict[str, object], refs: object) -> str:
    """The sources behind one claim, as titles rather than numbers."""
    sources = record.get("sources")
    if not isinstance(sources, list) or not isinstance(refs, list):
        return ""
    by_number = {s.get("n"): s for s in sources if isinstance(s, dict) and "n" in s}
    titles = []
    for ref in refs:
        source = by_number.get(ref)
        if isinstance(source, dict):
            title = str(source.get("title") or "").strip()
            if str(source.get("kind")) == "reverse_direction":
                title += " [describes the opposite direction]"
            titles.append(title)
    return " | ".join(t for t in titles if t)


def write_requirements(records: list[dict[str, object]], volumes: Counter[str]) -> int:
    """One row per requirement we believe we know."""
    OUT.mkdir(parents=True, exist_ok=True)
    rows = 0
    with (OUT / "bergen-validation-requirements.csv").open(
        "w", newline="", encoding="utf-8-sig"
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "Destination",
                "CSI shipments 2022-date",
                "Requirement",
                "What we believe",
                "Who produces it",
                "How sure we are",
                "Our source",
                *THEIR_COLUMNS,
            ]
        )
        ordered = sorted(records, key=lambda r: -volumes.get(str(r.get("slug")), 0))
        for record in ordered:
            country = str(record.get("country") or "")
            volume = volumes.get(str(record.get("slug")), 0)
            sureness = confidence_note(record)

            checklist = record.get("checklist")
            if isinstance(checklist, list):
                for item in checklist:
                    if not isinstance(item, dict):
                        continue
                    writer.writerow(
                        [
                            country,
                            volume,
                            str(item.get("item") or ""),
                            str(item.get("detail") or ""),
                            str(item.get("who_provides") or "unknown"),
                            sureness,
                            source_summary(record, item.get("sources")),
                            "",
                            "",
                            "",
                        ]
                    )
                    rows += 1

            for key, label in CLAIM_BLOCKS:
                block = record.get(key)
                if not isinstance(block, dict):
                    continue
                detail = str(block.get("detail") or "").strip()
                if not detail:
                    continue
                if key == "embalming" and block.get("required") is not None:
                    detail = (
                        "Required. " if block.get("required") else "Not required. "
                    ) + detail
                writer.writerow(
                    [
                        country,
                        volume,
                        label,
                        detail,
                        "n/a",
                        sureness,
                        source_summary(record, block.get("sources")),
                        "",
                        "",
                        "",
                    ]
                )
                rows += 1
    return rows


def write_gaps(
    records: list[dict[str, object]], volumes: Counter[str]
) -> tuple[int, int]:
    """Destinations where we have nothing, or nothing solid.

    Split in two on purpose. Asking a partner to fill in 169 countries is the kind
    of request that gets put in a drawer; asking about the ones CSI actually ships
    to is a request someone can finish. The rest go in a separate "if you ever have
    time" file so nothing is lost and nothing is implied to be urgent.
    """
    by_slug = {str(r.get("slug")): r for r in records}
    names: dict[str, str] = {}
    with REGIONS.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            name = row["country"].strip()
            # US territories are domestic movements with no consular file at all,
            # so asking Bergen about them would waste their time.
            if (row["kind"].strip() or "country") != "us_territory":
                names[slugify(name)] = name

    header = [
        "Destination",
        "CSI shipments 2022-date",
        "What we have",
        "What we are missing",
        "WHAT IS REQUIRED TO SHIP HERE FROM THE US",
    ]
    shipped: list[list[object]] = []
    never: list[list[object]] = []

    for slug, name in sorted(names.items(), key=lambda kv: -volumes.get(kv[0], 0)):
        record = by_slug.get(slug)
        checklist = record.get("checklist") if record else None
        count = len(checklist) if isinstance(checklist, list) else 0
        if record is not None and count >= 3:
            continue  # covered well enough to be a validation row instead
        have = "Nothing" if record is None else f"{count} item(s), unverified"
        missing = "The whole document list"
        if record is not None:
            unknowns = record.get("unknowns")
            if isinstance(unknowns, list) and unknowns:
                missing = " | ".join(str(u) for u in unknowns[:3])
        volume = volumes.get(slug, 0)
        (shipped if volume > 0 else never).append([name, volume, have, missing, ""])

    for filename, rows_out in (
        ("bergen-validation-gaps.csv", shipped),
        ("bergen-validation-gaps-no-history.csv", never),
    ):
        with (OUT / filename).open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(rows_out)

    return len(shipped), len(never)


def main() -> int:
    """Write both files and a note recording what went out."""
    volumes = load_volumes()
    records = load_records()

    requirement_rows = write_requirements(records, volumes)
    gap_rows, optional_rows = write_gaps(records, volumes)

    (OUT / "export.meta.json").write_text(
        json.dumps(
            {
                "script": "scripts/export_docs_for_bergen.py v1.0.0",
                "exported_at": datetime.now(tz=UTC).isoformat(timespec="seconds"),
                "records_read": len(records),
                "requirement_rows": requirement_rows,
                "gap_rows_we_ship_to": gap_rows,
                "gap_rows_no_history": optional_rows,
                "confidence_mix": dict(
                    Counter(str(r.get("confidence")) for r in records)
                ),
                "contains_decedent_or_family_data": False,
                "privacy_check": (
                    "Country names, document categories, who produces each document, "
                    "public source URLs, and an aggregate booking count per country. "
                    "No shipment-level data, no individuals, no funeral home names."
                ),
                "approval": (
                    "Outbound to a partner. Ethan sends it; this script only writes "
                    "files (CLAUDE.md §7.1)."
                ),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(f"requirements to check : {requirement_rows} rows")
    print(f"gaps we ship to       : {gap_rows} destinations")
    print(f"gaps, no history      : {optional_rows} destinations (separate file)")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
