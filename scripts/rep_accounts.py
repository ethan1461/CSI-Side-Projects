"""Answer "has this funeral home ever shipped with CSI?" without asking anyone.

PURPOSE
    Stacy's Year One plan says "check CSI's booking history" about a dozen times.
    She cannot, because the booking-level export does not exist and the account
    data is spread across eight derived files. This gives her the answer for any
    funeral home by name, or for a whole territory, from what CSI already holds.

    It is deliberately built on `data/derived/`, not `data/raw/`, so it keeps
    working when the raw exports are not on the machine.

MODES
    --name "Heritage"          one home, fuzzy matched, printed as a profile
    --state NV AZ              every known home in those states, ranked
    --rep stacy                that rep's whole territory, ranked, written to CSV
    --targets path/to/list.txt one name per line, batch profile

INPUTS   data/derived/hubspot-company-import-remaining.csv   (booking history)
         data/derived/accounts-one-and-done.csv              (status overlay)
         data/derived/accounts-dormant.csv                   (status overlay)
         data/derived/accounts-at-risk-volume-decline.csv    (status overlay)
         data/derived/fy27-seg{1,2,4}-*.csv                  (call rank, city, phone)
OUTPUT   stdout, and with --out a CSV plus .meta.json in data/derived/

OWNER   pm-orchestrator · DATE 2026-12-02 · VERSION 1.0.0
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from difflib import SequenceMatcher
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DERIVED = REPO / "data" / "derived"

# Territories. Source: CLAUDE.md standing authority 5, and Stacy's Year One plan.
TERRITORIES: dict[str, list[str]] = {
    "stacy": ["WA", "OR", "CA", "ID", "MT", "WY", "CO", "UT", "NV", "AZ", "NM", "AK", "HI"],
    "otto": ["TX", "OK", "KS", "NE", "SD", "ND", "MN", "IA", "MO", "AR", "LA", "WI", "IL",
             "IN", "MI", "OH"],
}

# No column carrying a person's identity may ever reach an output file.
# Mirrors scripts/safe_export.py. CLAUDE.md §7.2.
DENY_COLUMN_PATTERNS = (
    "deceased", "decedent", "next of kin", "nok", "family", "informant",
    "certificate", "cause of death", "date of death", "dob", "date of birth",
    "passport", "ssn", "social security", "beneficiary", "survivor",
    "contact_name", "first_name", "last_name", "email", "phone_number",
)

TODAY = date(2026, 12, 2)


def _norm(name: str) -> str:
    """Normalize a funeral home name for matching."""
    s = name.upper()
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    for noise in (" INC", " LLC", " LTD", " CO", " THE ", " AND ", " & "):
        s = s.replace(noise, " ")
    for word in ("FUNERAL", "HOME", "HOMES", "MORTUARY", "MORTUARIES", "CHAPEL",
                 "CHAPELS", "CREMATORY", "CREMATION", "SERVICES", "SERVICE"):
        s = re.sub(rf"\b{word}\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _read(path: Path) -> list[dict[str, str]]:
    """Read a derived CSV, or return [] and say so."""
    if not path.is_file():
        print(f"  [missing] {path.relative_to(REPO)}", file=sys.stderr)
        return []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def _as_int(value: str | None) -> int:
    """Parse an int from a CSV cell, treating blanks and junk as 0."""
    if not value:
        return 0
    try:
        return int(float(value))
    except ValueError:
        return 0


def _days_since(value: str | None) -> int | None:
    """Days between an ISO date cell and the data cut, or None."""
    if not value:
        return None
    try:
        return (TODAY - datetime.fromisoformat(value[:10]).date()).days
    except ValueError:
        return None


@dataclass
class Account:
    """What CSI knows about one funeral home, assembled from every source."""

    funeral_home_id: str
    name: str
    city: str = ""
    state: str = ""
    group: str = ""
    partner_tier: str = ""
    account_class: str = ""
    bookings_total: int = 0
    first_booking: str = ""
    last_booking: str = ""
    days_since_last: int | None = None
    bookings_2024: int = 0
    bookings_2025: int = 0
    bookings_2026: int = 0
    peak_annual: int = 0
    status: str = "unknown"
    call_rank: str = ""
    has_phone: str = ""
    sources: list[str] = field(default_factory=list)
    priority: int = 0
    why: str = ""


def _classify(a: Account) -> str:
    """Derive the sales status from the booking history. One label, explainable.

    Most homes have a total and a last-booking date but no per-year split, because
    only three of the eight sources carry year buckets. Where the split exists it
    decides; otherwise recency does. Calling a home that shipped last month
    "lapsed" would send a rep in with the wrong opening line.
    """
    if a.bookings_total == 0:
        return "never booked"
    if a.bookings_total == 1:
        return "one and done"

    has_year_split = bool(a.bookings_2024 or a.bookings_2025 or a.bookings_2026)
    if has_year_split:
        if a.bookings_2026 == 0 and (a.bookings_2025 or a.bookings_2024):
            return "dormant"
        if a.bookings_2025 and a.bookings_2026 and a.bookings_2026 < a.bookings_2025 * 0.7:
            return "declining"
        if a.bookings_2026:
            return "active"

    if a.days_since_last is None:
        return "unknown"
    if a.days_since_last <= 180:
        return "active"
    if a.days_since_last <= 540:
        return "slipping"
    return "dormant"


def _score(a: Account) -> tuple[int, str]:
    """Rank by how much volume is realistically recoverable, and say why.

    Deliberately simple and readable: a salesperson has to be able to argue with
    it. No weights nobody can explain.
    """
    points = 0
    reasons: list[str] = []

    prize = max(a.peak_annual, a.bookings_2024, a.bookings_2025, a.bookings_total)
    if prize >= 20:
        points += 40
        reasons.append(f"shipped {prize} in its best year")
    elif prize >= 5:
        points += 25
        reasons.append(f"shipped {prize} in its best year")
    elif prize >= 1:
        points += 10
        reasons.append(f"shipped {prize}")

    if a.status == "declining":
        points += 30
        reasons.append("volume falling now — still reachable")
    elif a.status == "dormant":
        points += 25
        reasons.append("stopped shipping, reason unknown")
    elif a.status == "slipping":
        points += 22
        reasons.append("no booking in 6-18 months")
    elif a.status == "one and done":
        points += 20
        reasons.append("tried CSI once and never came back")
    elif a.status == "active":
        points += 5
        reasons.append("already shipping — ask what else they send elsewhere")

    if a.days_since_last is not None:
        if a.days_since_last <= 365:
            points += 15
            reasons.append("shipped within the last year")
        elif a.days_since_last <= 730:
            points += 8
            reasons.append("last shipped 1–2 years ago")

    if a.partner_tier and a.partner_tier.lower() not in ("", "false", "none", "0"):
        points -= 100
        reasons.append("PARTNER TIER — do not cold-call, route via Ethan")

    return points, "; ".join(reasons) if reasons else "no booking history on file"


def load_accounts() -> dict[str, Account]:
    """Build the account book from every derived source that exists."""
    accounts: dict[str, Account] = {}

    for row in _read(DERIVED / "hubspot-company-import-remaining.csv"):
        fid = (row.get("oms_funeral_home_id") or "").strip()
        name = (row.get("name") or "").strip()
        if not name:
            continue
        key = fid or _norm(name)
        a = Account(funeral_home_id=fid, name=name)
        a.city = (row.get("city") or "").strip()
        a.state = (row.get("state") or "").strip().upper()
        a.group = (row.get("oms_funeral_home_group") or "").strip()
        a.partner_tier = (row.get("csi_partner_tier") or "").strip()
        a.account_class = (row.get("csi_account_class") or "").strip()
        a.bookings_total = _as_int(row.get("oms_booking_count"))
        a.first_booking = (row.get("oms_first_booking_date") or "")[:10]
        a.last_booking = (row.get("oms_last_booking_date") or "")[:10]
        a.days_since_last = _days_since(a.last_booking)
        a.sources.append("hubspot-company-import")
        accounts[key] = a

    def _find(fid: str, name: str) -> Account:
        """Get or create the account these overlay rows refer to."""
        key = fid.strip() or _norm(name)
        if key not in accounts:
            accounts[key] = Account(funeral_home_id=fid.strip(), name=name.strip())
        return accounts[key]

    for row in _read(DERIVED / "accounts-one-and-done.csv"):
        a = _find(row.get("funeral_home_id", ""), row.get("funeral_home", ""))
        a.state = a.state or (row.get("state") or "").strip().upper()
        a.group = a.group or (row.get("group") or "").strip()
        a.partner_tier = a.partner_tier or (row.get("is_partner_tier") or "").strip()
        a.first_booking = a.first_booking or (row.get("first_and_only_booking") or "")[:10]
        a.last_booking = a.last_booking or a.first_booking
        a.days_since_last = a.days_since_last or _days_since(a.last_booking)
        a.bookings_total = a.bookings_total or 1
        a.sources.append("one-and-done")

    for row in _read(DERIVED / "accounts-dormant.csv"):
        a = _find(row.get("funeral_home_id", ""), row.get("funeral_home", ""))
        a.state = a.state or (row.get("state") or "").strip().upper()
        a.bookings_2024 = _as_int(row.get("bookings_2024"))
        a.bookings_2025 = _as_int(row.get("bookings_2025"))
        a.last_booking = a.last_booking or (row.get("last_booking") or "")[:10]
        a.days_since_last = _days_since(a.last_booking)
        a.sources.append("dormant")

    for row in _read(DERIVED / "accounts-at-risk-volume-decline.csv"):
        a = _find(row.get("funeral_home_id", ""), row.get("funeral_home", ""))
        a.state = a.state or (row.get("state") or "").strip().upper()
        a.bookings_2024 = _as_int(row.get("bookings_2024"))
        a.bookings_2025 = _as_int(row.get("bookings_2025"))
        a.bookings_2026 = _as_int(row.get("bookings_2026_to_cut"))
        a.last_booking = a.last_booking or (row.get("last_booking") or "")[:10]
        a.days_since_last = _days_since(a.last_booking)
        a.sources.append("at-risk")

    for seg, src in (("fy27-seg1-one-time", "seg1"), ("fy27-seg2-churned", "seg2"),
                     ("fy27-seg4-net-new", "seg4")):
        for row in _read(DERIVED / f"{seg}.csv"):
            a = _find(row.get("funeral_home_id", ""), row.get("name", ""))
            a.city = a.city or (row.get("city") or "").strip()
            a.state = a.state or (row.get("state") or "").strip().upper()
            a.call_rank = a.call_rank or (row.get("call_rank") or "").strip()
            a.has_phone = a.has_phone or (row.get("has_phone") or "").strip()
            a.bookings_total = a.bookings_total or _as_int(row.get("booking_count"))
            a.last_booking = a.last_booking or (row.get("last_booking_date") or "")[:10]
            a.days_since_last = a.days_since_last or _days_since(a.last_booking)
            a.sources.append(src)

    for row in _read(DERIVED / "rep-call-sheet-stacy-2026-11.csv"):
        a = _find(row.get("funeral_home_id", ""), row.get("funeral_home", ""))
        a.bookings_2024 = a.bookings_2024 or _as_int(row.get("bookings_2024"))
        a.bookings_2025 = a.bookings_2025 or _as_int(row.get("bookings_2025"))
        a.bookings_2026 = a.bookings_2026 or _as_int(row.get("bookings_2026_to_10nov"))
        a.peak_annual = _as_int(row.get("peak_annual_bookings"))
        a.sources.append("stacy-call-sheet")

    for a in accounts.values():
        a.peak_annual = max(a.peak_annual, a.bookings_2024, a.bookings_2025, a.bookings_2026)
        a.status = _classify(a)
        a.priority, a.why = _score(a)

    return accounts


def match(
    accounts: dict[str, Account],
    query: str,
    limit: int = 5,
    state: str | None = None,
) -> list[Account]:
    """Fuzzy-match a funeral home name. Exact, then substring, then similarity.

    `state` matters more than it looks. There is a La Paloma in Las Vegas and a
    La Paloma in Memphis, and handing a rep the wrong one is worse than handing
    her nothing. When a state is given, only that state is searched.
    """
    q = _norm(query)
    if not q:
        return []
    pool = list(accounts.values())
    if state:
        pool = [a for a in pool if a.state == state.upper()]
        if not pool:
            return []

    exact = sorted((a for a in pool if _norm(a.name) == q),
                   key=lambda a: -a.bookings_total)
    subs = sorted((a for a in pool if _norm(a.name) != q
                   and (q in _norm(a.name) or _norm(a.name) in q)),
                  key=lambda a: (-a.bookings_total, -a.priority))
    # Exact first, then partials. A rep typing "Davis Funeral" in a state with two
    # Davises needs to see both, with the exact name at the top rather than only it.
    if exact or subs:
        return (exact + subs)[:limit]
    scored = ((SequenceMatcher(None, q, _norm(a.name)).ratio(), a) for a in pool)
    threshold = 0.72 if state else 0.84
    near = sorted((p for p in scored if p[0] >= threshold), key=lambda p: -p[0])
    return [a for _, a in near[:limit]]


def profile(a: Account) -> str:
    """One funeral home, printed the way a salesperson needs to read it."""
    where = ", ".join(x for x in (a.city, a.state) if x)
    lines = [
        "",
        f"  {a.name}" + (f"   ({where})" if where else ""),
        f"  {'-' * max(len(a.name), 40)}",
        f"  Status            {a.status.upper()}",
        f"  Shipped with CSI  {a.bookings_total if a.bookings_total else 'never on record'}",
    ]
    if a.first_booking:
        lines.append(f"  First booking     {a.first_booking}")
    if a.last_booking:
        ago = f"  ({a.days_since_last} days ago)" if a.days_since_last is not None else ""
        lines.append(f"  Last booking      {a.last_booking}{ago}")
    by_year = [f"{y}: {v}" for y, v in
               (("2024", a.bookings_2024), ("2025", a.bookings_2025), ("2026", a.bookings_2026))
               if v]
    if by_year:
        lines.append(f"  By year           {'   '.join(by_year)}")
    if a.group:
        lines.append(f"  Group             {a.group}")
    if a.account_class:
        lines.append(f"  Account class     {a.account_class}")
    lines.append(f"  Why call          {a.why}")
    if a.priority < 0:
        lines.append("  >> PARTNER TIER. Do not cold-call. Route through Ethan.")
    lines.append(f"  Sources           {', '.join(sorted(set(a.sources))) or 'none'}")
    return "\n".join(lines)


def _write_csv(rows: list[Account], out: Path, note: str) -> None:
    """Write the ranked list plus a .meta.json, refusing any identifying column."""
    fields = [f for f in asdict(rows[0]) if f != "sources"] if rows else []
    for f in fields:
        if any(p in f.lower() for p in DENY_COLUMN_PATTERNS):
            raise SystemExit(f"refusing to write column {f!r}: CLAUDE.md §7.2")
    out = out if out.is_absolute() else (Path.cwd() / out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for a in rows:
            d = asdict(a)
            d.pop("sources", None)
            writer.writerow(d)
    meta = {
        "script": "scripts/rep_accounts.py",
        "version": "1.0.0",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "data_cut": TODAY.isoformat(),
        "rows_out": len(rows),
        "selection": note,
        "sources": sorted({s for a in rows for s in a.sources}),
        "contains_person_level_data": False,
        "note": "Business names only. No decedent, family or individual contact data.",
    }
    out.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    try:
        shown = out.relative_to(REPO)
    except ValueError:
        shown = out
    print(f"\nwrote {shown} ({len(rows)} rows) + .meta.json")


def main() -> int:
    """Run one of the four lookup modes."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--name", help="funeral home name, fuzzy matched")
    g.add_argument("--state", nargs="+", help="two-letter state codes")
    g.add_argument("--rep", choices=sorted(TERRITORIES), help="a rep's whole territory")
    g.add_argument("--targets", type=Path, help="file of names, one per line")
    p.add_argument("--out", type=Path, help="also write a ranked CSV here")
    p.add_argument("--top", type=int, default=40, help="how many to print (default 40)")
    args = p.parse_args()

    print("Loading what CSI knows...", file=sys.stderr)
    accounts = load_accounts()
    print(f"  {len(accounts)} funeral homes on file\n", file=sys.stderr)

    if args.name:
        hits = match(accounts, args.name)
        if not hits:
            print(f"  No match for {args.name!r}.")
            print("  That means no booking history on file — treat as net new,")
            print("  and tell revops so the account gets created properly.")
            return 0
        for a in hits:
            print(profile(a))
        return 0

    if args.targets:
        if not args.targets.is_file():
            raise SystemExit(f"{args.targets} not found")
        raw = [n.strip() for n in args.targets.read_text(encoding="utf-8").splitlines() if n.strip()]
        found: list[Account] = []
        for line in raw:
            name, _, st = line.rpartition(",")
            if name and len(st.strip()) == 2 and st.strip().isalpha():
                query, state = name.strip(), st.strip().upper()
            else:
                query, state = line, None
            hits = match(accounts, query, limit=3, state=state)
            if hits:
                if len(hits) > 1:
                    print(f"\n  [{len(hits)} possible matches for {query!r}"
                          f"{' in ' + state if state else ''} — check the city]")
                found.extend(hits)
                for hit in hits:
                    print(profile(hit))
            else:
                where = f" in {state}" if state else ""
                print(f"\n  {query}{where}\n  {'-' * 44}")
                print("  No booking history on file — treat as net new.")
                print("  Tell revops so the account gets created before you call.")
        if args.out and found:
            _write_csv(sorted(found, key=lambda a: -a.priority), args.out, f"targets from {args.targets.name}")
        return 0

    states = [s.upper() for s in (args.state or TERRITORIES[args.rep])]
    rows = sorted((a for a in accounts.values() if a.state in states), key=lambda a: -a.priority)
    label = args.rep or ",".join(states)
    print(f"  {len(rows)} funeral homes on file in {', '.join(states)}\n")
    counts: dict[str, int] = {}
    for a in rows:
        counts[a.status] = counts.get(a.status, 0) + 1
    for status, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(f"    {n:>5}  {status}")
    print(f"\n  Top {min(args.top, len(rows))} by recoverable volume:")
    for a in rows[: args.top]:
        print(profile(a))
    if args.out:
        _write_csv(rows, args.out, f"territory: {label}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
