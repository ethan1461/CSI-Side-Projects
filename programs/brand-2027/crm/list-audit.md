# T2.3 List audit and segmentation (HubSpot)

**Owner:** revops-crm · **Date:** 2026-12-10 · **Due:** Dec 18 · **Portal:** CargoSales Intl (43703912)
**Scope:** read-only audit plus list definitions. No export, no enrollment, no email, workflow or sequence. Aggregates only: no contact names or email addresses in this file.

**Status: list definitions built and sized; the four lists are NOT created.** The one create attempted was refused by the HubSpot connector for missing permissions, the same block as Nov 10 (section 8). Even with the permission, each create also needs Ethan's approval in the live session. The exact definitions are in section 3, ready to create by tool or by hand.

All counts below are from the live portal on 2026-12-10. Counts marked "est." are HubSpot's own preview estimates for association-heavy filters; they move by a few records between calls. Exact counts will be read back from the created lists.

---

## 1. Baseline vs Dec 9

| Measure | Dec 9 (dossier) | Dec 10 (re-pull) | Change |
|---|---|---|---|
| Contacts with an email address | 3,239 | **3,239** | 0 |
| Opted out of all email | 47 | **47** | 0 |
| Companies | 2,362 | **2,362** | 0 |
| All contacts (with or without email) | — | 3,679 | — |

The baseline holds exactly. Contacts are 3,679 in total; 440 have no email.

---

## 2. Pre-write log (log-before-write, CLAUDE.md §7.1)

Written before any create call. Planned writes: **4 new contact lists, 0 record changes.** No list is overwritten or edited: a search for "SHIPOUT" returned 0 existing lists. The 6 lists already in the portal (IDs 3, 5, 6, 11, 12, 18) are untouched.

| # | Name | Type | Object | Members at create | Reversal |
|---|---|---|---|---|---|
| 1 | `SHIPOUT-ALL` | Active (dynamic) | Contact | ~1,388 (est.) | Delete list; restorable under same ID |
| 2 | `SHIPOUT-CUSTOMERS` | Active (dynamic) | Contact | ~174 (est.) | same |
| 3 | `SHIPOUT-PROSPECTS` | Active (dynamic) | Contact | ~1,214 (est.) = ALL minus CUSTOMERS | same |
| 4 | `SHIPOUT-TIER1` | Static, empty placeholder | Contact | 0 | same |

Order of execution once approved: TIER1 (empty, lowest risk) → ALL → CUSTOMERS (references ALL by ID) → PROSPECTS (references ALL, excludes CUSTOMERS). Read back 10 members of each populated list after create.

---

## 3. Exact list definitions

Internal property names are HubSpot's. Association `279` is contact → company. Filter grammar is the HubSpot segment tool's.

### 3.1 `SHIPOUT-ALL` (active)

**Description:** US funeral-home contacts with an email, for the SAVE THIS FOR YOUR NEXT SHIP-OUT send. Excludes opted out, hard bounced, chat-origin, CSI internal, airlines, vendors, competitors, associations, schools, government, non-US, partner tier, partner-routed holds, SCI/Dignity.

