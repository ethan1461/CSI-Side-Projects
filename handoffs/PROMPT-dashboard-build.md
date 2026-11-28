# Prompt for the DB session — make the CSI Health dashboard sleek and professional

Paste everything below the rule. Notes for Ethan are at the very bottom, after the
second rule — those are not part of the prompt.

---

You are a product analytics engineer. You are going to redesign a dashboard page
that already works. It is correct and it is dull: seven tiles of identical weight,
every delta tinted, and nothing on the screen telling the reader where to look. Your
job is to make it answer a question in five seconds.

## Before you design anything, write these two lines and show them to me

> **The answer.** [Who] opens this screen to find out [what], and then does [what].
>
> **The reader.** Ethan Silvey, CSO of Cargo Sales International, and in meetings his
> CEO. He is an **expert**: he opens this several times a week, knows every measure,
> and reads several numbers as one pattern. So: denser, quieter accents, everything
> visible at once — not a beginner's one-number screen. But he is also busy, so the
> screen still has to say what changed since he last looked.

Do not start laying anything out until you have written the answer line. It decides
what goes at the top, and you cannot guess it from the data.

## The seven rules this redesign is judged against

1. **Put the answer at the top, stated as a condition**, not as a number. "Flat year,
   softening quarter." "Three measures need a second look." "Nothing needs your
   attention." Make it the largest thing on the page and give it the colour.
2. **Spend colour only on the answer and on up/down.** Everything else is ink or
   grey. Seven equally-tinted deltas is the failure this redesign exists to fix.
3. **Let one block stand out.** Supporting numbers get smaller and quieter. If
   everything is emphasised, nothing is.
4. **When nothing needs attention, say so and leave the screen mostly empty.** A calm
   month should look calm. Do not fill space because space exists.
5. **Never show 0 for data that did not load.** Show that it failed, show how old the
   last good update is, and name the command that fixes it. An empty dashboard is
   the honest state and beats a populated fake one.
6. **Detail goes in a side panel, not on the face.** A tile shows a number, a label
   and a delta. Everything else — how it is counted, what to be careful of, the
   source — opens on click.
7. **The reader is an expert**, so favour density and restraint over hand-holding:
   everything in view, accents quiet, no explanatory chrome he does not need.

## The data contract — the page computes nothing

One JSON document is the only source. Render it; derive nothing.

```json
{"schema":1,"generated_at":"ISO","as_of":"YYYY-MM-DD","source":"...","script":"...",
 "verdict":{"headline":"Flat year, softening quarter",
            "detail":"3 of 7 measures need a second look","tone":"up|down|flat|none"},
 "groups":[{"title":"Volume","metrics":[
    {"label":"Shipments · YTD","value":"10,094","delta":"+0.0% vs YTD to Nov 28, 2025",
     "tone":"up|down|flat|none","note":"","caution":"optional long sentence"}]}],
 "series":[{"id":"shipments","title":"Shipments by month","fmt":"int|money",
    "months":["Jan",…,"Dec"],
    "current":{"label":"2026","values":[…12, null where absent]},
    "prior":{"label":"2025","values":[…12]},"source":"…","caution":"…"}],
 "notes":["…"]}
```

- `verdict` is rule 1. If it is present, it is the headline. If it is absent, render
  nothing in its place — never invent one.
- `value` and `delta` arrive **pre-formatted**. Never reformat, round, recompute or
  infer from them.
- `caution` is rule 6's payload and the most important field on the page. It is a
  computed condition that appears and disappears by itself. Mark the tile, and open
  the full text on click. Three exist today: a flat year hiding a recent fall, an
  invoice-dated figure lagging rather than falling, and a new-customer count
  inflated by records that never came back. Each would mislead someone who read only
  the headline number.
- A group is a section, a metric is a tile, a series is a chart. **The page must
  render a shape it has not seen before without a code change.** Adding a metric is
  adding a tile to the data, never editing the page.

## Hard rules

- **Never invent a number.** No sample rows, no placeholder figures, no "realistic"
  examples, no lorem. Every figure here gets quoted in a room where its source is
  not visible.
- **No decedent or family data, ever** — not in content, a comment, a fixture or an
  example. This company moves people's relatives. Funeral home business names are
  fine; nothing else about a shipment is.
- **Provenance in the header, always**: as-of date, source string, how long ago it
  was built. Past twelve hours, say so. A stale figure must never look current.
- **`tone` only tints.** The delta string carries its own sign, so colour is never
  the only thing saying which way a number went.

## The brand — exact values, not your taste

CSI Brand & Marketing Kit v1, direction "Deep Field". Two grounds, no third.

```
navy   #071A2E   dark ground: header, inset panels
bone   #F5F2EC   light ground: the page surface
ink    #0A0F14   text on bone
cyan   #0088B3   the signal: eyebrows, rules, interactive affordance
gold   #E3B341   cautions only, under 5% of the page
slate  #3A444E   body      mute #6A7480  secondary
series #007BC0 current year · #C98B2E prior year
```

**Archivo** 400–800 structural, **IBM Plex Mono** 400/500 for eyebrows, labels, axis
ticks and metadata. Google Fonts, pinned versions. Tabular figures on every numeral.
Headings −0.035em; mono +0.2em uppercase.

Dark mode is *selected*, not an inverted filter: its own surfaces, its own steps from
the same ramps, under `@media (prefers-color-scheme: dark)` guarded by
`:root:not([data-theme="light"])` and again under `:root[data-theme="dark"]`.

