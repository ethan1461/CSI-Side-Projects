# Ethan to Pam, Lauren, Julian — review of the send-ready draft

**Status:** DRAFT, outbound, names SCI / Dignity and named individuals → `CLAUDE.md §7.1`.
Ethan sends.
**Date:** 2026-12-14 · **Supersedes** `ethan-to-pam-questions-v2.md`

The Default Flow / Proposed Flow structure is Ethan's and it is better than the question list it
replaced. This is a review of the send-ready draft, not a rewrite.

---

## 1. The one that matters — the receiving location is now an assumption, not a question

**Both flows end with the consignee director doing last-mile delivery:**

> Default, step 5: *"Consignee director handles last mile delivery arrangements."*
> Proposed, step 7: *"Consignee directory handles last mile delivery arrangements."*

**That is the piece the whole service rests on, and SCI has never agreed to it.** Vadim raised it
on 10 December and it has not been answered:

> *"If SCI is not going to perform the delivery to the family, isn't that what already happens?
> We ship the cremated remains from FH-FH and the family picks up at receiving funeral home."*

Two risks in presenting it as a step rather than asking:

**It quietly commits SCI's locations to a job nobody at SCI has signed off.** If Pam forwards
this and an operations reader sees their locations tasked with home deliveries in a document
from a vendor, that is the wrong first impression of the program.

**"What is built and possible today" is doing a lot of work in that heading.** Last-mile delivery
to a family's home is not what happens today — today the family collects at the receiving home.
It is *possible* in the sense that nothing prevents a location from doing it, but the heading
reads as "this already happens," and that is the one sentence in the email an SCI reader could
fairly call wrong.

**The fix is a fourth open question, in your existing format:**

> - **What would you need from the receiving location — and can SCI commit them to it?**
>   - Both flows above have the consignee director handling the last mile, and that is the piece
>     the service rests on. Is that something SCI can ask of its locations as part of a network
>     offering, or would each location opt in? And is there an internal arrangement between your
>     locations for work like this, or would we be compensating the receiving location directly?
>     We can route the shipment, notify them and give them everything they need — what we can't
>     do is task one of your locations with a job.

**Also recommend softening the Default heading** to *"Default Flow — what the portal supports
today"*. It keeps your point (the technology is not the blocker) without claiming the service
already runs.

---

## 2. Closest to the airport is not closest to the family

Proposed, step 3:

> *"the receiver is automatically populated based on which SCI location is closest to the airport
> for pickup"*

Then step 7 has that same location driving to the family's home. **Those are two different
optimization targets** and they diverge badly in large metros — the location nearest ATL is not
the location nearest a family in north Atlanta, and the gap can be an hour each way.

An operations reader at SCI will notice. Suggested wording, which turns the gap into a question
you are inviting them to answer:

> *"...the receiver is automatically populated based on which SCI location is best placed to
> serve the family — we can optimize for closest to the arrival airport or closest to the
> family's address, and we'd want your read on which matters more."*

---

## 3. Two typos

| Where | Is | Should be |
|---|---|---|
| Proposed, step 7 | *"Consignee directory handles..."* | *"Consignee director handles..."* |
| Open question 1 | *"communicate with Cargo Sales's via API"* | *"communicate with Cargo Sales via API"* |

---

## Three more worth a moment, all your call

**The engineering-contracting offer.** *"We can offer software engineering contracting to build
out internal views in the SCI system."* That is a new commercial offer, made in a sub-bullet, and
it is the kind of line a corporate development team remembers. Worth checking against the
FreightFlow Software Development and Support Agreement before it goes — whether Kyri and Alex's
capacity can be contracted to a CSI customer is a contract question, and I am not in a position
to answer it. If it is clean, keep it; it is a strong differentiator. If it is not, *"we can work
with your team on the integration"* gets the same message without the commitment.

**"An instant all-in price" has a hole in it.** All-in includes the last-mile leg, and under both
flows that leg is performed by an SCI location, priced by SCI. CSI cannot quote a cost it does
not set. Either the instant price is air freight plus CSI's handling (and the last mile is
SCI's own internal number), or SCI tells us what to add. Worth one clause so the first operations
question does not catch you flat — and it links naturally to the pricing question you already
ask.

**20–30 locations.** The 7 December email proposed *"five locations a week, in batches, with
Cargo Sales hosting the training for each group."* This says 20–30 mid- and high-volume shippers.
If that is 20–30 over the next several weeks in batches, say so — otherwise it reads as a single
activation, and it is the sort of number an SCI operations lead will hold you to. Delivering it
is an `operations` capacity question, not a sales one.

---

## The corrected draft

