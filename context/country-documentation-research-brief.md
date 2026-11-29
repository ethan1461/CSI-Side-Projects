# Research brief — per-country repatriation documentation checklist

**Owner:** compliance · **Created:** 2026-11-29 · **Requested by:** Ethan

## Why this exists

CSI is building one page per destination country at `/repatriation/<country>/`. The goal
Ethan set: when a funeral director searches *"repatriation from the US to X"* or
*"shipping human remains from the US to X"* — on Google, or by asking ChatGPT or Claude —
Cargo Sales International is the first answer.

**The checklist on each page is the asset that wins that.** A page that lists exactly what
a funeral director must assemble, who produces each document, and what has to be
translated or legalised is the most useful page on that query. It is also the page an
answer engine quotes, because it is specific, structured and attributed. Everything else
on the page is table stakes.

So the research standard is high: a funeral director will act on this. A wrong entry means
a family waits while a shipment sits at a gateway.

## What you produce

One JSON file per country at `data/country-docs/<slug>.json`. The slug is the lowercase
hyphenated country name used in `data/country-regions.csv` (`dominican-republic`,
`cote-divoire`, `united-kingdom`). Validate every file with:

```
python3 scripts/validate_country_docs.py
```

It is part of the deliverable, not a formality. A file that does not validate is not done.

## The record

```json
{
  "slug": "guatemala",
  "country": "Guatemala",
  "direction": "us_export",
  "researched_on": "2026-11-29",
  "confidence": "medium",
  "summary": "One or two plain sentences a funeral director could read aloud.",
  "checklist": [
    {
      "item": "Embalming certificate",
      "detail": "Signed by the licensed embalmer. Guatemala asks for embalming within 24 hours of death where possible.",
      "who_provides": "US funeral home",
      "sources": [1]
    }
  ],
  "embalming": {"required": true, "detail": "...", "sources": [1]},
  "container": {"detail": "Hermetically sealed metal inner liner in an outer shipping container.", "sources": [1]},
  "translation": {"required": true, "language": "Spanish", "detail": "...", "sources": [3]},
  "legalisation": {"method": "consular legalisation or apostille", "detail": "...", "sources": [1, 3]},
  "cremated_remains": {"detail": "...", "sources": [5]},
  "consulate_note": "Which consulate has jurisdiction, and whether requirements differ by post.",
  "conflicts": ["Source 3 requires apostilled Spanish translations; source 1 does not mention translation."],
  "unknowns": ["Whether a consular mortuary certificate is still issued."],
  "sources": [
    {"n": 1, "title": "Disposition of Remains — U.S. Embassy in Guatemala",
     "url": "https://gt.usembassy.gov/disposition-of-remains-2/",
     "kind": "official", "dated": "2024"}
  ]
}
```

### Field rules

- **`direction` is always `"us_export"`.** We are documenting what is needed to send
  someone *from* the United States *to* that country. Much of what is published online
  describes the reverse — a US citizen who died abroad coming home. That material is
  useful background but it is **not** the same regime. Where a source is about the reverse
  direction, say so in the source's `kind` as `"reverse_direction"` and do not state its
  requirements as if they were ours.
- **`who_provides`** is one of: `US funeral home`, `US embalmer`, `issuing US state`,
  `destination consulate`, `family / next of kin`, `airline`, `CSI`, `unknown`. This column
  is what makes the checklist actionable, so fill it even when the answer is `unknown`.
- **`confidence`** is `high` only where an official government or consular source states
  the requirement for our direction. `medium` where official sources cover it partially or
  are more than two years old. `low` where only secondary sources (funeral homes, guides,
  news) carry it.
- **`sources` is mandatory on every claim.** An entry with no source number does not go in
  the file. If you cannot source it, it goes in `unknowns` instead.
- **`conflicts` is a feature, not an embarrassment.** Sources disagree constantly in this
  field. Record the disagreement rather than picking a winner. A page that says "two
  sources differ, confirm with us" is more trustworthy than one that guesses.
- **`consulate_note`** matters more than people expect: the Guatemalan consulate in Miami
  and in Los Angeles can ask for different things. Where you find evidence of that, say so.

### Source hierarchy — prefer in this order

1. The destination country's own foreign ministry, consulate or embassy pages in the US.
2. US government: `travel.state.gov`, a US embassy in that country, CDC import rules.
3. Another government's bereavement pack (the UK FCDO packs are detailed and public).
4. IATA / carrier published acceptance rules.
5. Secondary sources — funeral homes, legal guides, industry articles.

**Never cite a competitor's website as the authority for a requirement, and never copy its
wording.** If a competitor's page is the only source for a claim, the claim is an
`unknown`. `travel.state.gov` refuses automated fetching from this environment, so reach
its content through web search results and the individual US embassy sites (`xx.usembassy.gov`),
which are usually reachable.

## Hard rules

- **`CLAUDE.md` §7.3 — nothing invented.** No plausible-sounding document name, no
  estimated timeline, no assumed consulate fee. The honest output for a country nobody has
  published requirements for is a file with an empty `checklist`, a populated `unknowns`,
  and `confidence: "low"`. That is a complete and acceptable result.
- **No timelines or prices.** Do not record "typically 5–7 days" or a consular fee, even
  from a source. Both move, both get quoted back, and neither is ours to publish.
- **`CLAUDE.md` §7.2** — no decedent or family data anywhere near this work. The research
  is about document categories, never a case.
- **`CLAUDE.md` §7.4 — tone.** "Loved ones", "the person in your care", "the deceased".
  Never "cargo", "body", "remains" used as a mass noun for a person, never "units".
  Every line gets read by someone having the worst week of their life.
- **US territories are not foreign countries.** Puerto Rico, the US Virgin Islands, Guam,
  American Samoa and the Northern Mariana Islands are domestic shipments: no consulate, no
  customs entry, no legalisation. Their files record the burial transit permit regime and
  carrier documentation, and `legalisation.method` is `"none — domestic shipment"`.
- **Publish nothing.** This is repo work. The pages go to Ethan for approval under §7.1.

## How to work a country

1. Search for the destination's own consular instructions for repatriation from the US,
   in that country's language as well as English. The native-language phrase usually finds
   the official page where the English one finds a funeral home's blog —
   *traslado de cadáveres*, *rapatriement de corps*, *repatriação de corpos*.
2. Cross-check against a second, independent source.
3. Record what both agree on, what only one says, and what neither covers.
4. Write the file. Run the validator. Move on.

Budget your effort by what CSI actually ships. A country with 4,529 shipments deserves
several searches and real cross-checking. A country with two deserves one search and an
honest `unknowns` list.
