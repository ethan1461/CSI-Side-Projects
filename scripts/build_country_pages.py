"""Generate repatriation landing pages, one per destination country and continent.

PURPOSE
    CSI wants to rank for "repatriation from the US to <country>". That is won with
    pages a searcher and a crawler both judge useful, not with two hundred copies of
    one template with the country name swapped in.

    The thing CSI has that no competitor's generated pages have is a record of
    actually doing it: 26,682 international shipments across 142 destinations since
    2022. Every page built from a destination CSI has served states that history
    plainly. That is the differentiator and it is the whole SEO argument.

THE THIN-CONTENT PROBLEM, STATED BEFORE IT IS BUILT
    Mass-produced near-identical location pages are the textbook doorway pattern and
    search engines demote them. Three measures against it:

    1. Pages are tiered by what CSI can actually say. A destination with real
       shipment history gets a page carrying that history. One with none gets a
       shorter page that is honest about being a capability statement and is marked
       `noindex` until someone writes real substance into it. Publishing a smaller
       set of real pages beats publishing two hundred thin ones.
    2. No invented facts, ever. Volume comes from the shipment record or the page
       omits it. No invented transit times, no invented consulate addresses, no
       fabricated testimonials, no country detail nobody at CSI has confirmed. The
       documentation checklist is rendered only from a researched record that passed
       `scripts/validate_country_docs.py`; where no record exists the page says the
       requirements are confirmed case by case, which is true, rather than guessing a
       list of document names that sound plausible.
    3. US territories get their own copy, because the truth about them is different:
       no consulate, no customs entry, a domestic shipment. Puerto Rico alone is
       2,211 shipments and the generic international template would be wrong on it.

INPUT   data/raw/geo_4_intl_dest_by_year.tsv      year, country, alpha_3, bookings
        data/country-regions.csv                   canonical name, continent, region,
                                                   kind, aliases
        data/country-source-exclusions.csv         source names that get no page
        data/country-docs/<slug>.json              the documentation checklist, one
                                                   file per destination, researched
                                                   and sourced by `compliance` against
                                                   context/country-documentation-research-brief.md
OUTPUT  html/        one page per destination and per continent, plus an index
        markdown/    the same content as Markdown, for pasting into a CMS
        assets/      one stylesheet
        sitemap.xml, manifest.csv, BUILD.json

USAGE   python3 scripts/build_country_pages.py --out dist/repatriation-pages

FACTS THESE PAGES ASSERT, AND WHERE THEY COME FROM (`CLAUDE.md` §1, §7.3)
    Eight US gateways: JFK, IAD, MIA, BOS, DFW, IAH, LAX, SFO. Not six — the brand
    kit's "6 U.S. GATEWAYS" is stale and must not be copied here.
    23 years in business, not 25. No booking fee. Pickup in Miami, Houston and Los
    Angeles. Export handling only — inbound customs clearance is done by a licensed
    partner, and no page may claim CSI clears inbound customs itself.

TONE (`CLAUDE.md` §7.4)
    "Loved ones", "families", "the person in your care". Never "cargo", "bodies",
    "units". No urgency devices, no countdowns, no humour. Read every line as if a
    grieving family will see it, because many will.

PRIVACY (`CLAUDE.md` §7.2)
    The input is aggregate counts by country and year. No decedent or family data
    enters this script, and none can reach a page.

APPROVAL (`CLAUDE.md` §7.1)
    These are website pages. Publishing is Ethan's, every time. This script writes
    files to a folder and publishes nothing.

OWNER   marketing-lead · DATE 2026-11-29 · VERSION 2.0.0
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

SCRIPT_VERSION = "2.0.0"
REPO = Path(__file__).resolve().parent.parent
GEO = REPO / "data" / "raw" / "geo_4_intl_dest_by_year.tsv"
REGIONS = REPO / "data" / "country-regions.csv"
EXCLUSIONS = REPO / "data" / "country-source-exclusions.csv"
COUNTRY_DOCS = REPO / "data" / "country-docs"

SITE = "https://www.cargosalesintl.com"
PATH_PREFIX = "repatriation"
# CSI's only public number, per context/brain/company-facts.md. Do not substitute a
# gateway or desk number here: every one of these pages is read by families as well as
# funeral directors, and a number nobody answers is worse than no page.
PHONE_DISPLAY = "+1 (866) 287-2583"
PHONE_HREF = "+18662872583"
EMAIL = "bookings@cargosalesintl.com"

GATEWAYS = ("JFK", "IAD", "MIA", "BOS", "DFW", "IAH", "LAX", "SFO")
PICKUP = ("Miami", "Houston", "Los Angeles")
YEARS_IN_BUSINESS = 23

# Below this many shipments the count is true but too thin to carry a page, so the
# page says what CSI does rather than what it has done.
SERVED_FLOOR = 10

CONTINENT_ORDER = (
    "North America",
    "South America",
    "Europe",
    "Africa",
    "Asia",
    "Oceania",
)


@dataclass
class Place:
    """One destination, with whatever CSI's record can say about it."""

    name: str
    slug: str
    continent: str
    region: str
    kind: str  # country | dependency | us_territory
    total: int = 0
    by_year: dict[int, int] = field(default_factory=dict)
    docs: dict[str, object] | None = None  # the researched documentation record

    @property
    def tier(self) -> str:
        """What this page is allowed to be."""
        if self.total >= SERVED_FLOOR:
            return "served"
        if self.total > 0:
            return "thin"
        return "capability"

    @property
    def checklist(self) -> list[dict[str, object]]:
        """The researched document requirements, or nothing."""
        if not self.docs:
            return []
        items = self.docs.get("checklist")
        return items if isinstance(items, list) else []

    @property
    def indexable(self) -> bool:
        """Whether this page has enough of its own substance to put in front of Google.

        Either CSI's shipment record says something about the route, or the researched
        checklist does. A page with neither is a template with a country name in it,
        and asking a search engine to rank it is how a site earns a thin-content
        penalty across everything else on it.
        """
        return self.tier != "capability" or bool(self.checklist)

    @property
    def domestic(self) -> bool:
        """A US territory is a domestic shipment: no consulate, no customs entry."""
        return self.kind == "us_territory"

    @property
    def years_active(self) -> list[int]:
        return sorted(y for y, n in self.by_year.items() if n > 0)


