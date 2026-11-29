/**
 * Convert one of this repo's Markdown reports into a Word document.
 *
 * PURPOSE
 *   Reports live in `reports/` as Markdown because that is reviewable in git. But a
 *   CEO and a CFO review by leaving comments in Word, so a report that needs their
 *   feedback has to arrive as a .docx.
 *
 *   This handles the subset of Markdown the reports actually use: headings, bold and
 *   italic, inline code, bullet lists, tables, blockquotes and horizontal rules.
 *   It is not a general Markdown engine and is not trying to be.
 *
 * USAGE
 *   node scripts/md_to_docx.js <input.md> <output.docx> ["Document title"]
 *
 * OWNER corpdev · DATE 2026-11-29 · VERSION 1.0.0
 */

const fs = require("fs");
const {
  AlignmentType,
  Document,
  HeadingLevel,
  LevelFormat,
  Packer,
  Paragraph,
  ShadingType,
  Table,
  TableCell,
  TableRow,
  TextRun,
  WidthType,
} = require("docx");

// US Letter in DXA (1440 = 1 inch), with one-inch margins.
const PAGE = { width: 12240, height: 15840 };
const MARGIN = 1440;
const CONTENT_WIDTH = PAGE.width - MARGIN * 2;

const NAVY = "1B4A79"; // csi-navy, from the website brand kit.
const GREY = "555555";
const RULE = "D0D4D8";

/** Split inline Markdown into docx TextRuns. Handles **bold**, *italic*, `code`. */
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
          font: "Consolas",
          size: 19,
          color: GREY,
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

/** Markdown link syntax and HTML entities the reports use. */
function clean(text) {
  return text
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, "$1")
    .replace(/&mdash;/g, "—")
    .replace(/&rsquo;/g, "’")
    .replace(/&middot;/g, "·")
    .replace(/~~/g, "");
}

function splitRow(line) {
  return line
    .replace(/^\||\|$/g, "")
    .split("|")
    .map((cell) => cell.trim());
}

function buildTable(rows) {
  const header = splitRow(rows[0]);
  const body = rows.slice(2).map(splitRow);
  const columns = header.length;
  // Column widths must sum to the table width, and every cell needs its own width
  // or the table collapses in Google Docs.
  const width = Math.floor(CONTENT_WIDTH / columns);
  const widths = Array(columns).fill(width);
  widths[columns - 1] = CONTENT_WIDTH - width * (columns - 1);

  const cell = (text, index, isHeader) =>
    new TableCell({
      width: { size: widths[index], type: WidthType.DXA },
      shading: isHeader
        ? { type: ShadingType.CLEAR, fill: "EEF2F6", color: "auto" }
        : undefined,
      margins: { top: 80, bottom: 80, left: 120, right: 120 },
      children: [
        new Paragraph({
          spacing: { before: 0, after: 0 },
          children: runs(text, isHeader ? { bold: true, color: NAVY } : {}),
        }),
      ],
    });

  return new Table({
    width: { size: CONTENT_WIDTH, type: WidthType.DXA },
    columnWidths: widths,
    rows: [
      new TableRow({
        tableHeader: true,
        children: header.map((text, i) => cell(text, i, true)),
      }),
      ...body.map(
        (cells) =>
          new TableRow({
            children: Array.from({ length: columns }, (_, i) =>
              cell(cells[i] ?? "", i, false)
            ),
          })
      ),
    ],
  });
}

/** Whether a line begins a new block rather than continuing the current one. */
function isBlockStart(line) {
  const text = line.trim();
  return (
    /^#{1,4}\s/.test(text) ||
    /^[-*]\s/.test(text) ||
    /^\d+\.\s/.test(text) ||
    text.startsWith(">") ||
    text.startsWith("|") ||
    /^---+$/.test(text)
  );
}

