"""Known-answer tests for the roster matcher.

Covers the name normalisation and scoring that decide whether a roster entry is reported
as an existing CSI customer. A false positive here puts a rep in front of a home that is
already someone else's account; a false negative hides real history.

OWNER data-analyst · DATE 2026-11-28
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from check_roster_against_bookings import (
    HIGH,
    MEDIUM,
    SCORE_FLOOR,
    Home,
    RosterEntry,
    best_match,
    comparison_key,
    confidence,
    normalise,
    score,
    tokenise,
)


def make_entry(name: str, city: str = "", state: str = "") -> RosterEntry:
    """Build a roster entry the way load_roster does."""
    return RosterEntry(
        name=name,
        city=city,
        state=state,
        key=comparison_key(name),
        tokens=tokenise(name),
    )


def make_home(name: str, state: str = "", bookings: int = 0, fh_id: str = "1") -> Home:
    """Build a master row the way load_master does."""
    return Home(
        funeral_home_id=fh_id,
        name=name,
        city="",
        state=state,
        group="",
        booking_count=bookings,
        first_booking_date="",
        last_booking_date="",
        key=comparison_key(name),
        tokens=tokenise(name),
    )


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Smith Funeral Home, Inc.", "smith funeral home inc"),
        ("O'Brien & Sons", "o brien and sons"),
        ("Funerária São José", "funeraria sao jose"),
        ("  double   spaced  ", "double spaced"),
    ],
)
def test_normalise_known_answers(raw: str, expected: str) -> None:
    assert normalise(raw) == expected


def test_tokenise_drops_industry_noise_but_keeps_memorial() -> None:
    assert tokenise("Smith Funeral Home, Inc.") == frozenset({"smith"})
    assert "memorial" in tokenise("Hines Memorial Chapel")


def test_tokenise_never_returns_empty_for_an_all_noise_name() -> None:
    # "Funeral Home" is entirely noise; falling through to the raw words keeps the entry
    # comparable instead of silently matching everything.
    assert tokenise("Funeral Home") == frozenset({"funeral", "home"})


def test_identical_names_score_one() -> None:
    entry = make_entry("Bergen Funeral Service")
    assert score(entry, make_home("Bergen Funeral Service")) == pytest.approx(1.0)


def test_suffix_and_punctuation_variants_still_match() -> None:
    entry = make_entry("Ortiz Funeral Homes, Inc.")
    assert score(entry, make_home("Ortiz Funeral Home")) >= HIGH


def test_unrelated_names_fall_below_the_floor() -> None:
    entry = make_entry("Totally Fictional Funeral Parlour")
    assert score(entry, make_home("Bergen Funeral Service")) < SCORE_FLOOR


def test_state_disagreement_penalises_a_name_match() -> None:
    entry = make_entry("Riverside Chapel", state="FL")
    same = score(make_entry("Riverside Chapel"), make_home("Riverside Chapel"))
    differing = score(entry, make_home("Riverside Chapel", state="NY"))
    assert differing == pytest.approx(same - 0.15)


def test_confidence_buckets_are_contiguous() -> None:
    assert confidence(1.0) == "high"
    assert confidence(HIGH) == "high"
    assert confidence(MEDIUM) == "medium"
    assert confidence(HIGH - 0.01) == "medium"
    assert confidence(MEDIUM - 0.01) == "low"


def test_best_match_returns_none_below_the_floor() -> None:
    home, value = best_match(make_entry("Nothing Like It"), [make_home("Bergen")])
    assert home is None
    assert value < SCORE_FLOOR


def test_best_match_prefers_the_booking_record_on_a_tie() -> None:
    # Two records for the same home, one empty. The one with history must win, or the
    # verdict reads "in_system" for an account that has been shipping for years.
    homes = [
        make_home("Palm Mortuary Downtown", bookings=0, fh_id="empty"),
        make_home("Palm Mortuary Downtown", bookings=70, fh_id="real"),
    ]
    home, value = best_match(make_entry("Palm Mortuary Downtown"), homes)
    assert home is not None
    assert home.funeral_home_id == "real"
    assert value == pytest.approx(1.0)
