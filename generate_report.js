const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell,
  WidthType, ShadingType, ImageRun, AlignmentType, PageBreak
} = require("docx");

const NAVY = "1F2A44";
const BLUE = "2F5597";
const GREEN = "2E8B57";
const ORANGE = "D9822B";
const RED = "C0392B";
const GREY = "595959";

// ---- Load pipeline outputs dynamically (this is what makes the report "automated") ----
const summary = JSON.parse(fs.readFileSync("cleaning_summary.json", "utf-8"));
const log = JSON.parse(fs.readFileSync("cleaning_log.json", "utf-8"));

function heading(text, level=HeadingLevel.HEADING_1) {
  return new Paragraph({ text, heading: level, spacing: { after: 200, before: 300 } });
}
function body(text) {
  return new Paragraph({ children: [new TextRun({ text, size: 22 })], spacing: { after: 200 } });
}
function bulletRun(text) {
  return new Paragraph({ children: [new TextRun({ text, size: 22 })], bullet: { level: 0 }, spacing: { after: 100 } });
}
function img(path, width, height) {
  const data = fs.readFileSync(path);
  return new ImageRun({ type: "png", data, transformation: { width, height } });
}
function figCaption(text) {
  return new Paragraph({
    children: [new TextRun({ text, italics: true, size: 18, color: GREY })],
    alignment: AlignmentType.CENTER,
    spacing: { after: 300 },
  });
}
function centeredImg(path, w, h) {
  return new Paragraph({ children: [img(path, w, h)], alignment: AlignmentType.CENTER, spacing: { before: 150, after: 100 } });
}
function cell(text, opts={}) {
  return new TableCell({
    width: { size: opts.width || 1500, type: WidthType.DXA },
    shading: opts.header ? { type: ShadingType.CLEAR, fill: NAVY } : undefined,
    children: [new Paragraph({
      children: [new TextRun({ text: String(text), bold: !!opts.header, color: opts.header ? "FFFFFF" : "000000", size: 20 })],
      alignment: opts.align || AlignmentType.CENTER,
    })],
    margins: { top: 80, bottom: 80, left: 80, right: 80 },
  });
}

// ---- Build the cleaning log table dynamically from the JSON log ----
const logHeaders = ["Step", "Action Taken"];
const logRows = log.map(entry => [
  entry.step.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase()),
  entry.detail,
]);

const logTable = new Table({
  width: { size: 9500, type: WidthType.DXA },
  rows: [
    new TableRow({ children: [cell(logHeaders[0], {header:true, width: 2200, align: AlignmentType.CENTER}), cell(logHeaders[1], {header:true, width: 7300, align: AlignmentType.CENTER})] }),
    ...logRows.map(r => new TableRow({ children: [
      cell(r[0], {width: 2200, align: AlignmentType.LEFT}),
      cell(r[1], {width: 7300, align: AlignmentType.LEFT}),
    ]})),
  ],
});

const summaryHeaders = ["Metric","Value"];
const summaryRows = [
  ["Original Row Count", summary.original_rows],
  ["Original Column Count", summary.original_columns],
  ["Final Row Count", summary.final_rows],
  ["Rows Removed (Duplicates)", summary.rows_removed],
  ["Automated Cleaning Steps Applied", summary.cleaning_steps],
];
const summaryTable = new Table({
  width: { size: 9500, type: WidthType.DXA },
  rows: [
    new TableRow({ children: summaryHeaders.map(h => cell(h, {header:true, width: 4750})) }),
    ...summaryRows.map(r => new TableRow({ children: [cell(r[0], {width:4750, align: AlignmentType.LEFT}), cell(r[1], {width:4750})] })),
  ],
});

