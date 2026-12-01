# How international per-kilo rates are actually quoted — answered

**Date:** 2026-11-30 · **Source:** Kim Soto (Bookings Director), email reply to Ethan,
2026-11-30 20:07, thread "How we're actually calculating the per-kilo international rates"
**Status:** Established. Supersedes the assumption that the published rates in the system are unused.

---

## The headline: the 6,117 published rates are not orphaned data

Vadim's read (2026-11-30) was that nobody uses the published rates in the system for the
per-kilo carriers, and that he did not know where they came from. **Kim's answer
contradicts that, and she sits closer to the quoting desk.**

> "Published rates are generally used for clients who require both Published and Discounted
> pricing out of Bergen."

So those rows have a live commercial function: they are the **reference tier in the
partner dual-pricing structure.** Bergen is partner tier (`CLAUDE.md` §5, standing
authority 1). A published rate and a discounted rate are quoted together, and the
published number is what the discount is measured against.

**Why this matters more than the mystery it solves.** Anyone reading Vadim's answer alone
would reasonably have concluded the 6,117 rows were stale junk to be cleaned out. Doing
that would have broken partner quoting. The rows are not junk — but nobody has said
whether they are *maintained*, and a stale published rate produces a wrong discounted
rate for a partner account. That is the open risk, and it is a different question from the
one we started with.

## The actual quoting method

| Step | What happens |
|---|---|
| 1 | Review shipment details, determine the airline and routing |
| 2 | Check previous shipments for a recent rate on the same lane |
| 3 | **If a shipment on that lane is within the last 15 days, reuse that rate** as the reference |
| 4 | If older than 15 days, or no history, **email the airline** for current pricing |
| 5 | Apply the profit add-on to the carrier cost, quote the customer |

**Carrier cost comes from** previous shipment history, contracts, or direct confirmation
from the airline.

## The profit add-on is a flat dollar amount

> "Our general profit target is $500 per shipment. However, Cheryl would like us to apply
> $600 whenever possible."

So: **$500 standard, $600 where the shipment and pricing allow.** Not a percentage.

**This is the single most consequential line in the reply.** On a flat add-on, CSI earns
the same on an $800 carrier cost as on a $4,000 one. Margin percentage falls as shipment
value rises, which means the most complex, highest-cost international work is the least
profitable in percentage terms — the opposite of how it should price if the add-on is
meant to reflect the work involved (`CLAUDE.md` §7.6: price to complexity, service level
and cost to serve).

**A consistency check that supports both numbers.** `CLAUDE.md` §1 puts international gross
margin at ~41% on contracted lanes, from `reports/carrier-margin-resolved.md`. A $500–600
flat add-on against a blended yield of roughly $1,300–1,400 per booking lands in the same
region. The two figures were derived independently and they agree, which raises confidence
in both. **Caveat:** the yield figure is blended domestic and international, not
international-only, so this is corroboration, not a calculation.

## The 200 kg weight break — and the one thing to pin down

> "We also use 200kg weight breaks for international ship outs in which for the most part
> turns out in our favor profit wise as generally deceased are weighed in at 175kgs."

Ethan has separately confirmed the 200 kg basis is standard on every shipment, that CSI
absorbs the overage above 200 kg, and that the customer pays as though the shipment is
200 kg.

**What is not yet clear is where the gain between 175 kg and 200 kg actually sits**, and
the two readings have materially different implications:

1. **Rate-break arithmetic.** Air cargo rates step down at breakpoints. Declaring 200 kg
   at the 200-break rate can cost less than 175 kg at a higher break. Both CSI and the
   customer transact on 200 kg, CSI's cost falls, and the saving is ordinary good
   freight practice.
2. **A spread on the declared weight.** CSI charges the customer on 200 kg while paying
   the carrier on something nearer the actual 175 kg, and keeps the difference on top of
   the $500–600.

Reading 1 is routine. Reading 2 is a second, undocumented margin stream that is not in
any margin figure the team currently holds, and it would mean international margin is
understated. **Do not model either until it is confirmed.** `[UNRESOLVED]`

## No carrier relationship at the two largest international carriers

> "We do not currently have one specific designated contact at IAG or Emirates. When we
> need to verify pricing, we email the respective airline to request or confirm the
> applicable rate."

IAG and Emirates are **6,117 of the 6,919 published lanes** — the bulk of the
international lane book — and CSI has no named counterparty at either. That is why
pricing is case-by-case: there is nobody to negotiate a contract with. It connects
directly to the Emirates contract rates CSI held in 2025 and lost.

**This is a procurement gap, not a data gap**, and it is probably the largest single
margin opportunity named in this reply.

## Turnaround on a carrier quote is unbounded

> "There is no fixed turnaround time. It depends on whether the airline has the rate
> readily available and how quickly they respond."

The 15-day reuse window is what keeps most quotes fast. Outside it, CSI's response time
is set by airline responsiveness.

**This cuts against the core proposition.** CSI sells answering faster than the interline
route. On a per-kilo lane with no recent history, that advantage rests on a third party's
inbox. Nobody currently measures how often that happens or how long it takes.

## What this changes

1. **Do not "clean up" the published international rates.** They are partner reference
   pricing. Whether they are current is a separate and open question.
2. **The flat add-on is the pricing lever `CLAUDE.md` §2 says exists and has not been
   pulled.** Moving from a flat $500–600 to something that scales with cost to serve is
   the highest-value pricing question on the table, and it now has a documented starting
   point instead of an assumption.
3. **Lane-level profitability is computable in principle** — carrier cost exists in
   shipment history, just not as a queryable field. This is a system capability request,
   not a missing fact. Belongs in the Monday engineering ask.
4. **The 15-day stale-rate window is quantifiable risk.** When carrier cost rises inside
   that window, the increase comes out of the $500. Nobody has sized it.

## Open questions

| Question | Who | Why it matters |
|---|---|---|
| Where does the 175→200 kg gain actually sit? | Kim, Susej, or Vadim | Determines whether a second margin stream exists |
| Are the published international rates maintained, and by whom? | Cheryl, Kim | A stale published rate means a wrong partner discount |
| Is the reused rate ever reconciled against what the carrier finally invoices? | Vadim | Sizes the 15-day stale-rate exposure |
| Is there any record of what we quoted, as opposed to what we booked? | Kyri, Alex | Without a quote log there is still no win rate and no `[UNSOURCED]` 80% figure |

## Provenance

All quoted text is from Kim Soto's 2026-11-30 reply, verbatim. The 200 kg practice detail
is from Ethan's confirmation in session the same day. Carrier lane counts are from
`CLAUDE.md` §4.3, verified against the 2026-11-02 exports. The margin cross-check uses
`reports/carrier-margin-resolved.md` and the blended yield in `CLAUDE.md` §2, with its
limitation stated. No figure here is estimated; the one unresolved item is labeled.
