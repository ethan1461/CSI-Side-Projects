# CSI Health Dashboard — how to run it, and what to build next

**Date:** 2026-11-28 · **Dashboard:** `https://claude.ai/artifact/D9xMTvsoCuz6KsHGgYvZrd`
**Exporter:** `scripts/export_health_metrics.py` (v1.1.0) · **Handoff:**
`handoffs/HANDOFF-health-metrics-db-session.md`

---

## How it is wired today

```
  session with DB access          this session              the dashboard
  ──────────────────────          ────────────              ─────────────
  export_health_metrics.py  →  JSON  →  ArtifactData   →   live store
        --emit                                              ↓ onSnapshot
                                                        every open view
                                                        updates, no reload
```

**The page computes nothing.** Every number and every comparison is final as written
by the exporter. A tile is a row in the store; adding a metric is adding a tile to
the exporter, never a change to the page. That is the property worth protecting.

**It never shows a figure it cannot source.** Missing store, unreadable document,
wrong shape — all produce a plain statement and the command that fixes it. An empty
dashboard is the honest state.

---

## Keeping it honest — the three maintenance rules

**1. Every refresh re-runs the reconciliation, not just the query.** The first real
snapshot had three figures that misled at face value (§ below). None was a bug; all
three were definitional. Each refresh gets the same treatment before it goes live:
does the YTD split hide a turn, does an invoice-dated measure lag, is a count
inflated by duplicate records.

**2. A caveat belongs on the tile, not in a footnote.** The `caution` field renders
as a gold "read with care" marker and opens in the drawer. If a number needs a
sentence before anyone acts on it, that sentence goes on the tile. Footnotes do not
get read in a meeting.

**3. The booking definition does not move.** `hidden = 0`, a deceased-information
row present, counted by shipment date. It reproduces 10,571 / 10,867 / 10,985 and it
is what the Dignity deck and every published CSI figure use. A dashboard that
disagrees with the board deck is worse than one that is late.

---

## Automating the refresh — no engineering needed

The gap today is that a human triggers the export. This closes it without touching
the backend:

1. **A cron on Ethan's Mac** runs `export_health_metrics.py --emit --out
   ~/Google\ Drive/CSI/health-metrics.json`, daily at 07:00.
2. **Google Drive desktop sync** carries the file up. No API, no token.
3. **A scheduled Claude task** reads that file through the Drive connector, which is
   already live, and writes it to the dashboard store.
4. Every open dashboard updates.

**Latency: as fresh as the cron.** Daily is right for these measures — shipment
counts do not need minute-level currency, and a dashboard that claims to be live
when it is daily is worse than one that says "updated 6 hours ago", which this one
does.

**The only true-live path** is a token-authenticated JSON endpoint on
`cargo-sales-backend.com`. `/admin/analytics-dashboard` on the Vercel app is a
Next.js page behind Auth0 — authorization-code with PKCE, HttpOnly cookie — so it
serves HTML to a logged-in browser and no cross-origin page can read it. That is an
engineering ask, and it belongs in a Monday note, not in a workaround.

---

## What the first snapshot showed, and why each is on a tile

| Figure | At face value | What it actually says |
|---|---|---|
| Shipments YTD **+0.0%** | flat year | Jan–Aug **+1.3%**, Sep 1 – Nov 28 **−3.4%**. The softness is in the last three months |
| Invoiced Nov MTD **−11.0%** | revenue falling | Shipments +2.3%, yield +2.2% → implies ~+4.6%. The gap is invoice lag |
| New shippers **+43.8%** | acquisition booming | 288 of 394 shipped once (145 of 274 last year). New shippers that returned: **106 vs 129, down 18%** |

**`CLAUDE.md` §2 needs revisiting on the first of these.** It records 2026 as
outperforming and tracking to ~$15.0M on a Jan–Aug read. The Sep–Nov turn is new
information and a `/brain-propose` item.

---

## The build queue, in the order I would do it

### 1. A monthly series that reaches November `[small, unblocks the charts]`

The charts run on `data/derived/monthly-by-year.csv`, which is complete only through
**August 2026** — its September row is a partial month and is excluded rather than
drawn as a collapse. The exporter should emit a `series` block alongside the tiles:
month, shipments, revenue, for the current and prior year. One extra query.

### 2. Rep territory performance `[medium — read the constraint first]`

**The OMS has no rep field.** `csi_bookings.created_by` is the booking agent who
keyed it, not the salesperson who won it. There is no owner on the funeral home
record either. So rep attribution can only be built by joining **funeral home →
territory → rep**, using the standing territory split (`CLAUDE.md` §7.1 authority 5:
Otto Midwest, Stacy West, Northeast and South per
`data/derived/rep-hitlist-northeast-south.csv`).

**That is a territory measure, not individual credit, and the dashboard must say so
on the tile.** "New shippers in Otto's territory" is defensible. "New shippers Otto
brought in" is not, and the difference matters the moment anyone reads it as a
comp input.

**`CLAUDE.md` §7.7** allows territory plans and quota models and forbids anything
that would sit in a personnel file. A territory-level new-shipper and volume
tracker sits on the right side of that line. A per-person scorecard with a ranking
does not. **Default taken: territory-based, labelled as territory, no ranking.**
Say so if you want it built differently — but not as individual attribution without
a field in the system that actually records it.

The real fix is upstream: a `sold_by` or `owner` field on the funeral home record,
set when an account is opened. That is a Monday engineering ask and it would make
this measurable properly rather than inferred.

### 3. Marketing and ROAS `[blocked on instrumentation, not on build]`

What exists: one measured verdict — **0.65× revenue ROAS, 0.23× gross-profit, one
new account (Weddle)** against $4,117 of spend, with a $100/day budget running to a
15 December re-check. What does not exist is a feed. Google Ads is read-only to
agents, spend comes from a manual export, and tying a click to a booking still needs
**DNI and a lead-source field** — the same blocker named in
`reports/paid-search-verdict-2026-11-25.md`.

**So the marketing section is honest only as: spend to date, leads, matched
accounts, and the measured ROAS with its date.** Refreshed when the export is
pulled, labelled with when. Anything more frequent would be a live-looking number
over a monthly reality. Build it that way, and let the 15 December re-check populate
the first real comparison.

### 4. Shows and conventions `[small, and it is reference data, not system data]`

This one does not need the database at all — it is a list CSI maintains, which makes
it a natural second collection in the store, editable and drillable: show, body,
dates, city, booth or sponsorship status, cost, who attends, what CSI is doing there,
and the decision deadline.

What is already on the record and can seed it: **Western PA FDA, Erie, 21–24 June
2027** (sponsorship and a CE-session ask drafted); **PFDA**, **NFDA** and **ICCFA**
(education follow-ups outstanding with Nicole Krause and Lindsy). The rest of the
2027 calendar needs assembling — state association dates are published individually
and `market-intel` can collect them in one pass.

**The useful column is not the date — it is the decision deadline.** Sponsorship
tiers close months ahead, and the reason to have this on a dashboard is to stop a
deadline passing unseen.

---

## What not to do

- **Do not let the page compute.** Every derived number in the page is a number
  nobody can trace. The contract exists so the figure on screen and the figure in
  the repo are the same figure.
- **Do not add a dual-axis chart.** Shipments and revenue have different scales;
  they get two charts. One axis per chart, always.
- **Do not claim live.** The header says when it was built and marks it stale past
  twelve hours. That line is load-bearing.
- **Do not put a person's name on a performance number** without a field in the
  system that records attribution. §7.7.
