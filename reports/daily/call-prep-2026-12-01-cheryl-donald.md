# Call prep — Cheryl and Donald, 1 December 2026

**Agenda:** prospect outreach · API integration and profit share · flight notifications ·
legal · plans for Otto and Stacy
**Updated** after Kim Soto's rate reply, counsel's quote, Phoebe Garcia's testimonial, and
**Stacy's Year One Action Plan**, which arrived 30 November at 22:58 and is the most
substantial new input on this agenda.

---

## 1. Prospect outreach

### Context

Kyri raised this on 30 November: the daily prospect emails are going out, nobody has been
assigned to actually contact those funeral homes, and he wants it resolved before more
work goes in. Donald's answer was that outreach comes from CSI, and that a portal email
needs to be in solid shape first.

Underneath that sit two things Kyri cannot see. CSI's CRM is still not trustworthy —
`CLAUDE.md` names it as an active cost, with two new salespeople going to market against
it. And there is no way at present to tell whether a prospect email produced anything: no
source field, no distinct link, no attribution from email to signup to booking.

### The decision

Who owns outreach, and whether sending scales before attribution exists.

### Your position

Don't scale outreach you can't read. One source field or a distinct link first. The
instrumentation-before-spend rule is the one CSI has already paid for breaking once — a
year of marketing budget that cannot be accounted for.

### The trap

**This item and item 5 are the same conversation.** Taken separately, you will assign
outreach here and then discover in item 5 that there is no bandwidth for it. Merge them.

If the answer is "have Otto and Stacy call the list," note that the list comes out of the
CRM that isn't clean yet. Handing two new hires a dirty list burns the only 90 days in
which you find out whether they can sell.

---

## 2. API integration and profit sharing — spend the most time here

### Context

Gather and Passare are the practice-management systems funeral homes already work in all
day. The proposal is to embed CSI's booking flow inside them, so a director books from a
tab they already have open rather than coming to CSI's portal.

FreightFlow's existing contract gives them **30% of subscription profit**. Kyri now wants
an addendum extending that 30% to **booking profit** on anything arriving through those
integrations, on the grounds that the bookings would not exist without their work. The
contract deliberately excluded API bookings from profit sharing when it was written last
year.

Donald's reply was that he does not know what "bookings made via API" means and will not
amend until he does — which is the right instinct and the reason to give him the number
below rather than the principle.

### The number nobody has given Donald

International quoting is carrier cost plus a **flat $500, target $600** — confirmed by Kim
Soto on 30 November. So 30% of booking profit is **$150–180 per shipment, in perpetuity.**

| Integration-originated shipments/yr | Annual cost to CSI |
|---|---|
| 100 | $15K–18K |
| 500 | $75K–90K |
| 1,000 | $150K–180K |

`[ESTIMATE]` — the per-shipment figure is arithmetic from Kim's confirmed add-on. The
volumes are scenarios, not forecasts. That nobody can forecast them is itself the argument.

### Two lines that answer Donald's objection

- **30% of subscription profit is a share of software** — near-zero marginal cost, no
  liability, no staffing. **30% of booking profit is a share of a freight business** that
  CSI prices, operates, and carries the liability for. Same percentage, different thing.
- Because the add-on is **flat**, this is not a share of upside. It is a **fixed
  per-shipment toll on an already-fixed margin** — it takes the same $150 whether the
  shipment nets $500 or loses money.

### Your position

Either they build at their cost and share the upside, or CSI pays a change order and
there is no booking share. **Not both.** And the fair test is incrementality: a home
already shipping with CSI that switches to booking through Gather has created nothing, it
has changed channel. CSI cannot currently tell the two apart.

### Where to land

Change order now so the build is not blocked, instrument it, revisit on real data, and
credit the change order against a share if the economics support one later.

### The trap

**Do not agree to a percentage on this call.** A change order is one-time; a percentage
runs forever. "We need to run the economics against our real margins before I can give you
a number" is a complete and honest answer, and it is true.

