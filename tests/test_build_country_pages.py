"""Known-answer tests for the repatriation page generator.

The three things worth pinning here are the three that would quietly publish something
wrong: the alias folding (a country counted twice, or not at all), the indexability rule
(a thin page asking Google to rank it), and the guarantee that a documentation checklist
can only come from a researched record and never from the template.

OWNER marketing-lead · DATE 2026-11-29
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from build_country_pages import (
    GATEWAYS,
    REGIONS,
    SERVED_FLOOR,
    Place,
    heading,
    load_places,
    no_checklist_note,
    render_checklist_html,
    render_checklist_markdown,
    render_place_html,
    rounded_volume,
    slugify,
)


def visible(html: str) -> str:
    """The page without its inlined CSS or JSON-LD.

    Needed because a bare number assertion otherwise matches inside a hex color
    (`#616161` contains "61") or inside the structured-data blob.
    """
    html = re.sub(r"<style>.*?</style>", "", html, flags=re.DOTALL)
    return re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL)


def place(**kwargs: object) -> Place:
    """A destination with sensible defaults, overridden per test.

    A `total` with no `by_year` cannot arise from the real export, so the helper
    derives one. The degenerate case has its own test below.
    """
    base: dict[str, object] = {
        "name": "Testland",
        "slug": "testland",
        "continent": "Europe",
        "region": "Western Europe",
        "kind": "country",
    }
    base.update(kwargs)
    total = int(base.get("total", 0) or 0)
    if total and "by_year" not in base:
        base["by_year"] = {2025: total // 2, 2026: total - total // 2}
    return Place(**base)  # type: ignore[arg-type]


def test_a_total_with_no_year_behind_it_loses_a_sentence_not_the_build() -> None:
    # Guards a latent crash: record_line and faq both index years_active.
    orphan = place(total=500, by_year={})
    page = render_place_html(orphan, [])
    assert page
    assert "Testland" in page


# ------------------------------------------------------------------------ slugs


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("Dominican Republic", "dominican-republic"),
        ("Cote d'Ivoire", "cote-divoire"),
        ("Bosnia and Herzegovina", "bosnia-and-herzegovina"),
        ("Sao Tome and Principe", "sao-tome-and-principe"),
        ("US Virgin Islands", "us-virgin-islands"),
        ("Timor-Leste", "timor-leste"),
    ],
)
def test_slugify_is_url_safe_and_stable(name: str, expected: str) -> None:
    assert slugify(name) == expected


def test_every_slug_in_the_region_map_is_unique() -> None:
    # Two destinations sharing a slug would silently overwrite each other's page.
    with REGIONS.open(newline="", encoding="utf-8-sig") as handle:
        names = [row["country"].strip() for row in csv.DictReader(handle)]
    slugs = [slugify(n) for n in names]
    assert len(slugs) == len(set(slugs))


def test_the_validator_and_the_generator_agree_on_slugs() -> None:
    # They are separate modules; if the two slug functions drift, records stop
    # matching pages and the research vanishes without an error.
    from validate_country_docs import slugify as validator_slugify

    for name in ("Cote d'Ivoire", "US Virgin Islands", "Sao Tome and Principe"):
        assert slugify(name) == validator_slugify(name)


# ------------------------------------------------------------------------ tiers


def test_tier_follows_the_shipment_record() -> None:
    assert place(total=SERVED_FLOOR).tier == "served"
    assert place(total=SERVED_FLOOR - 1).tier == "thin"
    assert place(total=0).tier == "capability"


def test_a_page_with_neither_history_nor_a_checklist_is_not_indexable() -> None:
    # This is the thin-content guard. A template with a country name in it must not
    # be offered to a search engine.
    assert place(total=0).indexable is False


def test_a_researched_checklist_makes_a_zero_history_page_indexable() -> None:
    # Saudi Arabia has no CSI shipments but a real checklist is real substance.
    assert place(total=0, docs={"checklist": [{"item": "x"}]}).indexable is True


def test_an_empty_checklist_does_not_make_a_page_indexable() -> None:
    # A record whose research found nothing is honest, but it is not content.
    assert (
        place(total=0, docs={"checklist": [], "unknowns": ["all of it"]}).indexable
        is False
    )


def test_shipment_history_alone_makes_a_page_indexable() -> None:
    assert place(total=3).indexable is True


# ------------------------------------------------------------- the real data set


def test_the_export_reconciles_with_no_booking_unaccounted_for() -> None:
    # Every booking in the OMS export is either folded into a page or deliberately
    # excluded. Anything else means a destination is being dropped on the floor.
    _places, tally = load_places()
    assert tally["mapped"] + tally["excluded"] == 26_682
    assert tally["mapped"] == 26_564


def test_aliases_fold_rather_than_duplicate() -> None:
    places, _ = load_places()
    by_name = {p.name: p for p in places}
    # "MOLDOVA" (7) and "Moldova, Republic of" (4) are one country in the export.
    assert by_name["Moldova"].total == 11
    # The UK arrives under its long ISO name.
    assert by_name["United Kingdom"].total == 334
    # Turkey arrives as "Türkiye" but the page is titled for what people search.
    assert by_name["Turkey"].total == 35


def test_the_largest_destinations_match_the_export() -> None:
    places, _ = load_places()
    by_name = {p.name: p for p in places}
    assert by_name["Dominican Republic"].total == 4_529
    assert by_name["Mexico"].total == 4_169
    assert by_name["Puerto Rico"].total == 2_211


def test_no_destination_is_counted_twice() -> None:
    places, _ = load_places()
    assert len({p.slug for p in places}) == len(places)


# ------------------------------------------------------- US territories are domestic


def test_a_us_territory_is_not_described_as_a_repatriation() -> None:
    territory = place(name="Puerto Rico", slug="puerto-rico", kind="us_territory")
    assert territory.domestic is True
    assert "Repatriation" not in heading(territory)
    assert heading(territory) == "Shipping a loved one home to Puerto Rico"


def test_a_us_territory_page_never_asserts_a_consular_requirement() -> None:
    # The page may name a consulate, but only to say it does not apply — that is the
    # useful content. What it must never do is describe consular work as required, or
    # claim CSI deals with consulates on a domestic route.
    territory = place(
        name="Guam",
        slug="guam",
        kind="us_territory",
        continent="Oceania",
        region="Micronesia",
        total=40,
    )
    page = render_place_html(territory, []).lower()
    assert "no consular legalisation is required" in page
    assert "there is no consular legalisation and no customs entry" in page
    assert "consulates we deal with" not in page
    for claim in (
        "the consulate requires",
        "legalised at the",
        "apostille",
        "consular transit permit",
    ):
        assert claim not in page


def test_a_foreign_destination_page_does_describe_the_consular_work() -> None:
    page = render_place_html(place(total=500), [])
    assert "consular" in page.lower()


# ---------------------------------------------------------------- the checklist


def test_no_record_means_no_checklist_table_anywhere() -> None:
    # The whole §7.3 point: without research there is a true sentence, not a guess.
    for render in (render_checklist_html, render_checklist_markdown):
        output = render(place(total=500))
        text = output if isinstance(output, str) else "\n".join(output)
        assert "Who produces it" not in text
        assert no_checklist_note(place(total=500))[:40] in text


def test_a_record_renders_the_table_its_sources_and_its_open_questions() -> None:
    researched = place(
        total=500,
        docs={
            "confidence": "medium",
            "researched_on": "2026-11-29",
            "summary": "A summary sentence.",
            "checklist": [
                {
                    "item": "Certified death certificate",
                    "detail": "With a translation.",
                    "who_provides": "issuing US state",
                }
            ],
            "legalisation": {"method": "apostille", "detail": "Hague party."},
            "conflicts": ["Two sources differ on the liner."],
            "unknowns": ["Whether each post differs."],
            "sources": [{"n": 1, "title": "A source", "url": "https://example.gov/x"}],
        },
    )
    html = render_checklist_html(researched)
    assert "Certified death certificate" in html
    assert "issuing US state" in html
    assert "A summary sentence." in html
    assert "Two sources differ on the liner." in html
    assert "Whether each post differs." in html
    assert 'href="https://example.gov/x"' in html
    # Outbound citations must not pass authority to someone else's page.
    assert 'rel="nofollow noopener"' in html
    # Capitalising the method must not lowercase the rest of it.
    assert "Apostille." in html


def test_the_method_capitalisation_leaves_proper_nouns_alone() -> None:
    researched = place(
        total=1,
        docs={
            "confidence": "medium",
            "researched_on": "2026-11-29",
            "checklist": [{"item": "x", "who_provides": "CSI"}],
            "legalisation": {
                "method": "apostille or Guatemalan consular legalisation",
                "detail": "Detail.",
            },
            "sources": [],
        },
    )
    assert "Guatemalan" in render_checklist_html(researched)


def test_a_low_confidence_checklist_says_so_rather_than_claiming_certainty() -> None:
    weak = place(
        total=5,
        docs={
            "confidence": "low",
            "researched_on": "2026-11-29",
            "checklist": [{"item": "Something", "who_provides": "unknown"}],
            "sources": [{"n": 1, "title": "t", "url": "https://x.test"}],
        },
    )
    html = render_checklist_html(weak)
    assert "usually needed" in html
    assert "not been able to confirm" in html


# ---------------------------------------------------------------------- escaping


def test_markup_in_a_record_cannot_escape_into_the_page() -> None:
    hostile = place(
        total=5,
        docs={
            "confidence": "medium",
            "researched_on": "2026-11-29",
            "summary": "<script>alert(1)</script>",
            "checklist": [{"item": "<img src=x onerror=1>", "who_provides": "unknown"}],
            "sources": [],
        },
    )
    html = render_checklist_html(hostile)
    assert "<script>" not in html
    assert "<img src=x" not in html
    assert "&lt;script&gt;" in html


def test_the_json_ld_block_cannot_be_closed_early() -> None:
    hostile = place(
        total=5,
        docs={
            "confidence": "medium",
            "researched_on": "2026-11-29",
            "checklist": [{"item": "</script><script>x", "who_provides": "unknown"}],
            "sources": [],
        },
    )
    page = render_place_html(hostile, [])
    assert "</script><script>x" not in page
    # And what is emitted is still parseable JSON once unescaped.
    start = page.index('<script type="application/ld+json">') + len(
        '<script type="application/ld+json">'
    )
    blob = page[start : page.index("</script>", start)]
    assert json.loads(blob.replace("\\u003c", "<"))


# -------------------------------------------------------------- the stated facts


def test_every_page_states_eight_gateways_not_the_brand_kit_s_stale_six() -> None:
    page = render_place_html(place(total=500), [])
    assert len(GATEWAYS) == 8
    for gateway in GATEWAYS:
        assert gateway in page
    assert "six gateways" not in page.lower()
    assert "eight gateways" in page.lower()


def test_no_page_claims_csi_clears_inbound_customs() -> None:
    # CLAUDE.md §1: physical handling is export-only.
    page = render_place_html(place(total=500), []).lower()
    assert "licensed customs partner" in page
    assert "we clear" not in page


def test_no_page_uses_language_the_tone_rule_forbids() -> None:
    page = render_place_html(place(total=500), []).lower()
    for word in ("cargo sales", "loved ones"):
        assert word in page
    for forbidden in (" bodies", "the body", "inventory", "units", "act now"):
        assert forbidden not in page


# ------------------------------------------ no exact shipment counts, ever


@pytest.mark.parametrize(
    ("total", "expected"),
    [
        (2804, "2,000+"),
        (4529, "4,000+"),
        (1000, "1,000+"),
        (999, ""),
        (61, ""),
        (0, ""),
    ],
)
def test_volume_is_rounded_down_and_never_invented(total: int, expected: str) -> None:
    # Ethan, 2026-11-29: exact per-country counts tell competitors what CSI moves on
    # every lane. Rounding DOWN keeps the claim true; rounding a few hundred up to
    # "1,000+" would be a fabricated number.
    assert rounded_volume(total) == expected


def test_no_page_publishes_an_exact_shipment_count() -> None:
    # The guard that matters. A future edit that reinstates place.total anywhere in
    # the rendered output fails here rather than on the live site.
    served = place(total=2804, by_year={2024: 900, 2025: 950, 2026: 954})
    page = visible(render_place_html(served, []))
    for leaked in ("2,804", "2804", "900", "950", "954"):
        assert leaked not in page
    assert "2,000+" in page


def test_a_small_route_shows_no_number_rather_than_a_rounded_up_one() -> None:
    small = place(total=61, by_year={2025: 30, 2026: 31})
    page = visible(render_place_html(small, []))
    assert "1,000+" not in page
    assert "61" not in page


def test_the_page_still_says_csi_knows_the_route() -> None:
    # Removing the numbers must not remove the claim they supported.
    served = place(total=2804, by_year={2024: 900, 2025: 950, 2026: 954})
    page = render_place_html(served, []).lower()
    assert "a route we know" in page