> Hi Everyone,
>
> Just wanted to follow up on the ask to put together a one-pager on the white-glove cremains
> service we'd like to partner on.
>
> We started laying out how we think this could work and realized we were guessing on a few
> things that matter. Rather than hand over something built on the wrong assumptions, we'd
> rather get clarity from you and the team first, so the version you see is one you can feel
> confident taking up the chain.
>
> **Default Flow — what the portal supports today**
>
> 1. A family reaches out to SCI about transporting their loved one's cremated remains.
> 2. SCI director uses the Cargo Sales customer portal to get cremated remains shipping rates and
>    coordinates with the SCI receiving funeral home to plan pickup and, optionally, last-mile
>    delivery to the family's address.
> 3. SCI director creates the booking in the Cargo Sales customer portal. The booking shows up in
>    the shipper's and receiver's portal with AWB tracking.
> 4. Shipping director handles drop-off to the airport, consignee director handles pickup from
>    the airport.
> 5. Consignee director handles last-mile delivery arrangements.
>
> **Proposed Flow — what we can build to enable this**
>
> 1. A family reaches out to SCI about transporting their loved one's cremated remains.
> 2. SCI director gives an instant all-in price to the family using an agreed-upon Cargo Sales
>    shipment cost.
> 3. SCI director creates a booking in the Cargo Sales customer portal and the receiver is
>    automatically populated based on which SCI location is best placed to serve the family — we
>    can optimize for closest to the arrival airport or closest to the family's address, and we'd
>    want your read on which matters more.
> 4. SCI receiving director gets an automated email that they have been added as a receiver to a
>    booking.
> 5. Cargo Sales confirms flights and sends updates via the portal and email to the shipper and
>    receiver funeral homes.
> 6. Shipping director handles drop-off to the airport, consignee director handles pickup from
>    the airport.
> 7. Consignee director handles last-mile delivery arrangements.
>
> We're proposing this domestically to start. We move cremated remains internationally and we do
> it well — but the rules on who may receive them vary a great deal country to country. We'd
> rather prove this domestically and then open the international corridors deliberately, based on
> where we're seeing demand from your homes.
>
> **Open Questions**
>
> - **What would you need from the receiving location — and can SCI commit them to it?**
>   - Both flows above have the consignee director handling the last mile, and that's the piece
>     the service rests on. Is that something SCI can ask of its locations as part of a network
>     offering, or would each location opt in? And is there an internal arrangement between your
>     locations for work like this, or would we be compensating the receiving location directly?
>     We can route the shipment, notify them and give them everything they need — what we can't
>     do is task one of your locations with a job.
> - **Do you want us to build this into the SCI system natively?**
>   - We can work with your team to build out internal views in the SCI system and communicate
>     with Cargo Sales via API to create bookings and receive tracking information and quotes.
> - **How does SCI envision pricing this to customers?**
>   - Our rates differ per airline and source/destination region. Does SCI envision a single
>     all-inclusive price, or differentiated by location domestically? Worth noting that an
>     all-in price includes the last-mile leg, which your own location performs — so either we
>     quote the air freight and handling and you add the rest, or you tell us what to include. We
>     can work together on a pricing plan that makes the most sense.
> - **How can we improve our customer portal to facilitate this program?**
>   - We can build things like automatic email updates when a consignee is booked to receive a
>     shipment, filters on the bookings page to show active shipments a funeral home is the
>     receiver for, automatic recommendation of the closest receiving funeral home to the final
>     destination, and so on.
>
> Finally, in the spirit of continuing to co-develop and drive adoption of the customer portal,
> all other features will remain accessible for every location. We're also ready to onboard the
> next set of locations — anywhere from 20 to 30 mid- and high-volume shippers, in batches over
> the coming weeks — to the portal so they can get access to all these curated tools. After some
> really great feedback from the first set of locations, we feel confident this portal is
> becoming something that fits natively within your teams' existing workflows and drives both
> time and cost savings for your directors.
>
> Happy to take all of this on a call if you'd prefer. Once we have some further clarity, I'll
> follow up with the one-pager so we can start working this through the chain.
>
> Thanks all,
> Ethan

**Changes from Ethan's version:** the fourth open question added; Default heading narrowed to
"what the portal supports today"; step 3 routing turned into a question; "Consignee directory" and
"Cargo Sales's" fixed; the all-in-price gap addressed inside the pricing question; "in batches
over the coming weeks" added to the 20–30; the engineering-contracting sentence softened to
*"work with your team"* pending the FreightFlow check — **restore the original wording if that
check is clean.**

---

## What is still deliberately absent

- **No pricing numbers.** Ashes run roughly $70 domestically on United to over $500 on some
  international carriers, with thin margin because the underlying rates are so low. A figure here
  becomes the figure Pam remembers.
- **No Germany detail.** Ethan cut it and the paragraph reads fine without it. It belongs in the
  one-pager when international comes up.
- **"Exclusivity" is not used.** Cheryl's commercial question is not in this version at all — see
  below.

## Two open items this does not resolve

1. **Cheryl's email is still sitting with you unsent** (`CREMAINS PARTERNSHIP (take a look before
   I send)`, 11 December, 18:32, one-pager attached, to you only). This draft does not carry her
   volume-and-exclusivity question. **If she is still planning to send hers, these two need
   sequencing** — her note promises the attachment this email says is coming later.
2. **The one-pager itself holds** until the receiving-location question comes back. Kim and Susej
   cannot finish their draft without it, and the ZIP-routing and second-location-visibility work
   should not go into a change order for Kyri and Alex until SCI confirms its locations will do
   the work.