---

## 3. Flight notification emails

### Context

The portal can now send delay and cancellation notifications to funeral homes. Kyri asked
whether to switch it on, and whether homes should be able to add family email addresses so
families get the updates too.

Donald said delays are good, flagged that he had not realized cancellations were included,
and set two conditions: that the notification reaches the right person at the home — not
just whoever is on the account record — and that Cheryl signs off. He also asked why the
funeral home cannot simply forward to the family.

### The decision

Cheryl's sign-off to switch delay notifications on.

### Your position

Delays go now, to whoever actually made the booking — which means capturing that person at
booking time rather than relying on the account contact. That is a field, not a policy.

**No family addresses, and Donald's conclusion is right for a better reason than the one
he gave.** It is not that the home can forward it. It is that the director owns the
relationship with that family, and a delay notice arriving from a logistics company before
the director has had a chance to frame it makes their job harder, not easier. CSI would be
stepping into a conversation that is not its own.

**Cancellations are a phone call.** The email is the record, not the notification. Write
it as "we have seen this, your agent is already working on options and will call you" —
not a system alert that leaves a director staring at a screen with nothing to tell a
family.

### The trap

If Cheryl is uneasy about automated customer email, that instinct is correct and your
position already answers it: delays only, booker only, cancellations human. Three minutes.

---

## 4. Legal

### Context

The portal cannot accept document uploads until CSI has a Privacy Policy and Terms of
Service. The documents in question carry information about living people — next of kin,
informants, funeral home staff, per counsel — and they move onward from CSI to airlines,
consulates, notaries, translators and receiving homes, across many US states and a set of
countries that each have their own rules. CSI has neither document today.

You and Donald met Matthew Glick and Greg Testa on 23 November. Their proposal arrived
yesterday. Donald already told Kyri that CSI had met counsel and was awaiting the quote.

### The ask

Approve **up to $8,600**, prepaid.

| Work | Hours | Rate | Range |
|---|---|---|---|
| Privacy Policy — Greg Testa | 5.5–9 | $625/hr | $3,438–$5,625 |
| Terms of Service — Matthew Glick | 4.5–6 | $495/hr | $2,228–$2,970 |
| **Total** | **10–15** | | **$5,665–$8,595** |

**Say the ceiling out loud: $9,375.** The split of hours between the two attorneys is not
fixed in the proposal, so if more lands at Greg's rate the total exceeds $8,595. Approving
$8,600 and receiving a $9,000 invoice is an avoidable conversation.

### What Donald will ask

- *Why not cheaper?* Matt is already holding $495 against a $535 standard rate.
- *What if we don't?* No document upload. The portal stays a quoting and tracking tool,
  and Kyri stays blocked.
- *What's the risk?* Scope could widen on the jurisdictional review. The hedge is that the
  review call and jurisdictional analysis are the first 2–4 hours, roughly $1,250–$2,500,
  and Matt commits to flagging before going further. **Phase one alone is a valid
  approval.**

### The connection to tomorrow

Cheryl is in the SCI meeting tomorrow saying document upload is *"deliberately not live,
pending the privacy review — judgment, not delay."* **That line is not true until she
approves this.** Get it signed off on this call, not tomorrow morning.

---

## 5. Otto and Stacy — read Stacy's plan before this item

### Context

Stacy sent her **Year One Action Plan** on 30 November at 22:58, to you, Donald and
Cheryl. It is detailed, specific and account-level. Territory is settled: Otto Midwest,
Stacy West, Northeast and South split per `data/derived/rep-hitlist-northeast-south.csv`.

**Her plan is good, and it independently arrives at the right strategy.** Her second
objective is reconnecting with homes that booked once or have gone dormant, worked one
account at a time to learn how each handles ship-outs today and what would bring the
business back. That is exactly the 483-account play, reached without being told.

