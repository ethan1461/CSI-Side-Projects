/**
 * Render a chart spec to a PNG for embedding in a Word document.
 *
 * WHY
 *   The dossier's score comparison was an ASCII bar chart made of block characters.
 *   Ethan's verdict: "This sucks, you have access to amazing tools to create
 *   beautiful research papers and this is what you gave me." He is right — Word
 *   takes images, and there was no reason to draw a chart in text.
 *
 * WHAT IT DRAWS
 *   Two forms, chosen with `"form"` in the spec:
 *
 *   - `"bars"` (the default) - a horizontal bar chart: one measure across several
 *     named rows. Right when the job is comparing magnitude across entities whose
 *     names are long enough to need a horizontal axis.
 *
 *   - `"range"` - a range-and-markers plot: a band from low to high, a dot at the
 *     base case, and tick markers for other named values. Right when each row is an
 *     uncertain estimate rather than a measurement, which is exactly the valuation
 *     case: a single bar for a number nobody knows is the chart equivalent of a
 *     point estimate with its assumptions hidden.
 *
 *   The range form encodes by shape as well as color - a band, a filled dot, a
 *   solid tick, a dashed tick - so identity never rests on color alone, and it
 *   carries a legend because more than one thing is plotted.
 *
 * DESIGN DECISIONS, AND WHY
 *   - **One hue, not a palette.** Every bar is the same measure, so this is a
 *     single-series magnitude chart. Giving each company its own color would imply
 *     a categorical distinction that does not exist. CSI navy, from the brand kit.
 *   - **Entities with no score get a dashed track and the words "not scored",**
 *     never a zero-length bar. A zero bar reads as "scored badly"; these are
 *     companies nobody has identified yet, which is a different fact entirely.
 *   - **Direct value labels on every bar.** With five rows that is not clutter, and
 *     it means the chart is readable without the axis.
 *   - Recessive gridlines, no chart junk, rounded data-ends anchored to the
 *     baseline, a 2px gap between the bar and its track.
 *
 * USAGE
 *   node scripts/render_chart.js <spec.json> <out.png>
 *
 *   The spec:
 *   {
 *     "title":    "...",
 *     "subtitle": "...",            optional
 *     "max":      100,
 *     "unit":     "/ 100",          optional, appended to each value label
 *     "rows": [
 *       {"label": "Company", "value": 75},
 *       {"label": "Company", "value": null, "note": "not scored — identity unknown"}
 *     ]
 *   }
 *
 * OWNER corpdev · DATE 2026-11-30 · VERSION 1.0.0
 */

const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const NAVY = "#1b4a79";
const BAND_FILL = "#c3d3e4"; // the uncertainty range: navy, heavily lightened
const MARKER = "#2386b3"; // csi-blue, for the target-price tick
const INK = "#1a1a1a";
const MUTED = "#6b7280";
const TRACK = "#e8ecf1";
const GRID = "#e3e8ee";

const ROW_H = 46;
const BAR_H = 20;
const LABEL_W = 250;
const VALUE_W = 74;
const PAD = { top: 20, right: 28, bottom: 36, left: 28 };
const PLOT_W = 540;

