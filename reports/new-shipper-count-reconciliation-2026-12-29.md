# Reconciling the two views of 2026: Donald's 200 new customers vs. the 394 new shippers

**29 December 2026 · for the 2027 priorities meeting, Tuesday 5 January, 2pm**

---

## The answer in one paragraph

**Cheryl and Donald are both right, and the 394 should not have been in the document.** The
figure counts a funeral home as a new CSI customer whenever its name appears on a shipment,
including shipments CSI books for International Mortuary Shipping, National Mortuary Shipping
and Bergen and invoices to the partner. Those originating homes are the partner's customers,
not CSI's. Donald raised this exact mechanism on 17 November, it was measured on 18 November,
and the correction was published — **but the canonical metric was never updated, so the
dashboard kept computing the old way and the old number flowed into the year-end document.**
Donald's 200 is measured on who pays, which is the right basis for the question "did we win
new customers." The 394 is not.

---

## Why the two numbers differ: it is the grain, not an error in either system

| | Donald's view | The dashboard's view |
|---|---|---|
| Source | Accounting system, sales by customer | Booking system |
| Counts | **Who pays** (the invoiced customer) | **Whose name is on the shipment** |
| New customers, 2026 | **200** | **394** |
| Revenue | $14,863,422 (invoiced) | ~$14.72M (by ship date) |

Both are correct for their own question. They diverge on exactly one thing: **partner-routed
volume.** In 2026, up to **254 distinct originating funeral home names** carried **793
bookings** that CSI invoiced to a partner. Under the booking-system grain those are 254
separate homes. Under the accounting grain they collapse into **four payers.**

The revenue difference ($14.86M vs $14.72M) is ship date versus invoice date — a timing
artifact across the year boundary, not a disagreement. Ignore it.

---

## What the measurement actually showed

Measured 18 November on the trailing 365 days (`reports/customer-cohort-analysis.md`,
`scripts/analyze_partner_routing.py`):

| Figure | Published | Corrected | Basis |
|---|---|---|---|
| New accounts, trailing 365 days | 411 | **293** | MEASURED |
| Share of "new accounts" that were partner-routed | not measured | **30.9%** | MEASURED |
| Partner-routed bookings, 2026 | not measured | **793 of 10,943 (7.2%)** | MEASURED |
| Accounts that stopped shipping entirely | 349 | **~215–280** | `[ESTIMATE]` |
| First-to-second-booking conversion, 2025 cohort | 42.9% | **42%–60%** | `[ESTIMATE]` |

Of 418 homes that first shipped in the window, **129 (30.9%) had at least one partner-billed
booking** — NMS 72, IMS 43, Bergen 14. **125 of them had their *first* booking billed to a
partner.** Only 4 had also been billed directly.

**The canonical rule that came out of it:** a home counts as newly won only if CSI invoiced
**its first booking**. Do not strike every home that ever appears on a partner invoice — 121 of
them also bill directly and 70 bill directly at least as often. Those are real CSI customers
who sometimes arrive through a partner. Striking them is the same error pointed the other way.

---

## Applying the correction to the 394

The 30.9% was measured on a trailing-365 window, not on calendar 2026, so this is an estimate
rather than a recount:

> **394 × (1 − 0.309) ≈ 272 genuine new accounts** `[ESTIMATE]`

That lands reasonably near Donald's 200, and the remaining gap of roughly 70 is explainable but
**not yet measured**. Two candidates, both of them things Cheryl named:

1. **Ship-ins recorded under the receiving home's name.** A shipment arriving for an existing
   client, logged against the receiving home, reads as a new shipper. Billed to the existing
   client, so it never appears in Donald's count.
2. **Definition drift on "new."** Donald counts a customer as new if it had no 2025 sales; the
   dashboard counts a home as new on its first-ever booking. A home that shipped in 2023, went
   quiet, and returned in 2026 is new to Donald and a win-back to the dashboard.

