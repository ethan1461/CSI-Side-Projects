---
proposed_by: corpdev
date: 2026-11-30
target_file: context/brain/accounts-and-pipeline.md
type: add
status: open
---

# 483 accounts send CSI 1.5 shipments a year, and nobody has asked whether that is all they have

## Current text (if any)

> none — this is an addition.

## Proposed text

> **A funeral home that ships with CSI twice a year is not necessarily a small customer. It
> may be a customer CSI has barely won.** From `data/derived/base-decay-by-size-band.csv`
> (2026, annualized):
>
> | Accounts shipping | Accounts | Bookings a year | Average each |
> |---|---:|---:|---:|
> | 1–4 times a year | **483** | 719 | **1.5** |
> | 5–19 times a year | 192 | 1,628 | **8.5** |
> | 20–99 times a year | 86 | 3,096 | 36 |
> | 100+ times a year | 16 | 3,575 | 223 |
>
> **CSI does not know which of the 483 are genuinely small homes and which are sending a
> competitor the rest of their volume.** That question has never been asked. Sized
> `[ESTIMATE]` at $1,347 revenue per shipment and 19.2% earnings margin:
>
> | If CSI wins | Bookings | Revenue | Earnings a year |
> |---|---:|---:|---:|
> | One more shipment a year from each | +483 | $0.65M | **$125K** |
> | Half of them up to 4 a year | +606 | $0.82M | **$157K** |
> | All of them up to the 5–19 band average | +3,376 | $4.55M | **$874K** |
>
> **The top of that range exceeds the combined return from every acquisition candidate in
> `reports/acquisition-dossier-2026-11-29.md`, and it needs no purchase price, no legal
> process and nobody to want to sell.** The assumption that these accounts have volume to
> give is unverified and cuts both ways.
>
> **How to resolve it, and it is free:** add one question to the sales call script —
> *what share of this home's shipments do we get?* — and check whether booking records show
> a home's shipments clustering in a way that suggests CSI gets overflow rather than first
> call. No system change required.
>
> **Where this came from.** Ethan named a company as an acquisition target; CRM records
> showed it is a current CSI customer in the 2-to-4-booking tier. The disqualification was
> correct and the instinct behind it was more valuable than the target would have been.

## Evidence

- `data/derived/base-decay-by-size-band.csv` (bands, accounts, 2026 annualized bookings)
- `reports/acquisition-dossier-2026-11-29.md`, section *A target class we have not been
  counting*
- `data/derived/annual-totals.csv` for revenue per shipment; `reports/the-25m-gap.md` for
  the 19.2% earnings margin
- `reports/fy27-owner-assignment-log-final.csv` for the tiering of the account that
  prompted it

## Why another agent would act differently

`sales-lead` would add a share-of-wallet question to the call script and re-rank the
483-account tail above net-new prospecting, instead of treating low-volume accounts as low
value. `gtm-strategist` would treat the tail as a segmentation question rather than a
long tail to ignore. `data-analyst` would have a concrete, cheap analysis to run against
data already held. And `corpdev` would stop screening customers as acquisition targets —
the class is a sales opportunity, not a pipeline entry.
