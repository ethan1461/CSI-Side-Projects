"""Validate the per-country repatriation documentation records.

PURPOSE
    These files become public claims about what a foreign government requires before it
    will let a family bring someone home. A funeral director will act on them. So the
    schema is enforced rather than trusted, and the one rule it enforces hardest is
    `CLAUDE.md` §7.3: every claim carries a source, or it is not a claim.

    It also refuses the specific failure modes this research invites:
      - a requirement with no source number
      - a source number that points at nothing
      - a source that documents the *reverse* direction (someone who died abroad coming
        home) being used as the authority for what we need going out
      - a price or a timeline, neither of which CSI publishes
      - `confidence: high` with no official source behind it
      - a US territory file that talks about consulates

INPUT   data/country-docs/*.json
        data/country-regions.csv   (the slug and name must match a real destination)
OUTPUT  exit 0 and a one-line summary, or exit 1 and every problem found

USAGE   python3 scripts/validate_country_docs.py
        python3 scripts/validate_country_docs.py --strict   # also fail on warnings

OWNER   compliance · DATE 2026-11-29 · VERSION 1.0.0
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DOCS = REPO / "data" / "country-docs"
REGIONS = REPO / "data" / "country-regions.csv"

WHO = {
    "US funeral home",
    "US embalmer",
    "issuing US state",
    "destination consulate",
    "family / next of kin",
    "airline",
    "CSI",
    "unknown",
}
CONFIDENCE = {"high", "medium", "low"}
SOURCE_KINDS = {"official", "government", "carrier", "secondary", "reverse_direction"}

# Things CSI does not publish, however well sourced (brief: "No timelines or prices").
MONEY = re.compile(
    r"(?<![\w.])(?:US\$|\$|€|£)\s?\d|\b\d+\s?(?:USD|EUR|GBP|quetzal)", re.IGNORECASE
)
TIMELINE = re.compile(
    r"\b\d+\s*(?:[-–]\s*\d+\s*)?(?:business\s+)?(?:hour|day|week|month)s?\b",
    re.IGNORECASE,
)
# "within 24 hours of death" is a condition of the requirement, not a promise of speed,
# and several consulates state it, so it is allowed.
TIMELINE_OK = re.compile(
    r"within\s+\d+\s*(?:hour|day)s?\s+of\s+(?:death|arrival)", re.IGNORECASE
)

CLAIM_BLOCKS = (
    "embalming",
    "container",
    "translation",
    "legalisation",
    "cremated_remains",
)


def slugify(name: str) -> str:
    """Mirror of the page generator's slug, so the two cannot drift apart."""
    text = name.lower().replace("&", "and").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def load_destinations() -> dict[str, tuple[str, str]]:
    """slug -> (country name, kind) for every destination that can have a page."""
    if not REGIONS.is_file():
        raise FileNotFoundError(f"{REGIONS} is missing")
    out: dict[str, tuple[str, str]] = {}
    with REGIONS.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            name = row["country"].strip()
            out[slugify(name)] = (name, row["kind"].strip() or "country")
    return out


def text_of(value: object) -> str:
    """Every string in a nested structure, joined, for the prose checks."""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return " ".join(text_of(v) for k, v in value.items() if k != "sources")
    if isinstance(value, list):
        return " ".join(text_of(v) for v in value)
    return ""


def check_prose(where: str, value: object, problems: list[str]) -> None:
    """Refuse a price or a timeline wherever it appears in the record."""
    prose = text_of(value)
    if MONEY.search(prose):
        problems.append(
            f"{where}: carries a price. CSI does not publish consular fees."
        )
    for match in TIMELINE.finditer(prose):
        window = prose[max(0, match.start() - 24) : match.end() + 24]
        if not TIMELINE_OK.search(window):
            problems.append(
                f"{where}: carries a timeline ({match.group(0)!r}). "
                "Transit and processing times are not published."
            )
            break


def check_sources(
    where: str, block: object, source_kinds: dict[int, str], problems: list[str]
) -> list[int]:
    """Every claim must name at least one source that exists. Returns the kinds used."""
    if not isinstance(block, dict):
        problems.append(f"{where}: expected an object")
        return []
    refs = block.get("sources")
    if not isinstance(refs, list) or not refs:
        problems.append(
            f"{where}: no sources. An unsourced claim belongs in 'unknowns'."
        )
        return []
    used: list[int] = []
    for ref in refs:
        if not isinstance(ref, int) or ref not in source_kinds:
            problems.append(f"{where}: source {ref!r} is not in the 'sources' list")
            continue
        used.append(ref)
    if used and all(source_kinds[r] == "reverse_direction" for r in used):
        problems.append(
            f"{where}: every source documents the reverse direction (a death abroad "
            "coming home). That is a different regime and cannot carry a US-export claim."
        )
    return used


