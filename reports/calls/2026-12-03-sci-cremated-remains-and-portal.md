# SCI call, 3 December 2026 — cremated remains campaign and portal expansion

**Record and analysis** · **Author:** Ethan Silvey (notes) + this session (analysis) · **Date:** 2026-12-04
**Attendees (CSI side):** Ethan Silvey. **SCI side:** Pam and team.
**Status:** Internal. The one-pager this call asks for is staged at
`reports/pending-approval/sci-cremated-remains-one-pager.md` and needs Ethan's approval before
it goes to Pam (`CLAUDE.md §7.1` — outbound, names SCI).

---

## The headline

SCI wants to put a banner on the Dignity Memorial homepage offering cremated-remains shipping
to a family's doorstep, powered by CSI. That is the best distribution event in this
relationship's history and it should be pursued hard.

**Three things have to be settled before it ships, and two of them are CSI's own data.**

1. **CSI cannot count its own cremated-remains volume.** SCI asked for the number. It does not
   exist. The field that would produce it has been requested and not delivered.
2. **"Door-to-door" is a national claim CSI can keep in three cities.** Pickup runs at MIA,
   IAH and LAX. A Dignity homepage banner is the most public surface CSI will ever appear on.
3. **Domestically the competitor is a USPS box, not Eagle's Wings.** Internationally it is
   nobody. That asymmetry should decide how the one-pager is written.

None of these is a reason to slow down. All three are reasons to write the one-pager
carefully, and the third is an argument for a *stronger* pitch than the one in the notes.

---

## 1. What SCI asked for

**The end goal.** A banner on the Dignity Memorial homepage: families can have cremated remains
shipped directly to their door. All shipping needs, cremated and casketed. The hand-held last
mile can be done by local funeral directors.

**The product thinking.** SCI runs a "Signature dedication" today — cremated remains presented
at the funeral home with urns on a pedestal, lights and music, and the family comes to collect.
It is a good experience and it ends at the funeral home's door. With CSI they want the next
version: a white-glove experience that reaches the family's home, and ideally a matching
experience at the destination, not only in the origin city.

**Two facts SCI stated that CSI should keep.** SCI has never promoted cremated-remains shipping
through the CSI program. And the cremated remains CSI already moves travel either in an urn or
in a sealed bag inside a box, so long as the box will hold up.

**The deliverable.** A CSI one-pager Pam can forward to SCI's internal corporate communications
team, covering: cremated-remains shipping highlights; international support (paperwork,
consulate); book, manage and track in one place; door-to-door delivery; no booking fee;
everything in the portal; real-time quotes without a phone call.

**The second ask.** Pam wants more locations on the portal and wants CSI to tell her how many to
turn on. She also said funeral directors would love a strong mobile experience — not an app, but
a portal that works properly on a phone.

---

## 2. The number SCI asked for does not exist

SCI asked how many cremated remains CSI moves a year. **CSI cannot answer this today, and
nothing in the repo can be used to estimate it** (`§7.3` — no fabricated numbers).

The reason is a single empty column. `shipment_rate_type` is blank on all 6,919 published rate
rows, and every contracted rate is typed `Casket`
(`reports/carrier-margin-resolved.md`, defect 2). Casket and cremated-remains shipments cannot
be told apart anywhere in CSI's data. The monthly analytics export is aggregate only and carries
no shipment type at all.

**This field was already requested.** It is item 14 in `reports/oms-export-spec.md`, marked
Tier 1, defined as *"Casket, Cremated Remains, and any other value the OMS uses."* It has not
been delivered. It has been sitting in the queue as an analyst's request.

**It is now a customer request from CSI's largest enterprise relationship,** and it should be
re-ranked accordingly on Monday's engineering ask. The ask is narrow: populate one enum on
shipment records, and report its distinct values.

> **[RESOLVED 2026-12-11 — Kyri and Alex confirmed the portal CAN quote a cremains shipment
> today.]** My claim that it could not was an inference from the blank `shipment_rate_type`
> column, stated as fact across several documents, and it was wrong. The rate-book defect is
> real and still matters for margin analysis and for telling cremains from casketed in
> reporting — but it does not stop the portal quoting. **The item drops off the blocker list**
> and SCI's real-time-quote bullet is deliverable. The text below is left in place so the
> error is visible rather than quietly removed.