def slugify(name: str) -> str:
    """A stable, lowercase URL segment."""
    text = name.lower().replace("&", "and").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def esc(value: object) -> str:
    """Everything interpolated into markup goes through here."""
    return html.escape(str(value), quote=True)


def read_rows(path: Path, delimiter: str = ",") -> list[dict[str, str]]:
    """Read a CSV or TSV, failing loudly rather than silently returning nothing."""
    if not path.is_file():
        raise FileNotFoundError(
            f"{path} is missing. If it is under data/raw/ it is a manual OMS export "
            "and is gitignored — ask for a fresh one rather than inventing counts."
        )
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return [dict(row) for row in csv.DictReader(handle, delimiter=delimiter)]


def load_places() -> tuple[list[Place], dict[str, int]]:
    """Merge CSI's shipment record into the world map.

    Also returns a reconciliation of every booking in the source: folded into a page,
    deliberately excluded, or unmapped. Unmapped is a bug, so it raises.
    """
    places: dict[str, Place] = {}
    canonical_of: dict[str, str] = {}

    for row in read_rows(REGIONS):
        name = row["country"].strip()
        places[name] = Place(
            name=name,
            slug=slugify(name),
            continent=row["continent"].strip(),
            region=row["region"].strip(),
            kind=row["kind"].strip() or "country",
        )
        canonical_of[name.casefold()] = name
        for alias in (row.get("aliases") or "").split("|"):
            if alias.strip():
                canonical_of[alias.strip().casefold()] = name

    excluded = {r["source_name"].strip().casefold() for r in read_rows(EXCLUSIONS)}

    tally: Counter[str] = Counter()
    unmapped: Counter[str] = Counter()

    for row in read_rows(GEO, delimiter="\t"):
        source = (row.get("country_name") or "").strip()
        count = int(row.get("bookings") or 0)
        key = source.casefold()
        if key in excluded:
            tally["excluded"] += count
            continue
        name = canonical_of.get(key)
        if name is None:
            unmapped[source] += count
            continue
        place = places[name]
        year = int(row["yr"])
        place.total += count
        place.by_year[year] = place.by_year.get(year, 0) + count
        tally["mapped"] += count

    if unmapped:
        print(
            "ERROR: destinations in the export map to no page and are not listed in "
            "data/country-source-exclusions.csv. Add each to one file or the other:",
            file=sys.stderr,
        )
        for name, count in unmapped.most_common():
            print(f"  {name!r}: {count} bookings", file=sys.stderr)
        raise SystemExit(1)

    attach_docs(places)

    ordered = sorted(
        places.values(),
        key=lambda p: (CONTINENT_ORDER.index(p.continent), -p.total, p.name),
    )
    return ordered, dict(tally)


def attach_docs(places: dict[str, Place]) -> None:
    """Attach each researched documentation record to its destination.

    A record whose slug matches no destination is a mistake worth shouting about: it
    means someone researched a country the page set does not cover, and the work would
    otherwise vanish silently.
    """
    if not COUNTRY_DOCS.is_dir():
        return
    by_slug = {place.slug: place for place in places.values()}
    orphans: list[str] = []
    for path in sorted(COUNTRY_DOCS.glob("*.json")):
        place = by_slug.get(path.stem)
        if place is None:
            orphans.append(path.name)
            continue
        place.docs = json.loads(path.read_text(encoding="utf-8"))
    if orphans:
        print(
            "warning: documentation records match no destination and were ignored: "
            + ", ".join(orphans),
            file=sys.stderr,
        )


# ------------------------------------------------------------------------ copy
#
# Everything below is page copy. Three rules govern it: it must be true, it must be
# specific, and it must read the way a funeral director talks rather than the way a
# marketing page talks.


def record_line(place: Place) -> str:
    """The one sentence no competitor's generated page can write. ** marks bold."""
    if place.tier != "served":
        return ""
    years = place.years_active
    if not years:
        # A total with no year behind it should not happen, because the total is summed
        # from the years. If a future export ever produces one, the page loses a
        # sentence rather than the build losing every page.
        return ""
    span = (
        f"since {years[0]}"
        if len(years) == 1
        else f"between {years[0]} and {years[-1]}"
    )
    return (
        f"Cargo Sales International has carried **{place.total:,} loved ones** to "
        f"{place.name} {span}."
    )


def opening(place: Place) -> str:
    """The first paragraph. Written for a funeral director, read by a family."""
    if place.domestic:
        closing = (
            " This is one of our most-travelled routes."
            if place.tier == "served"
            else ""
        )
        return (
            f"{place.name} is part of the United States, so bringing someone home "
            "there is a domestic shipment: no consulate, no foreign documentation, no "
            "customs entry. It is still a long way, on a schedule that does not run "
            "every day, and that is the part we handle." + closing
        )
    if place.tier == "served":
        return (
            f"When a family needs someone brought home to {place.name}, the "
            "arrangements fall to you: the consulate, the paperwork, the airline, the "
            "timing. We have made those arrangements on this route many times, and we "
            "make them with you rather than handing you a form and a phone number."
        )
    if place.tier == "thin":
        return (
            f"Repatriation to {place.name} is a route we have handled, though not "
            "often. The requirements are the ones we work with every day: consular "
            "authorisation, certified documentation, and an airline that will accept "
            "the booking on the day you need it."
        )
    return (
        f"We arrange repatriation from the United States to {place.name}. If you have "
        "a family waiting, call us and we will tell you plainly what the route "
        "requires and what it will take to arrange."
    )


