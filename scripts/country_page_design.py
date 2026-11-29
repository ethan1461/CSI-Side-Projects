"""The visual design for the repatriation country pages.

PURPOSE
    Separated from `build_country_pages.py` so content and appearance change
    independently. The generator decides *what* a page says; this module decides how
    it looks.

WHERE THE DESIGN COMES FROM
    Cargo Sales International's **current website** brand kit, documented from
    cargosalesintl.com (`styles.min.css` v1.14, captured 2026-11-29). Colours, type,
    spacing, radii and component behaviour are the site's, not this module's taste.
    Tokens are mirrored into `assets/brand/csi-tokens.css`.

    These pages are going onto that website now, so they match that website now. CSI
    is separately building a new site against the marketing brand kit ("Deep Field",
    navy/bone/cyan with Archivo); when that lands, the tokens in this module are the
    single place to change.

    Three rules from the current kit that are easy to break by accident:

      - **White carries the page.** Navy is the anchor — one band, the footer, the
        header pill. The lighter blues appear only in large titles and the logo.
      - **There are no warm accents. Do not add one.** The kit says this in those
        words. An earlier draft tinted each country's hero with its flag colours;
        that is exactly the warm accent the kit forbids, so the motif is brand blues
        only and destinations differ by geometry alone.
      - **csi-blue and csi-teal sit near 4:1 on white**, so they are for 24px-plus
        text, icons and fills — never paragraphs.

WHY EVERY PAGE IS SELF-CONTAINED
    The CSS is inlined rather than linked. A linked stylesheet is a second file, and
    the moment a page is opened on its own — emailed, previewed in a CMS, sent to the
    agency — it renders as bare Times New Roman and looks like nothing. These pages
    get passed around before they are published.

    When they are built into the site template, drop this CSS and let the site's own
    `styles.min.css` take over; the markup follows the kit's component patterns.

WHAT THIS DESIGN IS COMPETING WITH
    The nearest competitor's country pages lead with full-bleed destination
    photography, keep a phone number visible at all times, and put a shipment request
    form on the page. Those three work and are matched here. What they do not have is
    substance: their page names five countries and says its people are experienced.
    Ours states what each destination actually requires, document by document, with
    sources. So the checklist sits above the marketing.

IMAGERY
    `hero_image` points at a photograph; where there is none, a generated motif
    stands in. `HERO_IMAGE_BRIEF` says what to source, and it matters: the obvious
    choice is a skyline or a landmark at golden hour, which is the travel-brochure
    register this subject cannot carry.

PRIVACY, AND A DELIBERATE DIFFERENCE FROM THE COMPETITOR (`CLAUDE.md` §7.2)
    Their request form asks for the deceased's name. Ours does not, and must not. A
    quote needs the route, the weight and the service — not a decedent's identity —
    so collecting it at first contact puts a family's name in a web form for no
    operational gain. The name belongs in the booking system, after a conversation.

TONE (`CLAUDE.md` §7.4, and the kit's own voice rules)
    Calm, clean, dependable. Plain provable claims. Never salesy. The kit's own line:
    "The subject is a family's loss, so the brand reads as competent and quiet."

OWNER   marketing-lead · DATE 2026-11-29 · VERSION 3.0.0
"""

from __future__ import annotations

import hashlib
import html
from dataclasses import dataclass, field

# ------------------------------------------------------- brand tokens (the kit)

NAVY = "#1b4a79"  # csi-navy. Primary: nav, pill, band, footer, headings.
BLUE = "#2386b3"  # csi-blue. Large section titles and hover only.
TEAL = "#3987ab"  # csi-teal. Service-page headings, breadcrumb band.
LINK = "#1a78a1"  # csi-link. Safe for text at 4.95:1 on white.
FORM = "#167dc1"  # csi-form. Input borders.
LOGO_SKY = "#3086af"
GRADIENT_START = "#1f4d7b"
GRADIENT_END = "#4f7399"
OUTLINE_INK = "#345e89"
FOOTER_RULE = "#7692af"
SURFACE = "#ffffff"
SURFACE_ALT = "#f9f9f9"
INK = "#000000"
TEXT_FORM = "#393939"
TEXT_MUTED = "#616161"
SHADOW_CARD = "0 9px 22px 0 rgba(0,0,0,0.2)"
SHADOW_HEADER = "0 2px 5px rgba(0,0,0,0.1)"
CONTAINER = "1200px"

