/**
 * Turn one of this repo's Markdown reports into a Word document that looks like it
 * came from a professional services firm.
 *
 * WHY THIS EXISTS AND WHY IT WAS REWRITTEN
 *   Reports live in `reports/` as Markdown because that is reviewable in git. A CEO
 *   and a CFO review by leaving comments in Word, so anything that needs their
 *   feedback has to arrive as a .docx.
 *
 *   Version 1 was a naive converter: Markdown in, default Word styling out. Ethan's
 *   verdict was that it looked like "a 3rd grader who just learned how to use Word",
 *   and he was right. The content was fine and the document was unreadable as a
 *   document — no cover, no running header, no page numbers, default table grids,
 *   no visual hierarchy beyond three heading sizes.
 *
 *   Version 2 treats the output as a designed artifact:
 *     - A cover page with the confidentiality statement, not a bare H1.
 *     - Running header and footer with page numbers.
 *     - A table style with a navy header row, banded rows and hairline rules —
 *       no black 1px grid.
 *     - Callout blocks for the lines that carry the argument.
 *     - A type scale with real spacing, not Word defaults.
 *     - Section breaks so each "Page N" heading starts a page, as the document's
 *       own structure already implies.
 *
 * TYPOGRAPHY
 *   The brand kit's own instruction for Office documents, which have no web fonts:
 *   "Roboto -> Arial Bold for headings, Open Sans -> Segoe UI or Arial for text."
 *   So Arial throughout, and the navy is csi-navy #1b4a79.
 *
 * SCOPE
 *   Handles the Markdown these reports actually use: headings, bold, italic, inline
 *   code, bullet and numbered lists, tables, blockquotes, horizontal rules. It is
 *   not a general Markdown engine.
 *
 * USAGE
 *   node scripts/md_to_docx.js <input.md> <output.docx> ["Cover title"] ["Subtitle"]
 *
 * VERIFY THE OUTPUT
 *   Always render and look at it before sending. That step is what this rewrite
 *   exists because of.
 *     python3 <skill>/scripts/office/soffice.py --headless --convert-to pdf out.docx
 *     pdftoppm -jpeg -r 80 out.pdf page && ls page-*.jpg
 *
 * OWNER corpdev · DATE 2026-11-29 · VERSION 2.0.0
 */

const fs = require("fs");
const path = require("path");
const {
  AlignmentType,
  BorderStyle,
  ImageRun,
  Document,
  Footer,
  Header,
  HeadingLevel,
  LevelFormat,
  PageBreak,
  PageNumber,
  Packer,
  Paragraph,
  ShadingType,
  Table,
  TableCell,
  TableRow,
  TextRun,
  VerticalAlign,
  WidthType,
} = require("docx");

// ------------------------------------------------------------------ tokens

const PAGE = { width: 12240, height: 15840 }; // US Letter, DXA (1440 = 1 inch)
const MARGIN = { top: 1300, bottom: 1180, left: 1260, right: 1260 };
const CONTENT_WIDTH = PAGE.width - MARGIN.left - MARGIN.right;

const NAVY = "1B4A79"; // csi-navy
const BLUE = "2386B3"; // csi-blue
const TEAL = "3987AB"; // csi-teal
const INK = "1A1A1A";
const BODY = "333333";
const MUTED = "6B7280";
const RULE = "D8DDE3";
const BAND = "F4F7FA"; // row banding
const CALLOUT_BG = "EEF3F8";

const FONT = "Arial"; // the brand kit's own Office fallback
const MONO = "Consolas";

const NONE = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const NO_BORDERS = { top: NONE, bottom: NONE, left: NONE, right: NONE };

// ------------------------------------------------------------------- inline

/** Markdown links, HTML entities and stray markers the reports use. */
function clean(text) {
  return text
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, "$1")
    .replace(/&mdash;/g, "—")
    .replace(/&ndash;/g, "–")
    .replace(/&rsquo;/g, "’")
    .replace(/&middot;/g, "·")
    .replace(/&amp;/g, "&")
    .replace(/~~/g, "");
}

