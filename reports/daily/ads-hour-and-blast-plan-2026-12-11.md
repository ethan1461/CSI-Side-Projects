# The one-hour Ads session, and the ship-out blast

**Date:** 2026-12-11 · **For:** Ethan
**Companion to:** `reports/paid-search-checkpoint-2026-12-11.md`

---

# PART 1 — The hour, in order

Sixty minutes, five tasks. **Do them in this order** — the first three are measurement and the
last two change the account, and you want to know what you have before you change it.

## 0:00–0:08 · Confirm the spend rate

The thing that may matter most and nobody has checked.

1. **Campaigns** in the left nav.
2. Date range, top right → **Last 28 days**.
3. Make sure the columns include **Cost** and **Conversions**. If not: **Columns → Modify
   columns → Performance → Cost, Conversions → Apply.**
4. Read total **Cost** for the period and divide by 28.

**What you are looking for:** if that number is near $100, the budget is being spent. If it is
near $44, **Google cannot find enough inventory to spend your budget**, and that is a finding
about the size of the audience, not about the campaign's settings.

5. While you are here: **Campaigns → the campaign → Settings → Budget.** Confirm it actually
   says $100/day and that the change from 25 November was saved.

## 0:08–0:18 · Decompose the conversion drop

The −48.57% needs a cause before anyone reacts to it.

1. **Campaigns → select the campaign → Segment** (the icon above the table) → **Conversions →
   Conversion action.**
2. Date range **Last 28 days**, then compare: **date picker → Compare → Previous period.**
3. Read conversions by action type for both periods.

**What you are looking for:** if the fall is in **"Contact"** actions, that is the YouTube junk
leaving and the number is getting more honest. If the fall is in **"Phone call lead"** or form
submissions, that is a real decline and it changes the 15 December read.

4. Also segment by **Network** (Segment → Network) to see Search vs Display vs YouTube
   vs Search partners separately.

**Write the answer down.** This is the number that decides how the checkpoint is interpreted.

## 0:18–0:26 · Check whether the November actions were ever applied

Two things were supposed to happen on 25 November. The recommendations screen suggests neither did.

**Existing-customer exclusion:**
1. **Campaigns → the campaign → Audiences.**
2. Look under **Excluded audience segments.**
3. If there is no customer list excluded, it was never applied.

**Tier A negative keywords:**
1. **Campaigns → Audiences, keywords and content → Search keywords → Negative keywords** tab.
2. Compare against `reports/paid-search-negative-keywords.md`.

**If neither was applied, say so in the 15 December record.** It means the checkpoint measures
the old campaign and the lead-quality question has not actually been tested.

## 0:26–0:34 · The negative keyword decision

**Recommendations → "Remove conflicting negative keywords."**

**My recommendation is to decline it and keep the block.** International Mortuary Shipping is on
CSI's partner tier. Removing the negative means CSI's ads can serve against a partner's brand
name.

**To decline and clear it from the list:**
1. **Recommendations** in the left nav.
2. Find the **"Remove conflicting negative keywords"** card.
3. Click the **three-dot menu** on the card → **Dismiss.**
4. Google will ask why. Choose the closest reason; it does not matter much, but dismissing stops
   it resurfacing weekly.

**If you decide you do want to remove it anyway** — that is your call, not mine — the path is:
**Campaigns → Audiences, keywords and content → Search keywords → Negative keywords →** find
*International Mortuary Shipping* → checkbox → **Remove.** I would talk to Cheryl first, since
the partner relationship is hers as much as anyone's.

**While you are in Recommendations, dismiss these three too**, all already tested and failed:

| Card | Why |
|---|---|
| **Create a Performance Max campaign** | Already run. 368 of 446 conversions were YouTube "Contact" |
| **Opt in to Search Partner Network** | Already tested: 33 clicks, 0 conversions, $101.84 |
| **Use Display Expansion** | Display produced 33 clicks, 0 conversions |

