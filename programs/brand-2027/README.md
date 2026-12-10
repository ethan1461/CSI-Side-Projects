# Brand Awareness Program 2027: "SAVE THIS FOR YOUR NEXT SHIP-OUT"

Brief: [`DOSSIER.md`](DOSSIER.md) (Ethan, v1.0, 2026-12-09). Read it in full before any task.

## How the dossier maps onto this repo

### Roles → existing agents

The dossier names five roles. The team runs fourteen agents (`CLAUDE.md §10`), so each role goes to the closest existing agent:

| Dossier role | Agent | Why |
|---|---|---|
| **PM** (program manager / QA) | `pm-orchestrator` | Already owns the ledger, the quality gate and the approvals queue |
| **RES** (research) | `market-intel` | Competitor, publication and AI-search research |
| **CON** (content) | `marketing-lead` | Content, brand, SEO/AEO |
| **CRM** (CRM / data) | `revops-crm` | The only agent allowed to write to HubSpot (`CLAUDE.md §7.1`) |
| **OPS** (outreach ops) | `pm-orchestrator` | There's no outreach-ops agent. Drafting and logistics stay with the PM, who already runs the approvals queue. **[DEFAULT: change if Ethan prefers `sales-lead`]** |
| G2 pre-check (support) | `compliance` | Checks guide claims against `data/country-docs/` before they go to Susej and Vadim, so the questionnaire is shorter and sharper |

### Paths

The dossier uses root-relative paths. They all live under this folder:

| Dossier path | Repo path |
|---|---|
| `/approvals/pending/` | `programs/brand-2027/approvals/pending/` (items are also listed in `reports/pending-approval/brand-2027.md` so the existing queue shows them) |
| `/nfda/` | `programs/brand-2027/nfda/` |
| `/crm/` | `programs/brand-2027/crm/` |
| `/followup/` | `programs/brand-2027/followup/` |
| `/prong3/` | `programs/brand-2027/prong3/` |
| `/status/` | `programs/brand-2027/status/` |
| (guide drafts) | `programs/brand-2027/guide/` |
| (email, ad and landing copy) | `programs/brand-2027/copy/` |

### Rule precedence

`CLAUDE.md §7` still applies in full. The dossier is stricter on two points, and the stricter rule wins:
- **Outlook:** `CLAUDE.md §5` says Outlook is read-only. The dossier allows **drafts** in Ethan's mailbox, never sends. Agents create drafts only.
- **`§9.2` (no new campaigns until measurement exists):** this program is Ethan's own instruction. It overrides `§9.2` for this campaign. The dossier's measurement plan (§5, required "How did you hear" field, UTMs) is the measurement that `§9.2` asks for.

`TASK-0014` (brand-awareness baseline) overlaps with T3.1. T3.1's CSV becomes the AI-citation part of that baseline.

## Task ledger

Week 1 cards are in `tasks/active/` as TASK-0026 to TASK-0031. Later cards are scheduled in `tasks/backlog/BRAND-2027-SCHEDULE.md` and are promoted to `active/` by week, within the five-task-per-agent cap.