/** Split inline Markdown into runs. Handles **bold**, *italic*, `code`. */
function runs(text, base = {}) {
  const out = [];
  const pattern = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  let last = 0;
  let match;
  while ((match = pattern.exec(text)) !== null) {
    if (match.index > last) {
      out.push(new TextRun({ text: clean(text.slice(last, match.index)), ...base }));
    }
    const token = match[0];
    if (token.startsWith("**")) {
      out.push(new TextRun({ text: clean(token.slice(2, -2)), bold: true, ...base }));
    } else if (token.startsWith("`")) {
      out.push(
        new TextRun({
          text: token.slice(1, -1),
          font: MONO,
          size: 17,
          color: MUTED,
          ...base,
        })
      );
    } else {
      out.push(new TextRun({ text: clean(token.slice(1, -1)), italics: true, ...base }));
    }
    last = pattern.lastIndex;
  }
  if (last < text.length) {
    out.push(new TextRun({ text: clean(text.slice(last)), ...base }));
  }
  return out.length ? out : [new TextRun({ text: "", ...base })];
}

// -------------------------------------------------------------------- table

function splitRow(line) {
  return line
    .replace(/^\||\|$/g, "")
    .split("|")
    .map((cell) => cell.trim());
}

/** The longest unbreakable word in a column, in characters. */
function longestWord(cells) {
  let longest = 0;
  for (const text of cells) {
    for (const word of String(text).replace(/\*\*|`/g, "").split(/\s+/)) {
      longest = Math.max(longest, word.length);
    }
  }
  return longest;
}

// Working in DXA directly rather than in normalized weights, because the failure
// mode is physical: a column has to hold its longest unbreakable word PLUS the cell
// margins, and a weight-based split has no idea how wide a character is.
const CHAR_DXA = 108; // ~9pt Arial, measured against rendered output
const CELL_PADDING = 260; // left + right cell margins

/** Column widths in DXA, summing exactly to the table width. */
function columnWidths(header, body) {
  const columns = header.map((text, i) => [text, ...body.map((r) => r[i] || "")]);

  // What each column needs so nothing breaks mid-word, and what it would like.
  const floors = columns.map((c) => longestWord(c) * CHAR_DXA + CELL_PADDING);
  const wants = columns.map((c, i) => {
    const longest = Math.max(...c.map((x) => String(x).length));
    return Math.max(floors[i], Math.min(longest, 46) * CHAR_DXA + CELL_PADDING);
  });

  const totalWanted = wants.reduce((a, b) => a + b, 0);
  let widths;
  if (totalWanted <= CONTENT_WIDTH) {
    // Room to spare: hand the surplus to the widest column, which is the prose one.
    widths = [...wants];
    widths[widths.indexOf(Math.max(...widths))] += CONTENT_WIDTH - totalWanted;
  } else {
    // Over budget: squeeze proportionally, but never below a column's floor.
    const totalFloor = floors.reduce((a, b) => a + b, 0);
    if (totalFloor >= CONTENT_WIDTH) {
      // Even the floors do not fit, so share the width by floor size and accept
      // that a long token will wrap. Nothing else is possible at this page width.
      widths = floors.map((f) => Math.round((f / totalFloor) * CONTENT_WIDTH));
    } else {
      const slack = CONTENT_WIDTH - totalFloor;
      const stretch = totalWanted - totalFloor;
      widths = wants.map((w, i) =>
        Math.round(floors[i] + ((w - floors[i]) / stretch) * slack)
      );
    }
  }

  // Word reflows the table unless the widths sum exactly to its width.
  const widest = widths.indexOf(Math.max(...widths));
  widths[widest] += CONTENT_WIDTH - widths.reduce((a, b) => a + b, 0);
  return widths;
}

function cell(text, width, { header = false, banded = false } = {}) {
  // A score bar drawn with block characters needs a font that renders them evenly.
  const isBar = /^[█░\s]+$/.test(text) && text.trim().length > 0;
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    margins: { top: 90, bottom: 90, left: 130, right: 130 },
    verticalAlign: VerticalAlign.CENTER,
    shading: header
      ? { type: ShadingType.CLEAR, fill: NAVY, color: "auto" }
      : banded
        ? { type: ShadingType.CLEAR, fill: BAND, color: "auto" }
        : undefined,
    borders: {
      top: NONE,
      bottom: { style: BorderStyle.SINGLE, size: 2, color: RULE },
      left: NONE,
      right: NONE,
    },
    children: [
      new Paragraph({
        spacing: { before: 0, after: 0, line: 250 },
        children: isBar
          ? [new TextRun({ text, font: MONO, size: 15, color: BLUE })]
          : runs(text, header ? { bold: true, color: "FFFFFF", size: 17 } : { size: 18, color: BODY }),
      }),
    ],
  });
}

function buildTable(lines) {
  const header = splitRow(lines[0]);
  const body = lines.slice(2).map(splitRow);
  const widths = columnWidths(header, body);
  return new Table({
    width: { size: CONTENT_WIDTH, type: WidthType.DXA },
    columnWidths: widths,
    borders: NO_BORDERS,
    rows: [
      new TableRow({
        tableHeader: true,
        children: header.map((text, i) => cell(text, widths[i], { header: true })),
      }),
      ...body.map(
        (cells, r) =>
          new TableRow({
            children: widths.map((w, i) =>
              cell(cells[i] ?? "", w, { banded: r % 2 === 1 })
            ),
          })
      ),
    ],
  });
}

/**
 * A Markdown image, scaled to the text column.
 *
 * Charts are rendered to PNG at 2x by `scripts/render_chart.js`, so the intrinsic
 * pixel size is twice the intended size on the page; the caller passes the CSS
 * width in the alt text as `|width=NNN` when it needs something other than full
 * column width.
 */
function image(src, alt, baseDir) {
  const file = path.resolve(baseDir, src);
  if (!fs.existsSync(file)) {
    return new Paragraph({
      spacing: { before: 60, after: 200 },
      children: [
        new TextRun({
          text: `[missing image: ${src}]`,
          font: MONO,
          size: 17,
          color: "B91C1C",
        }),
      ],
    });
  }
  const buffer = fs.readFileSync(file);
  const png = pngSize(buffer);
  // Fit to the text column, preserving the aspect ratio. docx-js takes the
  // transformation in PIXELS at 96 DPI, not points — getting that wrong is what
  // made the first embed render at three quarters width. A DXA is 1/1440 inch, so
  // the column in 96-DPI pixels is CONTENT_WIDTH / 15.
  const columnPx = CONTENT_WIDTH / 15;
  const naturalPx = png.width / 2; // charts are rendered at 2x
  const scale = naturalPx ? Math.min(1, columnPx / naturalPx) : 1;
  return new Paragraph({
    spacing: { before: 80, after: 240 },
    children: [
      new ImageRun({
        type: "png",
        data: buffer,
        transformation: {
          width: Math.round(naturalPx * scale),
          height: Math.round((png.height / 2) * scale),
        },
        altText: { title: alt, description: alt, name: alt },
      }),
    ],
  });
}

/** Intrinsic pixel size from a PNG's IHDR chunk. */
function pngSize(buffer) {
  if (buffer.length < 24 || buffer.readUInt32BE(0) !== 0x89504e47) {
    return { width: 0, height: 0 };
  }
  return { width: buffer.readUInt32BE(16), height: buffer.readUInt32BE(20) };
}

/**
 * A fenced code block: monospace, one paragraph per line so alignment survives,
 * in a tinted box. The dossier uses these for ASCII bar charts, and without this
 * the fence markers leak into the text and the bars scramble.
 */
function preformatted(lines) {
  return new Table({
    width: { size: CONTENT_WIDTH, type: WidthType.DXA },
    columnWidths: [CONTENT_WIDTH],
    borders: NO_BORDERS,
    rows: [
      new TableRow({
        children: [
          new TableCell({
            width: { size: CONTENT_WIDTH, type: WidthType.DXA },
            shading: { type: ShadingType.CLEAR, fill: BAND, color: "auto" },
            margins: { top: 160, bottom: 160, left: 200, right: 200 },
            borders: NO_BORDERS,
            children: lines.map(
              (text) =>
                new Paragraph({
                  spacing: { before: 0, after: 0, line: 250 },
                  children: [
                    new TextRun({
                      text: text || " ",
                      font: MONO,
                      size: 16,
                      color: NAVY,
                    }),
                  ],
                })
            ),
          }),
        ],
      }),
    ],
  });
}

/** A blockquote rendered as a tinted callout with a navy rule down the left. */
function callout(text) {
  return new Table({
    width: { size: CONTENT_WIDTH, type: WidthType.DXA },
    columnWidths: [CONTENT_WIDTH],
    borders: NO_BORDERS,
    rows: [
      new TableRow({
        children: [
          new TableCell({
            width: { size: CONTENT_WIDTH, type: WidthType.DXA },
            shading: { type: ShadingType.CLEAR, fill: CALLOUT_BG, color: "auto" },
            margins: { top: 170, bottom: 170, left: 240, right: 220 },
            borders: {
              top: NONE,
              bottom: NONE,
              right: NONE,
              left: { style: BorderStyle.SINGLE, size: 18, color: NAVY },
            },
            children: [
              new Paragraph({
                spacing: { before: 0, after: 0, line: 280 },
                children: runs(text, { size: 20, color: NAVY }),
              }),
            ],
          }),
        ],
      }),
    ],
  });
}

// ------------------------------------------------------------------ convert

function isBlockStart(line) {
  const t = line.trim();
  return (
    /^#{1,4}\s/.test(t) ||
    /^[-*]\s/.test(t) ||
    /^\d+\.\s/.test(t) ||
    t.startsWith(">") ||
    t.startsWith("|") ||
    /^---+$/.test(t)
  );
}

function convert(markdown, baseDir) {
  const lines = markdown.split("\n");
  const children = [];
  let i = 0;
  let seenFirstH1 = false;

  while (i < lines.length) {
    const line = lines[i];
    if (!line.trim()) {
      i += 1;
      continue;
    }

    const picture = line.trim().match(/^!\[([^\]]*)\]\(([^)]+)\)$/);
    if (picture) {
      children.push(image(picture[2], picture[1], baseDir));
      i += 1;
      continue;
    }

    if (line.trim().startsWith("```")) {
      const block = [];
      i += 1;
      while (i < lines.length && !lines[i].trim().startsWith("```")) {
        block.push(lines[i].replace(/\s+$/, ""));
        i += 1;
      }
      i += 1; // closing fence
      children.push(preformatted(block));
      children.push(new Paragraph({ text: "", spacing: { after: 220 } }));
      continue;
    }

    if (line.trim().startsWith("|") && (lines[i + 1] || "").includes("---")) {
      const rows = [];
      while (i < lines.length && lines[i].trim().startsWith("|")) {
        rows.push(lines[i]);
        i += 1;
      }
      children.push(buildTable(rows));
      children.push(new Paragraph({ text: "", spacing: { after: 220 } }));
      continue;
    }

    // A horizontal rule in the source separates sections; the page break does that
    // job better in Word, and the H1 handler already inserts one.
    if (/^---+$/.test(line.trim())) {
      i += 1;
      continue;
    }

    const heading = line.match(/^(#{1,4})\s+(.*)$/);
    if (heading) {
      const level = heading[1].length;
      const text = heading[2];
      if (level === 1) {
        // The cover page carries the document title, so the first H1 is dropped.
        if (!seenFirstH1) {
          seenFirstH1 = true;
          i += 1;
          continue;
        }
        children.push(
          new Paragraph({ children: [new PageBreak()], spacing: { after: 0 } })
        );
        children.push(
          new Paragraph({
            heading: HeadingLevel.HEADING_1,
            children: runs(text),
            border: {
              bottom: { style: BorderStyle.SINGLE, size: 10, color: TEAL, space: 8 },
            },
          })
        );
      } else {
        children.push(
          new Paragraph({
            // level 1 is handled above, so index 0 is never used.
            heading: [null, HeadingLevel.HEADING_2, HeadingLevel.HEADING_3,
              HeadingLevel.HEADING_3][level - 1],
            children: runs(text),
          })
        );
      }
      i += 1;
      continue;
    }

    if (line.trim().startsWith(">")) {
      const buffer = [line.replace(/^\s*>\s?/, "")];
      i += 1;
      while (i < lines.length && lines[i].trim().startsWith(">")) {
        buffer.push(lines[i].replace(/^\s*>\s?/, ""));
        i += 1;
      }
      children.push(callout(buffer.join(" ")));
      children.push(new Paragraph({ text: "", spacing: { after: 200 } }));
      continue;
    }

    const bullet = line.match(/^(\s*)[-*]\s+(.*)$/);
    const numbered = line.match(/^(\s*)(\d+)\.\s+(.*)$/);
    if (bullet || numbered) {
      const text = [bullet ? bullet[2] : numbered[3]];
      const indent = (bullet ? bullet[1] : numbered[1]).length;
      i += 1;
      while (i < lines.length && lines[i].trim() && !isBlockStart(lines[i])) {
        text.push(lines[i].trim());
        i += 1;
      }
      children.push(
        new Paragraph({
          numbering: {
            reference: bullet ? "bullets" : "numbers",
            level: bullet ? Math.min(1, Math.floor(indent / 2)) : 0,
          },
          spacing: { before: 0, after: 120, line: 290 },
          children: runs(text.join(" "), { size: 20, color: BODY }),
        })
      );
      continue;
    }

    const buffer = [line.trim()];
    i += 1;
    while (i < lines.length && lines[i].trim() && !isBlockStart(lines[i])) {
      buffer.push(lines[i].trim());
      i += 1;
    }
    children.push(
      new Paragraph({
        spacing: { before: 0, after: 190, line: 290 },
        children: runs(buffer.join(" "), { size: 20, color: BODY }),
      })
    );
  }

  return children;
}

// ------------------------------------------------------------------- cover

function coverPage(title, subtitle, meta) {
  const kids = [
    new Paragraph({ text: "", spacing: { before: 2300 } }),
    new Paragraph({
      spacing: { after: 70 },
      children: [
        new TextRun({
          text: "CARGO SALES INTERNATIONAL",
          font: FONT,
          size: 19,
          bold: true,
          color: TEAL,
          characterSpacing: 60,
        }),
      ],
    }),
    new Paragraph({
      spacing: { after: 240 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 12, color: NAVY, space: 14 } },
      children: [
        new TextRun({
          text: "CONFIDENTIAL — INTERNAL",
          font: FONT,
          size: 15,
          color: MUTED,
          characterSpacing: 40,
        }),
      ],
    }),
    new Paragraph({
      spacing: { before: 260, after: 150 },
      children: [
        new TextRun({ text: title, font: FONT, size: 52, bold: true, color: NAVY }),
      ],
    }),
  ];

  if (subtitle) {
    kids.push(
      new Paragraph({
        spacing: { after: 420 },
        children: [
          new TextRun({ text: subtitle, font: FONT, size: 26, color: BLUE }),
        ],
      })
    );
  }

  for (const [label, value] of meta) {
    kids.push(
      new Paragraph({
        spacing: { after: 90 },
        children: [
          new TextRun({
            text: `${label.toUpperCase()}   `,
            font: FONT,
            size: 15,
            bold: true,
            color: MUTED,
            characterSpacing: 30,
          }),
          new TextRun({ text: value, font: FONT, size: 19, color: INK }),
        ],
      })
    );
  }

  kids.push(
    new Paragraph({ text: "", spacing: { before: 900 } }),
    new Paragraph({
      border: { top: { style: BorderStyle.SINGLE, size: 6, color: RULE, space: 10 } },
      spacing: { before: 0, after: 0 },
      children: [
        new TextRun({
          text:
            "Draft — not for distribution — requires counsel review. This document " +
            "names companies we may approach. Nobody has been contacted. Nothing in it " +
            "is an offer, a letter of intent, or a commitment of any kind.",
          font: FONT,
          size: 16,
          italics: true,
          color: MUTED,
        }),
      ],
    }),
    new Paragraph({ children: [new PageBreak()] })
  );
  return kids;
}

// -------------------------------------------------------------------- main

function main() {
  const [input, output, title, subtitle] = process.argv.slice(2);
  if (!input || !output) {
    console.error(
      "usage: node scripts/md_to_docx.js <input.md> <output.docx> [title] [subtitle]"
    );
    process.exit(2);
  }

  const source = fs.readFileSync(input, "utf8");
  const coverTitle =
    title || (source.match(/^#\s+(.*)$/m) || [, "Cargo Sales International"])[1];

  const headingStyle = (size, color, before, after) => ({
    run: { font: FONT, size, bold: true, color },
    paragraph: { spacing: { before, after }, keepNext: true },
  });

  const doc = new Document({
    title: coverTitle,
    creator: "Cargo Sales International",
    description: "Confidential — internal. Draft, requires counsel review.",
    styles: {
      default: {
        document: { run: { font: FONT, size: 20, color: BODY } },
        heading1: headingStyle(34, NAVY, 0, 260),
        heading2: headingStyle(25, NAVY, 380, 150),
        heading3: headingStyle(20, BLUE, 280, 110),
      },
    },
    numbering: {
      config: [
        {
          reference: "bullets",
          levels: [
            {
              level: 0,
              format: LevelFormat.BULLET,
              text: "•",
              alignment: AlignmentType.LEFT,
              style: {
                paragraph: { indent: { left: 400, hanging: 230 } },
                run: { color: TEAL },
              },
            },
            {
              level: 1,
              format: LevelFormat.BULLET,
              text: "–",
              alignment: AlignmentType.LEFT,
              style: {
                paragraph: { indent: { left: 760, hanging: 230 } },
                run: { color: TEAL },
              },
            },
          ],
        },
        {
          reference: "numbers",
          levels: [
            {
              level: 0,
              format: LevelFormat.DECIMAL,
              text: "%1.",
              alignment: AlignmentType.LEFT,
              style: {
                paragraph: { indent: { left: 400, hanging: 230 } },
                run: { bold: true, color: NAVY },
              },
            },
          ],
        },
      ],
    },
    sections: [
      {
        properties: {
          titlePage: true, // no header or footer on the cover
          page: { size: { width: PAGE.width, height: PAGE.height }, margin: MARGIN },
        },
        headers: {
          default: new Header({
            children: [
              new Paragraph({
                alignment: AlignmentType.RIGHT,
                border: {
                  bottom: { style: BorderStyle.SINGLE, size: 4, color: RULE, space: 8 },
                },
                children: [
                  new TextRun({
                    text: coverTitle,
                    font: FONT,
                    size: 15,
                    color: MUTED,
                  }),
                ],
              }),
            ],
          }),
          first: new Header({ children: [new Paragraph("")] }),
        },
        footers: {
          default: new Footer({
            children: [
              new Paragraph({
                tabStops: [{ type: "right", position: CONTENT_WIDTH }],
                children: [
                  new TextRun({
                    text: "Confidential — internal — draft\t",
                    font: FONT,
                    size: 15,
                    color: MUTED,
                  }),
                  new TextRun({
                    children: [PageNumber.CURRENT],
                    font: FONT,
                    size: 15,
                    bold: true,
                    color: NAVY,
                  }),
                ],
              }),
            ],
          }),
          first: new Footer({ children: [new Paragraph("")] }),
        },
        children: [
          ...coverPage(coverTitle, subtitle || "", [
            ["Prepared for", "Cheryl Silvey, CEO · Donald Silvey, Finance"],
            ["Prepared by", "Ethan Silvey, Chief Strategy Officer"],
            ["Date", "November 29, 2026"],
          ]),
          ...convert(source, path.dirname(path.resolve(input))),
        ],
      },
    ],
  });

  Packer.toBuffer(doc).then((buffer) => {
    fs.writeFileSync(output, buffer);
    console.log(`wrote ${output}`);
  });
}

main();
