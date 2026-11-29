---
proposed_by: corpdev
date: 2026-11-29
target_file: context/brain/initiatives/acquisitions.md
type: correct
status: open
---

# Three reframes to the acquisitions initiative, all ruled by Ethan on 2026-11-29

## Current text (if any)

> `initiatives/acquisitions.md` carries gateway trade-service and ship-out preparation
> centres as target lane 3, and the partner tier (National Mortuary Shipping, Bergen,
> International Mortuary Shipping, Las Rosas) as names excluded from screening.
> `reports/ai-rollup-screen-and-platform-control.md` §B.4 ranks gateway trade services
> **above every named target** in the acquisition pipeline.

## Proposed text

> **1. Gateway trade services and document bureaus are not an acquisition lane. They are
> a build-or-insource lane.** Ethan, 2026-11-29: *"This shouldn't be an acquisition
> target, this should be something we aim to bring in house or do ourselves in more
> places."* Three rounds of public research found no nameable company, and CSI's desk
> already performs the work daily. Sized at `[ESTIMATE]` $109K/yr of earnings for
> documentation-as-a-service (setup $180K, ~2-year payback) and $63K/yr for gateway
> handling (setup $250K, ~4-year payback), against $622K/yr available simply from
> charging properly for consular work CSI already performs at cost
> (`data/derived/build-case-value.csv`). The Kim Soto / Susej Roffe questionnaire remains
> the first action, but it is now a sourcing exercise for an insourcing decision, not a
> target hunt.
>
> **2. The partner tier is not an exclusion list. It is the deepening list.** Ethan,
> 2026-11-29: *"Its more so the fact that we should look to see how we can do more
> business with each of them."* Doubling partner-routed volume (793 of 10,943 bookings in
> 2026) is worth `[ESTIMATE]` ~$235K/yr of gross profit at no purchase price; going from
> 123 to 300 SCI locations is worth ~$690K/yr. Both exceed the annual return from either
> top acquisition candidate. **Whether an operator like National Mortuary Shipping would
> ever sell is genuinely unclear and should not be asserted either way** (Ethan's second
> comment). Any such conversation is Cheryl's and Ethan's alone and starts from the
> commercial relationship, not from a screen.
>
> **3. The "AI-native disintermediation" gate is withdrawn.** Ethan, 2026-11-29: *"I also
> don't know how much I believe it considering part of our goal is to become a more
> AI-native workflow."* He is right that it is in tension with CSI's own direction. The
> replacement is a scored question, not a gate: *what does the customer pay this company
> for, and could software reproduce it?* A target whose work can be automated passes,
> because CSI captures that gain rather than losing to it. What fails is a target with
> neither a defensible commercial position nor work worth automating.
>
> **4. Antitrust is not a screening criterion.** Ethan, 2026-11-29: *"Kill this."* It
> moves to the counsel-review step: competitive overlap, certification transfer, and the
> Cuba corridor, all before any approach. `CLAUDE.md` §7.5 is unchanged.

## Evidence

- `reports/acquisition-dossier-2026-11-29.md` pages 3, 6, 7 and 13
- `data/derived/build-case-value.csv`, `data/derived/target-scorecard.csv`
  (`scripts/target_valuation_model.py`, 44 tests)
- `reports/adjacent-lane-sizing.md` and `data/derived/adjacent-lane-sizing.csv` for the
  pool sizes
- `reports/sci-footprint-strategy-2026-12.md` for the SCI estate figures
- `reports/customer-cohort-analysis.md` for partner-routed volume
- Ethan's four comments, relayed 2026-11-29

## Why another agent would act differently

`gtm-strategist` and `operations` would treat gateway trade services as an operational
build with a hiring constraint rather than waiting on a target that does not exist, and
`sales-lead` and `pricing-strategist` would treat the partner tier as a volume
opportunity to size rather than a set of names to leave alone. Any agent still applying
the withdrawn AI-native gate or the antitrust gate would screen out targets on criteria
Ethan has removed.
