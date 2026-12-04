# Engineering ask — to Kyri and Alex — week 50

**Status:** **DRAFT, INCOMPLETE.** Seeded 2026-12-04 from the SCI call. **Monday 7 December:**
add the booking-desk items (`operations`' standing job, `CLAUDE.md §10`) and the W49 carry-forward,
then this goes to Ethan to send.

**Why it was started on a Friday.** Three of these came from SCI's largest enterprise
relationship on 3 December, and one of them is a customer-driven re-rank of an ask that has been
sitting in the queue since the export spec was written. Holding them until someone remembers on
Monday is how an ask gets dropped.

---

## Notes for Ethan — delete everything above "The note"

**The re-rank is the point of this week's ask.** `shipment_rate_type` has been item 14, Tier 1,
in the export spec for weeks, framed as something the pricing analysis needed. It is now the
thing standing between CSI and a Dignity Memorial homepage banner. Same field, same one-line
fix, completely different priority — and Kyri and Alex have no way of knowing that unless the
note says so. **Lead with the business reason, not the field name.** That is the whole reason
this item moves to #1.

**On the mobile item:** stated as CSI's read that it is new work rather than a defect, per
`§9.6`. Pam asked for it, so the justification is a customer request and not a CSI preference,
which is worth saying plainly — it is the first portal requirement in this program that came
from outside CSI.

**On the cremated-remains portal fields:** deliberately specified narrowly (destination, point
of contact) rather than as "cremated-remains support," because the wide version invites a
discovery conversation and the narrow version is probably an afternoon.

**What is not in here:** anything about the revenue-share pool (Donald's, not theirs), the
banner itself, or Pam by name. They get the requirement, not the relationship.

---

## The note

Kyri, Alex,

Short list this week, and the first item has moved to the top for a reason that is not
analytical.

### 1. `shipment_rate_type` — now blocking a customer commitment

We have been asking for this field as a pricing-analysis item. It has become something else.

One of our largest enterprise customers wants to promote cremated-remains shipping to their
network, and they have asked us two questions we cannot answer: how many cremated-remains
shipments we handle a year, and whether a funeral director can get a quote for one in the portal
without calling us.

Both fail on the same column. `shipment_rate_type` is blank on all 6,919 published rate rows,
and contracted rates are all typed `Casket`, so cremated-remains shipments cannot be
distinguished from casketed ones anywhere in our data. We cannot count them, and the portal
cannot price what the rate book cannot tell apart.

**What we are asking for, in order:**

1. The field populated on shipment records, and its distinct values reported so we know what the
   OMS actually stores.
2. Whether published rate rows can carry it too — our read is that the 133 duplicate-key rows
   carrying different prices may be casket and cremated-remains rates that the export has
   flattened. If that is right, this is one fix for three defects rather than three fixes.
3. If the full populate is slow, a one-time count of cremated-remains bookings over the last 12
   months by any means available, so we have a defensible number while the proper fix lands.

**Our read: a defect, not new work** — the field exists and the contracted export fills it. We
could be wrong about why it is empty on the published side, and you will know in a minute what
would take us a week to guess at.

**What it unblocks:** the customer commitment above, portal quoting for cremated remains, the
pricing margin sample (currently 33 of 129 usable lanes), and the rate-table duplicate-key
defect. Four things, one column.

### 2. Portal on a phone

The same customer's feedback, in their words: funeral directors would love it if the portal had
a really good mobile component. Explicitly **not** an app — they are not asking for one and
neither are we. A portal that works properly on a phone.

The reason it matters more here than it sounds: a funeral director taking a call about an
international shipment is very often not at a desk.

**Our read: new work, not a defect.** We are not claiming responsive layout was in scope. We are
flagging it because it came from the customer rather than from us, and we would rather you
classify it than have us guess.

**What it unblocks:** portal adoption at the locations we are about to be asked to onboard,
which is the thing the whole program rests on.

### 3. Two fields on a cremated-remains booking

So a funeral director can enter a cremated-remains shipment end to end in the portal:

- **Destination** where the remains are going, where that is not simply the receiving funeral
  home.
- **Point of contact** at the destination — name and reachable number.

Narrow on purpose. We are not asking for a cremated-remains workflow, just the two fields a
booking needs that a casketed shipment does not.

**Our read: new work**, and small.

### On scope

As always — if any of this is a Change Order rather than something you would simply enable, tell
us and we will treat it as one. We would rather put the ask in front of you and let you classify
it than quietly drop something useful because we guessed wrong about scope.

Thanks both,
Ethan

---

## To add Monday before sending

- [ ] Booking-desk items from Maya, Abe, Sue, Renee, Kim, Susej (`operations`)
- [ ] W49 carry-forward: the 15-day rate-reuse lookup and the automated airline email, with status
- [ ] Any portal ideas from the week's sales conversations (`product`)
- [ ] Re-check whether the W46 and W45 open items are still open