FONTS = (
    "https://fonts.googleapis.com/css2?family=Bebas+Neue&"
    "family=Open+Sans:wght@300;400;500;600;700&"
    "family=Roboto:wght@400;700&display=swap"
)

# The site's own published proof points, from the kit's StatCard spec. These are
# CSI's live public claims, so the pages state them exactly as the site states them
# rather than inventing a variant (`CLAUDE.md` §7.3).
#
# Note for whoever maintains this: the site says "+24 years" and `CLAUDE.md` §1 says
# 23. The pages use the site's figure because they sit beside pages making that
# claim, and one site contradicting itself is the worse error. Raised with Ethan.
#
# "100% female owned" was removed on Ethan's instruction, 2026-11-29, even though the
# live site publishes it. Do not reinstate it without asking him.
SITE_PROOF = (
    ("+100k", "Cases safely shipped"),
    ("+24", "Years of logistics experience"),
    ("24 hrs", "We are not a call center"),
)

HERO_IMAGE_BRIEF = """\
Brief for the hero photograph, one per destination.

WHAT TO LOOK FOR
  - Somewhere a family is from, not somewhere a tourist goes: a street, a hillside,
    a doorway, a harbour, farmland, a town at distance.
  - Quiet and still. Early or overcast light rather than golden hour.
  - Muted and cool. It sits under a navy scrim with white text across it, so busy or
    high-contrast frames fail, and warm frames fight the brand (the kit: "There are
    no warm accents").
  - Landscape, 2000px wide or more.

WHAT TO AVOID, AND THIS IS THE PART THAT GOES WRONG
  - Travel-brochure imagery: skylines at sunset, floodlit landmarks, beaches,
    parasols, festivals, crowds. The nearest competitor leads with exactly this and
    it reads as a holiday advertisement on a page about a death.
  - Religious statuary and places of worship. The person being carried home may not
    share that faith, and the page cannot assume one.
  - Faces, and anyone identifiable.
  - Anything funerary: coffins, hearses, cemeteries, flowers, candles.
  - Aircraft interiors, cargo holds, pallets, freight.

THE TEST
  Read the headline over the image as if you were a family who lost someone this
  week. If it would feel like an advertisement, it is the wrong image.

LICENSING
  Royalty-free commercial licence only. Editorial-use-only assets cannot be used on
  a commercial page, and stock libraries mix the two in the same search results.

FILENAMES
  `assets/hero/<slug>.jpg`, matching the slug column in `manifest.csv` — so
  `assets/hero/guatemala.jpg`. A page with no file falls back to the generated motif
  automatically; nothing breaks and nothing looks unfinished.
"""


@dataclass(frozen=True)
class Cta:
    """One call to action. `primary` gets the gradient; others get the outline."""

    label: str
    href: str
    primary: bool = False


@dataclass
class Page:
    """Everything the shell needs to render one page."""

    title: str
    description: str
    canonical: str
    ld: str
    body: str
    robots: str = ""


@dataclass
class Chrome:
    """Site-wide values every page shares."""

    phone_display: str
    phone_href: str
    email: str
    booking_href: str = "#request"
    index_href: str = "index.html"
    logo_color: str = "../assets/brand/csi-logo-color.webp"  # on white: header
    logo_white: str = "../assets/brand/csi-logo-white.webp"  # on navy: footer
    favicon: str = "../assets/brand/csi-favicon.webp"
    associations: list[str] = field(default_factory=list)


def esc(value: object) -> str:
    """Everything interpolated into markup goes through here."""
    return html.escape(str(value), quote=True)


