# Pending approval — documentation validation request to Bergen

**What it is:** three CSVs and a short email asking Bergen to check our per-country
documentation requirements.
**What it costs:** nothing in money. It costs Bergen's time, which is the real currency here.
**What it claims externally:** nothing. It asks; it asserts nothing.
**What happens if it is wrong:** we publish country pages with wrong document lists, a funeral
director acts on one, and a family waits while a shipment sits at a gateway. **That is the risk
this request exists to remove.**
**Recommendation: send it.** It is the single highest-value unblock in the SEO programme.

---

## Why Bergen, and why now

Ethan's suggestion, and it is the right one. **Bergen is CSI's established partner for
international documentation processing** (`CLAUDE.md` §5) and already holds this knowledge. We
have been reconstructing it from consular web pages, which produced usable results for 71
destinations but only **9 at high confidence** — and left **156 destinations with nothing**.

Bergen can correct in an afternoon what would take us weeks of research to approximate, and
they would be correcting it from practice rather than from a web page that may be two years old.

**It is also a relationship item, not just a data item.** Ethan has named deepening the Bergen
relationship a top priority. This is a request that treats them as the experts they are, costs
them little, and visibly improves something CSI is putting in front of the whole industry.

## What they get

Three files, ordered by how much CSI actually ships to each destination, so stopping early still
covers the routes that matter.

| File | Rows | What we are asking |
|---|---|---|
| `bergen-validation-requirements.csv` | **488** | Each requirement we believe we know, with our source and how sure we are. Three empty columns: is it right, what is correct, what did we miss. |
| `bergen-validation-gaps.csv` | **79** | Destinations CSI ships to where we have nothing or almost nothing. **This is the half with the most value in it.** |
| `bergen-validation-gaps-no-history.csv` | **90** | Destinations with no CSI shipments since 2022. Explicitly optional. |

**The files were built to be marked up by a busy person, not admired.** Every row states our
claim in full, so the answer can be "Y" and nothing else.

## Privacy check (`CLAUDE.md` §7.2)

**These files carry no decedent or family data, and the export refuses to run if the record
schema ever changes without someone re-checking that.**

What is in them: country names, document categories, who produces each document, public source
URLs, and an aggregate count of bookings per country used only as the sort order. No
shipment-level data, no individuals, no funeral home names.

The one thing worth Ethan's eye before sending: **the booking counts per country are real CSI
volume figures.** Bergen is a partner and a customer and this is not sensitive in that
relationship — but it is CSI commercial data going to a company that also appears in competitor
lists, so it should be a conscious decision rather than an oversight. **If you would rather not
share it, say so and I will drop the column; the files still work without it.**

---

## Draft — for Ethan to send

**Subject:** Would you check our country documentation list?

Hi [name],

We are building out a set of country-by-country pages on our site that set out exactly what a
funeral director needs to assemble to ship to each destination — the documents, who produces
each one, what has to be translated or legalised.

We have put together what we believe is right from consular sources, but a lot of it is from
published pages rather than from practice, and I would rather have it checked by someone who
does this work every day than publish something that sends a funeral director down the wrong
path.

Would you be willing to look over it? Three files attached:

1. **The requirements we think we know** — 488 rows. There are three empty columns on the right:
   whether it is right, what is correct if not, and anything we have missed on that route. No
   need to retype anything; a "Y" is a complete answer where we have it right.
2. **The gaps** — 79 destinations we ship to where we have little or nothing. Honestly this is
   the more valuable one, if you only have time for one.
3. **The rest** — countries we have not shipped to since 2022. Entirely optional.

Everything is sorted with our highest-volume destinations first, so stopping anywhere still
helps. Partial is much better than nothing, and there is no deadline on this.

Happy to return the favour in whatever way is useful — and if any of it is more easily answered
on a call than in a spreadsheet, I will take the call.

Thank you,

Ethan

---

## What happens with the answers

| Answer | What it changes |
|---|---|
| A correction | The country record is updated and the page regenerates. Confidence rises to reflect a practitioner source. |
| A gap filled | A destination moves from "we confirm case by case" to a real published checklist — and from `noindex` to indexable. |
| "We do not know either" | Also useful. It tells us which routes are genuinely unsettled, which is worth saying on the page. |

**A new source type.** Our validator currently recognises official, government, carrier,
secondary and reverse-direction sources. Bergen's answers are none of those — they are practice,
which in this field is often better than a published page. That needs a `practitioner` source
kind adding before the answers are loaded, so the pages can cite "confirmed with our
documentation partner" honestly.

**Files:** `dist/bergen/` · **Generated by:** `scripts/export_docs_for_bergen.py`
**Staged:** 2026-11-29 · **Owner:** compliance