| Accounts shipping | Accounts | Avg/yr |
|---|---|---|
| 1–4 times | **483** | **1.5** |
| 5–19 times | 192 | **8.5** |

Sized `[ESTIMATE]`: one more shipment from each of the 483 is **$125K earnings**; all of
them to the 5–19 band average is **$874K** — more than the combined return from every
acquisition candidate in the dossier, with no purchase price and nobody needing to sell.

She has already found a live example: at Heritage Mortuary, Larnique Mickens recalls using
CSI once, was not sure why they never booked again, and reported no problem with the
shipment. That is the 483 question in one sentence.

### Four things in her plan that need a decision today

1. **The $750,000 benchmark came from Donald.** She is planning against it, using CSI's
   California average of $1,000 per shipment — 750 new shipments, about 63 a month. Worth
   testing in the room: that is roughly 7% of CSI's total annual volume from one rep in
   year one. And **revenue is not margin** — at CSI's rates $750K of revenue is roughly
   $260–300K of gross margin, before cost to serve. If the number is a stretch goal, say
   so now rather than at her first review.
2. **Northeast coverage.** She does not know whether her Northeast assignment is whole
   states or the specific accounts in HubSpot, and plans to ask Donald in **early 2027**.
   The answer already exists — it is account-level, per the rep hitlist. Settle it in one
   sentence today rather than leaving her guessing for a month.
3. **Legacy Funeral Group.** She has a warm advocate at Bunker's in Las Vegas, researched
   Legacy's locations at Donald's request, and is holding for approval before contacting
   Legacy corporate. Legacy is headquartered in **Otto's Texas territory**, so this needs
   both an approval and a coordination rule.
4. **Trade show budget.** Her calendar is concrete: ICCFA DEAD Talks 26–28 January in Las
   Vegas (no airfare or hotel), UFDA 7–8 April, ICCFA Experience 14–16 April in Denver
   (whole team), WSFDA 19–23 July, NFDA 26–29 September in Fort Lauderdale (whole team).
   Utah, California, Nevada and Arizona state shows are hers. **That is a Donald
   conversation and it is better had now than in March.**

### The blocker in her plan that connects to everything else

**"Check CSI's booking history" appears roughly a dozen times in her plan, and she cannot
do it.** Every target account she lists is gated on knowing whether and how that home has
shipped with CSI before.

That is the booking-level export — top of the engineering ask since week 45, still not
built. It has been framed as an analyst's request. **It is actually a new rep's daily
tool**, and that is a better argument to make to Kyri and Alex than any version sent so
far.

### Two smaller notes

- **Her plan says she is awaiting Phoebe's video for the SCI meeting.** That is a day out
  of date: Phoebe could not record one and sent a written testimonial instead, which Stacy
  forwarded last night. It is now slide 12 of the SCI deck. Worth telling her it landed
  and was used — she chased it and it mattered.
- **She asks whether CSI can use the testimonial in marketing.** Phoebe's permission was
  "share it with whomever," which covers the SCI meeting. Public marketing use is a
  separate and more public thing, and it needs your explicit approval under `§7.1`. Decide
  it, then tell Stacy either way.

### One thing to keep an eye on, not raise with her

Her targeting prioritizes funeral homes serving Hispanic, Jewish, Asian and Muslim
communities. **As targeting that is correct and smart** — it is where demand for
international repatriation actually sits. It must never cross into pricing. `CLAUDE.md`
§7.6 draws that line explicitly, and nothing in her plan comes near it. Flagged only so
that nobody downstream turns a demand signal into a pricing input.

---

## Cross-cutting

**Items 1 and 5 are one conversation.** Outreach ownership, Stacy's bandwidth, the dirty
CRM and the missing booking export are the same problem wearing four hats.

**Approve the legal spend on this call** so tomorrow's SCI line is true.

**Do not commit to a percentage on item 3.** Everything else can be decided today.
