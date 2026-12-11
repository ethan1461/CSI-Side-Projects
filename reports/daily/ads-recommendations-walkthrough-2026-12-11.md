# Every Google Ads recommendation on your screen — what to do with each

**Date:** 2026-12-11 · **For:** Ethan
**Source:** Recommendations screen, 11 Dec 2026. Optimization score 68.7%.

---

## Before you start: ignore the optimization score

Google's **68.7%** is not a measure of how well your account performs. It is a measure of how
much of Google's advice you have taken, and most of that advice is to spend more. **Dismissing a
recommendation lowers the score and that is fine.** An account at 68.7% that spends $34 a lead
beats an account at 100% that spends $80.

The score will fall as you work through this. Let it.

---

## APPLY — these four, in this order

### 1. Add sitelinks to your ads · +0.9%

**Free, improves position, no targeting risk.** Sitelinks take up more of the page and raise Ad
Rank directly, which is half of the top-of-page problem.

1. **Recommendations** → find **Add sitelinks to your ads** → **View recommendation**
2. Google will propose sitelinks. **Do not accept its auto-generated text blindly** — read each
   one against our tone rules
3. Suggested sitelinks for CSI: *International ship-outs* · *Our eight gateways* · *Consulate &
   documentation* · *Talk to an agent, 24/7*
4. **Apply**

**Note:** Google wants at least six sitelinks. Four good ones beat six where two are filler.

### 2. Use business logo in your search ads

**Free. Takes two minutes.**

1. **Recommendations** → **Use business logo in your search ads** → **View recommendation**
2. Upload the CSI logo — square format, 1200×1200 ideal, PNG
3. **Apply**

The brand asset is in the repo at `assets/brand/csi-logo-color.webp`; it will need converting to
a square PNG with padding.

### 3. Remove redundant keywords · +0.1%

**Housekeeping. Four duplicates, no judgment needed.**

The four named: *Reliable Funeral Transport* · *Worldwide Mortuary Shipping* · *Global Funeral
Shipping* · *Nationwide Funeral Shipping*

1. **Recommendations** → **Remove redundant keywords** → **View 3 recommendations**
2. Read the list to confirm nothing you care about is in it
3. **Apply all**

### 4. Add dynamic images · +3.1%

**Apply with one check first.** Dynamic images pull imagery from your landing pages into the ad.

**The check:** look at what it would pull. **This is a death-care advertisement.** An
auto-selected image that is cheerful, generic or stock-looking is worse than no image at all,
and we have no control over which it picks once it is on.

1. **Recommendations** → **Add dynamic images** → **View recommendation**
2. **Review the images Google proposes.** If any are wrong in tone, do not apply — add your own
   image assets manually instead via **Ads & assets → Assets → + → Image**
3. If the proposed images are acceptable, **Apply**

---

## DISMISS — these four, and why

**To dismiss any card:** three-dot menu on the card → **Dismiss** → pick the closest reason.
Dismissing stops it resurfacing weekly.

### 5. Create a Performance Max campaign · +10.1% · Google's top recommendation

**Dismiss. You already ran this and it is why the account's numbers were fiction.**

The November analysis found what the PMax campaign produced:

| Channel | Conversions | What they were |
|---|---|---|
| YouTube | **368** | **All 368 were "Contact"** |
| Google Search | 23 | 8 Contact, 15 phone call leads |
| Display / Search partners / Discover | 0 | — |

It reported **31.59x return on ad spend.** The recommendation then was to cut it, and you did.
Google is recommending you rebuild it.

### 6. Remove conflicting negative keywords · +3% · blocked keyword: "International Mortuary Shipping"

**Dismiss. International Mortuary Shipping is on CSI's partner tier.**

Someone deliberately blocked a partner's brand name so your ads would not serve against it.
Removing the negative means bidding on a partner's name — the kind of thing that gets noticed by
exactly the firms you have named a priority to work more closely with.

**If you decide otherwise** — your call, and I would speak to Cheryl first — the path is
**Campaigns → Audiences, keywords and content → Search keywords → Negative keywords** → find the
term → checkbox → **Remove.**

### 7. Opt in to Google Search Partner Network · +2.8%

**Dismiss. Already tested, already failed.** Search partners produced **33 clicks, 0 conversions,
$101.84** in the November data.

### 8. Use Display Expansion · +0.9%

**Dismiss. Same reason.** Display produced **33 clicks, 0 conversions, $3.93.** "Using unspent
budget" is only a benefit if the spending produces something.

---

## DECIDE — these three need a judgment, not a default

### 9. Set a target CPA · +8%

**This is the one genuinely worth thinking about, and I would not apply it this week.**

**What it does:** tells Google to bid toward a cost-per-acquisition you name, rather than
maximizing conversions within budget.

**Why not yet:** your conversion data is still contaminated. If the account is partly counting
YouTube "Contact" actions, a target CPA optimizes toward *those*. **Setting a target on a
polluted signal teaches the system to buy more of the wrong thing.**

**The sequence:** decompose the conversions by action type first (see the hour-by-hour plan).
Once you know the conversion count is clean leads only, come back to this and set the target at
**$35** — at or just above the $34 you are actually achieving, not below it.

1. **Recommendations** → **Set a target CPA** → **View recommendation**
2. **Do not click Apply** — it will use Google's suggested figure
3. Instead: **Campaigns → the campaign → Settings → Bidding → Change bid strategy → Maximize
   conversions → tick "Set a target cost per action" → enter your figure**

### 10. Add lead form ads · +1.8%

**Only if the form captures firm name. Otherwise it makes the measurement problem worse.**

Your central problem is that you cannot tell which leads are funeral directors and which are
families. A Google-hosted lead form that collects name, email and phone and nothing else
**produces more anonymous leads faster.**

1. **Recommendations** → **Add lead form ads** → **View recommendation**
2. In the form builder, **add a required question: "Funeral home name"**
3. Add a second: **"Is this for a ship-out you are arranging?"** with yes/no
4. Set the lead delivery to a destination someone actually monitors
5. **Then** apply

**If you cannot add a required firm-name field, skip it.**

### 11. Turn on AI Max for Search campaigns · +0.5%

**Hold until the position work is done.**

AI Max broadens matching and lets Google find traffic beyond your keywords. **That is the
opposite of what you asked for this week.** You want to concentrate on the terms that convert and
win the top slot on them; AI Max widens the net.

Revisit it once absolute top-of-page is where you want it on the core terms, and only if there is
budget left over.

---

## IGNORE

### 12. Try the new Google Ads mobile app

Not a recommendation about your account. Dismiss it or leave it.

---

## What to expect afterwards

**Your optimization score will drop**, probably into the high 50s or low 60s, because you are
declining the four biggest-scoring cards. That is the correct outcome and worth writing down now
so nobody reads it later as a problem.

**Google will resurface the PMax recommendation.** It is their highest-value product suggestion
and dismissing it is not permanent. When it comes back, the answer is the same and the reason is
in `reports/google-ads-should-we-pull-back.md`.

**The three things that will actually move the needle are not on Google's list:** the
keyword-level lost-impression-share analysis, call tracking, and excluding existing customers as
an audience. Those are in the hour-by-hour plan.
