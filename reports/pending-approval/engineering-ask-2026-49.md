# Engineering ask — to Kyri and Alex

**DRAFT for Ethan. Not sent (`CLAUDE.md §7.1`).** Week 2026-W49.

---

## Notes for Ethan — delete everything above "The note"

### First, a process failure worth naming

**W47 and W48 were never drafted.** `CLAUDE.md` §10 makes this a standing weekly
deliverable and it silently lapsed for three weeks. The practical cost is that the W46
items have had no status check in a month, so this draft asks about them rather than
assuming. Flagging it rather than quietly catching up.

### On your rate-lookup idea — I'd split it in two, and here is why

You described one feature: read the last quoted rate for the lane, and if there is
nothing inside 15 days, auto-email the airline. The logic is right. But bundled as one
ask it carries a risk, so the note below splits it:

**(A) the rate history itself, and (B) the automated email.**

**The prize is (A), and it is worth building even if (B) never happens.** A rate history
that is queryable by lane, carrier and date is the thing that unlocks lane-level
profitability, Donald's margin work, and the §4.3 problem that 93% of the lane book has
no cost side. (B) is the smaller, flashier half. If the two go over as one item and (B)
gets deferred on cost or risk, **(A) dies with it** — and (A) is the one that changes what
CSI can know about itself.

**(B) also has a dependency you do not have yet.** Kim confirmed there is no designated
contact at IAG or Emirates — the desk emails "the respective airline." You cannot
automate an email to an address that lives in someone's sent folder. **So the carrier
relationship P0 is a prerequisite to (B), not something running alongside it.**
(`reports/carrier-relationship-p0-iag-emirates-2026-12-01.md`.)

**Three design positions I have taken in the note, which you can overrule:**

1. **v1 drafts the email, a person presses send.** An automated system emailing airlines
   is a different risk class from a person doing it. A loop bug puts hundreds of rate
   requests into a carrier's inbox and damages exactly the relationship you are trying to
   build. Auto-send comes after the assisted version has run quietly for a while, with a
   per-carrier daily cap either way.
2. **No reply parsing in v1.** Airline rate replies are free text and PDFs in inconsistent
   formats. Sending is easy; ingesting is an extraction project. If we do not say this
   explicitly they will scope a parser and it will slip. v1 sends; the desk types the
   number back in.
3. **15 days is a per-carrier setting, not a constant.** It is a heuristic somebody chose.
   Rate volatility differs by carrier and lane, and we should be able to tune it once we
   have the data from item 3.

### The thing you may not have spotted — this gives you the quote log

If every rate lookup and rate request gets recorded, **CSI finally has quote data.** That
answers W46 item 2a, and it unblocks quote-to-booking win rate, marketing attribution,
and the `[UNSOURCED]` "we win on price 80% of the time" figure that has never had a
source. Your idea solves a problem three separate analyses have been stuck behind. Worth
leading with, because it makes the ask easier to justify as more than desk convenience.

### We appear to have answered one of our own W46 questions

W46 item 3 asked whether `included_weight`, `weight_unit` and `flat_overage_surcharge`
were genuinely empty or dropped by the export, across ~1,170 flat rates. Kim's reply says
the desk uses **200 kg weight breaks on international ship-outs** and CSI absorbs the
overage. So for international at least, those fields have a real-world answer the system
is not carrying. The note says so — it is better to show them we did our homework than to
re-ask a question we have half-solved.

### What is NOT in this note, deliberately

- **Dating the IAG and Emirates published-rate rows** — already asked directly in your
  reply on the "Open threads" thread. Not duplicated here.
- **Prospect-email to booking attribution** — same, it is item 2 of your reply to Kyri.
- **Broader booking desk input.** §10 makes gathering this operations' standing job and it
  has not been done this week. Kim's reply is the only fresh desk input I have, and it is
  reflected. Worth chasing Maya, Abe, Sue and Renee before the next one.

---

## The note

**Subject:** Follow-ups from last month, plus one idea that would save the desk real time

Hey Kyri, Alex,

Two things in here: a status check on the batch I sent last month, and one new idea that
came out of going through how the desk actually quotes international.

As always — tell me what is realistic and what is a Change Order before you start
anything, rather than me guessing.

---

### 1. Quick status on last month's list

No rush on any of these, I just do not want them quietly dropped:

- **Booking-level export** (one row per booking, with carrier, revenue and carrier cost —
  no decedent or family fields). Still the single most useful thing on my list. Is it
  feasible, and roughly what would it take?
