# TASK-0030 — T2.3: hubspot shipout lists audit

**Owner:** revops-crm (CRM)
**Created:** 2026-12-10 by pm-orchestrator
**Due:** 2026-12-18
**Priority:** CRITICAL
**Status:** BLOCKED — HubSpot connector lacks list-write permission
**Program:** Brand Awareness 2027 (`programs/brand-2027/DOSSIER.md`, card T2.3)

## Objective
Audit the email list and build SHIPOUT-ALL / -CUSTOMERS / -PROSPECTS (and a TIER1 placeholder) inside HubSpot, with counts and data problems. No exports.

## Line to the metric
Prong 2 reach. List quality decides deliverability on Jan 12 and whether quote requests can be attributed to identified homes.

## Deliverable
HubSpot lists plus `programs/brand-2027/crm/list-audit.md` (aggregates only).

## Success criteria
- [ ] Meets the "done when" in dossier card T2.3
- [ ] Complies with dossier §0.2 hard rules and CLAUDE.md §7
- [ ] Passes the quality bar in CLAUDE.md §8

## Constraints
See dossier §0 and card T2.3. Drafts only; nothing sent, published, bought or signed.

## Dependencies
- Blocks: T2.4, T2.6, T2.9

## Approval gate
None for lists. No sends, no enrolment. NFDA attendee list excluded until G4.

## Log
- 2026-12-10 — Opened from the dossier and started the same day.
- 2026-12-10 — Audit done; lists defined and sized (ALL ~1,388, CUSTOMERS ~174, PROSPECTS ~1,214, TIER1 placeholder). The create was refused by the connector ("requires additional permissions"); not retried. 83% of contacts with email have no company link, so customers are undercounted. 172 hard bounces. No marketing contacts and no visible marketing seat. Domain authentication can't be checked from here.

## Outcome