function esc(text) {
  return String(text).replace(/[&<>"]/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]
  );
}

function buildSvg(spec) {
  const rows = spec.rows || [];
  const max = spec.max || Math.max(...rows.map((r) => r.value || 0)) || 100;
  const plotX = PAD.left + LABEL_W;
  const width = plotX + PLOT_W + VALUE_W + PAD.right;
  const headH = spec.subtitle ? 58 : 36;
  const height = PAD.top + headH + rows.length * ROW_H + PAD.bottom;

  const ticks = [0, 0.25, 0.5, 0.75, 1].map((f) => Math.round(f * max));
  const x = (v) => plotX + (v / max) * PLOT_W;

  const parts = [];
  parts.push(
    `<text x="${PAD.left}" y="${PAD.top + 16}" font-size="16" font-weight="700" ` +
      `fill="${INK}" font-family="Arial, Helvetica, sans-serif">${esc(spec.title)}</text>`
  );
  if (spec.subtitle) {
    parts.push(
      `<text x="${PAD.left}" y="${PAD.top + 38}" font-size="12.5" fill="${MUTED}" ` +
        `font-family="Arial, Helvetica, sans-serif">${esc(spec.subtitle)}</text>`
    );
  }

  const top = PAD.top + headH;
  const bottom = top + rows.length * ROW_H;

  // Gridlines sit behind the bars and stay recessive.
  for (const t of ticks) {
    parts.push(
      `<line x1="${x(t)}" y1="${top - 6}" x2="${x(t)}" y2="${bottom}" ` +
        `stroke="${GRID}" stroke-width="1"/>`,
      `<text x="${x(t)}" y="${bottom + 20}" font-size="11" fill="${MUTED}" ` +
        `text-anchor="middle" font-family="Arial, Helvetica, sans-serif">${t}</text>`
    );
  }

  rows.forEach((row, i) => {
    const cy = top + i * ROW_H + ROW_H / 2;
    const barY = cy - BAR_H / 2;
    const scored = typeof row.value === "number";

    parts.push(
      `<text x="${plotX - 14}" y="${cy + 4}" font-size="13" ` +
        `fill="${scored ? INK : MUTED}" text-anchor="end" ` +
        `font-weight="${scored ? 600 : 400}" ` +
        `font-family="Arial, Helvetica, sans-serif">${esc(row.label)}</text>`
    );

    // The empty track, so an unscored row reads as "no data" and not as "zero".
    parts.push(
      `<rect x="${plotX}" y="${barY}" width="${PLOT_W}" height="${BAR_H}" rx="4" ` +
        `fill="${TRACK}"/>`
    );

    if (scored) {
      parts.push(
        `<rect x="${plotX}" y="${barY}" width="${Math.max(4, (row.value / max) * PLOT_W)}" ` +
          `height="${BAR_H}" rx="4" fill="${NAVY}"/>`,
        `<text x="${plotX + PLOT_W + 12}" y="${cy + 4}" font-size="13.5" ` +
          `font-weight="700" fill="${NAVY}" ` +
          `font-family="Arial, Helvetica, sans-serif">${row.value}${esc(spec.unit || "")}</text>`
      );
    } else {
      parts.push(
        `<text x="${plotX + 12}" y="${cy + 4}" font-size="12" fill="${MUTED}" ` +
          `font-style="italic" font-family="Arial, Helvetica, sans-serif">` +
          `${esc(row.note || "not scored")}</text>`
      );
    }
  });

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" ` +
    `viewBox="0 0 ${width} ${height}"><rect width="${width}" height="${height}" ` +
    `fill="#ffffff"/>${parts.join("")}</svg>`;
}

/**
 * Round an axis maximum up to a number a person would choose, so the quarter
 * ticks land on round values instead of $1.47M and $2.95M.
 */
function niceMax(value) {
  if (value <= 0) return 1;
  const magnitude = Math.pow(10, Math.floor(Math.log10(value)));
  for (const step of [1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10]) {
    const candidate = step * magnitude;
    if (candidate >= value) return candidate;
  }
  return 10 * magnitude;
}

/** Money and plain numbers, formatted the way the axis and the labels want them. */
function fmt(value, money) {
  if (!money) return String(Math.round(value));
  if (Math.abs(value) >= 1000000) return `$${(value / 1000000).toFixed(2)}M`;
  if (Math.abs(value) >= 1000) return `$${Math.round(value / 1000)}K`;
  return `$${Math.round(value)}`;
}

/**
 * A range-and-markers plot.
 *
 * Each row: a band from `low` to `high`, a filled dot at `base`, and a tick for
 * each entry in `markers`. The whole point of the form is that it refuses to show
 * an uncertain number as a single confident value.
 */
function buildRangeSvg(spec) {
  const rows = spec.rows || [];
  const money = spec.money !== false;
  const seen = rows
    .flatMap((r) => [r.low, r.base, r.high, ...(r.markers || []).map((m) => m.value)])
    .filter((v) => typeof v === "number");
  const max = spec.max || niceMax(Math.max(...seen));

  const plotX = PAD.left + LABEL_W;
  const width = plotX + PLOT_W + 92 + PAD.right;
  const headH = spec.subtitle ? 58 : 36;
  const height = PAD.top + headH + rows.length * ROW_H + 52 + PAD.bottom;
  const x = (v) => plotX + (v / max) * PLOT_W;

  const parts = [
    `<text x="${PAD.left}" y="${PAD.top + 16}" font-size="16" font-weight="700" ` +
      `fill="${INK}" font-family="Arial, Helvetica, sans-serif">${esc(spec.title)}</text>`,
  ];
  if (spec.subtitle) {
    parts.push(
      `<text x="${PAD.left}" y="${PAD.top + 38}" font-size="12.5" fill="${MUTED}" ` +
        `font-family="Arial, Helvetica, sans-serif">${esc(spec.subtitle)}</text>`
    );
  }

  const top = PAD.top + headH;
  const bottom = top + rows.length * ROW_H;
  for (const f of [0, 0.25, 0.5, 0.75, 1]) {
    const t = f * max;
    parts.push(
      `<line x1="${x(t)}" y1="${top - 6}" x2="${x(t)}" y2="${bottom}" ` +
        `stroke="${GRID}" stroke-width="1"/>`,
      `<text x="${x(t)}" y="${bottom + 20}" font-size="11" fill="${MUTED}" ` +
        `text-anchor="middle" font-family="Arial, Helvetica, sans-serif">` +
        `${fmt(t, money)}</text>`
    );
  }

  rows.forEach((row, i) => {
    const cy = top + i * ROW_H + ROW_H / 2;
    parts.push(
      `<text x="${plotX - 14}" y="${cy + 4}" font-size="13" fill="${INK}" ` +
        `text-anchor="end" font-weight="600" ` +
        `font-family="Arial, Helvetica, sans-serif">${esc(row.label)}</text>`,
      `<rect x="${x(row.low)}" y="${cy - 7}" ` +
        `width="${Math.max(3, x(row.high) - x(row.low))}" height="14" rx="4" ` +
        `fill="${BAND_FILL}"/>`
    );
    for (const marker of row.markers || []) {
      const solid = marker.style !== "hollow";
      parts.push(
        `<line x1="${x(marker.value)}" y1="${cy - 13}" x2="${x(marker.value)}" ` +
          `y2="${cy + 13}" stroke="${solid ? MARKER : MUTED}" stroke-width="2.5" ` +
          `${solid ? "" : 'stroke-dasharray="3 2.5" '}stroke-linecap="round"/>`
      );
    }
    parts.push(
      `<circle cx="${x(row.base)}" cy="${cy}" r="6" fill="${NAVY}" ` +
        `stroke="#ffffff" stroke-width="2"/>`,
      `<text x="${plotX + PLOT_W + 12}" y="${cy + 4}" font-size="12.5" ` +
        `font-weight="700" fill="${NAVY}" font-family="Arial, Helvetica, sans-serif">` +
        `${fmt(row.base, money)}</text>`
    );
  });

  // Four different things are plotted, so a legend is not optional.
  const ly = bottom + 46;
  let lx = plotX;
  const entry = (glyph, text) => {
    parts.push(glyph(lx, ly));
    parts.push(
      `<text x="${lx + 26}" y="${ly + 4}" font-size="11.5" fill="${MUTED}" ` +
        `font-family="Arial, Helvetica, sans-serif">${esc(text)}</text>`
    );
    lx += 38 + text.length * 6.2;
  };
  entry(
    (px, py) =>
      `<rect x="${px - 6}" y="${py - 6}" width="24" height="12" rx="3" ` +
      `fill="${BAND_FILL}"/>`,
    "plausible range"
  );
  entry((px, py) => `<circle cx="${px + 4}" cy="${py}" r="5.5" fill="${NAVY}"/>`,
    "base case");
  entry(
    (px, py) =>
      `<line x1="${px + 4}" y1="${py - 8}" x2="${px + 4}" y2="${py + 8}" ` +
      `stroke="${MARKER}" stroke-width="2.5" stroke-linecap="round"/>`,
    "what we should pay"
  );
  entry(
    (px, py) =>
      `<line x1="${px + 4}" y1="${py - 8}" x2="${px + 4}" y2="${py + 8}" ` +
      `stroke="${MUTED}" stroke-width="2.5" stroke-dasharray="3 2.5" ` +
      `stroke-linecap="round"/>`,
    "ceiling"
  );

  return (
    `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" ` +
    `viewBox="0 0 ${width} ${height}"><rect width="${width}" height="${height}" ` +
    `fill="#ffffff"/>${parts.join("")}</svg>`
  );
}

async function main() {
  const [specPath, outPath] = process.argv.slice(2);
  if (!specPath || !outPath) {
    console.error("usage: node scripts/render_chart.js <spec.json> <out.png>");
    process.exit(2);
  }
  const spec = JSON.parse(fs.readFileSync(specPath, "utf8"));
  const svg = spec.form === "range" ? buildRangeSvg(spec) : buildSvg(spec);

  const browser = await chromium.launch({ args: ["--no-sandbox"] });
  const page = await browser.newPage({ deviceScaleFactor: 2 });
  await page.setContent(
    `<!doctype html><meta charset="utf-8">` +
      `<style>html,body{margin:0;padding:0;background:#fff}</style>${svg}`,
    { waitUntil: "load" }
  );
  const element = await page.$("svg");
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  await element.screenshot({ path: outPath });
  await browser.close();

  const { width, height } = await Promise.resolve(
    svg.match(/width="(\d+)" height="(\d+)"/)
      ? { width: +RegExp.$1, height: +RegExp.$2 }
      : { width: 0, height: 0 }
  );
  console.log(`wrote ${outPath} (${width}x${height} css px, rendered at 2x)`);
}

main();