**And apply these two**, which are free and carry no targeting risk:
- **Add sitelinks to your ads**
- **Use business logo in your search ads**
- **Remove redundant keywords** (the four duplicates) — housekeeping

## 0:34–0:60 · Top of page, every time

This is the one you actually care about, so it gets the most time.

### What the numbers are telling you

internationalremainsshipping.com holds **23% impression share with a 57% absolute top-of-page
rate.** CSI holds **35% share with 20%.** They appear in fewer auctions and win the top slot
nearly three times as often when they do.

**That is not a bidding accident. It is a choice.** They are concentrated on fewer terms and
bidding to win them. CSI is spread across more terms and winning position on few.

**You cannot be top of page every time on every term at $100 a day.** Position is bought, and
absolute top is the most expensive slot there is. **But you can be top of page every time on the
terms that matter**, and that is the right version of what you asked for.

### How to do it

**Step 1 — find out which terms are worth winning.**
1. **Campaigns → Audiences, keywords and content → Search keywords.**
2. Add the columns that matter: **Columns → Modify columns → Competitive metrics → Search
   absolute top impression share, Search impression share, Search lost IS (rank), Search lost
   IS (budget) → Apply.**
3. Sort by **Conversions** descending.

**What you are reading:** *lost IS (rank)* is share you lost because your Ad Rank was too low —
fixable with bid and quality. *Lost IS (budget)* is share you lost because the money ran out —
fixable only with budget. **The split between those two tells you whether this is a bidding
problem or a budget problem**, and nobody has looked.

**Step 2 — pick the short list.** The keywords with conversions and high *lost IS (rank)*. Likely
five to fifteen terms, not fifty. These are the ones to own.

**Step 3 — separate them so they can be funded properly.** Move the short list into their own ad
group, or their own campaign. A campaign is cleaner, because it gets its own budget and its own
bid strategy and cannot be starved by the rest.

**Step 4 — set the bid strategy to buy position deliberately.**
1. On that campaign: **Settings → Bidding → Change bid strategy.**
2. Choose **Target impression share.**
3. Set **Where do you want your ads to appear? → Absolute top of results page.**
4. Set **Impression share to target: 65–80%** to start. Not 100% — 100% means bidding whatever it
   takes on every auction, including the worthless ones.
5. **Set a maximum CPC bid limit.** This is the important field and it is easy to skip. Without
   it the strategy has no ceiling. Start around 2× your current average CPC and watch it.

**Step 5 — raise Ad Rank the free way.** Position is bid × quality, and the quality half costs
nothing:
- **Sitelinks, callouts and structured snippets** on every ad — extensions lift Ad Rank directly.
- **Ad relevance:** the ad text should contain the keyword. Check **Search keywords → Quality
  Score** column (add it via Modify columns → Quality Score).
- **Landing page experience:** the term should land on a page about that term. This is where the
  233 repatriation pages become useful — a term about a specific country landing on a page about
  that country is a materially better experience than landing on the homepage.

**Step 6 — watch for a week, then judge.** Target impression share will spend more per click. The
question is whether cost per *lead* holds. If absolute top goes to 60% and cost per lead stays
near $34, it worked. If cost per lead doubles, you bought position from people who were never
going to convert.

**One caution worth stating plainly.** Being top of page every time against a competitor who
wants the same thing is an auction you can both lose — you bid, they bid, and the only certain
winner is Google. **Winning position on the fifteen terms that convert is a strategy. Winning
position on everything is an expense.**

---

# PART 2 — "Save for your next ship-out"

The guide and the blast. The idea is good — and Otto and Stacy's finding is exactly why it works.
They said funeral directors go to the books and to a trusted colleague. **A genuinely useful
reference that lands in the inbox and gets saved is the closest thing to being in the books.**
The name is right too: *save for your next ship-out* uses the words they actually use.

## Reaching everyone — where the addresses are