def motif_svg(name: str) -> str:
    """A deterministic abstract hero for one destination.

    Brand blues only — the kit forbids warm accents — so destinations differ by
    geometry rather than colour: where the flight arc sits, how far it bows, where
    the contour bands fall. Same name, same image, every build.
    """
    seed = int(hashlib.sha256(name.encode("utf-8")).hexdigest()[:12], 16)
    drift = seed % 80 - 40
    bow = 130 + (seed >> 8) % 90
    lift = 60 + (seed >> 16) % 70

    bands = "".join(
        f'<path d="M0 {470 + i * 52 + drift // (i + 2)} '
        f"Q 600 {470 + i * 52 + drift // (i + 2) - bow // (i + 2)} "
        f'1200 {470 + i * 52 + drift // (i + 3)}" '
        f'stroke="{LOGO_SKY if i % 2 else BLUE}" stroke-width="{1.6 - i * 0.2:.1f}" '
        f'fill="none" opacity="{0.4 - i * 0.07:.2f}"/>'
        for i in range(4)
    )
    origin_y = 560 - lift // 3
    arrive_y = 300 - lift // 2

    return f"""<svg viewBox="0 0 1200 700" xmlns="http://www.w3.org/2000/svg" \
role="img" aria-label="Abstract flight path motif for {esc(name)}" \
preserveAspectRatio="xMidYMid slice">
<defs>
<linearGradient id="f" x1="0" y1="0" x2="1" y2="1">
<stop offset="0%" stop-color="#143a5f"/><stop offset="100%" stop-color="{NAVY}"/>
</linearGradient>
<linearGradient id="a" x1="0" y1="0" x2="1" y2="0">
<stop offset="0%" stop-color="{LOGO_SKY}" stop-opacity="0.12"/>
<stop offset="55%" stop-color="{LOGO_SKY}" stop-opacity="0.95"/>
<stop offset="100%" stop-color="{BLUE}" stop-opacity="0.35"/>
</linearGradient>
<radialGradient id="g" cx="0.74" cy="0.26" r="0.62">
<stop offset="0%" stop-color="{BLUE}" stop-opacity="0.3"/>
<stop offset="100%" stop-color="{BLUE}" stop-opacity="0"/>
</radialGradient>
</defs>
<rect width="1200" height="700" fill="url(#f)"/>
<rect width="1200" height="700" fill="url(#g)"/>
{bands}
<path d="M140 {origin_y} Q 600 {170 - lift} 1080 {arrive_y}" stroke="url(#a)"
 stroke-width="2.6" fill="none" stroke-linecap="round"/>
<circle cx="140" cy="{origin_y}" r="5" fill="{LOGO_SKY}" opacity="0.9"/>
<circle cx="1080" cy="{arrive_y}" r="7" fill="{LOGO_SKY}"/>
<circle cx="1080" cy="{arrive_y}" r="16" fill="none" stroke="{LOGO_SKY}"
 stroke-width="1" opacity="0.45"/>
</svg>"""


# ------------------------------------------------------------------ the page