**Neither has been quantified.** That is the honest state of it, and it is the one piece of
work that would close the argument for good.

---

## What survives, and what has to be withdrawn

### Survives — both views agree

- **Revenue up about 3–4% on essentially flat volume.** The growth is yield, not shipments.
- **The plateau is real.** Roughly 2% a year, unaffected by any of this.
- **Concentration is real.** Top 10 = 36% of revenue, top 100 = 75%, and 327 accounts under
  $5,000 add up to 5%.
- **Large accounts declined while the rest of the book grew.** −3.3% against +9.9%.
- **Ortiz is declining, and worse than the email states.** Donald's −22.6% is a 2025-to-2026
  comparison. Across the full series the group peaked at **$1.81M in 2023** and is now about
  **$1.18M — down 34.8%**, with bookings down 32.3% from a 2024 peak.
- **Bergen is growing**, +$119,582.
- **New accounts are small.** A newly won home places fewer than two bookings in its first year.

### Has to be withdrawn

- **"394 new shippers."** Best current estimate is ~272, probably lower.
- **"288 of 394 shipped only once" (73%).** The one-and-done rate is materially overstated; a
  partner referral was never an acquisition and was never going to re-book directly. Corrected
  first-to-second conversion is **42%–60%**, so one-and-done is roughly 40–58%, not 73%.
- **"349 of 777 homes that shipped in 2023 have shipped nothing in 2026."** Corrected to
  **~215–280**. Much of the apparent loss is partner volume reappearing under a different
  originating name — IMS alone drew ~100 homes a year from a pool of 257 across five years.
- **"Churn cancelled out 54% of everything we won."** This was built on the two figures above,
  so **the bridge arithmetic in the 2027 plan does not stand** and the +400 shipment target has
  to be re-derived.
- **"Retention is deteriorating."** Partner-routed home-slots grew from 194 in 2023 to 254 in
  2026. Some or all of the apparent decline in repeat rate is a growing contaminant. This must
  not be quoted as a trend until the per-home manifest settles it.

---

## One correction to Donald's analysis

**Rivera (Janet) and Rivera (Celsa) are the same group**, and Donald established this himself
in November — his instruction to combine the entities is what made the Ortiz and Bergen
verdicts correct. His current slide has Janet as the single largest decline (−$175,163) and
Celsa as a top-five gain (+$60,550). Read as one group the net movement is about **−$115K**,
not −$175K.

Across 2024 / 2025 / 2026 the pattern is Janet 227 → 164 → 44 while Celsa 5 → 3 → 63. Read as
two accounts that is a catastrophe plus a triumph. Read as one group it is an internal
reshuffle inside a declining relationship.

This does not change his conclusion. It does change the headline number, and the "it takes 40
average new accounts to replace Rivera" line is sized off the larger figure.

---

## On Cheryl's point about the lanes

Her hypothesis — that much of the Ortiz and Bacon decline is driven by conditions in the
corridors those accounts ship to, and is not recoverable by sales effort — is credible and
deserves a real answer rather than a debate. **It is also cheap to test.**

One thing complicates it: **the Ortiz decline predates the period in question.** Revenue peaked
in 2023 and bookings in 2024, and the slide has been running roughly three years. So the likely
answer is that two things are happening at once and the meeting risks arguing about which is
the whole story when neither is.

**The test:** Ortiz and Bacon volume by destination corridor, 2023 through 2026. If the decline
concentrates in a handful of destinations, Cheryl is right and the effort belongs elsewhere. If
it is broad-based across their whole lane mix, it is a service or competitive problem and it is
ours. This is one query against the shipment export and should be run **before** Tuesday.

**It matters for strategy, not just for who is right.** If the large-account decline is largely
not recoverable, then growing the middle of the book matters *more*, not less — because the big
ones cannot simply be won back.

---

## Where Ethan's view and Donald's view actually converge