| Source | Roughly | How to get it |
|---|---|---|
| **HubSpot contacts** | Everything already in the CRM | Native. Build a list |
| **Outlook / 365 mail history** | Everyone who has ever emailed to book | **This is the big one and it is not in HubSpot.** Needs an export of sender addresses from the shared booking inbox |
| **OMS funeral home records** | 2,245 homes carry contact detail in the import file | Already in the repo; a one-time import |
| **NFDA attendee list** | — | See the warning below |
| **ICCFA membership list** | — | See the warning below |

## Three things that could go badly, in order of seriousness

**1. The ICCFA list came with rules, and CSI agreed to them.**

The membership list was supplied on the basis of being *"a member in good dues standing,"* with
an instruction to read and adhere to the rules of use. **Those terms have to be read before that
list is loaded into a marketing send.** Many association lists permit one-time contact and
prohibit bulk commercial email. Breaching them is a membership problem and a relationship
problem, with the association CSI is about to buy advertising from.

**Same question for the NFDA list.** CSI is mid-conversation with Anthony about a 2027 program —
this is a bad week to misuse their member data, and a good week to simply ask him what is
permitted. **Put the question in the Thursday call.**

**2. Deliverability — this is the one that can actually hurt the business.**

Sending a large volume to addresses that have never engaged is how a sending domain gets
throttled or blocklisted. **CSI sends booking confirmations from that same domain.** The downside
of getting this wrong is not a weak campaign; it is flight details not arriving at a funeral home.

**Protect against it:**
- **Send marketing from a subdomain** (for example `mail.cargosalesintl.com`), not the root
  domain, so transactional mail is insulated. HubSpot supports this.
- **Warm up.** Send to the most engaged few hundred first, then widen over two or three weeks.
  Do not send 5,000 on day one from a cold domain.
- **Clean the list first.** Run it through a verification service and drop the invalid addresses.
  Bounce rate is what triggers the problem.

**3. HubSpot will bill for it.** Every contact you email becomes a billable marketing contact.
Worth knowing the number before loading 5,000 records, not after.

## The sequence I would use

1. **Build the guide first.** It is the only part with no downside and it is reusable — the reps
   can hand it out, it can go in the NFDA program, it can be the Bulletin advertorial.
2. **Ask Anthony on Thursday** what NFDA permits, and read the ICCFA terms.
3. **Export the booking inbox senders.** That is CSI's own data, those people have a real
   relationship with CSI, and it is almost certainly the highest-quality list available.
4. **Import, dedupe against HubSpot, verify.**
5. **Send in waves**, most engaged first.
6. **Measure it.** Opens, clicks, and whether any recipient books within 60 days. This is the
   first marketing activity CSI could attribute cleanly — do not waste that.

---

# PART 3 — Change order priority, recorded

Per Ethan, 2026-12-11, replacing the earlier ranking:

| | Item | Note |
|---|---|---|
| **1** | **Mobile-compatible portal** | Unchanged — SCI's explicit request and the onboarding calendar forces it |
| **2** | **Margin recommendation in the system** — agents always shown the highest-margin route | **New, and not previously on any list.** See below |
| **3** | **API integration with other software providers** | |
| **4** | **Rowland Brothers integration and tracking** | Moves down from 2 |

**On the new number two.** This is the highest-value item anyone has added to the engineering
queue, and it is worth saying why. `reports/carrier-selection-lane-evidence.md` already found
real money being left on specific lanes — PHX–ORD and FLL–ORD among them — where the cheaper
carrier was available and not chosen. Vadim's own estimate was *"tens of thousands in profits
yearly."* **That is margin CSI is already entitled to and does not capture, on volume it already
has.** No new customers required.

**One precondition that has to be said:** a margin recommendation engine needs cost data, and
CSI has contracted rates for only four US domestic carriers. **It will work domestically and be
blind internationally** until the carrier-rate work lands. Worth scoping it that way deliberately
rather than discovering it in build.
