# T3.1 AI and search visibility baseline: December 2026

**Owner:** market-intel (RES) · **Run date:** 2026-12-10 · **Card:** DOSSIER T3.1 (due Dec 18) · **Feeds:** TASK-0014 (AI-citation row of the brand baseline)
**Data:** [`ai-baseline-2026-12.csv`](ai-baseline-2026-12.csv) (20 questions × 4 engines = 80 rows)

## Headline

**CSI's own site (cargosalesintl.com) appeared in 0 of 20 question searches.** `[VERIFIED: WebSearch, 2026-12-10]`

- CSI-authored content showed up **indirectly in 2 of 20**: Cheryl's June 2025 *Southern Funeral Director* byline ranked 12th (Q10, domestic airline shipping) and 16th (Q15, "air shipping service for funeral homes").
- **No competitor does better.** Eagle's Wings Air, Inman, ILS and International Remains Shipping (IRS) appeared in **0 of 20**. National Mortuary Shipping (a CSI **ally and customer**, not a threat, per `CLAUDE.md §5`) appeared in 2, both through third-party or trade-press pages. One of those was rank 1 on Q16, "best international repatriation company", via an SFD article the engine attributes to NMS `[INFERRED: the page returned 403, so the author is not verified]`.
- **This is not an indexing problem.** cargosalesintl.com is indexed. A site-restricted search returns at least 10 CSI pages, including `/international-mortuary-shipping`, `/how-to-ship-cremated-remains-internationally`, `/ashes-transport` and `/funeral-home-air-freight-services`. IRS is indexed too. The pages exist but don't win against government, NFDA and consulate pages.
- **So the category is open.** No broker owns the answers to funeral directors' questions. Whoever publishes the clearest citable answers first takes the slot.

**Monthly KPI (dossier §5): citation rate = 0/20 direct, 2/20 indirect.** ChatGPT, Gemini and Perplexity: **not accessed**.

## Method

1. Wrote 20 questions in a funeral director's voice, covering domestic, documents, consulates, containers, timing, cost, "best company", cremated remains, and these corridors: Mexico, Caribbean (DR and Jamaica), Colombia, Philippines, India and Germany. All 3 dossier examples are included verbatim (Q01, Q02, Q03).
2. Ran each question once through Claude Code's WebSearch tool (mode "standard", US results) on 2026-12-10, and recorded the result list in returned order.
   - Rank = position in that list.
   - "Present" = the brand's own domain, or a page clearly by or about the brand, in the returned list (typically 13 to 19 results).
   - "Indirect" = brand-authored or brand-named content on a third-party domain.
3. **Q08 was re-phrased.** "How to ship a body to India from the USA documents" returned only FedEx parcel pages. The CSV records the re-phrased run and notes the failure.
4. **Calibration queries** (not part of the 20) confirmed that the tool can find each brand when asked by name:
   - CSI: site-restricted search
   - IRS: site-restricted search
   - Inman: the official site is shipinman.com, per an NFDA article and an Inman portal training deck
   - EWA: SFD article, Selected Independent Funeral Homes page, news coverage
   - NMS: SFD article, cremation.green page
   - ILS: **no** result for "International Logistics Services" plus human remains. Its domain is unknown, so ILS absence is partly a detection limit.
5. **ChatGPT, Gemini, Perplexity:** agents can't log in, so these rows are marked "not accessed" and nothing was guessed.
6. **HubSpot AEO:** checked read-only. `get_aeo_metrics` was refused for lack of the `aeo-standalone-access` permission on HubSpot portal 43703912, so it's **unknown whether any AEO prompts or metrics exist**. No prompts were created.

### Limits (read before quoting the number)
- **WebSearch is not a Google SERP.** It is one search backend, US-only, with no personalisation, no local pack, no ads and no Google AI Overview. Ranks will differ from what a director sees in Google, and the result counts per query vary.
- **This is a single run on one day.** Search results move, so treat ±3 positions as noise.
- "Present" means present in the returned list, roughly the top 15 to 19 results. It does not mean page 1 of Google.
- **The re-run must use the same 20 questions and the same tool**, or the month-to-month trend is meaningless. Swap a question only with a note in the CSV.