const doc = new Document({
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 } } },
    children: [
      new Paragraph({
        children: [new TextRun({ text: "Data Cleaning & Reporting Automation", bold: true, size: 40, color: NAVY })],
        spacing: { after: 100 },
      }),
      new Paragraph({
        children: [new TextRun({ text: "An automated pipeline for cleaning raw data and generating this report", italics: true, size: 24, color: GREY })],
        spacing: { after: 100 },
      }),
      new Paragraph({
        children: [new TextRun({ text: `Report generated automatically from pipeline output on ${new Date().toISOString().slice(0,10)}`, italics: true, size: 18, color: GREY })],
        spacing: { after: 400 },
      }),

      heading("1. Objective"),
      body("This project automates the two most time-consuming parts of a typical data workflow: cleaning messy raw data and producing a summary report. A single Python pipeline ingests a raw CSV export, detects and fixes common data quality problems, and logs every change it makes. This report itself is generated automatically from that pipeline's output — the tables and figures below are populated directly from the pipeline's log and summary files, not written by hand."),

      heading("2. Source Data"),
      body("The pipeline was demonstrated on a simulated sales export containing realistic data entry problems: inconsistent text casing and whitespace, multiple date formats, exact duplicate rows, missing values across several fields, invalid numeric values (negative quantities, implausible ages), and malformed email addresses."),

      heading("3. Automated Cleaning Summary"),
      summaryTable,
      new Paragraph({ text: "", spacing: { after: 300 } }),

      centeredImg("chart_duplicates.png", 350, 292),
      figCaption("Figure 1: Row counts before and after duplicate removal."),

      heading("4. Full Cleaning Log"),
      body("Every action taken by the pipeline is logged automatically, making the cleaning process fully transparent and auditable:"),
      logTable,
      new Paragraph({ text: "", spacing: { after: 300 } }),

      new Paragraph({ children: [new PageBreak()] }),

      heading("5. Data Quality: Before vs. After"),
      centeredImg("chart_missing_values.png", 480, 293),
      figCaption("Figure 2: Missing value counts per column before and after the automated cleaning pipeline."),

      centeredImg("chart_region_standardization.png", 480, 218),
      figCaption("Figure 3: The Region field alone contained many inconsistent spellings/casings; the pipeline consolidated these into 5 standardized categories."),

      heading("6. Automated Business Reporting"),
      body("Beyond cleaning, the pipeline's output feeds directly into standard business summary visuals, generated automatically each time the pipeline runs — no manual chart-building required."),
      centeredImg("chart_revenue_by_category.png", 440, 275),
      figCaption("Figure 4: Total revenue by product category, computed on the cleaned dataset."),

      centeredImg("chart_business_summary.png", 480, 218),
      figCaption("Figure 5: Revenue by region and by sales channel, computed on the cleaned dataset."),

      heading("7. How the Automation Works"),
      bulletRun("A reusable DataCleaningPipeline class (Python) applies a configurable sequence of cleaning steps: deduplication, text standardization, date parsing, range validation, email validation, and missing-value imputation."),
      bulletRun("Every step logs a structured entry (step name, description, timestamp) to a JSON log file, so the cleaning process is fully auditable."),
      bulletRun("A separate visualization script reads the raw and cleaned datasets to automatically generate before/after comparison charts."),
      bulletRun("This report itself is generated by a script that reads the pipeline's JSON summary and log files and renders them into a formatted document — meaning the whole cleaning-to-reporting workflow can be re-run end-to-end on a new data export with a single command."),

      heading("8. Tools & Techniques Used"),
      bulletRun("Python (pandas, NumPy) for the cleaning pipeline"),
      bulletRun("Regular expressions for email/format validation"),
      bulletRun("Matplotlib for automated chart generation"),
      bulletRun("JSON for structured, machine-readable cleaning logs"),
      bulletRun("Automated document generation for the final report"),

      heading("9. Learning Outcomes"),
      body("This project demonstrates how to design a reusable, auditable data cleaning pipeline rather than one-off cleaning code, and how to close the loop by automatically turning that pipeline's output into a shareable report. Together, this reflects a realistic data engineering / analytics workflow: ingest, clean, validate, summarize, and report — repeatable on any new batch of raw data."),
    ],
  }],
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync("Data_Cleaning_Automation_Report.docx", buf);
  console.log("saved");
});
