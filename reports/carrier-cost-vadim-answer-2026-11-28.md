# There is no carrier cost to find — Vadim's answer

**Date:** 2026-11-28 · **Source:** Vadim Shapiro (COO), replying to Ethan's question of
2026-11-25 · **Changes:** `CLAUDE.md` §4.3, `reports/carrier-margin-resolved.md`

---

## The answer

**`CLAUDE.md` §4.3 has been framing this wrong. It records cost as "unknown" for 15
carriers covering 6,441 lanes, as though the data exists and CSI cannot reach it. It does
not exist.**

Vadim, verbatim:

> "As far as i know we dont have set buy rates with either. We get quotes on a case by case
> basis. Emirates we had contract rates in 2025 but after Trump started war with Iran they
> changed them and i dont have new rates with them. IAG i dont know if we ever had set
> rates. We would get them on case by case basis."

**So for 88% of the lane book there is no contracted buy rate to retrieve.** Every
international shipment on those carriers is quoted individually. That is a different
problem from a missing export, and it has a different answer: margin on those lanes can
only ever be computed **per shipment from the actual invoice**, never from a rate card.

## The part that needs attention

> "Additionally, i dont know where published rates in system even came from for those
> airlines (they are not on rate sheet and never have been)."

**CSI is quoting customers from 6,117 published rates whose origin nobody can identify.**
5,565 IAG lanes and 552 Emirates lanes, every row populated, and the COO says they have
never been on the rate sheet.

This is not an accounting curiosity. Those numbers are what a funeral director is charged.
They may be correct, stale, or invented years ago by someone who has left. **Nobody
currently at CSI can say which**, and that is worth more attention than the missing cost
side. Three things follow:

1. **Provenance.** Who loaded them, when, and from what. Kyri or Alex may be able to date
   the rows from the database; the OMS may hold a `created_at` or a source reference.
2. **Accuracy.** Pick ten IAG lanes, compare the published rate to what the desk actually
   quoted on a recent case-by-case basis. If they diverge materially, CSI is mispricing a
   lot of its international book in one direction or the other.
3. **This is `pricing-strategist` work, not a data cleanup.** `§7.6` — no agent changes a
   live rate; this produces a finding and Ethan and Donald decide.

## The audit scope, which also explains an earlier finding

> "As far as airline audits, those are currently only being done for SW, AA, UA and DL as
> those are the airlines we get the excel format we need to do the audit."

**This explains `csi_airline_invoice_lines` exactly.** Round 2 found carrier cost present
only for 2026 and only for Delta, American, Southwest, United and Volaris — 1,261 of 9,991
bookings. That is not a partial rollout waiting to extend. **It is the complete set of
carriers that send an auditable file**, and it will not grow until another carrier changes
its invoice format or CSI builds a parser for theirs.

## What changes

| Document | Change |
|---|---|
| `CLAUDE.md` §4.3 | "Cost unknown for 15 carriers" → **no contracted cost exists** for them; pricing is case-by-case. A `/brain-propose` item |
| `reports/carrier-margin-resolved.md` | Its ~35% domestic / ~41% international figures are rate-card margin on the four US majors. **The international figure cannot be extended to IAG or Emirates**, because there is no card to compute it from |
| `TASK-0018` (international carrier cost from rate sheets) | **Should be closed, not unblocked.** It waits for rate sheets that do not exist |
| Lane profitability generally | Only answerable on the four audited carriers, or per shipment from invoices |

## What this does not change

**The business is not broken by this.** Case-by-case quoting is normal for international
air freight on thin, irregular lanes, and CSI's margin comes from the spread it negotiates
per case plus secondary services. What is missing is the *ability to see* that margin in
aggregate — which matters for pricing decisions and for any buyer's diligence, not for
whether the shipments make money.

## Open, and who holds it

| Question | Owner |
|---|---|
| Where did the 6,117 published IAG and Emirates rates come from? | Kyri or Alex, from the database |
| Do they match what the desk actually quotes today? | Vadim and the booking directors; ten-lane spot check |
| Should Emirates contract rates be renegotiated? They lapsed in 2025 | Vadim and Cheryl — a carrier relationship question |
| Is per-shipment invoice capture worth building for the non-audited carriers? | `product`, for the Monday engineering note. **Low priority** — it only pays if the volume justifies a parser per carrier format |