def what_we_handle(place: Place) -> list[tuple[str, str]]:
    """The service list, which genuinely differs for a domestic destination."""
    routing = (
        "Eight US gateways means more than one way to get there, and on a week when "
        "the direct flight is full that is the difference between travelling tomorrow "
        "and travelling next week."
    )
    tracking = "With a named person you can reach at any hour, not a ticket queue."
    if place.domestic:
        return [
            (
                "Airline booking and routing",
                (
                    "We do not use airline interline departments. We hold the carrier "
                    "relationships directly, which is why we confirm faster and at a "
                    "better rate."
                ),
            ),
            (
                "Documentation",
                (
                    "Burial transit permits and the certified paperwork the carrier and "
                    "the receiving funeral home need. No consular legalisation is "
                    "required on this route."
                ),
            ),
            ("Routing options, not one answer", routing),
            ("Tracking from acceptance to arrival", tracking),
        ]
    return [
        (
            "Consular documentation",
            (
                "Authorisations, apostilles, translations and the certified paperwork the "
                "destination requires. This is usually the part that decides the timing, "
                "and it is the part we are known for."
            ),
        ),
        (
            "Airline booking and routing",
            (
                "We do not use airline interline departments. Interline typically takes "
                "three days or more to confirm and prices at the highest tariff. We hold "
                "the carrier relationships directly."
            ),
        ),
        ("Routing options, not one answer", routing),
        ("Tracking from acceptance to arrival", tracking),
    ]


def faq(place: Place) -> list[tuple[str, str]]:
    """Questions a funeral director actually asks, answered without invention."""
    out: list[tuple[str, str]] = []
    if place.tier == "served" and place.years_active:
        out.append(
            (
                f"Have you shipped to {place.name} before?",
                (
                    f"Yes — {place.total:,} times since {place.years_active[0]}. It is "
                    "a route we know, with carriers we deal with regularly."
                    + (
                        ""
                        if place.domestic
                        else " And consulates we deal with regularly."
                    )
                ),
            )
        )
    gate = "the carrier's schedule that week and on the documentation"
    if not place.domestic:
        gate = "the consulate, the documentation and the flight schedule that week"
    out.append(
        (
            f"How soon can you move someone to {place.name}?",
            (
                f"It depends on {gate}. Call us with the details and we will give you a "
                "real answer rather than a range — and if a date you have promised a "
                "family is not achievable, we will say so straight away."
            ),
        )
    )
    out.append(
        (
            "What does it cost?",
            (
                "You pay the air rate for the routing you choose. There is no Cargo Sales "
                "booking fee on top of it, and there never has been. Call or email and we "
                "will quote your specific case."
            ),
        )
    )
    if place.domestic:
        out.append(
            (
                f"Is a consulate involved in a shipment to {place.name}?",
                (
                    f"No. {place.name} is United States territory, so there is no consular "
                    "legalisation and no customs entry. What is required is the burial "
                    "transit permit and the carrier's own documentation."
                ),
            )
        )
    else:
        out.append(
            (
                f"What documentation does {place.name} require?",
                (
                    "Requirements differ by consulate and they change, so we confirm them "
                    "case by case rather than publishing a list that may be wrong on the "
                    "day you need it. The consular work is part of the booking, not an "
                    "extra you arrange yourself."
                ),
            )
        )
    out.append(
        (
            "Can you collect from our funeral home?",
            (
                f"In {', '.join(PICKUP[:-1])} and {PICKUP[-1]}, yes. Elsewhere we will "
                "arrange the transfer to the gateway with you."
            ),
        )
    )
    inbound = (
        "Yes, and on this route it is a domestic movement in both directions."
        if place.domestic
        else "Yes. We handle departures from the United States ourselves; for an "
        "arrival, a licensed customs partner from our network clears at the gateway "
        "and we carry the onward journey from there. Call us and we will arrange both "
        "halves."
    )
    out.append(
        (f"Can you bring someone from {place.name} into the United States?", inbound)
    )
    return out


CLAIM_SECTIONS = (
    ("embalming", "Preparation"),
    ("container", "Container"),
    ("translation", "Translation"),
    ("legalisation", "Legalisation"),
    ("cremated_remains", "Cremated remains"),
)


def checklist_heading(place: Place) -> str:
    """Also one of the two phrases Ethan wants CSI to own on this query."""
    confidence = str((place.docs or {}).get("confidence") or "low")
    if confidence == "low":
        return f"What is usually needed to ship a loved one to {place.name}"
    return f"What you need to ship a loved one from the US to {place.name}"


def checklist_provenance(place: Place) -> str:
    """The line that makes the checklist trustworthy instead of merely confident.

    It is also the line that keeps CSI out of trouble. A funeral director who treats a
    web page as the authority and skips the consulate is the failure this sentence
    exists to prevent, and it is true in every case: CSI does confirm the requirements
    as part of the booking.
    """
    docs = place.docs or {}
    confidence = str(docs.get("confidence") or "low")
    sources = docs.get("sources")
    count = len(sources) if isinstance(sources, list) else 0
    researched = str(docs.get("researched_on") or "")
    if confidence == "low":
        return (
            f"We have not been able to confirm every item here against an official "
            f"source, so treat it as a starting point rather than a final list. "
            f"Confirming the current requirements with the consulate is part of the "
            f"booking, not something we leave to you. Compiled from {count} "
            f"source{'s' if count != 1 else ''} on {researched}."
        )
    return (
        f"Compiled from {count} source{'s' if count != 1 else ''} on {researched}, "
        "listed below. Requirements change, and they can differ between consulates "
        "covering different parts of the United States, so we confirm them for your "
        "case before the booking rather than asking you to take a web page's word for "
        "it."
    )