def css() -> str:
    """One stylesheet, inlined into every page, built on the kit's tokens."""
    return f"""
*,*::before,*::after{{box-sizing:border-box}}
:root{{
--csi-navy:{NAVY};--csi-blue:{BLUE};--csi-teal:{TEAL};--csi-link:{LINK};
--csi-form:{FORM};--logo-sky:{LOGO_SKY};--gradient-start:{GRADIENT_START};
--gradient-end:{GRADIENT_END};--btn-outline-ink:{OUTLINE_INK};
--footer-rule:{FOOTER_RULE};--surface:{SURFACE};--surface-alt:{SURFACE_ALT};
--ink:{INK};--text-form:{TEXT_FORM};--text-muted:{TEXT_MUTED};
--border:#e5e5e5;--divider:#e0e4e5;
--shadow-card:{SHADOW_CARD};--shadow-header:{SHADOW_HEADER};
--font-display:Roboto,"Helvetica Neue",Arial,sans-serif;
--font-body:"Open Sans","Segoe UI",Arial,sans-serif;
--font-banner:"Bebas Neue",Impact,"Arial Narrow",sans-serif;
}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--surface);color:var(--ink);
font:400 18px/1.5 var(--font-body);-webkit-font-smoothing:antialiased;
overflow-x:hidden}}
a,p,li,td,summary{{overflow-wrap:anywhere}}
img,svg{{max-width:100%;display:block}}
a{{color:var(--csi-link)}}
.wrap{{max-width:{CONTAINER};width:80%;margin:0 auto}}
@media (max-width:992px){{.wrap{{width:88%}}}}
@media (max-width:575px){{.wrap{{width:100%;padding:0 18px}}}}

/* ---- buttons: the kit's four treatments ---- */
.btn{{display:inline-flex;align-items:center;justify-content:center;
padding:12px 30px;border-radius:5px;font:700 18px/1.5 var(--font-body);
text-transform:uppercase;text-decoration:none;border:0;cursor:pointer;
white-space:nowrap;max-width:100%}}
/* A destination name can make a button wider than a phone. Let it wrap rather
   than push the whole page sideways. */
@media (max-width:620px){{.btn{{white-space:normal;text-align:center}}}}
.btn-primary{{background:linear-gradient(var(--gradient-start),var(--gradient-end));
color:#fff}}
.btn-primary:hover{{background:var(--csi-blue)}}
.btn-outline{{background:transparent;color:#fff;
border:2px solid rgba(255,255,255,.7)}}
.btn-outline:hover{{border-color:#fff}}
/* A documented extension to the kit's four treatments. On navy, the primary
   gradient (#1f4d7b -> #4f7399) sits too close to the ground to read as a button,
   so on dark sections it inverts to white with a navy label — the nav pill
   reversed. Brand colours only; no new hue is introduced. */
.hero .btn-primary,.band .btn-primary{{background:#fff;color:var(--csi-navy)}}
.hero .btn-primary:hover,.band .btn-primary:hover{{background:#e8eef4}}
.btn-pill{{background:var(--csi-navy);color:#fff;padding:10px 20px;
font:500 18px/1.5 var(--font-body);text-transform:none}}
.btn-pill:hover{{background:var(--csi-blue)}}

/* ---- header: utility bar + nav, per the kit ---- */
.topbar{{background:var(--surface);border-bottom:1px solid var(--border);
font:600 18px/1.5 var(--font-body)}}
.topbar .wrap{{display:flex;justify-content:flex-end;align-items:center;gap:14px;
padding:9px 0}}
.topbar a{{color:var(--ink);text-decoration:none}}
.topbar a:hover{{color:var(--csi-blue)}}
.topbar .sep{{color:var(--border)}}
.main-header{{position:sticky;top:0;z-index:60;background:var(--surface);
box-shadow:var(--shadow-header)}}
.main-header .wrap{{display:flex;align-items:center;justify-content:space-between;
gap:24px;padding:12px 0}}
.logo img{{width:170px;height:auto}}
.navbar{{display:flex;align-items:center;gap:30px}}
.navbar a:not(.btn){{font:500 18px/1.5 var(--font-body);color:var(--csi-navy);
text-decoration:none}}
.navbar a:not(.btn):hover{{color:var(--csi-blue)}}

/* ---- hero banner: Bebas Neue over photography, per the kit ---- */
.hero{{position:relative;background:var(--csi-navy);color:#fff;isolation:isolate}}
.hero .media{{position:absolute;inset:0;z-index:-2;overflow:hidden}}
.hero .media img,.hero .media svg{{width:100%;height:100%;object-fit:cover}}
.hero .scrim{{position:absolute;inset:0;z-index:-1;
background:linear-gradient(100deg,rgba(13,38,64,.93) 0%,rgba(13,38,64,.8) 44%,
rgba(13,38,64,.42) 100%)}}
.hero.motif .scrim{{background:linear-gradient(100deg,rgba(13,38,64,.8) 0%,
rgba(13,38,64,.46) 52%,rgba(13,38,64,.08) 100%)}}
.hero .wrap{{padding:72px 0 64px}}
.hero .inner{{max-width:42rem}}
.crumb{{font:400 16px/1.5 var(--font-body);color:#bcd0e2;margin-bottom:20px}}
.crumb a{{color:#bcd0e2;text-decoration:none}}
.crumb a:hover{{color:#fff;text-decoration:underline}}
.hero h1{{font:400 clamp(2.4rem,5.2vw,65px)/1.08 var(--font-banner);
letter-spacing:2px;text-transform:uppercase;margin:0 0 20px;text-wrap:balance}}
.hero .lead{{font:300 clamp(1.05rem,2vw,22px)/1.4 var(--font-body);color:#dbe6f0;
margin:0 0 22px;max-width:34em}}
.proof{{display:inline-flex;align-items:baseline;gap:12px;padding:14px 22px;
border-radius:5px;background:rgba(255,255,255,.1);
border:1px solid rgba(255,255,255,.2);margin-bottom:26px}}
.proof .n{{font:700 40px/1 var(--font-body)}}
.proof .t{{font-size:16px;color:#cfdde9}}
.actions{{display:flex;flex-wrap:wrap;gap:14px}}

/* ---- stat cards ---- */
.stats{{background:var(--surface-alt);padding:50px 0}}
.stats .row{{display:grid;grid-template-columns:repeat(3,1fr);gap:30px}}
.stat{{background:var(--surface);border-radius:20px;box-shadow:var(--shadow-card);
padding:34px 24px;text-align:center}}
.stat .n{{font:700 44px/1.2 var(--font-body);color:var(--csi-navy)}}
.stat .l{{font:400 16px/1.3 var(--font-body);text-transform:uppercase;
color:var(--text-muted);margin-top:8px;letter-spacing:.04em}}

/* ---- sections ---- */
section{{padding:70px 0}}
h2{{font:400 clamp(1.8rem,3.6vw,50px)/1.2 var(--font-display);
color:var(--csi-blue);margin:0 0 20px;text-wrap:balance}}
h2.navy{{color:var(--csi-navy);font-weight:700;text-transform:uppercase}}
h3{{font:600 20px/1.3 var(--font-body);color:var(--csi-navy);margin:0 0 8px}}
.eyebrow{{font:700 14px/1.3 var(--font-body);letter-spacing:2px;
text-transform:uppercase;color:var(--csi-teal);margin-bottom:12px}}
.intro{{font:300 22px/1.4 var(--font-body);color:var(--text-form);max-width:60ch;
margin:0 0 36px}}
p{{margin:0 0 16px}}

/* ---- checklist ---- */
.docs{{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));
gap:24px}}
.doc{{background:var(--surface);border-radius:20px;box-shadow:var(--shadow-card);
padding:28px 30px;display:flex;flex-direction:column}}
.doc p{{margin:0;font-size:17px;color:var(--text-form)}}
.who{{align-self:flex-start;margin-top:auto;padding-top:18px}}
.who b{{display:inline-block;padding:5px 13px;border-radius:5px;
background:rgba(35,134,179,.12);color:var(--csi-link);
font:700 12px/1.3 var(--font-body);letter-spacing:1.4px;text-transform:uppercase}}
.reqs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(265px,1fr));
gap:26px;margin-top:36px}}
.req{{border-left:3px solid var(--csi-teal);padding:4px 0 4px 18px}}
.req p{{margin:0;font-size:17px;color:var(--text-form)}}
.note{{margin-top:36px;padding:24px 26px;background:var(--surface-alt);
border-radius:20px;font-size:16px;color:var(--text-muted)}}
.note.warn{{border-left:4px solid var(--csi-teal)}}
.note p{{margin:0}}
details{{margin-top:16px}}
details summary{{cursor:pointer;font-weight:600;color:var(--csi-navy)}}
details ul,details ol{{margin:12px 0 0;padding-left:22px;font-size:16px;
color:var(--text-form)}}
details li{{margin-bottom:8px}}

/* ---- features / faq / table ---- */
.feats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));
gap:34px}}
.feat p{{margin:0;font-size:17px;color:var(--text-form)}}
.feat .rule{{width:34px;height:3px;background:var(--csi-teal);margin-bottom:14px}}
.faq{{max-width:74ch}}
.faq details{{border-bottom:1px solid var(--divider);padding:20px 0;margin:0}}
.faq summary{{font-size:19px}}
.faq details p{{margin:12px 0 0;color:var(--text-form);font-size:17px}}
table{{border-collapse:collapse;width:100%;max-width:460px;font-size:17px}}
th,td{{text-align:left;padding:11px 14px;border-bottom:1px solid var(--divider)}}
th{{font:700 14px/1.3 var(--font-body);letter-spacing:1.6px;text-transform:uppercase;
color:var(--text-muted)}}
td:last-child,th:last-child{{text-align:right}}

/* ---- band + request form ---- */
.band{{background:var(--csi-navy);color:#fff;text-align:center;padding:80px 0}}
.band h2{{font:700 clamp(1.9rem,4vw,60px)/1.1 var(--font-display);
text-transform:uppercase;color:#fff;margin:0 auto 20px;max-width:20ch}}
.band p{{font:300 22px/1.4 var(--font-body);color:#d4e1ed;max-width:54ch;
margin:0 auto 30px}}
.band .actions{{justify-content:center}}
.request{{background:var(--surface-alt);padding:70px 0}}
.request .inner{{display:grid;grid-template-columns:.85fr 1.15fr;gap:50px;
align-items:start}}
.request .phone{{margin-top:26px;padding-top:24px;
border-top:1px solid var(--divider)}}
.request .phone .big{{font:700 30px/1.2 var(--font-body);color:var(--csi-navy);
margin-top:8px}}
.request .phone a{{color:var(--csi-navy);text-decoration:none}}
.card{{background:var(--surface);border-radius:20px;box-shadow:var(--shadow-card);
padding:34px}}
.fields{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
.f{{display:flex;flex-direction:column;gap:7px}}
.f.wide{{grid-column:1/-1}}
.f label{{font:600 15px/1.3 var(--font-body);color:var(--text-form)}}
.f input,.f select,.f textarea{{font:400 17px/1.5 var(--font-body);padding:11px 13px;
border:1px solid var(--csi-form);border-radius:0;background:var(--surface);
color:var(--text-form);width:100%}}
.f input:focus,.f select:focus,.f textarea:focus{{outline:2px solid var(--csi-navy);
outline-offset:1px}}
.f textarea{{min-height:90px;resize:vertical}}
.card .btn{{width:100%;margin-top:22px;padding:15px}}
.card .fine{{font-size:14px;color:var(--text-muted);margin:16px 0 0}}

/* ---- places + footer ---- */
.places{{columns:3;column-gap:34px;list-style:none;padding:0;margin:0;font-size:17px}}
.places li{{margin-bottom:9px;break-inside:avoid}}
.places a{{text-decoration:none}}
.places a:hover{{text-decoration:underline}}
footer{{background:var(--csi-navy);color:#fff;padding:60px 0 34px}}
footer img{{width:190px;margin-bottom:22px}}
footer a{{color:#fff;font-weight:300}}
footer .cols{{display:grid;grid-template-columns:1.4fr 1fr;gap:50px}}
footer .h{{font:700 14px/1.3 var(--font-body);letter-spacing:2px;
text-transform:uppercase;margin-bottom:20px}}
footer .fine{{margin-top:30px;padding-top:20px;
border-top:1px solid var(--footer-rule);font-size:15px;font-weight:300;
color:#d4e1ed;max-width:76ch}}

@media (max-width:992px){{
.request .inner{{grid-template-columns:1fr;gap:34px}}
.stats .row{{grid-template-columns:repeat(2,1fr)}}
.places{{columns:2}}
.navbar a:not(.btn){{display:none}}
footer .cols{{grid-template-columns:1fr;gap:30px}}
}}
@media (max-width:768px){{
.topbar{{font-size:15px}}
.topbar .wrap{{justify-content:center;flex-wrap:wrap;gap:8px}}
.logo img{{width:140px}}
}}
@media (max-width:575px){{
.stats .row,.fields{{grid-template-columns:1fr}}
.places{{columns:1}}
section,.request,.band{{padding:44px 0}}
.hero .wrap{{padding:48px 0 44px}}
.card{{padding:22px}}
.intro{{font-size:19px}}
}}
@media print{{.topbar,.main-header,.request,.band,footer{{display:none}}
.hero{{background:#fff;color:#000}}.hero .media,.hero .scrim{{display:none}}
.hero h1,.hero .lead,.crumb{{color:#000}}}}
"""


