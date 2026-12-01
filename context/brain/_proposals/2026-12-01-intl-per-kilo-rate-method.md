---
proposed_by: pm-orchestrator
date: 2026-12-01
target_file: context/brain/company-facts.md
type: add
status: open
---

# Record how international per-kilo rates are actually quoted, and correct the belief that the published international rates are unused

## Current text (if any)

Nothing in the brain describes the international quoting method. `CLAUDE.md` §4.3 records
that cost is unknown for 15 carriers covering 6,441 lanes, which remains true as a
*system* statement but is misleading as a *business* statement — the desk does establish
carrier cost on every quote, just not in a queryable field.

## Proposed text

> ### How international per-kilo rates are quoted
>
> Confirmed by Kim Soto (Bookings Director) 2026-11-30, with the 200 kg practice confirmed
> by Ethan the same day. Applies to the per-kilo carriers — IAG, Emirates, and others
> priced per kilo rather than at a flat rate.
>
> 1. Review shipment details, determine carrier and routing.
> 2. Check previous shipments on that lane. **If one falls within the last 15 days, that
>    rate is reused as the cost reference.**
> 3. If older than 15 days, or no history exists, email the airline for current pricing.
>    There is no fixed turnaround; it depends on the airline.
> 4. Add the profit figure and quote the customer.
>
> **The profit add-on is a flat dollar amount, not a percentage: $500 standard, with
> Cheryl asking for $600 where the shipment and pricing allow.**
>
> **The 200 kg weight break.** International ship-outs are quoted on a 200 kg basis.
> The customer pays as though the shipment weighs 200 kg and CSI absorbs any overage above
> it. Kim reports typical actual weight is around 175 kg and that the break works in CSI's
> favor. `[UNRESOLVED]` — it is not yet established whether the 175-to-200 kg gain is
> ordinary rate-break arithmetic (both sides transact on 200 kg, CSI's cost falls) or a
> spread between what the customer is charged and what the carrier is paid. The two have
> materially different margin implications. **Do not model either until confirmed.**
>
> **Carrier cost sources:** previous shipment history, contracts, or direct confirmation
> from the airline.
>
> ### The published international rates are partner reference pricing, not dead data
>
> Kim Soto, 2026-11-30: published rates "are generally used for clients who require both
> Published and Discounted pricing out of Bergen." The published number is the reference
> tier against which a partner's discount is quoted.
>
> **This supersedes the reading that nobody uses them.** Vadim Shapiro reported on
> 2026-11-30 that he did not know where those rates came from and did not believe anyone
> used them. Both statements can be true — he may not know their provenance — but the rows
> have a live commercial function and **must not be cleaned up or deleted.** Doing so would
> break partner quoting.
>
> Open risk: nobody has confirmed whether those published rates are maintained. A drifted
> published rate produces a wrong discount for a partner account, silently.
>
> ### No carrier relationship at IAG or Emirates
>
> Kim Soto, 2026-11-30: "We do not currently have one specific designated contact at IAG
> or Emirates." Those two carriers are 6,117 of the 6,919 published lanes. This is a
> procurement gap, not a data gap. Plan:
> `reports/carrier-relationship-p0-iag-emirates-2026-12-01.md`.

## Evidence

- Kim Soto email, 2026-11-30 20:07, thread "How we're actually calculating the per-kilo
  international rates" — quoted verbatim in the report below.
- `reports/intl-rate-method-kim-soto-2026-11-30.md` — full findings with provenance.
- `reports/carrier-relationship-p0-iag-emirates-2026-12-01.md` — carrier-side research.
- Vadim Shapiro email, 2026-11-30 15:29, thread "RE: Quick questions" — the superseded
  reading, recorded so the conflict is visible rather than silently overwritten.

## Why another agent would act differently

Three ways, each of which has nearly happened already:

1. **pricing-strategist or data-analyst would have recommended cleaning up the 6,117
   published international rate rows as stale data.** That would have broken partner
   quoting for Bergen. The brain currently contains nothing that would stop it.
2. **Any agent computing international margin would have no idea the add-on is flat.**
   A flat add-on behaves completely differently from a percentage under a cost change, and
   the difference decides whether procurement work produces margin or price competitiveness.
3. **finance or corpdev reading `CLAUDE.md` §4.3 would conclude carrier cost does not
   exist.** It does exist — on every booking — it is simply not queryable. That is a
   system capability request, not a missing fact, and the distinction changes who gets
   asked.