def claim_blocks(place: Place) -> list[tuple[str, str]]:
    """The non-document requirements: preparation, container, translation, legalisation."""
    docs = place.docs or {}
    out: list[tuple[str, str]] = []
    for key, label in CLAIM_SECTIONS:
        block = docs.get(key)
        if not isinstance(block, dict):
            continue
        detail = str(block.get("detail") or "").strip()
        if not detail:
            continue
        if key == "embalming":
            required = block.get("required")
            if required is True:
                detail = f"Required. {detail}"
            elif required is False:
                detail = f"Not required. {detail}"
        if key == "legalisation" and (method := str(block.get("method") or "").strip()):
            # Only the first letter — str.capitalize() would lowercase "Guatemalan".
            detail = f"{method[0].upper()}{method[1:]}. {detail}"
        if key == "translation" and (
            language := str(block.get("language") or "").strip()
        ):
            detail = f"Into {language}. {detail}"
        out.append((label, detail))
    return out


def open_questions(place: Place) -> list[str]:
    """What the research could not settle, said out loud."""
    docs = place.docs or {}
    out: list[str] = []
    for key in ("conflicts", "unknowns"):
        value = docs.get(key)
        if isinstance(value, list):
            out += [str(v) for v in value if str(v).strip()]
    return out


def no_checklist_note(place: Place) -> str:
    """What the page says when nobody has researched the route yet.

    This is the honest version and it is not a weak one: a funeral director reading it
    learns that the requirements are real, specific and handled, which is the actual
    offer. What it does not do is invent six document names.
    """
    if place.domestic:
        return (
            f"{place.name} is United States territory, so there is no consular file to "
            "assemble. Call us with the case and we will tell you exactly what the "
            "carrier and the receiving funeral home need."
        )
    return (
        f"Requirements for {place.name} differ by consulate and they change, so rather "
        "than publish a list that may be wrong on the day you need it, we confirm the "
        "current requirements with the consulate that covers the place of death and "
        "tell you what to assemble. That confirmation is part of the booking."
    )


def meta_description(place: Place) -> str:
    """Kept short, and true.

    Leads with whichever of the two assets the page actually has — the document
    checklist or the shipment record — because that is what the searcher is after and
    what an answer engine will lift.
    """
    if place.checklist:
        count = len(place.checklist)
        if place.tier == "served":
            return (
                f"The {count} documents needed to ship a loved one from the US to "
                f"{place.name}, and who produces each. Cargo Sales International has "
                f"carried {place.total:,} loved ones there. No booking fee."
            )
        return (
            f"The {count} documents needed to ship a loved one from the US to "
            f"{place.name}, and who produces each. Eight US gateways, consular work "
            "handled, no booking fee."
        )
    if place.tier == "served":
        return (
            f"Cargo Sales International has carried {place.total:,} loved ones to "
            f"{place.name}. Eight US gateways, documentation handled, no booking fee, "
            "a named agent at any hour."
        )
    return (
        f"Repatriation from the United States to {place.name}: documentation, airline "
        "booking from eight US gateways, no booking fee, and a named agent available "
        "at any hour."
    )


def heading(place: Place) -> str:
    """The h1, which is also the search phrase."""
    if place.domestic:
        return f"Shipping a loved one home to {place.name}"
    return f"Repatriation from the United States to {place.name}"


# ---------------------------------------------------------------------- render