**The series pair passes a full colourblind-separation check on both surfaces. Do not
substitute it on taste.** If you change it, revalidate it.

## Layout

- **Header** on navy: lockup, title, one mono metadata row (freshness dot, as-of,
  source).
- **The answer** immediately below, on bone, as the largest block on the page.
- **Tiles**, grouped under a mono section label and a hairline rule. A tile is a
  large tabular numeral, a mono label, the delta, and a marker when flagged. Use
  `auto-fill`, not `auto-fit`, or a group of two stretches across the page.
- **Charts**, one per series, side by side.
- **Notes** last, under a rule.
- **Click anything** → right-hand drawer: value large, label, comparison, how it is
  counted, the caution in full, source, as-of. Escape and scrim click both close;
  focus moves to the close control and is trapped.

## Charts — these are not stylistic

- **One axis per chart. Never a dual axis.** Different scales get different charts.
  This is the most common dashboard mistake there is.
- Two series: current solid, prior dashed. **Both direct-labelled at their last
  point**, plus a legend. Identity never rests on colour alone.
- Thin marks: 2px lines, recessive gridlines, mono ticks, no value on every point.
- **Crosshair and tooltip on hover**, reading both series for the month under the
  pointer.
- **A table view toggle beside every chart** — the accessibility relief, and what
  someone uses to copy a figure.
- A `null` is a **gap, never a zero**.
- The series stops at the last closed month by design; the month in progress is on
  the tiles as month-to-date. **Never draw a half-month as a short bar** — it reads
  as a collapse.

## Motion — specific, or leave it out

Attentive, not animated. Four places, nothing else:

1. **Numerals count up** from zero on first paint, ~600ms eased out, staggered ~40ms.
   Tabular figures so nothing reflows.
2. **Chart lines draw in** left to right via `stroke-dasharray`/`stroke-dashoffset`,
   ~900ms, prior year then current.
3. **Caution markers breathe** — a 3s opacity pulse, never faster. The one thing on
   the page asking to be clicked.
4. **The drawer** slides from the right in 200ms, scrim fading beneath.

Nothing flashes more than three times a second. All of it collapses to the finished
state under `prefers-reduced-motion: reduce` — the plain rule *is* the finished look;
the animation starts from `@starting-style` or a `from` frame.

## What this must not look like

No purple or neon gradients. No glassmorphism, blur-behind, or glow. No shadow
heavier than a soft 8px lift on hover. No emoji. No icon for its own sake. No
sparkline crammed in a KPI tile. No donut, gauge or progress ring. No "vs last
period" badge repeating the delta. No card that exists to fill a grid cell.

**Calm, not busy.** Five seconds to know whether to worry.

## Technical

Single self-contained HTML file: inline CSS, vanilla JS, no build step, no framework.
A charting library only from cdnjs or jsdelivr at an exact pinned version — but
hand-written inline SVG is lighter, themes correctly from CSS variables, and is
preferred. Set values with `textContent`, never by building HTML strings: this data
is shared state and is untrusted input. Works at 390px with a 16px gutter and no
horizontal scroll.

## Before you call it done

1. Render it and look at it, light and dark. Do not ship a layout you have not seen.
2. Delete the data and look again. The empty state is what a reader hits on a bad
   day; it must read as deliberate.
3. Shrink to 390px. Nothing overflows.
4. Tab through it. Every tile reachable, focus trapped in the drawer.
5. Cover the top third. Can you still tell what the screen is saying? If yes, the
   answer block is not doing its job.
6. Confirm there is not one number on screen that did not come out of the JSON.

---

## Notes for Ethan — not part of the prompt

**What the article adds that my first draft lacked.** Its argument is right and my
draft missed most of it. I had the failure states and the side-panel detail, but not
the two things it leads with: name the answer and the reader before designing, and
put the answer at the top as a condition. I checked the live dashboard against its
test and it fails — seven tiles of identical weight, every delta tinted, nothing
telling the eye where to look. That is the christmas tree it describes. Rules 1–7
above are its argument, adapted.

**One thing it says that I have deliberately bent.** It recommends a simpler screen
for a reader who knows less. Your primary reader is an expert, so the prompt asks
for density and quiet accents — but it still demands the answer at the top, because
even an expert benefits from being told what changed since they last looked.

**Three things wrong with the template you found, for this use.**
- *"realistic sample rows, including edge cases like failed or delayed items"* — the
  most dangerous line in it. Fabricated rows are why generic dashboards look
  plausible and say nothing, and in a death-care business they are a §7.2 and §7.3
  problem, not a style one.
- *"revolutionary, awe-inspiring, amazing"* — superlatives give a model nothing to
  aim at; the reliable output is more decoration. Every instruction above is a
  constraint instead.
- *The generic palette (`#F8F9FA`, `#FFFFFF`)* — you have a real brand system with
  validated series colours. A blog's palette throws that away.

**Two findings from their last run, worth passing on.**
1. Their series now reaches **October** — the stale-CSV problem is gone.
2. Only two cautions fired, not three, and that is my bug. The "recent" window used
   `months_back(today, 3)`, which from November reaches back to **August — four
   months**. A strong August diluted the September-to-November fall of −3.4% below
   the threshold, so the softening never flagged. Fixed in the repo
   (`build_dashboard_payload.py`, now v2.1.0, window corrected and 41 tests green).
   **Send them the updated script**, or their next run will keep missing it.
3. v2.1.0 also computes the `verdict` the prompt's rule 1 needs. v2.0.0 does not, so
   until they take the update, that block has nothing to render.