> **[CORRECTION 2026-12-10 — this claim is an inference, not a verified fact.]**
> What is verified is narrower: `shipment_rate_type` is blank on all 6,919 published rate rows
> and contracted rates are all typed `Casket` (`reports/carrier-margin-resolved.md`). That the
> **portal** therefore cannot quote cremated remains was my inference and nobody has tested it.
> Three things could make it wrong: the portal may price on lane and chargeable weight without
> reading commodity type at all; Donald confirmed the booking flow does capture shipment type as
> a required field; and Alex wrote on 25 Nov *"I don't see why we couldn't quote"* on domestic
> lanes given chargeable weight. Worse, **whether the portal does instant quoting at all is
> itself an open question** — brain open-question 10 and
> `reports/sci-footprint-strategy-2026-12.md` both record that which pilot features are live is
> unconfirmed. **Verify before repeating: log into the portal and attempt one cremated-remains
> quote.** Two minutes settles it.

**The consequence nobody has drawn yet.** SCI wants funeral directors to get a real-time quote
for a cremated-remains shipment in the portal, without calling. **The portal cannot price a
shipment type the rate book cannot distinguish.** If cremated remains and caskets share one
untyped rate row, a portal quote for cremated remains is either a casket price or a guess.
This is not a reporting inconvenience — it is a blocker on the specific capability SCI is
asking to advertise on their homepage.

**The cheap version, if the full field is slow:** a one-time count of cremated-remains bookings
for the last 12 months, however the desk can identify them — a rate sheet column, a booking
note, Kim's or Susej's recollection sampled against records. One number, labeled `[ESTIMATE]`
with its method, is enough for a one-pager. Zero is not.

---

## 3. "Door-to-door" is the claim to get right

`context/brain/company-facts.md` is explicit: pickup runs at **MIA, IAH and LAX** only, ORD in
progress, and *"never publish a flat 'eight gateways' claim that implies pickup everywhere."*

A Dignity Memorial homepage banner is the widest possible audience for exactly that claim. If a
family in Phoenix reads "we will ship to your door" and the honest answer is "to the airport,
then your local Dignity location brings it," CSI has made SCI's marketing team promise something
CSI does not operate.

**The notes already contain the fix.** SCI said the hand-held element can be done by local
funeral directors. So the real offer is a **joint** one: CSI runs the transport and the
documentation, the SCI location completes the last mile and the presentation. That is a better
story than a courier drop anyway — it keeps a funeral professional in the room when a family
receives their loved one, which is what the Signature dedication is for in the first place.

Written that way the claim is true everywhere, it extends the service SCI already sells, and it
gives the destination location a role — which is the thing SCI said they wanted and currently
have no way to deliver.

**Recommendation:** the one-pager says "to the family's door, with your local Dignity location
completing the final hand-off." It does not say CSI delivers to doorsteps nationwide. If Ethan
wants the stronger phrasing, the precondition is a named courier solution for the other five
gateways, costed, before the banner goes live — not after.

---

## 4. The competitive picture, and why it argues for leading with international

This is the part worth reading twice, because the notes lead with the domestic doorstep and the
evidence says international is the stronger half.

