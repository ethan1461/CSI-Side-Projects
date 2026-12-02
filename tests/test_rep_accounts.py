"""Known-answer tests for the rep account lookup.

Every metric a salesperson acts on gets a test. CLAUDE.md §8.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from rep_accounts import Account, _classify, _norm, _score, match


def _acct(**kw: object) -> Account:
    """An account with sensible defaults, overridden per test."""
    base = {"funeral_home_id": "1", "name": "Test Funeral Home"}
    base.update(kw)
    return Account(**base)  # type: ignore[arg-type]


class TestNormalize:
    def test_strips_suffixes_and_nouns(self) -> None:
        assert _norm("Heritage Mortuary Inc") == "HERITAGE"
        assert _norm("Casa De Paz Funeral Home") == "CASA DE PAZ"

    def test_matches_across_punctuation(self) -> None:
        assert _norm("Davis Funeral Home, LLC") == _norm("Davis Funeral Home LLC")


class TestClassify:
    def test_never_booked(self) -> None:
        assert _classify(_acct(bookings_total=0)) == "never booked"

    def test_one_and_done(self) -> None:
        assert _classify(_acct(bookings_total=1, days_since_last=368)) == "one and done"

    def test_year_split_wins_over_recency(self) -> None:
        a = _acct(bookings_total=50, bookings_2024=29, bookings_2025=23,
                  bookings_2026=0, days_since_last=30)
        assert _classify(a) == "dormant"

    def test_declining_needs_a_real_drop(self) -> None:
        assert _classify(_acct(bookings_total=30, bookings_2025=20,
                               bookings_2026=5)) == "declining"
        assert _classify(_acct(bookings_total=30, bookings_2025=20,
                               bookings_2026=18)) == "active"

    def test_recency_fallback_when_no_year_split(self) -> None:
        """The bug this test exists for: 28 bookings 97 days ago is not 'lapsed'."""
        assert _classify(_acct(bookings_total=28, days_since_last=97)) == "active"
        assert _classify(_acct(bookings_total=3, days_since_last=238)) == "slipping"
        assert _classify(_acct(bookings_total=5, days_since_last=900)) == "dormant"

    def test_unknown_when_nothing_to_go_on(self) -> None:
        assert _classify(_acct(bookings_total=4, days_since_last=None)) == "unknown"


class TestScore:
    def test_partner_tier_is_pushed_below_everything(self) -> None:
        partner = _acct(bookings_total=100, peak_annual=50, status="dormant",
                        partner_tier="True")
        ordinary = _acct(bookings_total=1, status="one and done")
        assert _score(partner)[0] < _score(ordinary)[0]
        assert "PARTNER TIER" in _score(partner)[1]

    def test_partner_tier_false_string_is_not_a_partner(self) -> None:
        a = _acct(bookings_total=10, peak_annual=10, status="dormant",
                  partner_tier="False")
        assert _score(a)[0] > 0

    def test_bigger_prize_scores_higher(self) -> None:
        big = _acct(bookings_total=40, peak_annual=40, status="dormant")
        small = _acct(bookings_total=2, peak_annual=2, status="dormant")
        assert _score(big)[0] > _score(small)[0]

    def test_every_score_carries_a_reason(self) -> None:
        assert _score(_acct(bookings_total=0, status="never booked"))[1]


class TestMatch:
    def test_state_prevents_a_cross_country_match(self) -> None:
        """A La Paloma in Memphis is not Stacy's La Paloma in Las Vegas."""
        accounts = {
            "1": _acct(funeral_home_id="1", name="La Paloma Funeral Services", state="TN"),
            "2": _acct(funeral_home_id="2", name="La Paloma Funeral Home", state="NV"),
        }
        hits = match(accounts, "La Paloma", state="NV")
        assert len(hits) == 1
        assert hits[0].state == "NV"

    def test_no_state_match_returns_nothing_rather_than_the_wrong_home(self) -> None:
        accounts = {"1": _acct(funeral_home_id="1", name="Larkin Mortuary", state="UT")}
        assert match(accounts, "Larkin", state="CA") == []

    def test_exact_name_ranks_first_but_partials_are_still_shown(self) -> None:
        """A rep typing "Davis Funeral" in NV must see both Davises, exact first."""
        accounts = {
            "1": _acct(funeral_home_id="1", name="Davis Funeral Home", state="NV",
                       bookings_total=3),
            "2": _acct(funeral_home_id="2", name="Davis Funeral Home and Memorial Park",
                       state="NV", bookings_total=30),
        }
        hits = match(accounts, "Davis Funeral", state="NV")
        assert len(hits) == 2
        assert hits[0].name == "Davis Funeral Home"
        assert {h.bookings_total for h in hits} == {3, 30}

    def test_partials_sort_by_volume_when_there_is_no_exact_hit(self) -> None:
        accounts = {
            "1": _acct(funeral_home_id="1", name="Riverview Abbey North", state="OR",
                       bookings_total=2),
            "2": _acct(funeral_home_id="2", name="Riverview Abbey Mortuary", state="OR",
                       bookings_total=19),
        }
        assert match(accounts, "Riverview Abbey", state="OR")[0].bookings_total == 19

    def test_empty_query_is_not_a_wildcard(self) -> None:
        accounts = {"1": _acct(funeral_home_id="1", name="Anything", state="NV")}
        assert match(accounts, "   ") == []
