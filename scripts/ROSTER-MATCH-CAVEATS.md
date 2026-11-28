# Roster match — caveats (send with every output)

Produced by `scripts/match_roster.py` v2.0.0 against a master built by
`scripts/db/build_master.py`.

1. **A match is a name match, not proof.** `high` = the names are near-identical and,
   where the roster gave a state, in that state. `medium`/`low` and every `ambiguous` row
   are candidates for a person to check before anyone acts on them.
2. **`ambiguous` lists every close candidate.** Common names ("Smith Funeral Home") match
   many homes — **1,271 distinct normalised names in the master are held by more than one
   record.** Add city and state to the roster to resolve them.
3. **Where a roster entry's city matches one of several ambiguous candidates, the note
   says so.** An exact name match scores the maximum, so the city cannot break that tie
   automatically; the flag is there to let a reader resolve it at a glance rather than
   have the tool guess.
4. **State is a hard filter when given.** A name match in another state is shown in
   `note`, not as the match. Homes with no state on record (about 7,300 of 18,900, 16 of
   them with bookings) stay eligible and are flagged.
5. **`not_found` means no similar name in CSI's directory**, not that the home has never
   shipped. A home can ship under a parent, a former name or a misspelling.
6. **One home may have several records.** Duplicate and per-location records each carry
   their own counts. A "never booked" record can sit beside a busy one (e.g. John A
   Gentleman 2798 with 316 bookings vs 16315 with none).
7. **Booking counts definition:** bookings with `hidden = 0` where the home was the
   shipping home or the bill-to. `shipped_as_shipper` and `billed_as_third_party` split
   that. Dates are `registration_date`, so counts **will not tie exactly to published
   annual figures**, which use shipment date and need a deceased-information row (about
   1% different recently). Bookings billed to the ALREADY PAID placeholder count for the
   shipping home only.
8. **Data is as of the run date.** Re-run `build_master.py` for fresh counts.
9. **Records that are not funeral homes are never candidates.** 407 `Carrier Agent`
   records (airport cargo locations), 12 `USA Agent` records (transport and logistics
   firms — Casket Carriers, Cargo Express International, SFLA Transport), and
   funeral_home_id 8652, the ALREADY PAID placeholder, which sits in the master typed
   `Funeral Home` with 560 bookings. None of the 419 excluded agent records has ever had
   a booking, so nothing real is lost.
10. **The master itself still contains ALREADY PAID (8652).** It is excluded as a match
    candidate here, but anyone reusing `fh_master.csv` for another purpose must exclude
    it themselves — it is not a customer.
11. Output holds business names, ids, city, state, group and counts only. No emails,
    phones, addresses or decedent data.
