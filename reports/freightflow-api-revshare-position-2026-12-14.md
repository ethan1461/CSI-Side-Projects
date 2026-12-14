# The API rev-share question — it has already been asked and refused, twice

**NOT LEGAL ADVICE — PREPARED FOR COUNSEL REVIEW**

**Date:** 2026-12-14 · **For:** Ethan, in response to Donald's 14 December note
**Sources:** the "Open threads — getting on the same page" thread (30 Nov – 4 Dec),
`reports/freightflow-agreement-review.md` (2026-11-02),
`reports/freightflow-agreement-gaps.md` (2026-11-10)

---

## The answer first

**Donald is bracing for a claim that has already been made, already been refused, and is weaker
than he thinks — because Kyri conceded the key point in writing.**

Donald's 14 December note says:

> *"I'm going to guess that Kyri is going to say that any new funeral homes that come to us thru
> this type of integration count as NEW funeral homes that he has brought to the company and thus
> he gets a rev share on that also... I think both you and I need to look at the contract on this
> and get comfortable on what the contract says."*

He does not need to guess. **Kyri put his position in writing on 30 November and it is narrower
than Donald fears.**

---

## 1. Kyri conceded that the contract excludes API bookings

Kyri's own words, "Open threads," 30 November, item 3:

> *"As we had concluded last year, bookings made via API by potential integration partners were
> **explicitly left out of the profit sharing clause of the contract**. Before we start building
> with Gather and Passare, can we draft up a **lightweight addendum** to our agreement that
> extends FreightFlow's 30% share on subscription profits to booking profits that come through
> those integrations, since they wouldn't happen without our work?"*

**This is the single most useful sentence in the thread.** Kyri is not claiming an existing
entitlement. He is stating that the contract excludes API bookings and asking CSI to create a new
one by amendment. That is a request CSI can simply decline, and declining it changes nothing
about the existing agreement.

**It also means the worry about "new funeral homes he brought in" has not been raised by Kyri at
all.** The ask on the table is about booking profit through integrations, not about an
origination credit for new accounts. If that broader claim ever comes, Kyri's own 30 November
characterization is the first thing to put in front of him.

## 2. Both Donald and Ethan have already refused it

**Donald, 30 November**, in red caps on Kyri's item 3:

> *"NOT GOING TO AMMEND THE CONTRACT UNTIL WE MORE FULLY UNDERSTAND WHAT THIS MEANS AND WHY FFS
> SHOULD GET A CUT OF THIS."*

**Ethan, 2 December**, item 3 — a complete and correct statement of the position:

> *"the 30% in the contract is a share of subscription profit, and we are not charging funeral
> homes on a subscription basis — so there is nothing of that kind for it to apply to. More to
> the point, FreightFlow already participates in business that comes through the portal.
> Extending that to a share of booking profit on the same bookings would be double-dipping for
> the same thing. So, no profit sharing on API booking, but we'll gladly pay for the change order
> required to build the integrations."*

**Kyri, 3 December**, did not accept it and reframed:

> *"Our thinking is that API bookings count as revenue from new business, so we believe they
> should be treated the same as revenue from other new sources like we had considered (i.e.
> subscriptions)."*

**Donald, 4 December**, pushed back on the economics and asked the right question — what
incremental revenue is there that FreightFlow is not already sharing in?

**Kyri, 4 December**, moved it to a live call and introduced a new element:

> *"Alex's subcontractor relationship with FreightFlow entitles him to a percentage of the revenue
> from CSI contracts, and he is a huge component of what makes these projects possible, so I'd
> like him to also be included in our discussion."*

**The pattern worth naming:** a written refusal, a reframing, a second written refusal, then a
request to move to a call. Each round restates the ask in different language rather than engaging
the reason it was refused. **CSI's position should stay in writing.**

---

## 3. What the contract actually says

From `reports/freightflow-agreement-review.md`, read against the PDF on 2026-11-02 and
spot-checked 2026-11-10.

**The 30% is on subscription fees only.** Ex. C §6 — if CSI charges funeral homes subscription
fees for OMS features, Developer receives 30% of subscription fees received, net of costs
directly attributable to those features. **CSI charges no subscription fees. There is nothing for
this clause to operate on.** Ethan's 2 December statement is correct.

**The revenue share is on portal-originated shipments.** Ex. C §5.1(c), p.41 — "Shipment Revenue"
is revenue CSI invoices for services a customer *"initiated directly … through the Frontend
System for CSI Clients"*, at 1.5% on the first $500,000 rising to 3.5% above $2,000,000. Anything
*"originated exclusively by email, phone, text or in any other manner other than through the OMS"*
is excluded.

**The one genuine ambiguity, and it is the hook Kyri would use.** That definition contains two
tests that pull in different directions for an API booking:

- The **inclusion** test is the *"Frontend System for CSI Clients"* — the customer-facing portal.
  A booking entered in Gather, Passare or SCI's own system and passed to CSI by API is **not**
  initiated through that frontend.
- The **exclusion** test is *"other than through the OMS."* An API booking arguably does pass
  *through the OMS*, just not through its customer-facing front end.

**Plain reading favors CSI** — the inclusion test is the operative one and an API booking fails
it. But the exclusion wording is loose enough to argue, and **this is exactly where counsel should
close the language** if CSI ever does build these integrations. Kyri's 30 November concession is
CSI's strongest asset here and it should be preserved in the record.

**On Alex.** CSI's counterparty is **FreightFlow Software LLC**, not Alex Ellison. How FreightFlow
compensates its subcontractor is FreightFlow's internal arrangement and not a CSI cost driver.
Donald's P.S. of 4 December states this correctly:

> *"our deal is with Freightflow and not Alex."*