**Domestic.** USPS is the only parcel carrier that accepts cremated remains; FedEx and UPS
refuse them. Domestic shipments must go Priority Mail Express, and since 1 March 2025 USPS
requires its own `BOX-CRE` packaging
([USPS Pub 139](https://about.usps.com/publications/pub139/pub139_v05_revision_012025_tech_002.htm),
[Federal Register, Feb 2025](https://www.govinfo.gov/content/pkg/FR-2025-02-19/html/2025-02544.htm)).
A funeral home can already put cremated remains on a family's doorstep themselves for the price
of an Express box. **CSI's domestic advantage on cremated remains is therefore not the
transport.** It is the wrapper: tracking a family can see, a named agent who answers, chain of
custody, and the booking sitting in the same system as everything else the location ships. That
is a real offer. It is not a price offer, and the one-pager should not imply it is.

**International.** The picture inverts completely. Priority Mail Express International is not
accepted by every destination, the customs declaration must name the contents, consulate rules
differ by country, documents often need certified translation, and some countries impose
structural requirements — Germany requires a licensed cemetery to receive the remains and a
licensed funeral director to send them
([CANA](https://www.cremationassociation.org/transport.html),
[NFDA](https://nfda.org/resources/operations-management/shipping-remains/international-shipping-information)).
There is no universal standard. **This is precisely what CSI does and precisely what a postal
service cannot do for a family.** It is also where CSI's margin is higher (~41% international
vs ~35% domestic, `reports/carrier-margin-resolved.md`, rate-card basis).

**So the one-pager should lead international and treat domestic as the volume tail,** not the
other way round. The sentence that sells this to SCI's communications team is not "we ship
cremated remains" — a box does that. It is **"a family in Miami can send their mother home to
Manila, and you can tell them exactly what it takes before they ask."**

A second-order benefit: international cremated-remains shipping is the one category where
rising cremation rates *help* CSI instead of eroding it (`CLAUDE.md §2`, structural headwind).
If a cremation-majority market still wants remains repatriated, CSI's addressable volume moves
from caskets to urns rather than disappearing. **This campaign is a hedge against CSI's single
largest structural risk,** and that belongs in how Cheryl and Donald hear about it.

---

## 5. Portal expansion — the answer to Pam's question

Pam asked CSI to tell her how many locations to turn on. Here is a defensible answer rather
than a number picked to sound ambitious.

**CSI has shipped for 248 SCI locations. 138 of them shipped in 2026, for 1,053 bookings**
(`data/derived/sci-location-trajectory.csv`, 2026 to the export cut). Volume is heavily
concentrated:

| Turn on the top… | Bookings covered | Share of 2026 SCI volume |
|---|---|---|
| 4 locations | 398 | 37.8% |
| **10 locations** | **594** | **56.4%** |
| **20 locations** | **733** | **69.6%** |
| 30 locations | 820 | 77.9% |
| 50 locations | 930 | 88.3% |
| all 138 | 1,053 | 100% |

**The pilot never touched the big locations.** The four pilot homes — Palm Downtown, Palm South
Jones, Hines Rinaldi and the Lincoln Heights record — rank 9th, 18th, 17th and outside the top
20. The three largest SCI locations by 2026 volume are **Borthwick Mortuary** (HI, 129),
**Riverside-Stanetsky** (FL, 123) and **Riverside Gordon** (FL, 85), and none of them is on the
portal. The pilot proved the portal works on mid-tier volume. It has not been tried where the
volume actually is.

**Recommendation: ask Pam for the top 20, and name them.** It covers 69.6% of SCI volume, it is
a small enough number that SCI can actually drive adoption location by location, and it is
specific — a named list is a different conversation from "more locations." CSI should also offer
the trainings and webinars Ethan already floated, scheduled against that list.

**What CSI should *not* do** is ask for all 138. Adoption at a location that ships twice a year
is not worth a training slot, and a long list invites SCI to do the prioritizing with worse
information than CSI has.

**One thing to check first** (`reports/sci-portal-pilot-evidence.md §3`): every portal-initiated
dollar carries a 1.5–3.5% revenue share payable to the software developer under the FreightFlow
agreement. Moving 70% of SCI volume into the portal moves that volume into the revenue-share
pool. This is not an argument against doing it — the channel is worth more than the share — but
**Donald should see the arithmetic before CSI asks for 20 locations,** not after.

---

## 6. Mobile

Pam's note that funeral directors want a strong mobile experience is the cheapest high-value
item in this call. A funeral director is rarely at a desk. It does not need an app; it needs the
portal to work on a phone.

This goes on Monday's engineering ask as a new item, stated as CSI's read that it is new work
rather than a defect, with Pam's request as the justification. It is the first portal requirement
in this program that came from the customer rather than from CSI.

---

## 7. Action items and owners

| # | Action | Owner | Needs |
|---|---|---|---|
| 1 | One-pager for Pam → SCI corporate communications | Ethan | Approval; a cremated-remains volume number or a decision to ship without one |
| 2 | Decide the door-to-door wording (joint hand-off vs. courier) | Ethan | §3 above |
| 3 | Populate `shipment_rate_type`; report distinct values | Kyri / Alex | Monday ask, re-ranked to the top |
| 4 | How does the desk price a cremated-remains shipment today? | Kim / Susej | One email. Blocks portal quoting |
| 5 | Portal mobile experience | Kyri / Alex | Monday ask, new item |
| 6 | Name the top 20 SCI locations for activation; offer trainings | Ethan → Pam | List is in `sci-location-trajectory.csv` |
| 7 | Revenue-share impact of moving SCI volume into the portal | Donald | §5 above |
| 8 | Portal fields for a cremated-remains booking (destination, point of contact) | Product → Kyri / Alex | Monday ask |

---

## 8. Confidence

**High** — the location concentration numbers, the pickup-coverage constraint, the empty
`shipment_rate_type` field, the revenue-share mechanic. All traceable to files named above.

**High** — that USPS is the only parcel carrier accepting cremated remains domestically, and the
international documentation picture. Sourced to USPS, CANA and NFDA, linked in §4.

**Medium** — that CSI has no price advantage on domestic cremated remains. It follows from USPS
Express pricing against air cargo, but CSI's actual cremated-remains cost and price are both
unknown, which is the same gap as §2. Settling item 3 settles this too.

**Unknown** — CSI's cremated-remains volume, revenue and margin. All three blocked on item 3.
