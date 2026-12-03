from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Preformatted
)
from reportlab.lib.units import inch
from xml.sax.saxutils import escape
import re

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "FINAL_REPORT.md"
OUTPUT = BASE / "reports" / "Drone_Security_Analyst_Markdown_Report.pdf"

if not SOURCE.exists():
    raise FileNotFoundError("FINAL_REPORT.md was not found.")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="ReportTitle",
    parent=styles["Title"],
    alignment=TA_CENTER,
    textColor=colors.HexColor("#17365D"),
    spaceAfter=20,
))
styles.add(ParagraphStyle(
    name="H2Custom",
    parent=styles["Heading2"],
    textColor=colors.HexColor("#1F4E79"),
    spaceBefore=12,
    spaceAfter=6,
))
styles.add(ParagraphStyle(
    name="BodyCustom",
    parent=styles["BodyText"],
    leading=14,
    spaceAfter=7,
))
styles.add(ParagraphStyle(
    name="CodeCustom",
    parent=styles["Code"],
    fontName="Courier",
    fontSize=8,
    leading=10,
))

story = []
in_code = False
code_lines = []
first_heading = True

def add_code():
    if code_lines:
        story.append(Preformatted(
            "\n".join(code_lines),
            styles["CodeCustom"]
        ))
        story.append(Spacer(1, 8))
        code_lines.clear()

for raw_line in SOURCE.read_text(encoding="utf-8").splitlines():
    line = raw_line.rstrip()

    if line.strip().startswith("```"):
        if in_code:
            add_code()
            in_code = False
        else:
            in_code = True
        continue

    if in_code:
        code_lines.append(line)
        continue

    if not line.strip():
        story.append(Spacer(1, 4))
        continue

    if line.startswith("# "):
        heading = escape(line[2:].strip())
        if first_heading:
            story.append(Paragraph(heading, styles["ReportTitle"]))
            first_heading = False
        else:
            story.append(Paragraph(heading, styles["Heading1"]))
        continue

    if line.startswith("## "):
        story.append(Paragraph(
            escape(line[3:].strip()), styles["H2Custom"]
        ))
        continue

    if line.startswith("### "):
        story.append(Paragraph(
            escape(line[4:].strip()), styles["Heading3"]
        ))
        continue

    if line.startswith("- ") or line.startswith("* "):
        text = escape(line[2:].strip())
        story.append(Paragraph(
            "&#8226; " + text, styles["BodyCustom"]
        ))
        continue

    if re.match(r"^\d+\.\s", line):
        text = escape(re.sub(r"^\d+\.\s", "", line))
        story.append(Paragraph(
            text, styles["BodyCustom"]
        ))
        continue

    story.append(Paragraph(
        escape(line), styles["BodyCustom"]
    ))

if in_code:
    add_code()

def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(
        A4[0] - 0.6 * inch,
        0.35 * inch,
        f"Page {doc.page}"
    )
    canvas.restoreState()

doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=0.65 * inch,
    leftMargin=0.65 * inch,
    topMargin=0.65 * inch,
    bottomMargin=0.65 * inch,
    title="Drone Security Analyst Report",
)

doc.build(
    story,
    onFirstPage=add_page_number,
    onLaterPages=add_page_number
)

print(f"Updated PDF created successfully: {OUTPUT}")