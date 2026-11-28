"""Known-answer tests for the roster matcher.

Each test pins one of the behaviours that distinguishes v2.0.0 from the version it
replaced. A false positive here puts a rep in front of a home that is already someone
else's account; a false negative hides real shipping history.

OWNER data-analyst · DATE 2026-11-28
"""

from __future__ import annotations

import csv
import math
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from match_roster import (
    EXCLUDED_TYPES,
    FLOOR,
    HIGH,
    NOT_A_CUSTOMER,
    load_master,
    load_roster,
    norm,
    rows_for_entry,
    score,
    state_code,
    tokens,
)

MASTER_COLUMNS = [
    "funeral_home_id",
    "name",
    "type",
    "city",
    "state",
    "state_code",
    "country",
    "funeral_home_group",
    "bookings",
    "shipped_as_shipper",
    "billed_as_third_party",
    "first_booking",
    "last_booking",
]


def write_master(path: Path, records: list[dict[str, Any]]) -> Path:
    """Write a master CSV with the columns build_master.py produces."""
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=MASTER_COLUMNS)
        writer.writeheader()
        for r in records:
            row = dict.fromkeys(MASTER_COLUMNS, "")
            row.update(bookings="0", shipped_as_shipper="0", billed_as_third_party="0")
            row.update(r)
            row["state_code"] = row["state_code"] or row["state"]
            writer.writerow(row)
    return path


def home(name: str, **kw: Any) -> dict[str, Any]:
    """One master record, prepared the way load_master prepares it."""
    r: dict[str, Any] = dict.fromkeys(MASTER_COLUMNS, "")
    r.update(funeral_home_id="1", name=name, type="Funeral Home", bookings=0)
    r.update(kw)
    r["_tok"] = tokens(name)
    r["_norm"] = norm(name)
    r["_state"] = (r["state_code"] or "").upper()
    r["_city"] = norm(r["city"])
    return r


def entry(name: str, city: str = "", st: str = "") -> dict[str, Any]:
    """One roster entry, prepared the way load_roster prepares it."""
    return {
        "name": name,
        "city": city,
        "state": state_code(st),
        "_tok": tokens(name),
        "_norm": norm(name),
        "_city": norm(city),
    }


def filler(n: int = 12) -> list[dict[str, Any]]:
    """Unrelated records, so token weights are not degenerate as they never are in the
    real master of 18,929 homes."""
    return [home(f"Riverside Chapel {i}", funeral_home_id=f"f{i}") for i in range(n)]


def weights(homes: list[dict[str, Any]]) -> tuple[dict[str, float], float]:
    """Inverse-document weights over a list of prepared homes."""
    df = Counter(t for h in homes for t in h["_tok"])
    n = len(homes)
    return {t: math.log(n / c) for t, c in df.items()}, math.log(n)


# ---------------------------------------------------------------- normalisation


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Smith Funeral Home, Inc.", "smith funeral home inc"),
        ("O'Brien & Sons", "o brien and sons"),
        ("Funerária São José", "funeraria sao jose"),
        ("  double   spaced  ", "double spaced"),
    ],
)
def test_norm_known_answers(raw: str, expected: str) -> None:
    assert norm(raw) == expected


def test_tokens_drops_noise_and_the_trailing_state_tag() -> None:
    assert tokens("Smith Funeral Home, Inc.") == {"smith"}
    # "JOHNSON FUNERAL HOME (NC)" carries a location tag, not a name word.
    assert tokens("JOHNSON FUNERAL HOME (NC)") == {"johnson"}
    assert "memorial" in tokens("Hines Memorial Chapel")


def test_tokens_never_returns_empty_for_an_all_noise_name() -> None:
    assert tokens("Funeral Home") == {"funeral", "home"}


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("nc", "NC"), ("North Carolina", "NC"), ("new jersey", "NJ"), ("", "")],
)
def test_state_code_accepts_codes_and_spelled_out_names(
    raw: str, expected: str
) -> None:
    assert state_code(raw) == expected


# ---------------------------------------------------------------- scoring


