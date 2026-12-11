# Paid search — reading the console four days before the checkpoint

**Date:** 2026-12-11 · **For:** Ethan
**Source:** Google Ads console screenshots (Overview insight, Recommendations, Insights), 11 Dec
**Against:** `reports/paid-search-verdict-2026-11-25.md` §8, which froze a baseline and set a
**15 December** re-evaluation.
**Confidence:** **High** on the recommendations to decline and why. **Medium** on the spend
arithmetic, which is read off a low-resolution screenshot and should be confirmed in the console.

---

## The short version

1. **The one question this test could answer in 20 days has been answered, and it passed.**
2. **The campaign appears to be underspending by more than half**, which is a finding in its own
   right and nobody has flagged it.
3. **Google's top recommendation is to repeat the exact mistake CSI diagnosed on 3 November.**
4. **One recommendation would have CSI bid against its own partner.** Decline it.

---

## 1. The test passed on its own terms

The 25 November decision set one criterion that 20 days could settle:

> *"Whether cost per lead holds near $34 as budget rises, or inflates as Google reaches for less
> qualified traffic. **This is the one thing 20 days answers cleanly**, and a sharp rise is
> itself a verdict."*

**The console shows CPA $34.08.** The frozen baseline was **$34.37**.

Cost per lead held, to within thirty cents, while the daily budget went up 43%. On the single
measure this checkpoint was designed to read, **the answer is that quality did not degrade when
spend rose.** That argues for running to February on the fuller test rather than cutting.

**It does not say the channel works.** The verdict report was explicit that 20 days cannot
separate a 1-in-14 conversion rate from 1-in-40, and that a real ROAS read needs three to four
months and call tracking. That has not changed.

---

## 2. The thing nobody has flagged: the budget is not being spent

The Insights panel shows **total cost around $1,231 over the 28 days to 10 December**, against
conversions of 36.12 — which is what produces the $34.08 figure.

**That is roughly $44 a day against a $100 a day budget.**

If that reading is right, **CSI is spending less than half of what it authorised**, and the
money is not being withheld by CSI — Google cannot find the inventory to spend it on.

**Check this in the console before acting on it**, because it is read off a screenshot. But if it
holds, it is the most informative number on the page, and it points the same way as everything
else: **the qualified audience for these terms is small.** Otto and Stacy said funeral directors
do not search for this. An auction that cannot absorb $100 a day is consistent with that.

It also means the 15 December checkpoint has less data behind it than planned — roughly 36 leads
rather than the ~58 the verdict projected.

---

## 3. Decline Google's top recommendation

**"Create a Performance Max campaign" (+10.1%), presented as the top recommendation for the
account.**

CSI already ran one. `reports/google-ads-should-we-pull-back.md` §3 found what it produced:

| Channel | Conversions | What they were |
|---|---|---|
| **YouTube** | **368** | **All 368 were "Contact"** |
| Google Search | 23 | 8 Contact, 15 phone call leads |
| Display, Search partners, Discover | 0 | — |

**368 of 446 reported conversions were YouTube "Contact" actions**, and the campaign reported a
**31.59x return on ad spend** that the analysis called fiction. The recommendation then was to
cut roughly 60% of spend, specifically that part.

**Google is now recommending CSI rebuild it.** Decline.

**And this probably explains the −48.57% conversions figure.** If the junk YouTube conversions
have gone, a near-halving of the conversion count is the number getting *more* honest, not the
campaign getting worse. **Worth confirming by channel before anyone treats it as a problem** —
but do not panic at it, and do not let it justify turning PMax back on.

---

## 4. Decline this one for a different reason, and it matters more

**"Remove conflicting negative keywords" (+3%) — the blocked keyword named is
"International Mortuary Shipping."**

**International Mortuary Shipping is on CSI's partner tier** (`CLAUDE.md` standing authority 1,
alongside Bergen, National Mortuary Shipping and Las Rosas). Someone deliberately blocked a
partner's name so CSI would not appear against it.

**That was the right call and it should stand.** Removing it means CSI bidding on a partner's
brand name — a thing that gets noticed, and gets noticed by exactly the people CSI has named a
top priority to work more closely with.

**Related, and worth seeing:** `natlmortuaryshipping.com` appears in the competitor table at
under 10% impression share with 12% overlap. **National Mortuary Shipping is also partner tier.**
CSI is already in auctions against two of its own partners. That is not necessarily wrong — they
compete as well as partner — but it is worth being deliberate about rather than discovering it in
a report.

---