**Caveat on all of the above:** the copy reviewed was **unsigned** — blank Effective Date and blank
signature blocks — and the repo does not hold the executed agreement, the Change Orders, the
acceptance notices, or the **17 February 2026 assignment**. `data/raw/` is empty in this session,
so I could not re-read the PDF today; the clause citations come from the two prior reviews that
did read it. **Before relying on any of this in a negotiation, Ethan and Donald should confirm the
clauses against the executed copy** — which is precisely what Donald proposed.

---

## 4. The collision Donald's note creates, and it is live today

**Ethan's email to Pam, Lauren and Julian is still an unsent draft** (verified 2026-12-14 — the
Outlook item shows `isDraft: true`). It contains this open question:

> *"Do you want us to build this into the SCI system natively? We can offer software engineering
> contracting to build out internal views in the SCI system and communicate with Cargo Sales via
> API to create bookings and receive tracking information and quotes."*

**That is the exact work Donald wants back-burnered**, and sending it would do three things he has
just objected to:

1. **Invite SCI to ask for the integration** before the internal rev-share question is settled —
   creating external expectation against an unresolved internal position.
2. **Put Kyri and Alex in front of a partner.** Donald: *"I am extremely uncomfortable with them
   speaking to potential partners when they are not CSI employees."* Ethan already agreed with
   this on 3 December: *"I don't disagree that we should be limiting their contact with funeral
   homes and partners on our behalf."*
3. **Commit CSI to engineering capacity it has not scoped** — the FreightFlow question I flagged
   on this line in the previous review, now with a second reason behind it.

**Recommendation: replace that one bullet before sending. Two options, both ready to paste.**

**Option A — keep the door open, commit nothing (recommended):**

> - **Would you want this to live natively in the SCI system down the road?**
>   - Worth knowing your view, but we would not take it on in the near term. Starting in our
>     portal gets this running fastest, and a deeper systems integration is a bigger conversation
>     we would rather have once the service is proven.

**Option B — drop the bullet entirely** and let the existing "Where do you envision this living?"
question carry it. Cleanest, and SCI loses nothing — they can still raise it.

**Nothing else in the Pam email needs to change.** The portal-based flows are unaffected; they run
on what is already built.

---

## 5. Donald's other four items

**Ortiz and Bacon exclusion — agreed, but ask for the rule rather than the list.** On 2 December
Ethan recorded: *"Donald is setting a revenue threshold so we exclude the larger shippers from
this and handle them properly rather than by a templated email. He will send the criteria."* Two
names is a partial delivery of that. **A named-account list does not scale and breaks silently** —
every future campaign then depends on someone remembering two names. Ask Donald for the revenue
threshold he had in mind; `revops-crm` can then build the suppression as a rule in HubSpot that
holds for the portal emails, the Save For Your Next Ship-Out blast, and everything after.

**Open question for Ethan:** Donald said *"portal sign-up emails."* Does the exclusion also cover
the Save For Your Next Ship-Out guide blast? That is a content piece rather than a portal ask, so
the reasoning may not transfer — but it should be his call, not an assumption.

**Key-person risk — agreed, and it is already documented.**
`reports/freightflow-agreement-gaps.md` Gap 3 is this exact problem: **no source-code escrow of
any kind** (the word does not appear in the agreement), no standing export right during the term,
and hosting, the production database, the GitHub organization and airline API credentials not
addressed as items CSI owns or controls. Donald's mid-2027 timeline is reasonable for the
succession conversation, but **two pieces of it should not wait that long**: confirming whether
the §4.3(b) source upload to a CSI-controlled repository actually happened, and whether what is
there still builds. Those are cheap to check and they are the difference between a hard transition
and an impossible one.

**Security guidance — agreed, and CSI knows where it is exposed.** Gap 2 of the same report: the
only data-protection obligation on Developer is §12.2, "comply with applicable data privacy and
security laws." No security standard, no breach-notification duty, no data-location or
sub-processor term, no audit right over Developer, no backup or disaster-recovery duty — and
§15.2 expressly disclaims that the work product will "be secure." Liability is capped at the
amount paid to Developer in the preceding twelve months, with **no carve-out for data breach**.
The system holds decedent and family data (`CLAUDE.md §7.2`). **When Donald's feelers come back,
that report is the brief to hand whoever he finds** — it is a specific list of what is missing,
not a general request for help.

**The cost of the program during the FreightFlow term.** Nothing to add; Donald's read that CSI
bites the bullet and tests adoption on smaller accounts first is consistent with the exclusion
above.

---

## What I recommend happens next

| # | Action | Owner | When |
|---|---|---|---|
| 1 | Replace or drop the API bullet in the Pam draft | Ethan | Before sending |
| 2 | Send Donald the paper trail — he is preparing for a fight already had | Ethan | Today |
| 3 | Ask Donald for the revenue threshold, not the name list | Ethan | This week |
| 4 | Confirm whether the §4.3(b) source upload happened and still builds | Ethan / Kyri | Before mid-2027 — cheap now |
| 5 | Hold CSI's position on API rev share **in writing**, not on a call | Ethan, Donald | Ongoing |
| 6 | Counsel closes the Ex. C §5.1(c) inclusion/exclusion ambiguity | Counsel | Before any integration is built |

**One point of disagreement with Donald, stated once.** He proposes to *"discourage them from
having these conversations"* with integration partners. Agreed on who holds the relationship. But
"back burner the whole API thing" and "Kyri does not represent CSI to partners" are two different
decisions, and only the second needs to be made now. Gather, Passare and a native SCI integration
may still be the right distribution strategy; what should not happen is CSI's contractor
negotiating them. **Separate the channel question from the representation question** — otherwise a
governance problem quietly kills a growth channel, and in six months nobody remembers it was a
governance decision.