- **Funeral home records export.** Kyri sent the file directly last month because the bulk
  CSV in admin tools was not working. Is that export fixed, or is sending the file still
  the only route?
- **Margin at carrier selection** — the build Vadim was going to work through with you.
  Where did that land?
- **Portal event-level logging** — logins, quote requests, uploads, bookings started
  versus completed, visible per funeral home. Did you get a chance to look at what is
  captured today?

---

### 2. The new one — stop the desk re-asking airlines for rates it already has

Here is how international per-kilo quoting works today, as the desk described it to me:
check whether we shipped that lane recently, and if there is something inside about 15
days, use that rate as the reference. If not, email the airline and wait.

That works, but the "check whether we shipped it recently" step is someone going back
through past shipments by hand, and the "email the airline and wait" step is open-ended.

**What I would love, split into two pieces because I think the first is worth doing on its
own:**

**a) Rate history we can actually query.** Every carrier rate we have used, stored as
lane, carrier, date, cost, and where it came from (shipment history, airline email,
contract). I suspect this data is already in the system inside booking records — the desk
retrieves it manually today — so this may be closer to a reporting or export gap than new
build. **That is our read, not a ruling; you two know the schema.**

This is the one I would prioritize even if we did nothing else, because it is also what
lets us finally see which international lanes actually make money. Right now we have the
sell side on about 6,900 lanes and the cost side on almost none.

**b) Surface it at quote time.** When an agent prices a lane, show the most recent rate we
have for it and **how old it is** — so the decision to reuse or re-ask is visible rather
than remembered. The 15-day threshold should be a setting you can change per carrier
rather than a fixed number in the code; it is a rule of thumb someone chose, and once we
have (a) we will be able to tell whether it is the right one.

Also worth a manual "this rate is superseded" flag — a fuel surcharge or tariff change can
invalidate a three-day-old rate, so age alone is not the whole test.

**c) Then, the automated rate request.** If there is no usable rate, the system drafts the
request to the airline.

**I would start with it drafting and an agent pressing send, rather than sending by
itself.** Partly so the desk can sanity-check the first few, and honestly partly because
if something ever loops we would be firing rate requests into an airline's inbox, and we
are in the middle of trying to build proper relationships with these carriers. A cap on
requests per carrier per day would make me comfortable either way.

**And please do not build reply parsing into this.** Airline rate replies come back as
free text and PDFs in every format going. Let the system send the request and record that
it was sent; the desk can enter the number that comes back. Reading the replies
automatically is a separate project and I would rather have the simple version working
than the clever version late.

**One more thing that would make this much more valuable:** when we reuse a rate and the
airline's invoice later comes back at a different number, capture the difference. That is
the only way we will ever know whether 15 days is right, or what the gap is costing us.
If that is easy to add, it may be the most useful part of the whole thing.

**Why this matters beyond saving the desk time:** if we are recording every rate we look
up and every rate we request, we end up with something we have never had — a record of
what we quoted, not just what we booked. That is the missing piece for working out which
quotes we win, and whether any of our marketing is producing anything.

---

### 3. Published rates — a maintenance question

I had this wrong and want to correct it with you. I had assumed the published rates on the
per-kilo international lanes were unused. They are not: the desk uses them for partner
accounts that need both a published and a discounted price quoted together.

Which raises the thing I would want to know: **is there anything in the system that shows
when a published rate was last updated?** If a partner's discounted price is calculated
off the published number, then a published rate that has drifted gives them the wrong
discount and nobody would see it. Even a last-modified date on those rows would tell us
whether we have a problem.

---

### 4. One we may have half-answered ourselves

Last month I asked whether `included_weight`, `weight_unit` and `flat_overage_surcharge`
were genuinely empty on the flat rates, or whether the export was dropping them —
about 1,170 rows.

Talking to the desk, I now think there is a real answer for the international ones at
least: they quote on a **200 kg weight break** and we absorb the overage above it. So the
terms exist in practice, they are just not in those fields.

So the question narrows: **can those fields hold values, and would it be sensible for us
to populate them?** If yes, that is probably ours to fill in rather than yours to build.

---

### On scope

Same as last time — I know there is the monthly support arrangement and I do not want to
blow through it without a conversation. If any of this is a Change Order, or would push
the month over, tell me before you start and I will sort it out. And if any of it is
twenty minutes, say so and let us do those first.

Item 2a is the one I care most about if you only have room for one thing.

Thanks both,

Ethan
