# Ethan's reply to Donald — the API rev share, and his four other items

**Status:** DRAFT. Internal, names Kyri and Alex → drafted freely under `CLAUDE.md §7.1`
standing authority 7. **Ethan sends.**
**Date:** 2026-12-14 · **Backing analysis:** `reports/freightflow-api-revshare-position-2026-12-14.md`

Cheryl has also replied in this thread (14 Dec, 16:18): *"Given all that has gone down with Kyri
I think we need to tread very lightly with him. He has ulterior motives which we all know and I
also do not want him double dipping."* She is aligned with Donald, so this reply effectively
answers both.

---

## The draft

> **Subject:** Re: A few action items & updates
>
> Donald,
>
> Taking these in turn.
>
> **On the API rev share — you don't have to guess at this one. He's already told us.**
>
> Kyri's own words from the 30 November thread:
>
> *"As we had concluded last year, bookings made via API by potential integration partners were
> explicitly left out of the profit sharing clause of the contract. Before we start building with
> Gather and Passare, can we draft up a lightweight addendum to our agreement that extends
> FreightFlow's 30% share on subscription profits to booking profits that come through those
> integrations…"*
>
> So he is not claiming he already has this. He is telling us the contract **excludes** it and
> asking us to add it. That is a request we can decline, and declining changes nothing about the
> agreement we have.
>
> It also means the thing you are bracing for — a claim that funeral homes arriving via
> integration count as new business he brought in — **hasn't been made.** And if it ever is, his
> 30 November sentence is the first thing I'd put back in front of him.
>
> We have also both already said no. You on 30 November, me on 2 December: the 30% is on
> subscription fees, we don't charge subscription fees, so there is nothing for it to attach to —
> and FreightFlow already shares in portal bookings, so adding a share of booking profit on the
> same bookings is the double-dip. He came back on 3 December reframing it as "revenue from new
> business," you pushed back on 4 December, and he moved it to a call. **Three rounds, the same
> ask in different words each time, and no engagement with why we said no.**
>
> My view: we keep this in writing. Every time it moves to a call it comes back reworded.
>
> **On looking at the contract — agreed, and here is what it says.**
>
> From the review we did in November:
>
> - The **30% is on subscription fees only** (Ex. C §6). No subscription fees, no clause.
> - The **revenue share** is on shipments a customer *"initiated directly through the Frontend
>   System for CSI Clients"* — the customer-facing portal (Ex. C §5.1(c)). A booking entered in
>   Gather or Passare or SCI's own system and passed to us by API is **not** that.
>
> One honest caveat, because it is the gap he would push on. That same definition also excludes
> anything originated *"other than through the OMS"* — and an API booking arguably does go through
> the OMS, just not its customer-facing front end. Plain reading still favors us, but it is loose
> enough to argue, and **counsel should tighten it before we ever build one of these.**
>
> Also worth noting: the copy we reviewed was **unsigned** — blank effective date, blank signature
> blocks — and we don't have the executed version, the change orders, or the February assignment
> in one place. Worth us fixing that regardless of this issue.
>
> **On Alex.** Our contract is with FreightFlow, not Alex. How FreightFlow pays its subcontractor
> is FreightFlow's business and not a CSI cost. Your P.S. had this exactly right.
>
> **On keeping the big customers out — agreed, with one ask.** Can you send me the revenue
> threshold rather than the names? Two named accounts works this week and then breaks the first
> time someone builds a list without remembering them. A threshold we can set once in HubSpot and
> it holds for the portal emails and everything after. Also — does this cover just the portal
> sign-up emails, or the ship-out guide we're putting together too? Happy either way, just want to
> know which.
>
> **On a system world without Kyri and Alex — agreed, and we should start sooner than mid-2027 on
> two pieces of it.** The November review found there is **no source-code escrow in the
> agreement at all** — the word doesn't appear. What we have instead is a one-time condition that
> source for the initial deliverables be uploaded to a repository under CSI's control. **Nobody
> has confirmed that actually happened, or that what's there still builds.** That is cheap to
> check now and it is the whole difference between a hard transition and an impossible one. The
> broader succession conversation can take your timeline.
>
> **On security — agreed, and we already know where we're exposed.** Same review: the only
> obligation on them is "comply with applicable data privacy and security laws." No security
> standard, no breach notification, no audit right over them, no backup or DR duty — and the
> warranty section expressly disclaims that the product will "be secure." Liability is capped at
> what we've paid them in the trailing twelve months with no carve-out for a data breach, on a
> system holding decedent and family data. When your feelers come back, I'll send whoever you find
> that report rather than a vague ask — it's a specific list of what's missing.
>
> **One place I'd push back slightly.** I agree Kyri shouldn't be representing CSI to partners,
> and I said as much on 3 December. But "he doesn't represent us" and "the whole API thing goes on
> the back burner" are two different decisions, and only the first needs making now. Gather,
> Passare and a native SCI integration might still be the right distribution play. What shouldn't
> happen is our contractor negotiating them. I'd keep the channel open and take the conversations
> myself.
>
> Last thing — the SCI email I was about to send had a question in it offering to build the
> integration into their system. **Pulling that before it goes**, for exactly the reasons above.
>
> Ethan

---

## Notes for Ethan before sending

**Length.** This is long for Donald. If you want it shorter, the two sections that can go are
"On the contract — here is what it says" (he can read the report) and the security paragraph
(he already agrees). **Do not cut the Kyri quote** — it is the whole point of the reply.

**The quote is load-bearing, so it should be exact.** It is from Kyri's 30 November email,
"Open threads — getting on the same page," item 3. Worth forwarding him that email alongside this
rather than only quoting it, so he has the original.

**What this reply does not do.** It does not propose what CSI says to Kyri next. The three-round
pattern suggests the next move is a short written note closing the matter rather than attending a
fourth discussion — but that is a call for you and Donald, and the two of you may want counsel's
read on the Ex. C §5.1(c) wording first.

**One thing to decide separately.** Donald asked you on 3 December for a signed copy of the
confidentiality agreement Kyri signed, for the file. If that is still outstanding it belongs in
this reply as a one-liner; if it went already, ignore this.