STYLESHEET = """/* Cargo Sales International - repatriation pages
   Brand & Marketing Kit v1, direction "Deep Field".
   One stylesheet for every generated page. If these pages are lifted into the
   website template, treat this file as the reference for type and colour, not as
   the layout - drop it and let the template's own styles take over. */

:root {
  --navy: #071a2e;
  --bone: #f5f2ec;
  --ink: #0a0f14;
  --cyan: #0088b3;
  --slate: #3a444e;
  --mute: #6a7480;
  --rule: #d9d3c8;
  --surface: #fffdf9;
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bone: #0b1420;
    --ink: #eef2f6;
    --slate: #b8c2cc;
    --mute: #8b95a1;
    --rule: #1e2b3a;
    --surface: #0f1b2a;
    --cyan: #4fb9dd;
  }
}

:root[data-theme="dark"] {
  --bone: #0b1420;
  --ink: #eef2f6;
  --slate: #b8c2cc;
  --mute: #8b95a1;
  --rule: #1e2b3a;
  --surface: #0f1b2a;
  --cyan: #4fb9dd;
}

* { box-sizing: border-box; }

body {
  margin: 0;
  background: var(--bone);
  color: var(--ink);
  font: 400 17px/1.65 Archivo, "Helvetica Neue", Arial, sans-serif;
  font-variant-numeric: tabular-nums;
}

main { max-width: 46rem; margin: 0 auto; padding: 2.5rem 1rem 5rem; }

nav[aria-label="Breadcrumb"] {
  font: 500 11px/1.6 "IBM Plex Mono", ui-monospace, monospace;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--mute);
  margin-bottom: 1.75rem;
}

h1 {
  font-weight: 700;
  font-size: clamp(1.9rem, 5vw, 2.7rem);
  line-height: 1.12;
  letter-spacing: -0.035em;
  margin: 0 0 1rem;
}

h2 {
  font-weight: 600;
  font-size: 1.3rem;
  letter-spacing: -0.02em;
  margin: 2.75rem 0 0.75rem;
  padding-top: 1.25rem;
  border-top: 1px solid var(--rule);
}

.lede { font-size: 1.16rem; color: var(--slate); margin: 0 0 1.5rem; }

a { color: var(--cyan); text-decoration-thickness: 1px; text-underline-offset: 2px; }

.record {
  background: var(--surface);
  border: 1px solid var(--rule);
  border-left: 3px solid var(--cyan);
  padding: 1.25rem 1.4rem;
  margin: 1.75rem 0;
}
.record p { margin: 0; font-size: 1.1rem; }

.accent {
  background: var(--navy);
  color: #f5f2ec;
  padding: 1.5rem 1.6rem;
  margin: 2.5rem 0;
}
.accent h2 { border: 0; padding: 0; margin: 0 0 0.5rem; color: #fff; }
.accent p { margin: 0; color: #cdd6e0; }

dl.handles { margin: 0; }
dl.handles dt { font-weight: 600; margin-top: 1.1rem; }
dl.handles dd { margin: 0.15rem 0 0; color: var(--slate); }

table { border-collapse: collapse; width: 100%; margin: 1rem 0; font-size: 0.95rem; }
th, td { text-align: left; padding: 0.5rem 0.6rem; border-bottom: 1px solid var(--rule); }
th {
  font: 500 11px/1.6 "IBM Plex Mono", ui-monospace, monospace;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--mute);
}
/* The year table reads better with the count right-aligned. The checklist does not:
   its last column is a role, not a number. */
table:not(.checklist) td:last-child,
table:not(.checklist) th:last-child { text-align: right; }

table.checklist td:first-child { width: 68%; }
table.checklist td { vertical-align: top; }
table.checklist td:last-child { white-space: nowrap; }
@media (max-width: 34rem) {
  table.checklist td:first-child { width: auto; }
  table.checklist td:last-child { white-space: normal; }
}

details { border-bottom: 1px solid var(--rule); padding: 0.85rem 0; }
summary { cursor: pointer; font-weight: 600; }
details p { margin: 0.6rem 0 0; color: var(--slate); }

.cta {
  background: var(--surface);
  border: 1px solid var(--rule);
  padding: 1.5rem 1.6rem;
  margin: 2.5rem 0 0;
}
.cta h2 { border: 0; padding: 0; margin: 0 0 0.5rem; }
.cta .lines { font-size: 1.15rem; font-weight: 600; }

.src, .quiet { color: var(--mute); font-size: 0.88rem; }

ul.places { columns: 2; column-gap: 2rem; padding-left: 1.1rem; }
@media (max-width: 34rem) { ul.places { columns: 1; } }

footer { margin-top: 3rem; padding-top: 1.25rem; border-top: 1px solid var(--rule); }
"""


def bolded(text: str) -> str:
    """Turn the copy's ** markers into escaped markup."""
    parts = re.split(r"\*\*(.+?)\*\*", text)
    return "".join(
        esc(part) if index % 2 == 0 else f"<strong>{esc(part)}</strong>"
        for index, part in enumerate(parts)
    )


def render_checklist_html(place: Place) -> str:
    """The section that wins the query, or the honest note that stands in for it."""
    docs = place.docs
    if not docs or not place.checklist:
        return (
            f"<h2>{esc(checklist_heading(place))}</h2>"
            f"<p>{esc(no_checklist_note(place))}</p>"
        )

    rows = "".join(
        f"<tr><td><strong>{esc(item.get('item', ''))}</strong>"
        + (
            f'<br><span class="src">{esc(item["detail"])}</span>'
            if str(item.get("detail") or "").strip()
            else ""
        )
        + f"</td><td>{esc(item.get('who_provides', 'unknown'))}</td></tr>"
        for item in place.checklist
    )
    summary = str(docs.get("summary") or "").strip()
    out = [
        f"<h2>{esc(checklist_heading(place))}</h2>",
        f"<p>{esc(summary)}</p>" if summary else "",
        '<table class="checklist">',
        "<tr><th>What is needed</th><th>Who produces it</th></tr>",
        rows,
        "</table>",
    ]

    if blocks := claim_blocks(place):
        out.append('<dl class="handles">')
        out += [
            f"<dt>{esc(label)}</dt><dd>{esc(detail)}</dd>" for label, detail in blocks
        ]
        out.append("</dl>")

    if note := str(docs.get("consulate_note") or "").strip():
        out.append(f"<p>{esc(note)}</p>")

    out.append(f'<p class="src">{esc(checklist_provenance(place))}</p>')

    if questions := open_questions(place):
        items = "".join(f"<li>{esc(q)}</li>" for q in questions)
        out.append(
            "<details><summary>What we are still confirming on this route</summary>"
            f"<ul>{items}</ul></details>"
        )

    sources = docs.get("sources")
    if isinstance(sources, list) and sources:
        items = "".join(
            f'<li><a href="{esc(s.get("url", ""))}" rel="nofollow noopener">'
            f"{esc(s.get('title', ''))}</a>"
            + (
                f" ({esc(s['dated'])})"
                if str(s.get("dated") or "") not in ("", "unknown")
                else ""
            )
            + "</li>"
            for s in sources
            if isinstance(s, dict)
        )
        out.append(
            "<details><summary>Sources</summary>"
            f'<ol class="src">{items}</ol></details>'
        )
    return "".join(part for part in out if part)