def header(chrome: Chrome) -> str:
    """The site's own two-row header: utility bar, then logo and nav."""
    return f"""<div class="topbar"><div class="wrap">
<a href="tel:{esc(chrome.phone_href)}">{esc(chrome.phone_display)}</a>
<span class="sep">|</span>
<a href="mailto:{esc(chrome.email)}">{esc(chrome.email)}</a>
</div></div>
<header class="main-header"><div class="wrap">
<a class="logo" href="/"><img src="{esc(chrome.logo_color)}"
alt="Cargo Sales International" width="170" height="84"></a>
<nav class="navbar">
<a href="{esc(chrome.index_href)}">Destinations</a>
<a href="#documents">What you need</a>
<a href="#questions">Questions</a>
<a class="btn btn-pill" href="{esc(chrome.booking_href)}">Get a quote</a>
</nav></div></header>"""


def hero(
    *,
    crumbs: str,
    title: str,
    lede: str,
    media: str,
    has_photo: bool,
    ctas: list[Cta],
    proof_number: str = "",
    proof_text: str = "",
) -> str:
    """The interior-page photo banner: Bebas Neue over imagery, per the kit."""
    proof = ""
    if proof_number:
        proof = (
            f'<div class="proof"><span class="n">{esc(proof_number)}</span>'
            f'<span class="t">{esc(proof_text)}</span></div>'
        )
    buttons = "".join(
        f'<a class="btn {"btn-primary" if c.primary else "btn-outline"}" '
        f'href="{esc(c.href)}">{esc(c.label)}</a>'
        for c in ctas
    )
    return f"""<section class="hero{"" if has_photo else " motif"}">
<div class="media">{media}</div><div class="scrim"></div>
<div class="wrap"><div class="inner">
<div class="crumb">{crumbs}</div>
<h1>{esc(title)}</h1>
<p class="lead">{esc(lede)}</p>
{proof}
<div class="actions">{buttons}</div>
</div></div></section>"""