function convert(markdown) {
  const lines = markdown.split("\n");
  const children = [];
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];

    if (!line.trim()) {
      i += 1;
      continue;
    }

    // Table: a pipe row followed by a separator row.
    if (line.trim().startsWith("|") && (lines[i + 1] || "").includes("---")) {
      const rows = [];
      while (i < lines.length && lines[i].trim().startsWith("|")) {
        rows.push(lines[i]);
        i += 1;
      }
      children.push(buildTable(rows));
      children.push(new Paragraph({ text: "", spacing: { after: 160 } }));
      continue;
    }

    // Horizontal rule becomes a bottom border, not an empty table.
    if (/^---+$/.test(line.trim())) {
      children.push(
        new Paragraph({
          text: "",
          border: { bottom: { style: "single", size: 6, color: RULE, space: 1 } },
          spacing: { before: 160, after: 220 },
        })
      );
      i += 1;
      continue;
    }

    const heading = line.match(/^(#{1,4})\s+(.*)$/);
    if (heading) {
      const level = heading[1].length;
      children.push(
        new Paragraph({
          heading: [
            HeadingLevel.TITLE,
            HeadingLevel.HEADING_1,
            HeadingLevel.HEADING_2,
            HeadingLevel.HEADING_3,
          ][level - 1],
          children: runs(heading[2]),
        })
      );
      i += 1;
      continue;
    }

    if (line.trim().startsWith(">")) {
      children.push(
        new Paragraph({
          indent: { left: 360 },
          border: { left: { style: "single", size: 12, color: NAVY, space: 10 } },
          spacing: { before: 120, after: 160 },
          children: runs(line.replace(/^\s*>\s?/, ""), { italics: true, color: GREY }),
        })
      );
      i += 1;
      continue;
    }

    const bullet = line.match(/^(\s*)[-*]\s+(.*)$/);
    const numbered = line.match(/^(\s*)(\d+)\.\s+(.*)$/);
    if (bullet || numbered) {
      // A wrapped list item continues on the following lines. Without this they
      // escape the list and render as unindented body text under the number.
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
          spacing: { before: 0, after: 100, line: 288 },
          children: runs(text.join(" ")),
        })
      );
      continue;
    }

    // Paragraph: gather continuation lines so wrapped Markdown reads as one block.
    const buffer = [line.trim()];
    i += 1;
    while (i < lines.length && lines[i].trim() && !isBlockStart(lines[i])) {
      buffer.push(lines[i].trim());
      i += 1;
    }
    children.push(
      new Paragraph({
        spacing: { before: 0, after: 160, line: 288 },
        children: runs(buffer.join(" ")),
      })
    );
  }

  return children;
}

function main() {
  const [input, output, title] = process.argv.slice(2);
  if (!input || !output) {
    console.error("usage: node scripts/md_to_docx.js <input.md> <output.docx> [title]");
    process.exit(2);
  }

  const headingStyle = (size) => ({
    run: { font: "Arial", size, bold: true, color: NAVY },
    paragraph: { spacing: { before: 280, after: 120 }, keepNext: true },
  });

  const doc = new Document({
    title: title || "Cargo Sales International",
    creator: "Cargo Sales International",
    description: "Internal. Contains acquisition target names. Do not distribute.",
    styles: {
      default: {
        document: { run: { font: "Calibri", size: 22, color: "1A1A1A" } },
        title: {
          run: { font: "Arial", size: 40, bold: true, color: NAVY },
          paragraph: { spacing: { before: 0, after: 200 }, keepNext: true },
        },
        heading1: headingStyle(30),
        heading2: headingStyle(25),
        heading3: headingStyle(22),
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
              style: { paragraph: { indent: { left: 420, hanging: 240 } } },
            },
            {
              level: 1,
              format: LevelFormat.BULLET,
              text: "◦",
              alignment: AlignmentType.LEFT,
              style: { paragraph: { indent: { left: 780, hanging: 240 } } },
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
              style: { paragraph: { indent: { left: 420, hanging: 240 } } },
            },
          ],
        },
      ],
    },
    sections: [
      {
        properties: {
          page: {
            size: { width: PAGE.width, height: PAGE.height },
            margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN },
          },
        },
        children: convert(fs.readFileSync(input, "utf8")),
      },
    ],
  });

  Packer.toBuffer(doc).then((buffer) => {
    fs.writeFileSync(output, buffer);
    console.log(`wrote ${output}`);
  });
}

main();