def ld_json(place: Place, canonical: str) -> str:
    """Structured data. Only claims that are also on the page."""
    service: dict[str, object] = {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": heading(place),
        "serviceType": (
            f"Shipping of human remains from the United States to {place.name}"
            if place.domestic
            else f"Repatriation of human remains from the United States to {place.name}"
        ),
        "provider": {
            "@type": "Organization",
            "name": "Cargo Sales International",
            "url": SITE,
            "telephone": PHONE_DISPLAY,
            "email": EMAIL,
        },
        "areaServed": [
            {"@type": "Country", "name": "United States"},
            {"@type": "Place", "name": place.name},
        ],
        "url": canonical,
    }
    faqs: dict[str, object] = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": question,
                "acceptedAnswer": {"@type": "Answer", "text": answer},
            }
            for question, answer in faq(place)
        ],
    }
    graph: list[dict[str, object]] = [service, faqs]

    # The checklist as an ItemList. This is the part an answer engine lifts, so it
    # carries only what is on the page, in the same order, with the same wording.
    if place.checklist:
        graph.append(
            {
                "@context": "https://schema.org",
                "@type": "ItemList",
                "name": checklist_heading(place),
                "numberOfItems": len(place.checklist),
                "itemListOrder": "https://schema.org/ItemListUnordered",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": position,
                        "name": str(item.get("item") or ""),
                        "description": (
                            f"{item.get('detail', '')} "
                            f"Produced by: {item.get('who_provides', 'unknown')}."
                        ).strip(),
                    }
                    for position, item in enumerate(place.checklist, 1)
                ],
            }
        )

    # A "<" inside a <script> block would close the element early.
    return json.dumps(graph, ensure_ascii=False).replace("<", "\\u003c")


def render_place_html(place: Place, siblings: list[Place]) -> str:
    """One destination page."""
    canonical = f"{SITE}/{PATH_PREFIX}/{place.slug}/"

    # The record splits in two: the one-line proof sits with the lede, the year table
    # sits further down. The checklist goes between them, because the checklist is
    # what the search was for.
    record_box = ""
    record_table = ""
    if line := record_line(place):
        rows = "".join(
            f"<tr><td>{year}</td><td>{place.by_year.get(year, 0):,}</td></tr>"
            for year in place.years_active
        )
        record_box = f'<div class="record"><p>{bolded(line)}</p></div>'
        record_table = (
            "<h2>Our record on this route</h2>"
            f"<table><tr><th>Year</th><th>Loved ones carried</th></tr>{rows}</table>"
            '<p class="src">From Cargo Sales International&rsquo;s own shipment '
            "records. Counts are of completed bookings by year of travel.</p>"
        )

    handles = "".join(
        f"<dt>{esc(title)}</dt><dd>{esc(body)}</dd>"
        for title, body in what_we_handle(place)
    )
    faqs = "".join(
        f"<details><summary>{esc(question)}</summary><p>{esc(answer)}</p></details>"
        for question, answer in faq(place)
    )
    sibling_block = ""
    if siblings:
        items = "".join(
            f'<li><a href="{esc(s.slug)}.html">{esc(s.name)}</a></li>' for s in siblings
        )
        sibling_block = (
            f"<h2>Other destinations in {esc(place.region)}</h2>"
            f'<ul class="places">{items}</ul>'
        )
    robots = (
        "" if place.indexable else '<meta name="robots" content="noindex,follow">\n'
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(heading(place))} | Cargo Sales International</title>
<meta name="description" content="{esc(meta_description(place))}">
{robots}<link rel="canonical" href="{esc(canonical)}">
<link rel="stylesheet" href="../assets/csi-pages.css">
<script type="application/ld+json">{ld_json(place, canonical)}</script>
</head>
<body>
<main>
<nav aria-label="Breadcrumb"><a href="index.html">Repatriation</a> &rsaquo;
<a href="{esc(slugify(place.continent))}.html">{esc(place.continent)}</a> &rsaquo;
<span>{esc(place.name)}</span></nav>

<h1>{esc(heading(place))}</h1>
<p class="lede">{esc(opening(place))}</p>
{record_box}
{render_checklist_html(place)}
{record_table}
<h2>Shipping human remains from the United States to {esc(place.name)}</h2>
<dl class="handles">{handles}</dl>

<div class="accent">
<h2>There is no booking fee</h2>
<p>You pay the air rate. Routing, documentation, tracking and a named agent at any
hour of any day are included. There is no Cargo Sales booking fee, and in
{YEARS_IN_BUSINESS} years there never has been.</p>
</div>

<h2>Departing from any of eight gateways</h2>
<p>We ship to {esc(place.name)} from {esc(", ".join(GATEWAYS[:-1]))} and
{esc(GATEWAYS[-1])}. More than one gateway usually means more than one routing, and
on a difficult week that is the difference between travelling tomorrow and travelling
next week.</p>
<p>We collect from funeral homes in {esc(", ".join(PICKUP[:-1]))} and
{esc(PICKUP[-1])}.</p>

<h2>Questions we are asked about {esc(place.name)}</h2>
{faqs}

<div class="cta">
<h2>Speak to someone now</h2>
<p>We answer around the clock, every day of the year, and you will reach a named
person rather than a queue.</p>
<p class="lines"><a href="tel:{esc(PHONE_HREF)}">{esc(PHONE_DISPLAY)}</a> &middot;
<a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></p>
</div>