def stat_cards() -> str:
    """The site's own proof points, stated exactly as the site states them."""
    cards = "".join(
        f'<div class="stat"><div class="n">{esc(number)}</div>'
        f'<div class="l">{esc(label)}</div></div>'
        for number, label in SITE_PROOF
    )
    return (
        f'<div class="stats"><div class="wrap"><div class="row">{cards}</div>'
        "</div></div>"
    )


def request_form(chrome: Chrome, destination: str = "") -> str:
    """The shipment request.

    No decedent name field, deliberately — see this module's docstring. A quote needs
    the route, the weight and the service; a family's name belongs in the booking
    system after a conversation, not in a web form.
    """
    preset = (
        f'value="{esc(destination)}"' if destination else 'placeholder="City, country"'
    )
    return f"""<section class="request" id="request"><div class="wrap">
<div class="inner">
<div>
<div class="eyebrow">Request a shipment</div>
<h2 class="navy">Tell us the route</h2>
<p class="intro" style="margin-bottom:0">We will come back with options, not one
price and one routing &mdash; the choices, and what each one means for timing.
There is no booking fee on any of them.</p>
<div class="phone"><div class="eyebrow" style="margin-bottom:0">Or speak to someone
now, any hour of any day</div>
<div class="big"><a href="tel:{esc(chrome.phone_href)}">
{esc(chrome.phone_display)}</a></div>
<p style="margin:10px 0 0"><a href="mailto:{esc(chrome.email)}">
{esc(chrome.email)}</a></p></div>
</div>
<form class="card" method="post" action="{esc(chrome.booking_href)}">
<div class="fields">
<div class="f wide"><label for="home">Funeral home</label>
<input id="home" name="home" required autocomplete="organization"></div>
<div class="f"><label for="name">Your name</label>
<input id="name" name="name" required autocomplete="name"></div>
<div class="f"><label for="phone">Phone</label>
<input id="phone" name="phone" type="tel" required autocomplete="tel"></div>
<div class="f wide"><label for="email">Email</label>
<input id="email" name="email" type="email" required autocomplete="email"></div>
<div class="f"><label for="origin">Origin city or gateway</label>
<input id="origin" name="origin" required></div>
<div class="f"><label for="dest">Destination</label>
<input id="dest" name="destination" required {preset}></div>
<div class="f"><label for="service">Service</label>
<select id="service" name="service"><option>Full remains</option>
<option>Cremated remains</option><option>Not sure yet</option></select></div>
<div class="f"><label for="weight">Approximate weight (lbs)</label>
<input id="weight" name="weight" inputmode="numeric"></div>
<div class="f wide"><label for="notes">Anything we should know</label>
<textarea id="notes" name="notes"></textarea></div>
</div>
<button class="btn btn-primary" type="submit">Request a shipment</button>
<p class="fine">We do not ask for the name of the person in your care on this form.
That belongs in a conversation, not a web form, and we do not need it to quote.</p>
</form>
</div></div></section>"""