def test_rare_shared_token_beats_a_common_one() -> None:
    # "altmeyer" appears once; "smith" appears in many. A shared rare surname must
    # score far above a shared common one. v1.0.0 scored them identically.
    homes = [home("Altmeyer Funeral Home")] + [
        home(f"Smith Funeral Home {i}") for i in range(30)
    ]
    idf, maxidf = weights(homes)
    rare = score(entry("Altmeyer Funeral Home"), homes[0], idf, maxidf)
    common = score(entry("Smith Funeral Home"), homes[1], idf, maxidf)
    assert rare > common
    assert rare >= HIGH


def test_a_contained_name_is_not_a_perfect_match() -> None:
    # v1.0.0's containment rule scored this 1.0 and reported it at high confidence.
    homes = [home("Hines Memorial Chapel"), home("Riverside Gordon Chapel")]
    idf, maxidf = weights(homes)
    assert score(entry("Hines"), homes[0], idf, maxidf) < HIGH


def test_identical_names_score_one() -> None:
    homes = [home("Bergen Funeral Service"), home("Unrelated Chapel")]
    idf, maxidf = weights(homes)
    assert score(
        entry("Bergen Funeral Service"), homes[0], idf, maxidf
    ) == pytest.approx(1.0)


def test_a_matching_city_raises_the_score_of_an_imperfect_name_match() -> None:
    homes = [
        home("Palm Mortuary Chapel", city="Las Vegas", state_code="NV"),
        home("Palm Mortuary Chapel", city="Henderson", state_code="NV"),
        *filler(),
    ]
    idf, maxidf = weights(homes)
    e = entry("Palm Mortuary", "Las Vegas", "NV")
    assert score(e, homes[0], idf, maxidf) > score(e, homes[1], idf, maxidf)


def test_an_exact_name_match_clamps_so_the_city_cannot_break_the_tie() -> None:
    # Documented limitation: score is capped at 1.0, so two same-name locations of one
    # group in one state both reach 1.0 and the row stays ambiguous. The city agreement
    # is reported in the note instead, so a reader can resolve it at a glance.
    homes = [
        home("Palm Mortuary", funeral_home_id="lv", city="Las Vegas", state_code="NV"),
        home("Palm Mortuary", funeral_home_id="hn", city="Henderson", state_code="NV"),
        *filler(),
    ]
    idf, maxidf = weights(homes)
    e = entry("Palm Mortuary", "Las Vegas", "NV")
    assert score(e, homes[0], idf, maxidf) == score(e, homes[1], idf, maxidf)

    rows = rows_for_entry(e, homes, idf, maxidf)
    assert {r["verdict"] for r in rows} == {"ambiguous"}
    flagged = [r for r in rows if "roster city matches" in r["note"]]
    assert [r["funeral_home_id"] for r in flagged] == ["lv"]


def test_unrelated_names_fall_below_the_floor() -> None:
    homes = [home("Bergen Funeral Service"), home("Zzyzx Memorial Chapel")]
    idf, maxidf = weights(homes)
    assert score(entry("Zzyzx Memorial Chapel"), homes[0], idf, maxidf) < FLOOR


def test_a_token_held_by_every_record_falls_back_to_the_name_ratio() -> None:
    # A token in 100% of records carries zero weight, so the overlap denominator is
    # zero. Raw division raised ZeroDivisionError; returning 0.0 instead would have
    # turned an identical name into not_found. The ratio carries it.
    homes = [home("Dignity"), home("Dignity")]
    idf, maxidf = weights(homes)
    assert idf["dignity"] == pytest.approx(0.0)
    assert score(entry("Dignity"), homes[0], idf, maxidf) == pytest.approx(1.0)
    assert score(entry("Something Else"), homes[0], idf, maxidf) == 0.0


# ---------------------------------------------------------------- verdicts


def test_a_given_state_is_a_hard_filter_and_the_miss_is_noted() -> None:
    homes = [
        home("Wilmington Funeral & Cremation", city="Wilmington", state_code="NC"),
        *filler(),
    ]
    idf, maxidf = weights(homes)
    rows = rows_for_entry(
        entry("Wilmington Funeral & Cremation", "", "TX"), homes, idf, maxidf
    )
    assert len(rows) == 1
    assert rows[0]["verdict"] == "not_found"
    assert "out of state" in rows[0]["note"]