## Who dominates which question types

| Question type | Qs | Who wins | Brokers present |
|---|---|---|---|
| Domestic process, airlines, known shipper | Q10, Q11, Q12 | **NFDA** resource pages (ranks 1 to 8), state regulations | CSI indirect only (SFD byline) |
| Consulate and country rules | Q02, Q05, Q07, Q08, Q09, Q17 | **Consulates and embassies** (Consulmex, German Missions, Philippine and Indian missions, Jamaica MFAFT) | None |
| Corridor "how do I ship to X" | Q01, Q04, Q06 | Government archives, CDC (wrong direction: import rules), and **individual funeral homes with corridor pages** (Casper, Rinaldi, Greenwich Village, Southern Cremations) | None |
| Cremated remains | Q02, Q06, Q13 | **USPS** publications and IMM | None |
| Documents (apostille) | Q14 | State Dept FAM and county health departments | None |
| Container, timing | Q18, Q19 | AA Cargo, USPS, assorted. **Nobody gives a transit time.** | None |
| "Best company / service" | Q03, Q15, Q16 | Q03: household **movers** (query misread). Q15: airline cargo pages (Amerijet, Alaska, Qantas). Q16: SFD trade press, THANOS members, ITIJ | NMS (ally), plus Above International Transport Solutions, Euro City Direct USA, Homeland International |
| Cost | Q20 | Content farms (thepricer, risingsunartscentre ×5) | None (CSI must not publish rates) |

**Other names that recur:**
- **Amerijet**, an airline that sells direct to funeral homes, appeared in 3 queries.
- **sfdmagazine.funeraltechweb.com** appeared in 3. Trade-press bylines are currently CSI's *only* visible footprint.
- **cremation.green** appeared in 2. It is a Texas cremation provider running SEO pages on competitor names.

## Which CSI pages rank

**None in the 20.** These pages are indexed but did not appear: `/human-remains-transport`, `/` ("Funeral Logistics Support"), `/ashes-transport`, `/articles`, `/dead-body-transport-business`, `/funeral-home-air-freight-services`, `/international-mortuary-shipping`, `/international-cargo-services-near-me`, `/nationwide-funeral-transportation-solutions` and `/how-to-ship-cremated-remains-internationally`.

**Two observations for marketing-lead:**
- **Some slugs read as keyword-stuffed** ("dead-body-transport-business", "international-cargo-services-near-me"). Consumer-style phrasing doesn't match how a director asks, and `§7.4` prefers "loved one".
- **Two items in the live site's navigation conflict with the dossier.** Every page fetched (`/international-mortuary-shipping`, `/human-remains-transport`, `/funeral-home-air-freight-services`) lists services called "Customs clearance funeral transport" and "Local funeral pickup and delivery".
  - The customs item conflicts with the rule that CSI never clears customs itself (§0.2, imports).
  - The pickup-and-delivery item sits close to the "no door-to-door promise" rule.
  - Raise both with marketing-lead and compliance as live stale-claim risks. AI engines will quote these pages once they start citing CSI. `[VERIFIED: curl of cargosalesintl.com pages, 2026-12-10]`

## Content gaps T3.2 should target (ranked)

All claims in these pages need G2 (Susej and Vadim) before publishing. No rates, and no competitor comparisons.

1. **"What documents do I need to ship a loved one internationally?" from the sending funeral director's side.** Every corridor and document query (Q01, Q04, Q05, Q07, Q08, Q14, Q17) is won by a consulate page written for families or by a single funeral home.
   - Nobody publishes the director-side checklist: what to gather, who issues each document, and where apostilles and translations fit.
   - This is exactly guide sections 3 and 7. Publish it as question-led sections with a 2–3 sentence direct answer first, plus FAQPage JSON-LD.
   - **This has the highest leverage, because it can answer many queries at once.**