def validate_file(
    path: Path, destinations: dict[str, tuple[str, str]]
) -> tuple[list[str], list[str]]:
    """Check one record. Returns (problems, warnings)."""
    problems: list[str] = []
    warnings: list[str] = []
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"{path.name}: not valid JSON — {exc}"], []
    if not isinstance(record, dict):
        return [f"{path.name}: top level must be an object"], []

    name = path.name
    slug = record.get("slug")
    if slug != path.stem:
        problems.append(
            f"{name}: 'slug' is {slug!r} but the filename says {path.stem!r}"
        )
    if path.stem not in destinations:
        problems.append(
            f"{name}: {path.stem!r} is not a destination in data/country-regions.csv"
        )
        return problems, warnings
    expected_name, kind = destinations[path.stem]
    if record.get("country") != expected_name:
        problems.append(
            f"{name}: 'country' is {record.get('country')!r}; "
            f"data/country-regions.csv says {expected_name!r}"
        )
    if record.get("direction") != "us_export":
        problems.append(f"{name}: 'direction' must be \"us_export\"")
    if record.get("confidence") not in CONFIDENCE:
        problems.append(f"{name}: 'confidence' must be one of {sorted(CONFIDENCE)}")
    if not str(record.get("summary") or "").strip():
        problems.append(f"{name}: 'summary' is empty")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(record.get("researched_on") or "")):
        problems.append(f"{name}: 'researched_on' must be an ISO date")

    sources = record.get("sources")
    if not isinstance(sources, list):
        problems.append(f"{name}: 'sources' must be a list")
        return problems, warnings
    source_kinds: dict[int, str] = {}
    for entry in sources:
        if not isinstance(entry, dict):
            problems.append(f"{name}: every source must be an object")
            continue
        number = entry.get("n")
        if not isinstance(number, int):
            problems.append(f"{name}: a source has no integer 'n'")
            continue
        if number in source_kinds:
            problems.append(f"{name}: source n={number} appears twice")
        source_kind = entry.get("kind")
        if source_kind not in SOURCE_KINDS:
            problems.append(
                f"{name}: source n={number} has kind {source_kind!r}; "
                f"expected one of {sorted(SOURCE_KINDS)}"
            )
        url = str(entry.get("url") or "")
        if not url.startswith("http"):
            problems.append(f"{name}: source n={number} has no usable url")
        if not str(entry.get("title") or "").strip():
            problems.append(f"{name}: source n={number} has no title")
        source_kinds[number] = str(source_kind)

    checklist = record.get("checklist")
    if not isinstance(checklist, list):
        problems.append(f"{name}: 'checklist' must be a list (empty is allowed)")
        checklist = []
    kinds_used: list[str] = []
    for index, item in enumerate(checklist, 1):
        where = f"{name}: checklist[{index}]"
        if not isinstance(item, dict):
            problems.append(f"{where}: expected an object")
            continue
        if not str(item.get("item") or "").strip():
            problems.append(f"{where}: 'item' is empty")
        if item.get("who_provides") not in WHO:
            problems.append(
                f"{where}: 'who_provides' is {item.get('who_provides')!r}; "
                f"expected one of {sorted(WHO)}"
            )
        kinds_used += [
            source_kinds.get(r, "")
            for r in check_sources(where, item, source_kinds, problems)
        ]
        check_prose(where, item, problems)

    for block in CLAIM_BLOCKS:
        if block not in record or record[block] is None:
            continue
        where = f"{name}: {block}"
        kinds_used += [
            source_kinds.get(r, "")
            for r in check_sources(where, record[block], source_kinds, problems)
        ]
        check_prose(where, record[block], problems)

    for field in ("conflicts", "unknowns"):
        value = record.get(field, [])
        if not isinstance(value, list) or any(not isinstance(v, str) for v in value):
            problems.append(f"{name}: '{field}' must be a list of strings")
        else:
            check_prose(f"{name}: {field}", value, problems)
    check_prose(f"{name}: summary", record.get("summary"), problems)
    check_prose(f"{name}: consulate_note", record.get("consulate_note"), problems)

    if record.get("confidence") == "high" and not {"official", "government"} & set(
        kinds_used
    ):
        problems.append(
            f"{name}: confidence 'high' needs an official or government source behind at "
            "least one claim."
        )

    if kind == "us_territory":
        prose = text_of(record).lower()
        for word in (
            "consulate",
            "consular",
            "apostille",
            "legalisation",
            "legalization",
        ):
            if word in prose:
                problems.append(
                    f"{name}: {expected_name} is US territory — a domestic shipment. "
                    f"The record mentions {word!r}, which does not apply."
                )
                break

    if not checklist and not record.get("unknowns"):
        warnings.append(
            f"{name}: no checklist and no 'unknowns'. If nothing could be sourced, say "
            "what is missing."
        )
    if record.get("confidence") == "low" and len(sources) > 2:
        warnings.append(
            f"{name}: confidence 'low' with {len(sources)} sources — recheck it."
        )

    return problems, warnings


def main() -> int:
    """Validate every record and report."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--strict", action="store_true", help="fail on warnings too")
    args = parser.parse_args()

    destinations = load_destinations()
    if not DOCS.is_dir():
        print(f"{DOCS} does not exist yet — nothing to validate.")
        return 0
    files = sorted(DOCS.glob("*.json"))
    if not files:
        print(f"{DOCS} holds no records yet.")
        return 0

    problems: list[str] = []
    warnings: list[str] = []
    for path in files:
        file_problems, file_warnings = validate_file(path, destinations)
        problems += file_problems
        warnings += file_warnings

    for line in warnings:
        print(f"warning: {line}")
    for line in problems:
        print(f"ERROR:   {line}", file=sys.stderr)

    covered = len(files)
    print(
        f"\n{covered} of {len(destinations)} destinations have a record. "
        f"{len(problems)} errors, {len(warnings)} warnings."
    )
    if problems or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