## 5. The competitive picture, read honestly

| | Impression share | Change | Abs. top of page |
|---|---|---|---|
| **CSI** | 44% → **35%** | **−9pp** | 20% |
| **internationalremainsshipping.com** | 28% → 23% | −5pp | **57%** |
| swacargo.com | 22% → 19% | −3pp | 24% |
| natlmortuaryshipping.com | <10% | — | 2% |
| mortuary-shipping.com | <10% | — | 9% |

**Two things stand out.**

**CSI has the largest impression share and the worst position.** 35% share against
internationalremainsshipping.com's 23% — but their absolute top-of-page rate is **57% against
CSI's 20%.** They appear less often and win the top slot nearly three times as often when they
do. That is the shape of a competitor bidding harder on fewer, better-chosen terms. It is also
the firm you named as the benchmark to beat.

**swacargo.com is Southwest Airlines Cargo.** An airline is bidding on these terms at 19–23%
share. Worth knowing when CSI's pitch is that it routes across carriers rather than being one.

**Everyone's share fell.** CSI −9pp, IRS −5pp, Southwest −3pp. When every named advertiser loses
share simultaneously, the usual cause is new entrants or broader matching diluting the auction,
not a CSI-specific problem.

---

## 6. Search demand is up 56% — and that is not necessarily good news

The console reports the "national mortuary shipping" category up **19% month over month** and
**56% year over year**, 10K–100K searches.

**Set that against what the reps said this week.** Otto: funeral directors go to the books, then
a colleague, then the consulate — *"not google."* Stacy: *"we don't really Google it because
there's too much information on the Internet that is incorrect."* Neither has met a funeral home
that has heard of CSI.

**Both can be true, and the reconciliation is the important part: the searches are real, but they
are probably not funeral directors.** The search-term categories in the console support that —
*another state*, *another country*, *transporting*, *shipping ashes internationally*. Those read
like families. A funeral director says **ship out**.

That is consistent with the only hard outcome CSI has: **one new account in nine weeks**, and
three of four matched leads already customers.

**So a growing category here is not automatically CSI's market growing.** It may be consumer
search growing, which is traffic CSI pays for and cannot convert.

---

## 7. What to actually do

**Before 15 December**

1. **Confirm the spend figure.** If the account is running at ~$44/day against a $100 budget,
   that changes what the checkpoint means and it is a two-minute check.
2. **Decompose the −48.57%.** Conversions by channel, this period against last. If YouTube
   Contact actions are what fell, say so in the record so nobody reads it as decline.
3. **Check whether the two priority actions from 25 November were ever applied** — excluding
   existing customers as an audience, and the Tier A negative keywords. The recommendations
   screen still showing keyword conflicts suggests the account has not been touched. If they were
   not applied, **the 15 December number measures the old campaign**, and the checkpoint should be
   read accordingly rather than as a clean test.

**Decline, and record why**

4. Create a Performance Max campaign — already tried, already diagnosed.
5. Remove the "International Mortuary Shipping" negative — partner tier.
6. Opt in to Search Partner Network (+2.8%) — the November analysis showed search partners
   produced **33 clicks, 0 conversions, $101.84**. It has already been tested and failed.
7. Display Expansion (+0.9%) — display produced **33 clicks and 0 conversions**.

**Worth doing, cheap, no downside**

8. **Sitelinks** (+0.9%) and **business logo** — free, improve the ad, no targeting risk.
9. **Lead form ads** (+1.8%) — only if the form captures funeral home name. A lead form that
   returns more anonymous families makes the measurement problem worse, not better.
10. **Remove redundant keywords** (+0.1%) — housekeeping, four terms, no judgment needed.

**The one that is not in Google's list**

11. **Call tracking.** 15 phone leads were unmeasured in November and the number has grown since.
    Google's own call details export would close part of it and only you can pull it. Until phone
    leads are attributable, every ROAS figure for this channel is a partial count — and the
    console will keep recommending ways to spend more against numbers nobody can verify.

---

## 8. The honest summary for 15 December

**Cost per lead held at $34 while budget rose 43%. That is a pass on the only question this
window could answer, and it argues for continuing to February rather than cutting.**

**But the campaign is likely underspending by half, the lead volume is lower than projected, and
the strategic evidence from the field says the people searching these terms are mostly not the
buyer.** None of that is a reason to stop a $100/day test on a $15M business. It is a strong
reason not to scale it, and a stronger reason to put the next marketing dollar into the NFDA
program, where the audience is verified and the buying power is documented.
