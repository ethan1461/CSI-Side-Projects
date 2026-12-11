# Call prep — Kyri and Alex on the SCI cremains program and the portal

**Date:** 2026-12-11 · **For:** Ethan

---

## Open with this, because it is the one that is already promised

**The one-pager going to Pam says this, in writing:**

> *"One record, visible throughout, so a location is never calling to ask where something is."*
>
> *"The Miami location, the Seattle location and Cargo Sales are all looking at the same
> record."*

**That requires two different Dignity locations to see the same shipment — one that created it
and one that did not.** The receiving location has to know it is coming, when it lands, and
that it is theirs to complete.

**Nobody has asked whether the portal can do that.** It is the single biggest product
implication of this program and it is already in a document a partner is about to read.

**The ask:** can a shipment be visible to a second location that did not book it? If not, what
would it take? Until that exists, the Seattle location finds out by phone, and the sentence
above is not true.

---

## The five asks, in order

### 1. Can the portal quote a cremains shipment today? Yes or no.

**Thirty seconds of their time and it settles something I have been treating as a blocker.**

I have been saying the portal cannot price cremated remains, because `shipment_rate_type` is
blank across the published rate book. **That was my inference and I have not verified it.** The
portal may price on lane and chargeable weight without reading commodity type at all.

Ask them to try one. If it quotes, the item drops down the priority list and I will correct the
record. If it does not, it stays where it is.

### 2. Two fields on a cremains booking

- **Destination** — and specifically, **can it be a residential address?** Today the portal
  presumably expects a funeral home. The whole point of this program is delivery to a family's
  home, so a booking has to be able to carry one.
- **Point of contact at the destination** — a name and a reachable number.

Small, and they said as much. Worth confirming they are still small now that the destination may
be a house rather than a business.

### 3. Mobile is now the number one change order

The priority order, revised:

| | | |
|---|---|---|
| **1** | **Mobile-compatible portal** | SCI's explicit ask, and the onboarding calendar forces the timing |
| **2** | **Margin recommendation at carrier selection** | **New — see below** |
| **3** | **API integration with other software providers** | |
| **4** | **Rowland Brothers integration and tracking** | Was 2 |

**On the new number two, because it is new to them.** The ask is that when an agent is choosing a
carrier, the system shows which option carries the best margin. `carrier-selection-lane-evidence.md`
already found cheaper carriers available and not chosen on specific lanes — PHX–ORD and FLL–ORD
among them — with Vadim estimating *"tens of thousands in profits yearly."*

**That is margin CSI is already entitled to, on volume it already has.** No new customers
required, which makes it the highest-return item on the list.

**One precondition to state up front rather than discover in build:** CSI holds contracted cost
data for four US domestic carriers only. **It will work domestically and be blind
internationally** until the carrier-rate work lands. Scope it that way deliberately.

### 4. Who put the ashes rates in the system?

**Vadim cannot account for them.** His words: *"I don't know what rates for ashes you have put in
system or where you would have gotten them… I definitely did not give you any of these rates."*
And separately: *"I did not see any rates in there for United at all."*

**There are rates live in the OMS that the COO does not recognize, and someone is quoting from
them.** This is not an accusation — it is a provenance question and it needs an answer before a
cremains program scales on top of it.

### 5. The confirmation-email signup link — where is it?

One sentence under the flight details in the shipment confirmation, with a portal signup link.
Three conditions, all stated before: **suppress for partner-routed customers** (National
Mortuary, Bergen, International Mortuary), **suppress for firms already on the portal**, and
**instrument it** so clicks and signups can be counted.

**Why it matters more than it sounds:** CSI confirms roughly 11,000 shipments a year. It is the
cheapest adoption lever in the business and it reaches the person who books at the moment they
have just had a good experience.

---

## Talking points — the why, if they ask

**What the program is.** SCI puts a banner on the Dignity Memorial homepage offering families
door-to-door delivery of cremated remains. **Domestically it is a joint service:** CSI flies it,
a Dignity location at the destination completes the last mile and hands it to the family in
person. **Internationally CSI handles it end to end**, case by case.

**Why the portal is central rather than incidental.** The thing that makes this different from a
parcel service is that a funeral professional is present at both ends and nobody loses sight of
the shipment in between. **That promise is a software promise.** If the two locations cannot see
the same record, the service is a phone tree with better marketing.

**The timing pressure.** SCI wants locations onboarded at five a week. Every location brought on
before mobile exists is a firm whose directors try the portal once from a phone and go back to
calling. **We only get one first impression per location.**

**The scale risk, honestly.** Vadim's read on volume if this works: *"we would be stretched paper
thin with current staff."* That is a desk problem rather than a platform problem, but it is a
reason the portal needs to absorb load rather than add steps.

---

## Two things to raise that are not asks

**The training cap.** The FreightFlow agreement caps Training Services at **five hours a month
or fifty a year**. Between the agent walkthrough and hosting training for five SCI locations a
week, that budget gets spent early. **Decide on this call whether Kyri and Alex run those
sessions or whether they train CSI once and CSI runs them.** Better decided now than discovered
in March.

**The revenue share, for Donald rather than for them.** A portal *signup* link means bookings
that follow are portal-originated and carry the developer revenue share of 1.5–3.5%. Unlike the
tracking-only link discussed in November, this one does create a share. It is still worth doing —
the channel is worth more than the share — but it should be a decision rather than an accrual
surprise.

---

## What a good outcome looks like

1. A yes or no on whether the portal quotes cremains today.
2. A view on two-location visibility, even if it is only *"that is a change order and here is
   roughly what size."*
3. Agreement that mobile is first, and a rough date.
4. An answer, or a commitment to find one, on where the ashes rates came from.
5. The training decision made.

**What does not need to happen on this call:** scoping the margin engine properly, or settling
the Rowland integration. Those are Monday's list.