def test_a_home_with_no_state_on_record_stays_eligible_and_is_flagged() -> None:
    homes = [home("Altmeyer Funeral Home", city="", state_code=""), *filler()]
    idf, maxidf = weights(homes)
    rows = rows_for_entry(entry("Altmeyer Funeral Home", "", "VA"), homes, idf, maxidf)
    assert rows[0]["verdict"] in {"customer", "in_system"}
    assert "no state on record" in rows[0]["note"]


def test_several_close_candidates_are_all_reported_as_ambiguous() -> None:
    homes = [
        home("Smith Funeral Home", funeral_home_id="a", state_code="OK"),
        home("SMITH FUNERAL HOME", funeral_home_id="b", state_code="LA"),
        home("Smith Funeral Home", funeral_home_id="c", state_code="NJ", bookings=40),
        *filler(),
    ]
    idf, maxidf = weights(homes)
    rows = rows_for_entry(entry("Smith Funeral Home"), homes, idf, maxidf)
    assert len(rows) == 3
    assert {r["funeral_home_id"] for r in rows} == {"a", "b", "c"}
    assert {r["verdict"] for r in rows} == {"ambiguous"}
    # Never 'high' when ambiguous, however good the name match.
    assert "high" not in {r["confidence"] for r in rows}


def test_a_single_match_is_customer_or_in_system_by_booking_count() -> None:
    homes = [
        home("Altmeyer Funeral Home", funeral_home_id="x", bookings=110),
        *filler(),
    ]
    idf, maxidf = weights(homes)
    rows = rows_for_entry(entry("Altmeyer Funeral Home"), homes, idf, maxidf)
    assert rows[0]["verdict"] == "customer"
    assert rows[0]["confidence"] == "high"

    quiet = [home("Altmeyer Funeral Home", funeral_home_id="y", bookings=0), *filler()]
    idf, maxidf = weights(quiet)
    assert (
        rows_for_entry(entry("Altmeyer Funeral Home"), quiet, idf, maxidf)[0]["verdict"]
        == "in_system"
    )


# ---------------------------------------------------------------- loading


def test_load_master_drops_non_home_records(tmp_path: Path) -> None:
    path = write_master(
        tmp_path / "m.csv",
        [
            {
                "funeral_home_id": "1",
                "name": "Real Funeral Home",
                "type": "Funeral Home",
            },
            {
                "funeral_home_id": "2",
                "name": "Casket Carriers LLC",
                "type": "USA Agent",
            },
            {"funeral_home_id": "3", "name": "MIA Cargo", "type": "Carrier Agent"},
            {
                "funeral_home_id": NOT_A_CUSTOMER,
                "name": "ALREADY PAID",
                "type": "Funeral Home",
                "bookings": "560",
            },
        ],
    )
    homes, _, _ = load_master(path)
    assert [h["funeral_home_id"] for h in homes] == ["1"]
    assert {"usa agent", "carrier agent"} == set(EXCLUDED_TYPES)


def test_load_master_raises_on_missing_columns(tmp_path: Path) -> None:
    path = tmp_path / "bad.csv"
    path.write_text("funeral_home_id,name\n1,Some Home\n", encoding="utf-8")
    with pytest.raises(ValueError, match="missing expected columns"):
        load_master(path)


def test_load_roster_skips_comments_headers_and_duplicates(tmp_path: Path) -> None:
    path = tmp_path / "r.csv"
    path.write_text(
        "Name,City,State\n"
        "# a comment\n"
        "\n"
        "Altmeyer Funeral Home,Virginia Beach,VA\n"
        "Altmeyer Funeral Home,Virginia Beach,Virginia\n"  # same home, state spelled out
        "Weddle Funeral Home\n",
        encoding="utf-8",
    )
    roster = load_roster(path)
    assert [e["name"] for e in roster] == [
        "Altmeyer Funeral Home",
        "Weddle Funeral Home",
    ]
    assert roster[0]["state"] == "VA"
    assert roster[1]["state"] == ""