2. **Mexico and Caribbean (DR, Jamaica) corridor pages.** Funeral homes with simple corridor pages (Casper, Rinaldi) outrank everyone on Q04. Consulmex owns Q05, but its pages are per-consulate and fragmented.
   - A director-facing summary of the common consulate path, linking out to each consulate, is the natural citable page.
   - Mexico is among CSI's largest cremated-remains destinations (dossier T3.2).
3. **Cremated remains where mail isn't an option.** USPS owns the cremated-remains queries (Q06, Q13).
   - The USPS International Mail Manual page for Germany, returned on Q09, lists human and cremated remains as **prohibited** in mail to Germany. Directors then need an air-cargo route.
   - A "Shipping cremated remains to Germany (and other no-mail countries)" page fills a real hole and fits the Germany/Europe corridor and the Rowland delivery partnership. **Remember the cremated-remains fee rule:** no "no booking fee" claim on these pages.
4. **"How long does it take?" (Q18): nobody answers it.** This is CSI's data-story opening.
   - A citable, dated line such as "in 2026 CSI moved cremated remains to at least 51 countries through 89 airports" (T3.4, "at least 198" shipments) is exactly what AI engines quote.
   - Pair it with ranges for typical transit and consulate time, but only once G2 confirms the guide's §6 timing.
5. **"Who do I call?" commercial queries (Q03, Q15, Q16).**
   - **Q03 ("best company … from Miami") returned only household movers.** CSI is based in Doral, next to MIA, and has nothing ranking there.
   - Fix this with entity signals rather than an ad-style page:
     - a "For funeral homes: international ship-outs from Miami (MIA) and our other 7 gateways" page
     - consistent NFDA supplier-directory and Google Business Profile listings (T3.5)
     - more trade-press bylines, which are already CSI's only ranking asset (T3.3)

Watch only: **cost queries (Q20)** are dominated by content farms. CSI can't answer with figures (§0.2), so leave it.

## Competitive notes surfaced in passing (internal only; never for external copy)

- **Inman** advertises in *The Director*: its CEO gives the testimonial in both the 2026 and 2027 NFDA media kits. It also markets a case-status portal. `[VERIFIED: NFDA media kits; nfda.org article "Inman Launches Software Portal"]`
- **Inman and EWA ownership.** A search summary of a CANA member page describes Inman as working with "a sister company, Eagle's Wings Air". `[INFERRED: from a search summary, page not opened]` If true, this matters for the competitive picture in `reports/competitive-landscape.md`. Verify before anyone repeats it.
- **EWA and Selected.** EWA has a booking partnership with Selected Independent Funeral Homes. `[VERIFIED: selectedfuneralhomes.org, STS Quarterly Issue 6, June 2019, so the date is old]`
- **EWA news story.** Local TV syndicated a 2026-09-17 story about an EWA shipment that missed a Delta transfer; EWA refunded the family. `[VERIFIED: wcax.com and others]` **Never use this in CSI marketing** (§0.2; `§7.4` tone).

## HubSpot AEO: recommendation (a write, so Ethan decides)

- **Status:** unknown. The connector lacks `aeo-standalone-access`, so nothing could be read. A HubSpot admin must grant it at Settings → Users & Teams (portal 43703912).
- **Recommendation:** once access exists, load these 20 questions as tracked AEO prompts for monthly ChatGPT, Gemini and Perplexity tracking. That fills the "not accessed" columns automatically and makes the dossier §5 "AI citation rate" metric real.
- **This is a write that may consume HubSpot credits.** It needs Ethan's go-ahead and should be done by `revops-crm` (the only HubSpot writer). Flagged for Ethan; nothing was created.

## Re-run (monthly, next ~2027-01-12)

- Same 20 questions and the same tool (WebSearch, standard mode).
- Append rows with the new date to a new `ai-baseline-YYYY-MM.csv`.
- Report the direct and indirect counts.
- If HubSpot AEO access is granted, add its per-assistant results in the chatgpt, gemini and perplexity rows.