def closing_band(chrome: Chrome, destination: str) -> str:
    """The navy statement band the kit specifies, used as the closing call."""
    return f"""<section class="band"><div class="wrap">
<h2>We are not a call center</h2>
<p>A named agent is on the desk right now, at any hour of any day, who can tell you
what this route needs and what it will take.</p>
<div class="actions">
<a class="btn btn-primary" href="{esc(chrome.booking_href)}">Request a shipment to
{esc(destination)}</a>
<a class="btn btn-outline" href="tel:{esc(chrome.phone_href)}">
{esc(chrome.phone_display)}</a>
</div></div></section>"""


def footer(chrome: Chrome) -> str:
    """Navy footer with the white logo, per the kit."""
    return f"""<footer><div class="wrap">
<div class="cols">
<div>
<img src="{esc(chrome.logo_white)}" alt="Cargo Sales International"
width="190" height="94">
<p style="font-weight:300;color:#d4e1ed;max-width:46ch">Mortuary transport since
2000. Eight United States gateways, consular paperwork handled, and a named agent
reachable at any hour of any day.</p>
</div>
<div>
<div class="h">Contact</div>
<p><a href="tel:{esc(chrome.phone_href)}">{esc(chrome.phone_display)}</a></p>
<p><a href="mailto:{esc(chrome.email)}">{esc(chrome.email)}</a></p>
<p><a href="{esc(chrome.index_href)}">All destinations</a></p>
</div>
</div>
<p class="fine">Cargo Sales International arranges air transportation for human
remains on behalf of funeral directors and funeral home groups. We do not work
directly with families.</p>
</div></footer>"""


def document(page: Page, chrome: Chrome) -> str:
    """The shell. Self-contained — the CSS is inlined, so this renders anywhere."""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(page.title)}</title>
<meta name="description" content="{esc(page.description)}">
{page.robots}<link rel="canonical" href="{esc(page.canonical)}">
<meta property="og:title" content="{esc(page.title)}">
<meta property="og:description" content="{esc(page.description)}">
<meta property="og:type" content="website">
<link rel="icon" href="{esc(chrome.favicon)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<style>{css()}</style>
<script type="application/ld+json">{page.ld}</script>
</head>
<body>
{page.body}
</body>
</html>
"""