The two of us have been describing the same problem from opposite ends.

- **Donald's framing:** new customers average $4,349, so replacing one $175K account takes
  roughly 40 of them.
- **The corrected cohort finding:** CSI wins a reasonable number of homes each year and each
  one is worth under two bookings in its first year.

**These are the same sentence.** The issue is not that CSI fails to acquire, and it is not
primarily that CSI loses what it acquires. **It is that the accounts CSI wins never grow.**
That is account development, and it sits in the gap between acquisition and retention where
nobody currently works.

Cheryl's point lands in the same place. If the top of the book is partly beyond our control,
the middle of the book is where the controllable growth is.

**So all three views point at one job: grow the accounts in the middle of the book.**

---

## Answering Donald's six questions against the corrected data

| His question | What the data says |
|---|---|
| 1. Stop the decline in the biggest clients | Real and confirmed, worse than stated for Ortiz. Test the corridor hypothesis before spending effort |
| 2. Find the next Ortiz or Bacon | Hardest of the six. Ortiz took from 2016 to 2023 to reach $1.8M — this is a multi-year build, not a 2027 tactic |
| 3. Keep the 2026 new clients | Real, but smaller than stated. Roughly 40–58% one-and-done, not 73% |
| 4. Grow the 2026 growth clients | **The most under-exploited group in the business.** 244 accounts added $2.17M and nobody owns them |
| 5. Why so many lost accounts | Between a fifth and a half of apparent loss is partner rotation, not loss. Real churn is smaller but not zero |
| 6. Stop the one-and-done slide | Overstated, still real. Same job as 3 and 4 |

**If we can only resource two or three, the case from the data is:**

1. **Account development on the middle of the book** — questions 3, 4 and 6 are one job, and it
   is the largest controllable pool. Needs a named owner whose target is second and third
   shipments.
2. **Defend the top 10** — 36% of revenue with no formal relationship owner. Settle the corridor
   question first so the effort goes where it can actually work.
3. **Report partner-routed volume separately, always** — this is what caused the argument, and
   it is the cheapest of the three.

Question 2 — finding the next large account — is the one to consciously defer. It is real, and
it will not pay inside 2027.

---

## Root cause, and the fix

The correction was published in a report on 18 November and stated that the new rule *"becomes
M-13a in `context/metric-definitions.md`."* **It never was.** `M-13` still carries the old
definition, the dashboard computes from `M-13`, and so a number that had been formally
withdrawn six weeks earlier reappeared in a year-end document sent to the CEO and CFO.

Three fixes, in order of cheapness:

1. **Add M-13a to `context/metric-definitions.md`** and point the dashboard at it. A correction
   that lives only in a report is not a correction.
2. **Give every account count a partner-routed line underneath it**, every time, so the two
   grains are never silently mixed again.
3. **Produce the per-home manifest** Donald asked for: the full list with each home flagged
   direct, partner-billed, or mixed, and which partner. This also settles the ship-in question.

**Note on producing the list:** it requires `data/raw/shipments-since-2022-20261110.xlsx`, which
is not in the working environment — `data/raw/` is gitignored and holds nothing in a fresh
checkout. Restore that export (or pull a current one) and
`scripts/analyze_partner_routing.py` will regenerate the breakdown. A fresher export would be
better anyway, since the November cut is seven weeks old.

---

## Sources

- `reports/customer-cohort-analysis.md`, corrected 18 November 2026 — the measurement and the
  canonical rule
- `scripts/analyze_partner_routing.py`, `scripts/analyze_customer_cohorts.py`
- `context/metric-definitions.md` — M-12 to M-17, and the bill-to versus shipper-name grain
- `reports/health-dashboard-roadmap.md` — the origin of the 394 and 288 figures
- `data/derived/named-account-trajectory.csv` — Ortiz and Rivera multi-year series
- Donald's sales-by-customer analysis, 29 December 2026