{sibling_block}
<footer class="quiet"><p>Cargo Sales International arranges air transportation for
human remains on behalf of funeral directors and funeral home groups.</p></footer>
</main>
</body>
</html>
"""


def render_continent_html(name: str, members: list[Place]) -> str:
    """One continent page, built from the destinations beneath it."""
    served = [m for m in members if m.total > 0]
    total = sum(m.total for m in served)
    canonical = f"{SITE}/{PATH_PREFIX}/{slugify(name)}/"

    rows = "".join(
        f'<tr><td><a href="{esc(m.slug)}.html">{esc(m.name)}</a></td>'
        f"<td>{m.total:,}</td></tr>"
        for m in sorted(served, key=lambda x: -x.total)
    )
    record = ""
    if total:
        record = (
            '<div class="record"><p>Cargo Sales International has carried '
            f"<strong>{total:,} loved ones</strong> to {len(served)} destinations in "
            f"{esc(name)} since 2022.</p></div>"
        )

    rest = sorted((m for m in members if m.total == 0), key=lambda x: x.name)
    rest_block = ""
    if rest:
        items = "".join(
            f'<li><a href="{esc(m.slug)}.html">{esc(m.name)}</a></li>' for m in rest
        )
        rest_block = (
            f"<h2>Also in {esc(name)}</h2>"
            f"<p>Destinations in {esc(name)} we arrange but have no shipment history "
            "on since 2022. Call us and we will tell you what the route requires.</p>"
            f'<ul class="places">{items}</ul>'
        )

    description = (
        f"Repatriation from the United States to {len(served)} destinations in {name}. "
        "Eight US gateways, consular documentation handled, no booking fee."
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Repatriation from the United States to {esc(name)} | Cargo Sales International</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}">
<link rel="stylesheet" href="../assets/csi-pages.css">
</head>
<body>
<main>
<nav aria-label="Breadcrumb"><a href="index.html">Repatriation</a> &rsaquo;
<span>{esc(name)}</span></nav>
<h1>Repatriation from the United States to {esc(name)}</h1>
<p class="lede">Every country sets its own rules for bringing someone home, and the
consulate is usually the part that decides the timing. We handle that work as part of
the booking, from any of eight US gateways, with no booking fee.</p>
{record}
<h2>Where we have shipped in {esc(name)}</h2>
<table><tr><th>Destination</th><th>Loved ones carried</th></tr>{rows}</table>
<p class="src">From Cargo Sales International&rsquo;s own shipment records, 2022 to
date.</p>
{rest_block}
<div class="cta">
<h2>Speak to someone now</h2>
<p class="lines"><a href="tel:{esc(PHONE_HREF)}">{esc(PHONE_DISPLAY)}</a> &middot;
<a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></p>
</div>
</main>
</body>
</html>
"""


def render_index_html(by_continent: dict[str, list[Place]]) -> str:
    """The hub every destination page links up to."""
    blocks: list[str] = []
    for name in CONTINENT_ORDER:
        members = by_continent.get(name, [])
        if not members:
            continue
        total = sum(m.total for m in members)
        items = "".join(
            f'<li><a href="{esc(m.slug)}.html">{esc(m.name)}</a></li>'
            for m in sorted(members, key=lambda x: x.name)
        )
        blocks.append(
            f'<h2><a href="{esc(slugify(name))}.html">{esc(name)}</a></h2>'
            f'<p class="src">{total:,} loved ones carried since 2022.</p>'
            f'<ul class="places">{items}</ul>'
        )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Repatriation from the United States, country by country | Cargo Sales International</title>