**Setting:** `excludeUnsubscribers = true` (HubSpot's own "unsubscribed from all email" exclusion).

**Filter:**
```
email IS NOT NULL
AND hs_email_hard_bounce_reason_enum IS NULL
AND hs_object_source_label != 'CONVERSATIONS'
AND NOT hs_email_domain CONTAINS_ANY ('cargosalesintl','fda','.edu','.gov','.mil','aero','aviation',
    'airline','airways','cargo','logistic','trucking','freight','inman','eagleswing','mortuaryshipping',
    'bergenfuneral','internationalmortuary','iccfa','abfse','nfdma','batesville','casket','hubspot',
    'wilbert','trustage','preneed','homesteaders','paperwise','datalabs','datashub','datacrest','database',
    'fairhavendata','fsdataservices','b2bdigital','expoadvisor','dealsync','channelpartners','leadretreive',
    'experient','maritz','stpeter')
AND (country IS NULL OR country IN ('united states','usa','united states of america','us','puerto rico','pr'))
AND (
      ASSOCIATION(object='0-2', association=279) { country IN ('united states','puerto rico','virgin islands (u.s.)','guam') }
   OR ASSOCIATION(object='0-2', association=279) { country IS NULL }
   OR company CONTAINS_ANY ('funeral','mortuar','chapel','cremat','memorial','funeraria')
   OR hs_email_domain CONTAINS_ANY ('funeral','mortuar','chapel','cremat','memorial','cares','funeraria',
        'nsmg','foundationpartners','carriageservices','everstorypartners','plcorp')
)
AND NOT ASSOCIATION(object='0-2', association=279) { csi_partner_tier = 'true' }
AND NOT ASSOCIATION(object='0-2', association=279) { csi_partner_routing IN ('partner_routed_hold','mixed_hold') }
AND NOT ASSOCIATION(object='0-2', association=279) { oms_funeral_home_group = 'sci' }
AND hs_email_domain NOT IN ('dignitymemorial.com','sci-us.com','sci.com')
```

**How "funeral home" is decided (the core judgement).** There is no contact-level "funeral home" or "contact type" property with data (`funeral_home` and `hs_email_type` are blank on all 3,239). So a contact counts as a funeral-home contact if **any** of:
1. it is associated with a US (or no-country) Company record. Every Company in this portal is a funeral home: 2,318 come from the OMS funeral-home table and the other 44 were created for funeral homes and groups (checked by name);
2. its free-text `company` field names a funeral business (funeral, mortuary, chapel, cremation, memorial, funeraria);
3. its email domain carries one of those words, or "cares" (a common funeral-home domain pattern), or belongs to a non-SCI funeral group.

Rule 2 is what lets a freemail contact in: a Gmail address with "Smith Funeral Home" in the company field is an identified home. A freemail contact with no company association and no funeral word in the company field is out. That is how the "freemail where the home can't be identified" standing exclusion is applied.

### 3.2 `SHIPOUT-CUSTOMERS` (active)

```
IN_LIST(list = <SHIPOUT-ALL id>)
AND ASSOCIATION(object='0-2', association=279) { lifecyclestage = 'customer' }
```
Company lifecycle is set from OMS booking history (customer if ever booked: standing authority 2). Same result as `oms_booking_count > 0` on this portal.

### 3.3 `SHIPOUT-PROSPECTS` (active)

```
IN_LIST(list = <SHIPOUT-ALL id>)
excludedSegmentIds = [<SHIPOUT-CUSTOMERS id>]
```
New contacts that join ALL (e.g. the NFDA import, section 9) land here automatically unless associated with a customer Company.

### 3.4 `SHIPOUT-TIER1` (static, empty)

Created empty as a placeholder. **T2.4 (due Dec 30) populates it** from the 878-account workbook. No scoring done here. Note for T2.4: Tier 1 is a printed mailer (one recipient per location, needs a mailing address). Most Tier 1 homes will be Companies with no contact, so T2.4 may be better as a **Company** list; it can be re-created as one then. Ethan's capacity answer (about 5 calls a week) does not change any list in this file. It only shrinks T2.9's weekly hot list, which reads from these lists.

---

## 4. Counts

### 4.1 Lists (pre-create preview, 2026-12-10)

| List | Contacts | Notes |
|---|---|---|
| SHIPOUT-ALL | **~1,388** (est.) | ~219 via a Company association, ~1,170 identified by company text or domain only |
| SHIPOUT-CUSTOMERS | **~174** (est.) | contacts at customer Companies; at most 282 homes |
| SHIPOUT-PROSPECTS | **~1,214** (est.) | ALL minus CUSTOMERS. **Overstated: see 5.2.** |
| SHIPOUT-TIER1 | 0 | placeholder for T2.4 |

### 4.2 Exclusion waterfall (sequential, from 3,239 contacts with email)

Each row removes what is left after the rows above it, so counts don't double-count.

| Step | Rule | Removed | Remaining |
|---|---|---|---|
| 0 | Contacts with an email | — | 3,239 |
| 1 | Unsubscribed from all email | 47 | 3,192 |
| 2 | Hard bounced (any hard-bounce reason) | 171 | 3,021 |
| 3 | Chat-origin (record source = Conversations) | 752 | 2,269 |
| 4 | Non-funeral-home domains: CSI internal, airlines/aviation/cargo, trucking/logistics, competitors (Inman, Eagle's Wings), partner domains, associations (NFDA, state FDAs, ICCFA, ABFSE), schools (.edu), government/military, casket/vault vendors | 91 | 2,178 |
| 5 | Contact country set and not US/PR | 240 | 1,938 |
| 6 | Home not identifiable (no Company association, no funeral word in company field or domain; mostly freemail) | 423 | 1,515 |
| 7 | Partner tier (Bergen NJ/FL, NMS, IMS, Las Rosas + the discount-eligible set, 18 Companies) | 0 | ~1,515 |
| 8 | Partner-routed homes on hold (`csi_partner_routing` = partner_routed_hold / mixed_hold) | 4 | ~1,511 |
| 9 | **SCI / Dignity-affiliated** (Company group = sci, or dignitymemorial.com / sci-us.com / sci.com) | **~120** | ~1,391 |
| 10 | Extra vendor tokens added after sampling (HubSpot, preneed/insurance, data and list vendors, a Philippine importer) | ~3 | **~1,388** |

Steps 1 to 6 are exact counts. Steps 7 to 10 are HubSpot estimates.

Notes on the waterfall:
- **Chat-origin dominates (752).** It also catches most airlines: all airline-domain contacts checked (Turkish, American, Delta, United, Lufthansa, Air Canada, Copa, Fiji, Amerijet and others, 101 contacts) are chat-origin, as are 11 of the 13 cargosalesintl.com contacts. 252 chat-origin contacts **are** associated with a funeral-home Company. They stay out per standing authority 4 (and the 2026-11-02 baseline's warning that chat records may hold family data). If Ethan wants them, they need a triage pass first.
- **Partner tier removes 0** because the partner contacts are chat-origin and were already out at step 3. The rule stays in the filter so a future partner contact can't slip in.
- **Freemail:** about 978 non-chat contacts with no Company association use a personal mailbox. Of the ~423 dropped at step 6, most are freemail with no funeral name in the company field.

---

## 5. Data problems (aggregates)

| # | Problem | Count | Why it matters for the send |
|---|---|---|---|
| 1 | **Contacts with no Company association** | 2,685 of 3,239 with email (83%); ~1,170 of ~1,388 in SHIPOUT-ALL | Customer vs prospect can't be read for them (see 5.2) |
| 2 | **US funeral homes with no contact at all** | 1,771 of 2,072 US Companies (1,768 of them customers) | Most CSI customers can't be emailed from HubSpot as records stand. Some have unassociated contacts; how many is unknown until association runs. |
| 3 | **Multiple contacts per home** | 87 US Companies have 2+ associated contacts (max 13). Among unassociated contacts, about 220 email domains carry 2+ contacts [ESTIMATE: manual count of a domain roll-up, non-chat, includes freemail and group domains] | Several emails to one home; affects the one-per-home question (section 6) |
| 4 | **Generic role addresses** (info@, office@, admin@, contact@, frontdesk@ and 17 similar prefixes) | 88 of all contacts with email; ~86 in SHIPOUT-ALL (est.) | Fine for a desk-reference email, often the best route to the arrangement desk. A floor: the prefix list isn't exhaustive. |
| 5 | **Hard bounces** | 172 contacts with a hard-bounce reason (Other 104, Unknown user 57, Mailbox full 6, Policy 4, Spam 1). 73 have a non-zero bounce counter | These come from past sends (5.3). Against the 2,205 contacts ever sent to, about 7.8%, well above the dossier's 3% pause line. Clean lists matter. |
| 6 | **Non-US records** | 240 contacts with a non-US country; 236 non-US Companies (receiving homes) | Excluded. Receiving-home exclusion (standing authority 4) is applied by country, the best proxy available. |
| 7 | **Chat-origin records** | 808 contacts with email | Excluded wholesale (standing authority 4) |
| 8 | **No marketing contacts** | 0 of 3,239 are marketing contacts (all "Non-marketing") | **HubSpot will not send marketing email to non-marketing contacts.** See section 7. |
| 9 | **Unused classification fields** | contact `funeral_home`, `hs_email_type`: blank on 100% | No contact-level type; filters rely on Company association and text rules |

### 5.1 What can't be expressed, and the proxy used
| Needed | Gap | Proxy used |
|---|---|---|
| Airline / vendor / competitor / government / association flag | No contact or company property marks them (`csi_contact_type` was proposed in Nov but never created) | Domain-token exclusions in 3.1 plus the chat-origin rule |
| International partner | Same | Country rule (contact and Company), plus partner domains |
| Receiving homes | No property | Non-US country on Company or contact |
| "Funeral home contact" | No contact property | Company association, or funeral words in company text or domain |
| Freemail where the home can't be identified | No freemail flag (`hs_email_type` empty) | Freemail is only in if it is associated or the company field names a funeral business |

**Known residual risk:** text rules are porous. "Memorial" in a company field could be a hospital, and a funeral-word domain could be a vendor. The 20-record preview sample (5.4) showed none, but a fuller screen before the send is worth an hour.

### 5.2 Prospects are overstated: customers hiding as prospects
CUSTOMERS can only see contacts associated with a customer Company: ~174 contacts, at most 282 homes. CSI has about 2,050 US customer Companies, and 1,768 have no associated contact. Many of the ~1,170 unassociated contacts in ALL almost certainly work at customer homes, so today they fall into PROSPECTS and would get the "prospect" wave and copy. **How many is unknown.**

**Fix (recommended before Jan 12, revops-crm can do it, not in T2.3 scope):** associate unassociated contacts with existing Companies by exact business domain and by company-name match to the OMS name. Tier by confidence, log first, spot-check. The lists are active, so CUSTOMERS grows and PROSPECTS shrinks on their own as associations land. Estimated effort: one session.

### 5.3 Past HubSpot marketing sends (found during the audit)
`hs_email_last_email_name` shows marketing emails were sent from this portal before: "chicago - nfda (official)" (Oct 2025, last send to 1,917 contacts), "las vegas - iccfa (official)" (Apr 2025, 257), and two small booth sends (31). 36 contacts were last sent in Sep 2023. This is where the 172 hard bounces come from. 1,897 contacts were created by import, close to the 1,917 NFDA 2025 recipients. **That suggests a 2025 NFDA-related list may already be in HubSpot. Unconfirmed; worth checking under G4 before the 2026 import.**

### 5.4 Preview spot-check (definition test, before create)
A 20-record sample of the SHIPOUT-ALL definition, read back with domain, company field and country: **20/20 were funeral homes or funeral groups.** 0 airline, vendor, internal, SCI, non-US or chat records. 1 is a non-SCI group HQ (Carriage Services) and 1 is a cremation consultant (borderline). The post-create read-back is in section 8.

---

## 6. One recipient per home, or all contacts?

**Recommendation: all valid contacts for the email; one per home for the printed mailer.**
- The email is a "save this" reference, and in a funeral home the person who takes the 9 p.m. call is often not the owner. Reaching the director, the office and info@ raises the odds it lands by the phone. Cost per extra email is nil.
- Multi-contact homes are few among identified records (87 associated homes with 2+ contacts). The cap that matters is on **funeral-group domains**, where one domain holds dozens of HQ staff (e.g. 46 at one group, 17 at another). **Default taken: no cap in the list.** Flag for Ethan: Northstar (NSMG), Foundation Partners, Park Lawn, Carriage and Everstory HQ staff are in SHIPOUT-ALL (about 90 contacts). Only SCI was excluded, per his answer. If he wants their HQs handled like SCI (through the relationship, not the cold send), it is one more domain/group rule.
- The printed desk reference (T2.4/T2.8) stays at **one recipient per location**, the owner or managing director, as the dossier says.
- Deliverability: send customers first (warmest, as T2.6 plans). The 7.8% historic hard-bounce rate argues for the staged send and the 3% pause rule as written.

---

## 7. Marketing email and sending-domain authentication (dossier blockers 2 and 3)

**Blocker 2, marketing email: partly determinable. The answer leans "not active now".**
- Evidence it existed: marketing emails were sent from this portal in Apr and Oct 2025 (5.3).
- Evidence it isn't active now: **0 marketing contacts** out of 3,239 (all "Non-marketing"). The segment tool's marketing-email lookup returns **no marketing emails at all**. Seats listed: core, partner, sales-starter, service-starter, view-only. Account type: STANDARD. No Marketing Hub seat or tier is shown. When a Marketing Hub subscription lapses, contacts fall back to non-marketing, which fits this picture.
- **What this means:** even if marketing email is available, nobody on SHIPOUT-ALL can receive a marketing email until they are set as marketing contacts. That usually adds to the HubSpot bill: marketing contacts are a paid tier on Marketing Hub. **Ethan or a HubSpot admin must confirm the Marketing Hub tier** in Settings > Account & Billing. If none: decide the tool (dossier's $500 contingency). Setting ~1,400 contacts to marketing status is a billing decision, so it's Ethan's, not an agent's.
- The connector exposes no subscription or billing field, so the tier itself is **not determinable** from here.

**Blocker 3, sending-domain authentication (SPF/DKIM/DMARC for cargosalesintl.com): not determinable.** No HubSpot tool in this session reads domain or email-sending settings. Check in HubSpot: Settings > Content > Domains & URLs > Email Sending Domains (Kyri or Cheryl, DNS at GoDaddy, moving to Cloudflare). Still open.

---

## 8. Write attempt and read-back

**Attempt (2026-12-10):** one create only, the lowest-risk one. `SHIPOUT-TIER1`, static contact list, empty, sent without a confirmation flag, because no approval from Ethan exists in this thread.

**Result: refused by the connector.** Exact error: `Error POSTing to endpoint: This connector requires additional permissions. The user needs to reconnect it from connector settings with the appropriate access.`

- This is a **permissions (scope) refusal**, not the confirmation gate. It matches the Nov 10 failure in `reports/fy27-lists-in-hubspot.md` (missing list-write scope). The HubSpot connector still cannot create lists.
- **Nothing was created.** Verified afterwards: a search for "SHIPOUT" returns 0 lists. No record was changed. Not retried, and no workaround built.
- ALL, CUSTOMERS and PROSPECTS were not attempted: same permission.

**Read-back of members:** not possible, since no list exists. In its place, two definition spot-checks from HubSpot's preview (sample records returned by the segment engine for the exact filters):

| Check | Sample | Funeral home / group | Airline, vendor, internal, SCI, non-US | Chat-origin | Opted out |
|---|---|---|---|---|---|
| SHIPOUT-ALL definition | 20 | 20 yes (1 group HQ, 1 cremation consultant, borderline) | 0 | 0 | 0 |
| SHIPOUT-CUSTOMERS definition | 20 | 20 yes | 0 | 0 | 0 |

**To unblock (two separate gates, both human):**
1. **Scope:** reconnect the HubSpot connector with list (segment) write permission. A HubSpot super admin may need to approve the scope. Then start a new session.
2. **Approval:** in that session, Ethan approves the four create calls (payloads in section 3, order in section 2). The tool requires the approval from the person in the session; an agent relay doesn't count.
3. **Fallback if the scope can't be granted:** Ethan builds the 4 lists by hand in HubSpot (Contacts > Lists > Create list > Active) from section 3. About 20 minutes. Then revops-crm reads back counts and samples and fills this section in.

---

## 9. Importing the NFDA 2026 attendee list (G4 approved in principle, Ethan 2026-12-10)

Agents do not import it and never copy contacts out of the email. A person imports it with HubSpot's own importer:

1. **Before importing:** record NFDA's terms of use for the list (G4; file is marked © NFDA). Check whether a 2025 NFDA list is already in HubSpot (5.3).
2. **Import as Contacts** (Contacts > Import > File from computer > One object > Contacts). Map email, first/last name, **company name → `company`**, city, state, country, phone. **Mapping the company name is what puts these contacts into SHIPOUT-ALL** (rule 2 in 3.1). Without it most attendees on freemail would be excluded as unidentifiable.
3. **Dedupe:** HubSpot matches on email and updates existing contacts instead of duplicating. Choose "Create and update contacts". Existing contacts keep their associations and stay in whichever list they're already in.
4. **Tag the source.** No contact "source" property exists today, and the connector can't create one. Two options:
   - (a) Ethan creates a contact property, e.g. `csi_list_source` (single-line text or dropdown) at Settings > Data Management > Properties > Contacts. The importer maps a column of `NFDA 2026 attendee list` into it.
   - (b) Use the import itself: every import makes a list, and segments can filter on `IN_LIST(import = '<id>')`.
   (a) is better: it stays on the record. Either works for reporting.
5. **Marketing status:** do **not** set imported contacts as marketing contacts during import until blocker 2 is settled (billing).
6. **Where they land:** new attendees that pass the 3.1 rules flow into **SHIPOUT-PROSPECTS** automatically. Exception: attendees whose company is associated with a customer Company go to CUSTOMERS, which is correct. Non-funeral-home attendees (vendors, suppliers, schools) are filtered out by the same rules.
7. After import, revops-crm reads back the counts (imported, updated, new in ALL/PROSPECTS) and appends them here.

---

## 10. Gaps and blockers

| # | Blocker / gap | Owner | Effect |
|---|---|---|---|
| 1 | **Lists not created: the connector lacks list-write permission** (same 403 as Nov 10). After the scope is fixed, each create also needs Ethan's in-session approval. Fallback: build by hand from section 3 | Ethan / HubSpot admin | Lists not yet in HubSpot. All definitions and counts are ready |
| 1b | **Partner tier (Bergen, NMS, IMS, Las Rosas + discount-eligible) excluded from the cold send by default.** They are allies and customers; send them the guide personally if wanted | Ethan | 0 contacts affected today (all partner contacts are chat-origin) |
| 2 | **Marketing Hub tier unknown; 0 marketing contacts** | Ethan / HubSpot admin | Nobody on the lists can get a HubSpot marketing email until fixed; billing decision |
| 3 | **Sending-domain auth** not readable by any tool | Kyri or Cheryl | T2.6 blocker stands |
| 4 | Customers misfiled as prospects (5.2) | revops-crm (association pass) | Warm wave too small, prospect wave contains customers |
| 5 | No contact-type / source properties | Ethan (create property) | Text-rule proxies; NFDA source tagging |
| 6 | Group HQ staff (Northstar, Foundation Partners, Park Lawn, Carriage, Everstory) included by default | Ethan | Possible relationship cross-over like SCI |
| 7 | Partner-routed homes (`partner_routed_hold`, `mixed_hold`) excluded by default (4 contacts) | Ethan | Consistent with the 2026-11-18 "keep out of segments" ruling |
| 8 | Chat-origin contacts at known homes (252) excluded | Ethan / triage | Could be added after a family-data check |
