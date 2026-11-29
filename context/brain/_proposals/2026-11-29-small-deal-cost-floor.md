---
proposed_by: corpdev
date: 2026-11-29
target_file: context/brain/learnings-and-principles.md
type: add
status: open
---

# Below roughly $700K of purchase price, a deal's fixed costs eat a third to a half of it

## Current text (if any)

> none — this is an addition.

## Proposed text

> **Small acquisitions are expensive per dollar, and the cost floor decides the pipeline
> shape.** Legal, quality-of-earnings and tax work on a transaction of CSI's likely size
> runs roughly **$125,000 whether the price is $400,000 or $1.5M** `[ASSUMPTION — lower-
> middle-market convention; no CSI quote exists]`. Add integration cost and the fixed
> component dominates small deals:
>
> | Purchase price | Deal costs as a share of price |
> |---:|---:|
> | ~$377K | **49%** |
> | ~$540K | **34%** |
> | ~$699K | **30%** |
> | ~$1.36M | **17%** |
> | ~$1.45M | **18%** |
>
> Three consequences: **one deal of $1.5M beats three of $500K**; below roughly $700K a
> deal has to be exceptional to be worth doing at all; and **a thin pipeline is not a
> reason to buy something small.**
>
> **The related finding: these deals are worth doing because of the overhead CSI can
> remove, not the volume it can buy.** Carrier re-rating and back-office elimination are
> about 80% of identified synergy, and the back-office piece (~$120K–$140K a year) is
> roughly the whole economic gain. Strip it out — because the owner is retained, as the
> only observed precedent in this niche did (Starmark / AMA Containers, Apr 2024) — and
> both leading candidates fall to break-even. **Excluding overhead elimination, a
> 1,000-shipment acquisition at a fair price creates about $16,000 of value**
> (`data/derived/target-valuation-unit-card.csv`).
>
> **Also: never defer purchase price against the target's future profit.** CSI intends to
> run acquired volume on its own systems and carrier rates, so a profit-based earnout
> pays the seller for CSI's own work, or produces an argument about whose margin it was in
> an industry small enough that the argument would be public. Defer against revenue or
> against named customers retained instead.

## Evidence

- `reports/acquisition-dossier-2026-11-29.md` page 10
- `data/derived/target-valuation-summary.csv` (`deal_costs_pct_of_price`,
  `headroom_at_target_price`) and `data/derived/target-valuation-unit-card.csv`
- `scripts/target_valuation_model.py`, 44 tests, including
  `test_fixed_deal_costs_are_material_on_a_small_deal` and
  `test_economic_cost_excludes_holdback_and_working_capital`
- Starmark / AMA Containers founder-consultant structure:
  [Funeral Director Daily](https://funeraldirectordaily.com/starmark-acquires-ama-containers/)

## Why another assistant would act differently

Any agent ranking targets by strategic fit alone would put a small, high-fit candidate
ahead of a larger one, when the arithmetic says a sub-$700K deal is likely to destroy
value. `finance` would model cost to acquire as price plus everything, when the retention
holdback is deferred price and working capital is a recoverable asset — counting either as
a cost overstates it and changes whether a deal clears its own costs.