<meta name="description" content="Where Cargo Sales International arranges repatriation from the United States, country by country, with our shipment history on each route.">
<link rel="canonical" href="{SITE}/{PATH_PREFIX}/">
<link rel="stylesheet" href="../assets/csi-pages.css">
</head>
<body>
<main>
<h1>Repatriation from the United States, country by country</h1>
<p class="lede">Cargo Sales International has arranged air transportation for human
remains for {YEARS_IN_BUSINESS} years, from eight US gateways, with no booking fee.
Choose a destination to see what the route requires and what we have carried on it.</p>
{"".join(blocks)}
<div class="cta">
<h2>Speak to someone now</h2>
<p class="lines"><a href="tel:{esc(PHONE_HREF)}">{esc(PHONE_DISPLAY)}</a> &middot;
<a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></p>
</div>
</main>
</body>
</html>
"""


def render_checklist_markdown(place: Place) -> list[str]:
    """The checklist section as Markdown, matching the HTML line for line."""
    docs = place.docs
    lines = [f"## {checklist_heading(place)}", ""]
    if not docs or not place.checklist:
        return lines + [no_checklist_note(place), ""]

    if summary := str(docs.get("summary") or "").strip():
        lines += [summary, ""]
    lines += ["| What is needed | Who produces it |", "| --- | --- |"]
    for item in place.checklist:
        detail = str(item.get("detail") or "").strip()
        label = f"**{item.get('item', '')}**" + (f" — {detail}" if detail else "")
        lines.append(f"| {label} | {item.get('who_provides', 'unknown')} |")
    lines.append("")
    for heading_text, detail in claim_blocks(place):
        lines += [f"**{heading_text}.** {detail}", ""]
    if note := str(docs.get("consulate_note") or "").strip():
        lines += [note, ""]
    lines += [f"*{checklist_provenance(place)}*", ""]
    if questions := open_questions(place):
        lines += ["### What we are still confirming on this route", ""]
        lines += [f"- {q}" for q in questions]
        lines.append("")
    sources = docs.get("sources")
    if isinstance(sources, list) and sources:
        lines += ["### Sources", ""]
        for source in sources:
            if not isinstance(source, dict):
                continue
            dated = str(source.get("dated") or "")
            suffix = f" ({dated})" if dated and dated != "unknown" else ""
            lines.append(
                f"- [{source.get('title', '')}]({source.get('url', '')}){suffix}"
            )
        lines.append("")
    return lines


def render_place_markdown(place: Place) -> str:
    """The same content as Markdown, for pasting into a CMS."""
    indexable = "yes" if place.indexable else "no - needs real content first"
    lines = [
        f"# {heading(place)}",
        "",
        f"> **Meta title:** {heading(place)} | Cargo Sales International",
        f"> **Meta description:** {meta_description(place)}",
        f"> **URL:** /{PATH_PREFIX}/{place.slug}/",
        f"> **Index:** {indexable}",
        "",
        opening(place),
        "",
    ]
    if line := record_line(place):
        lines += [line, ""]
    lines += render_checklist_markdown(place)
    if record_line(place):
        lines += [
            "## Our record on this route",
            "",
            "| Year | Loved ones carried |",
            "| --- | --- |",
        ]
        lines += [
            f"| {year} | {place.by_year.get(year, 0):,} |"
            for year in place.years_active
        ]
        lines += [
            "",
            (
                "*From Cargo Sales International's own shipment records. Counts are of "
                "completed bookings by year of travel.*"
            ),
            "",
        ]
    lines += [
        f"## Shipping human remains from the United States to {place.name}",
        "",
    ]
    for title, body in what_we_handle(place):
        lines += [f"**{title}.** {body}", ""]
    lines += [
        "## There is no booking fee",
        "",
        (
            "You pay the air rate. Routing, documentation, tracking and a named agent at "
            "any hour of any day are included. There is no Cargo Sales booking fee, and "
            f"in {YEARS_IN_BUSINESS} years there never has been."
        ),
        "",
        "## Departing from any of eight gateways",
        "",
        (
            f"We ship to {place.name} from {', '.join(GATEWAYS[:-1])} and {GATEWAYS[-1]}. "
            "More than one gateway usually means more than one routing, and on a difficult "
            "week that is the difference between travelling tomorrow and travelling next "
            "week."
        ),
        "",
        f"We collect from funeral homes in {', '.join(PICKUP[:-1])} and {PICKUP[-1]}.",
        "",
        f"## Questions we are asked about {place.name}",
        "",
    ]
    for question, answer in faq(place):
        lines += [f"**{question}**", "", answer, ""]
    lines += [
        "## Speak to someone now",
        "",
        (
            "We answer around the clock, every day of the year, and you will reach a named "
            "person rather than a queue."
        ),
        "",
        f"{PHONE_DISPLAY} / {EMAIL}",
        "",
    ]
    return "\n".join(lines)


# ----------------------------------------------------------------------- build


def write_manifest(path: Path, written: list[Place]) -> None:
    """One row per page, so a human can see the whole set without opening it."""
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "url_path",
                "html",
                "markdown",
                "destination",
                "continent",
                "region",
                "kind",
                "shipments_2022_to_date",
                "tier",
                "checklist_items",
                "checklist_confidence",
                "researched_on",
                "index",
            ]
        )
        for place in written:
            docs = place.docs or {}
            writer.writerow(
                [
                    f"/{PATH_PREFIX}/{place.slug}/",
                    f"html/{place.slug}.html",
                    f"markdown/{place.slug}.md",
                    place.name,
                    place.continent,
                    place.region,
                    place.kind,
                    place.total,
                    place.tier,
                    len(place.checklist),
                    docs.get("confidence", ""),
                    docs.get("researched_on", ""),
                    "yes" if place.indexable else "no",
                ]
            )


def main() -> int:
    """Build every page into the output folder."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--out",
        type=Path,
        default=REPO / "dist" / "repatriation-pages",
        help="output folder; files are overwritten in place on each run",
    )
    parser.add_argument(
        "--served-only",
        action="store_true",
        help="write only destinations with shipment history, skipping the rest",
    )
    args = parser.parse_args()

    places, tally = load_places()
    out: Path = args.out
    for sub in ("html", "markdown", "assets"):
        (out / sub).mkdir(parents=True, exist_ok=True)

    by_region: dict[str, list[Place]] = defaultdict(list)
    by_continent: dict[str, list[Place]] = defaultdict(list)
    for place in places:
        by_region[place.region].append(place)
        by_continent[place.continent].append(place)

    written: list[Place] = []
    for place in places:
        if args.served_only and place.tier == "capability":
            continue
        siblings = [
            s
            for s in sorted(by_region[place.region], key=lambda x: (-x.total, x.name))
            if s.slug != place.slug
        ][:14]
        (out / "html" / f"{place.slug}.html").write_text(
            render_place_html(place, siblings), encoding="utf-8"
        )
        (out / "markdown" / f"{place.slug}.md").write_text(
            render_place_markdown(place), encoding="utf-8"
        )
        written.append(place)

    for name, members in by_continent.items():
        (out / "html" / f"{slugify(name)}.html").write_text(
            render_continent_html(name, members), encoding="utf-8"
        )
    (out / "html" / "index.html").write_text(
        render_index_html(by_continent), encoding="utf-8"
    )
    (out / "assets" / "csi-pages.css").write_text(STYLESHEET, encoding="utf-8")

    indexable = [p for p in written if p.indexable]
    urls = [f"{SITE}/{PATH_PREFIX}/"]
    urls += [
        f"{SITE}/{PATH_PREFIX}/{slugify(n)}/"
        for n in CONTINENT_ORDER
        if n in by_continent
    ]
    urls += [f"{SITE}/{PATH_PREFIX}/{p.slug}/" for p in indexable]
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{esc(url)}</loc></url>\n" for url in urls)
        + "</urlset>\n",
        encoding="utf-8",
    )
    write_manifest(out / "manifest.csv", written)

    tiers = Counter(p.tier for p in written)
    researched = sum(1 for p in written if p.checklist)
    confidences = Counter(
        str((p.docs or {}).get("confidence", "")) for p in written if p.checklist
    )
    (out / "BUILD.json").write_text(
        json.dumps(
            {
                "script": f"build_country_pages.py v{SCRIPT_VERSION}",
                "built_at": datetime.now(tz=UTC).isoformat(timespec="seconds"),
                "source": str(GEO.relative_to(REPO)),
                "destination_pages": len(written),
                "continent_pages": len(by_continent),
                "tiers": dict(tiers),
                "urls_in_sitemap": len(urls),
                "bookings_reconciliation": tally,
                "checklists": {
                    "destinations_with_a_checklist": researched,
                    "destinations_without_one": len(written) - researched,
                    "by_confidence": dict(confidences),
                },
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(f"destination pages : {len(written)}  {dict(tiers)}")
    print(f"continent pages   : {len(by_continent)}")
    print(f"with a checklist  : {researched} of {len(written)}  {dict(confidences)}")
    print(f"urls in sitemap   : {len(urls)}")
    print(f"bookings          : {tally}")
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
