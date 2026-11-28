# Handoff — health metrics for the CSI exec dashboard

**To:** the Claude session that has database access
**From:** the CSI growth session (no DB access; `CLAUDE.md` §5 forbids it from trying)
**Date:** 2026-11-28
**Script:** `scripts/export_health_metrics.py` — self-contained, copy it alone

---

## What I need

One JSON document, produced by the attached script, holding CSI's operating health:
shipments month to date and year to date, invoiced revenue, yield per shipment,
active shippers and new shippers — each against the same period last year.

An exec dashboard renders it. The dashboard computes nothing: **every number and
every comparison in that file is final as written.**

## What to do, in order

**1. Discover the schema. Do this before anything else.**

```
python3 export_health_metrics.py --discover
```

It prints the tables and columns that look relevant. **Send that output back.**

The metric SQL in the script is written against **CSI's OMS MySQL replica**
(`csi_bookings`, `csi_booking_deceased_information`, `csi_invoiced_bookings`,
`csi_booking_shipper_information`). If the database you can reach is a different
one — the Next.js app's own database, for instance — those names will not exist
and the queries will fail loudly rather than quietly return nothing. That is
deliberate. Send the discovery output and the queries get rewritten for your
schema before anyone runs them for real.

**2. Connect.** The script tries, in order:

- `from utils.query import query` — the helper on Ethan's machine
- `--dsn`, or the `CSI_DB_DSN` environment variable, through SQLAlchemy

Put the DSN in the environment. **Do not paste a connection string into a chat.**

**3. Emit.**

```
python3 export_health_metrics.py --emit --out health-metrics.json
```

It prints the JSON to stdout as well, so it can be pasted straight back.

## Rules that are not negotiable

- **Read-only.** Every statement is a SELECT and the script refuses anything else.
  Do not add a write, and do not run it against a primary if a replica exists.
- **No decedent or family data leaves the database** (`CLAUDE.md` §7.2). The queries
  select counts and sums only. If a metric you add needs a name column to join,
  aggregate it away inside the query — never return a row per shipment.
- **Keep the booking definition.** A published CSI booking is `hidden = 0`, has a
  `csi_booking_deceased_information` row, and counts in the year of its **shipment**
  date. That is what every other published CSI figure uses — 10,571 / 10,867 /
  10,985 for 2023 / 2024 / 2025. If your schema expresses it differently, say so
  rather than substituting a definition; a dashboard that disagrees with the
  board deck is worse than one that is late.
- **Exclude funeral_home_id 8652 (ALREADY PAID)** from every customer and shipper
  count. It is a billing placeholder, not a customer, and it has already corrupted
  two analyses this month.
- **No invented numbers.** If a measure cannot be computed from what you can reach,
  leave its tile out and add a line to `notes` saying why. The dashboard shows a
  gap honestly; it has no way to show a wrong number honestly.

## The output contract

```json
{
  "schema": 1,
  "generated_at": "2026-11-28T23:40:00+00:00",
  "as_of": "2026-11-28",
  "source": "OMS replica via utils.query (read-only)",
  "groups": [
    { "title": "Volume",
      "metrics": [
        { "label": "Shipments · Nov to date", "value": "812",
          "delta": "+4.1% vs Nov 2025", "tone": "up", "note": "" }
      ] }
  ],
  "notes": ["Shipments: hidden = 0, counted by shipment date — the published definition."]
}
```

`value` and `delta` are **pre-formatted strings**. `tone` is `up`, `down`, `flat` or
`none` and only tints the text — the delta string carries the sign itself, so the
dashboard never relies on colour to say which way a number went.

**Adding a metric is adding a tile here.** No change to the dashboard page. If you
can compute something useful that is not on the list — portal-initiated bookings,
on-time performance, international share, documentation turnaround — add it as a
tile in a sensible group and note how you computed it. That is wanted, not
out of scope.

## What comes back

The JSON, and the discovery output if the schema differed. If a query had to change,
send the new SQL too so it can be committed next to the old one and the change is
on the record.

## Two notes on scope

The original request was for the dashboard to call
`https://cargo-sales-app.vercel.app/admin/analytics-dashboard` live. That route is a
Next.js **page** behind Auth0 — authorization-code flow with PKCE, an HttpOnly
session cookie, backend audience `cargo-sales-backend.com`. It returns HTML to a
logged-in browser, not JSON, and no browser-side page on another origin can read it.
A true live feed needs a token-authenticated JSON endpoint on the backend. **If you
can see that backend, say what it would take** — that is the version worth building.

**Nothing in the agent workflow runs this script.** A human or a session with
explicit access does. CSI's security officer declined programmatic OMS access for
the agent team, and that still stands.
