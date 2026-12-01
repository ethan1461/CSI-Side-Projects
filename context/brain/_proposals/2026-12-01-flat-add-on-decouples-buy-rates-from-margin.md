---
proposed_by: pm-orchestrator
date: 2026-12-01
target_file: context/brain/learnings-and-principles.md
type: add
status: open
---

# Under a flat profit add-on, better carrier rates do not produce margin — they produce a lower customer price

## Current text (if any)

None. `CLAUDE.md` §2 states that CSI "has a working pricing lever it has not deliberately
pulled" without saying what the lever is or how it interacts with carrier cost.

## Proposed text

> ### Cheaper carrier rates do not raise margin while the add-on stays flat
>
> International per-kilo quoting is **carrier cost plus a flat $500–600**
> (see `company-facts.md`). The arithmetic of that is easy to miss and it has caught the
> team out once already:
>
> **If the add-on sits on top of cost, a carrier rate that falls $200 produces a quote
> $200 cheaper to the funeral home and leaves CSI earning exactly the same $500.**
>
> So procurement work and pricing work are **coupled decisions, and only one of them is a
> carrier conversation:**
>
> | Contract rates deliver | Conditional on |
> |---|---|
> | Better win rate, lower price to the home | nothing — follows from cost alone |
> | Faster quotes, no waiting on an airline inbox | nothing |
> | No longer absorbing cost rises inside the 15-day reuse window | nothing |
> | **More margin per shipment** | **CSI also changing how it prices** — holding the sell price and keeping the spread, or moving off a flat add-on |
>
> **This does not make carrier negotiation less valuable.** Lower prices buy volume, and
> `CLAUDE.md` §2 identifies volume as the binding constraint — 2026 growth is yield-led
> at +1.3% bookings. Handing the benefit to customers may well be the right strategic
> choice. The principle is that it must be **a choice made by Ethan, Cheryl and Donald,
> not a default that happens because nobody did the arithmetic.**
>
> **The general form, which applies beyond this case:** whenever cost and price are linked
> by a fixed markup, cost reduction is a competitiveness lever, not a margin lever. Any
> agent proposing a cost-reduction program must say which of the two it is claiming.

## Evidence

- Kim Soto email, 2026-11-30: the method is carrier cost plus a flat $500, target $600.
- `reports/carrier-relationship-p0-iag-emirates-2026-12-01.md` — where this was first
  worked through, with the table above.
- `CLAUDE.md` §2 — 2026 revenue +4.4% on bookings +1.3%; volume is the constraint.

## Why another agent would act differently

**This has already nearly caused a wrong recommendation.** The carrier-relationship work
was framed as "probably the largest margin opportunity" and endorsed as a P0 on that
basis. Under the current pricing method it is not a margin opportunity at all unless
pricing changes alongside. An agent — or a principal — walking into a carrier negotiation
expecting the savings to land in margin would have been wrong, and would have found out
after the fact.

Any of pricing-strategist, finance, operations or corpdev could repeat the error, since
each of them reasons about cost reduction routinely and none has anything in the brain
that flags the coupling.
