#!/usr/bin/env python3
"""Generate the 15-slide GCI World telecom retention deck.

This script intentionally creates no PowerPoint file until it is executed.
Run from the repository root, or pass --project-root explicitly:

    python scripts/generate_retention_deck.py \
        --output outputs/GCI_World_Telecom_Retention_PoC.pptx

Dependencies:
    pip install python-pptx Pillow

The script uses only the verified project outputs in outputs/figures and
outputs/tables. It does not download data, browse the web, or fabricate
metrics. Raw CSV files are not required to build the deck.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, Sequence

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


# ---------------------------------------------------------------------------
# Verified project constants and visual theme
# ---------------------------------------------------------------------------
NAVY = RGBColor(15, 41, 66)
BLUE = RGBColor(0, 114, 178)
TEAL = RGBColor(0, 158, 115)
AMBER = RGBColor(230, 159, 0)
CORAL = RGBColor(213, 94, 0)
INK = RGBColor(34, 45, 55)
MUTED = RGBColor(92, 105, 115)
LIGHT = RGBColor(244, 247, 249)
PALE_BLUE = RGBColor(230, 242, 249)
PALE_TEAL = RGBColor(229, 246, 240)
PALE_AMBER = RGBColor(255, 247, 224)
PALE_CORAL = RGBColor(252, 235, 226)
WHITE = RGBColor(255, 255, 255)

FONT = "Aptos"
TITLE_SIZE = 25
BODY_SIZE = 12.5
SMALL_SIZE = 8.5

SLIDE_W = 13.333
SLIDE_H = 7.5


# ---------------------------------------------------------------------------
# Low-level drawing helpers
# ---------------------------------------------------------------------------
def rgb(hex_value: str) -> RGBColor:
    value = hex_value.replace("#", "")
    return RGBColor(int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def add_text(
    slide,
    text: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    size: float = BODY_SIZE,
    color: RGBColor = INK,
    bold: bool = False,
    font: str = FONT,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    margin: float = 0.04,
    italic: bool = False,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.space_after = Pt(0)
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return box


def add_rich_text(slide, lines: Sequence[tuple[str, bool]], x, y, w, h,
                  *, size=BODY_SIZE, color=INK, bullet=False, gap=2):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, (text, bold) in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.level = 0
        if bullet:
            p.text = "• " + text
        else:
            p.text = text
        for run in p.runs:
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.color.rgb = color
            run.font.bold = bold
    return box


def add_box(slide, x, y, w, h, *, fill=WHITE, line=WHITE, radius=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line
    shape.line.width = Pt(0.7)
    return shape


def add_line(slide, x1, y1, x2, y2, color=BLUE, width=1.5):
    line = slide.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    line.line.color.rgb = color
    line.line.width = Pt(width)
    return line


def add_title(slide, title: str, number: int, *, dark=False):
    color = WHITE if dark else NAVY
    add_text(slide, title, 0.55, 0.25, 12.2, 0.62, size=TITLE_SIZE,
             color=color, bold=True)
    add_text(slide, f"{number:02d}", 12.55, 0.25, 0.35, 0.3, size=10,
             color=AMBER if dark else MUTED, bold=True, align=PP_ALIGN.RIGHT)
    if not dark:
        add_line(slide, 0.55, 0.96, 12.78, 0.96, color=PALE_BLUE, width=1)


def add_footer(slide, text: str, *, dark=False):
    color = RGBColor(210, 222, 230) if dark else MUTED
    add_text(slide, text, 0.58, 7.16, 12.0, 0.18, size=SMALL_SIZE,
             color=color, italic=True)


def add_image(slide, path: Path, x, y, w=None, h=None):
    if not path.exists():
        raise FileNotFoundError(f"Required figure not found: {path}")
    kwargs = {}
    if w is not None:
        kwargs["width"] = Inches(w)
    if h is not None:
        kwargs["height"] = Inches(h)
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), **kwargs)


def add_kpi(slide, x, y, w, h, value, label, fill=PALE_BLUE, value_color=NAVY):
    add_box(slide, x, y, w, h, fill=fill, line=fill, radius=True)
    add_text(slide, value, x + 0.13, y + 0.16, w - 0.26, 0.45,
             size=20, color=value_color, bold=True)
    add_text(slide, label, x + 0.13, y + 0.72, w - 0.26, h - 0.82,
             size=10, color=INK)


def add_bullets(slide, bullets: Iterable[str], x, y, w, h, *, size=BODY_SIZE,
                color=INK, gap=4):
    lines = [(b, False) for b in bullets]
    return add_rich_text(slide, lines, x, y, w, h, size=size, color=color,
                         bullet=True, gap=gap)


def add_tag(slide, text, x, y, w, fill=PALE_BLUE, color=NAVY):
    add_box(slide, x, y, w, 0.34, fill=fill, line=fill, radius=True)
    add_text(slide, text, x + 0.05, y + 0.04, w - 0.1, 0.23, size=9,
             color=color, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


def add_table(slide, x, y, w, h, headers, rows, col_widths=None,
              header_fill=NAVY, font_size=8.6):
    rows_count = len(rows) + 1
    cols_count = len(headers)
    table = slide.shapes.add_table(rows_count, cols_count, Inches(x), Inches(y),
                                   Inches(w), Inches(h)).table
    if col_widths:
        for i, width in enumerate(col_widths):
            table.columns[i].width = Inches(width)
    for c, header in enumerate(headers):
        cell = table.cell(0, c)
        cell.text = str(header)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_fill
        for p in cell.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
            for run in p.runs:
                run.font.name = FONT
                run.font.size = Pt(font_size)
                run.font.bold = True
                run.font.color.rgb = WHITE
    for r, row in enumerate(rows, start=1):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.text = str(value)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r % 2 else LIGHT
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.CENTER if c else PP_ALIGN.LEFT
                for run in p.runs:
                    run.font.name = FONT
                    run.font.size = Pt(font_size)
                    run.font.color.rgb = INK
    return table


def add_arrow_step(slide, x, y, w, label, fill):
    shape = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x), Inches(y), Inches(w), Inches(0.55))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = WHITE
    add_text(slide, label, x + 0.06, y + 0.12, w - 0.12, 0.25, size=11,
             color=WHITE, bold=True, align=PP_ALIGN.CENTER)


def read_csv_rows(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


# ---------------------------------------------------------------------------
# Slide-specific composition
# ---------------------------------------------------------------------------
def build_deck(project_root: Path, output_path: Path) -> None:
    figures = project_root / "outputs" / "figures"
    tables = project_root / "outputs" / "tables"
    # Fail early if a figure was accidentally omitted from the repository.
    required_figures = [figures / f"fig{i}.png" for i in range(1, 12)]
    # Actual filenames include descriptive suffixes.
    required_figures = [next(figures.glob(f"fig{i}_*.png")) for i in range(1, 12)]
    benchmark = read_csv_rows(tables / "model_benchmark.csv")
    roi = read_csv_rows(tables / "roi_simulation.csv")
    if not benchmark or not roi:
        raise ValueError("Expected model_benchmark.csv and roi_simulation.csv to be populated.")

    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    blank = prs.slide_layouts[6]

    # 1. Title
    slide = prs.slides.add_slide(blank)
    add_box(slide, 0, 0, SLIDE_W, SLIDE_H, fill=NAVY, line=NAVY)
    add_text(slide, "Company A Telecom Retention PoC", 0.75, 1.16, 11.6, 0.65,
             size=29, color=WHITE, bold=True)
    add_text(slide, "Turn churn risk into a targeted retention pilot\nwith a measurable value gate",
             0.78, 2.02, 11.0, 1.05, size=23, color=WHITE, bold=True)
    add_text(slide, "Risk ranking, targeted interventions, and a Madagascar transferability test",
             0.82, 3.28, 10.8, 0.4, size=14, color=RGBColor(196, 215, 226))
    for x, label, fill in [(0.9, "Customer signals", BLUE), (3.85, "Risk ranking", TEAL),
                           (6.8, "Targeted offer", AMBER), (9.75, "A/B test", CORAL)]:
        add_arrow_step(slide, x, 4.65, 2.55, label, fill)
    add_text(slide, "Prepared for: Company A executive team\nGCI World Final Assignment | 17 December 2026",
             0.82, 6.15, 5.5, 0.52, size=11, color=RGBColor(210, 222, 230))
    add_footer(slide, "Company A supplied sample | Executed notebook analysis | Scenario economics are explicitly labeled", dark=True)

    # 2. Executive summary
    slide = prs.slides.add_slide(blank)
    add_title(slide, "A ranked, calibrated pilot can create value in the US sample, but Madagascar requires local validation first", 2)
    add_kpi(slide, 0.62, 1.18, 2.88, 1.28, "100,000", "supplied customer records\ninner join: (100000, 100)")
    add_kpi(slide, 3.68, 1.18, 2.88, 1.28, "0.6999767124", "held-out ROC-AUC\nLightGBM (Tuned)", fill=PALE_TEAL, value_color=TEAL)
    add_kpi(slide, 6.74, 1.18, 2.88, 1.28, "29.82715717%", "test churners captured\nin highest-risk 20%", fill=PALE_AMBER, value_color=AMBER)
    add_kpi(slide, 9.80, 1.18, 2.88, 1.28, "$23,460.08", "net annual impact per 100k\n3% prior / 20% win-back", fill=PALE_CORAL, value_color=CORAL)
    add_text(slide, "Company A can start with a focused retention pilot rather than treating the full customer base. The model concentrates risk, the financial case is positive under a transparent base scenario, and the Madagascar transfer should remain a validation hypothesis rather than a launch recommendation.", 0.72, 2.85, 12.0, 0.9, size=14, color=INK)
    for x, label, fill in [(1.2, "Rank", BLUE), (4.5, "Target", TEAL), (7.8, "Test", AMBER)]:
        add_arrow_step(slide, x, 4.25, 2.5, label, fill)
    add_box(slide, 1.2, 5.25, 10.7, 0.86, fill=PALE_CORAL, line=PALE_CORAL, radius=True)
    add_text(slide, "Decision requested: approve a 4-month US A/B pilot with a break-even gate at 10.5745% incremental win-back. Do not transfer offer economics to Madagascar until local ARPU, costs, churn prior, and treatment response are measured.", 1.45, 5.46, 10.2, 0.45, size=12.3, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, "Source: executed notebook outputs and PROJECT_STATE.md | Financial figures are conditional scenarios, not observed campaign effects")

    # 3. Market context
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Madagascar has broad mobile access but a large usage gap, making retention economics highly local", 3)
    add_text(slide, "Verified context (denominators differ)", 0.72, 1.12, 5.1, 0.3, size=14, color=NAVY, bold=True)
    bars = [("Internet users", 18.7, CORAL), ("Cellular connections", 72.9, BLUE), ("4G population coverage", 80.0, TEAL), ("3G population coverage", 98.0, AMBER)]
    y = 1.65
    for label, value, color in bars:
        add_text(slide, label, 0.72, y, 1.85, 0.28, size=10.5, color=INK)
        add_box(slide, 2.65, y + 0.02, 3.35, 0.22, fill=LIGHT, line=LIGHT)
        add_box(slide, 2.65, y + 0.02, 3.35 * value / 100, 0.22, fill=color, line=color)
        add_text(slide, f"{value:.1f}%", 6.15, y - 0.01, 0.7, 0.28, size=11, color=color, bold=True)
        y += 0.62
    add_box(slide, 7.45, 1.25, 5.15, 2.12, fill=PALE_BLUE, line=PALE_BLUE, radius=True)
    add_text(slide, "24.6m cellular connections\n6.30m internet users", 7.75, 1.55, 4.5, 0.72, size=21, color=NAVY, bold=True)
    add_text(slide, "late-2026 DataReportal figures; connections may include multiple SIMs and are not a unique-person count", 7.78, 2.43, 4.35, 0.5, size=10.5, color=MUTED)
    add_box(slide, 7.45, 3.72, 5.15, 1.75, fill=PALE_AMBER, line=PALE_AMBER, radius=True)
    add_text(slide, "Affordable 4G handset initiative", 7.75, 4.02, 4.45, 0.32, size=15, color=AMBER, bold=True)
    add_text(slide, "GSMA coalition target: approximately $40 entry-level smartphone across participating African markets; Madagascar was not among the six initial 2026 pilots.", 7.78, 4.48, 4.35, 0.66, size=11.5, color=INK)
    add_text(slide, "Implication: retain active data, care, and mobile-money usage while validating each intervention under local purchasing power and multi-SIM behavior.", 0.75, 5.55, 11.85, 0.63, size=14, color=NAVY, bold=True)
    add_footer(slide, "External sources: [R2] [R3] [R6] [R7] | Market figures are context, not Madagascar-specific model inputs")

    # 4. Data audit
    slide = prs.slides.add_slide(blank)
    add_title(slide, "The sample is analytically rich but financially misleading unless its artificial 50/50 balance is corrected", 4)
    add_image(slide, next(figures.glob("fig1_*.png")), 0.62, 1.15, w=7.25)
    add_kpi(slide, 8.25, 1.35, 2.05, 1.08, "133", "eqpdays < 0", fill=PALE_CORAL, value_color=CORAL)
    add_kpi(slide, 10.52, 1.35, 2.05, 1.08, "8,160", "dormant accounts\n8.16%", fill=PALE_AMBER, value_color=AMBER)
    add_kpi(slide, 8.25, 2.68, 4.32, 1.08, "49.562%", "observed sample churn — not a real-world prior", fill=PALE_BLUE, value_color=BLUE)
    add_bullets(slide, [
        "Client.csv: 100,000 × 50; Record.csv: 100,000 × 51; inner join: 100,000 × 100.",
        "Duplicate IDs: 0 in each source; 342,969 missing cells across 43 of 100 columns.",
        "Observed sample: 49,562 churners vs 50,438 stayers. Financial analysis uses explicit 2%, 3%, and 4% prior scenarios.",
    ], 8.22, 4.05, 4.45, 1.62, size=10.7, gap=5)
    add_footer(slide, "Company A supplied sample | Executed Phase 1 notebook output")

    # 5. EDA
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Equipment age, usage decline, service friction, and overage each reveal a different retention conversation", 5)
    add_image(slide, next(figures.glob("fig2_*.png")), 0.58, 1.15, w=4.0)
    add_image(slide, next(figures.glob("fig3_*.png")), 4.67, 1.15, w=4.1)
    add_image(slide, next(figures.glob("fig4_*.png")), 8.86, 1.15, w=3.88)
    add_text(slide, "Mean valid eqpdays: 363.905503 stay vs 421.491548 churn; risk is non-monotonic across quintiles.", 0.72, 5.56, 3.85, 0.55, size=9.6, color=INK)
    add_text(slide, "Largest usage decline: 52.2908% churn vs 46.3202% for usage growth.", 4.78, 5.56, 3.8, 0.55, size=9.6, color=INK)
    add_text(slide, "Positive overage Q1→Q4: 46.6685%→53.9901%; value and risk must be combined.", 8.95, 5.56, 3.65, 0.55, size=9.6, color=INK)
    add_footer(slide, "Company A supplied sample | Executed Phase 1 output | Associations do not establish causality")

    # 6. Framework
    slide = prs.slides.add_slide(blank)
    add_title(slide, "The business problem is to rank avoidable churn and spend only where retained value can exceed intervention cost", 6)
    add_text(slide, "Rank risk first; apply the value gate second", 0.72, 1.16, 5.2, 0.32, size=15, color=NAVY, bold=True)
    add_box(slide, 0.82, 1.75, 5.3, 3.62, fill=LIGHT, line=PALE_BLUE)
    add_text(slide, "Decision rule", 1.12, 2.02, 2.2, 0.3, size=16, color=BLUE, bold=True)
    add_text(slide, "EVᵢ = P(real churnᵢ) × incremental win-back × retained annual EBITDAᵢ − intervention costᵢ", 1.12, 2.62, 4.7, 0.88, size=19, color=NAVY, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(slide, "Target only accounts with EVᵢ > 0 and one dominant actionable lever.", 1.15, 4.22, 4.6, 0.55, size=13, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "High risk is not automatically high value.", 1.15, 4.92, 4.6, 0.28, size=11, color=MUTED, italic=True, align=PP_ALIGN.CENTER)
    # matrix
    add_text(slide, "Value × calibrated risk", 7.0, 1.16, 4.5, 0.32, size=15, color=NAVY, bold=True)
    add_box(slide, 7.55, 2.0, 4.1, 2.75, fill=WHITE, line=NAVY)
    add_box(slide, 9.62, 2.0, 2.03, 1.36, fill=PALE_CORAL, line=PALE_CORAL)
    add_box(slide, 9.62, 3.38, 2.03, 1.37, fill=PALE_AMBER, line=PALE_AMBER)
    add_text(slide, "PRIORITIZE\nonly after EV filter", 9.78, 2.36, 1.72, 0.52, size=13, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "test / nurture", 9.9, 3.92, 1.45, 0.28, size=11, color=AMBER, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "low", 7.72, 4.86, 0.7, 0.25, size=10, color=MUTED)
    add_text(slide, "high value →", 10.2, 4.86, 1.25, 0.25, size=10, color=MUTED)
    add_text(slide, "↑ calibrated risk", 6.58, 2.28, 0.8, 1.3, size=10, color=MUTED, align=PP_ALIGN.CENTER)
    add_footer(slide, "Method: Elkan/Saerens prior-shift correction and account-level expected value | Executed Phase 3 output")

    # 7. Pipeline
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Leakage controls make the risk ranking usable for a real campaign rather than a retrospective score", 7)
    add_text(slide, "Observation-period signals translated into business language", 0.72, 1.15, 5.8, 0.3, size=14, color=NAVY, bold=True)
    add_bullets(slide, [
        "Equipment age and invalid-age flag → handset tenure and data quality.",
        "Dormancy, drop/block rate, completion rate → separate no-attempt accounts from service friction.",
        "Overage share and usage/revenue trends → billing pressure and deterioration.",
        "Care duration, tenure ratio, revenue per MOU, missing-profile count → value and context.",
    ], 0.78, 1.6, 5.3, 2.45, size=11.2, gap=5)
    add_text(slide, "Leakage-free production path", 0.72, 4.45, 5.2, 0.3, size=14, color=NAVY, bold=True)
    steps = [(0.78, "Raw fields", BLUE), (3.0, "Domain signals", TEAL), (5.22, "Train-only\npreprocessing", CORAL), (7.44, "Risk model", BLUE), (9.66, "Ranked action", AMBER)]
    for x, label, color in steps:
        add_box(slide, x, 5.0, 1.85, 0.74, fill=color, line=color, radius=True)
        add_text(slide, label, x + 0.08, 5.16, 1.69, 0.35, size=10.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    for x in [2.63, 4.85, 7.07, 9.29]:
        add_line(slide, x, 5.37, x + 0.35, 5.37, color=MUTED, width=2)
    add_box(slide, 10.05, 1.55, 2.42, 2.1, fill=PALE_CORAL, line=PALE_CORAL, radius=True)
    add_text(slide, "Guardrails", 10.35, 1.86, 1.8, 0.28, size=15, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    add_bullets(slide, ["70/30 stratified split", "random_state=42", "19 high-correlation pairs retained", "Customer_ID and churn excluded"], 10.25, 2.35, 2.0, 1.12, size=9.6, gap=3)
    add_footer(slide, "Executed Phase 2 notebook output | No post-observation target leakage used")

    # 8. Model selection
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Tuned LightGBM is the strongest ranking model, with an exact held-out ROC-AUC of 0.6999767124", 8)
    add_box(slide, 0.68, 1.15, 4.05, 1.58, fill=PALE_TEAL, line=PALE_TEAL, radius=True)
    add_text(slide, "Selected model: LightGBM (Tuned)", 0.98, 1.42, 3.45, 0.29, size=16, color=TEAL, bold=True)
    add_text(slide, "Primary metric: ROC-AUC\nExact test score: 0.6999767124", 0.98, 1.88, 3.35, 0.55, size=14, color=NAVY, bold=True)
    add_text(slide, "Selection basis: mean 5-fold CV 0.6984790878 (SD 0.0020066621)", 0.98, 2.45, 3.35, 0.22, size=8.8, color=MUTED)
    add_image(slide, next(figures.glob("fig5_*.png")), 4.95, 1.13, w=4.25)
    rows = [("LightGBM", "0.698479", "0.699977", "0.645639"), ("XGBoost", "0.692807", "0.693775", "0.639653"), ("Random Forest", "0.680381", "0.680915", "0.641200"), ("Logistic Reg.", "0.639284", "0.641564", "0.591365"), ("Dummy", "0.500000", "0.500000", "0.000000")]
    add_table(slide, 9.38, 1.22, 3.38, 3.12, ["Model", "CV AUC", "Test AUC", "Recall"], rows, col_widths=[1.25, .7, .75, .68], font_size=7.5)
    add_box(slide, 0.78, 3.15, 3.82, 2.02, fill=LIGHT, line=LIGHT, radius=True)
    add_text(slide, "Executive interpretation", 1.02, 3.43, 3.3, 0.28, size=14, color=NAVY, bold=True)
    add_text(slide, "Useful for prioritization, not for treating raw probabilities as a real-world churn rate. Test capture remains a property of the artificially balanced sample.", 1.02, 3.88, 3.25, 0.78, size=11.2, color=INK)
    add_footer(slide, "Company A supplied sample | Test set untouched during model selection | Exact model name, metric, and score shown above")

    # 9. Explainability
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Targeting the highest-risk 20% captures 29.82715717% of test churners, creating a practical starting cohort", 9)
    add_image(slide, next(figures.glob("fig6_*.png")), 0.62, 1.18, w=6.25)
    add_image(slide, next(figures.glob("fig7_*.png")), 7.15, 1.18, w=5.55)
    add_tag(slide, "29.82715717% captured in top 20%", 0.95, 5.65, 3.15, fill=PALE_CORAL, color=CORAL)
    add_text(slide, "Top five predictive drivers", 7.35, 5.42, 2.8, 0.28, size=13, color=NAVY, bold=True)
    add_text(slide, "eqpdays · months · mou_trend_cur_vs_3 · totmrc_Mean · change_rev", 7.35, 5.82, 5.1, 0.42, size=10.5, color=INK)
    add_footer(slide, "Executed Phase 2 output | Gain and permutation importance are predictive diagnostics, not causal effects")

    # 10. Playbook
    slide = prs.slides.add_slide(blank)
    add_title(slide, "A three-lever playbook converts ranked risk into one clear customer intervention per account", 10)
    cards = [
        (0.7, "Handset Upgrade Offer", "High equipment age\nand high revenue", "$45", BLUE, "Targeted upgrade or subsidy; confirm eligibility and affordability."),
        (4.48, "VIP Care & Network Relief", "High drop/block rate\nor care contact", "$9", TEAL, "Proactive care, service recovery, and targeted data goodwill."),
        (8.26, "Automated Plan Right-Sizing", "High overage share\nor declining usage", "$3", AMBER, "Recommend a better-fit plan and automate the offer where possible."),
    ]
    for x, title, trigger, cost, color, action in cards:
        add_box(slide, x, 1.35, 3.35, 3.36, fill=WHITE, line=color, radius=True)
        add_box(slide, x, 1.35, 3.35, 0.55, fill=color, line=color, radius=True)
        add_text(slide, title, x + 0.16, 1.51, 3.03, 0.24, size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, trigger, x + 0.25, 2.17, 2.85, 0.58, size=14, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
        add_tag(slide, f"Illustrative unit cost: {cost}", x + 0.58, 3.02, 2.2, fill=PALE_AMBER if color == AMBER else (PALE_TEAL if color == TEAL else PALE_BLUE), color=color)
        add_text(slide, action, x + 0.25, 3.72, 2.85, 0.62, size=10.5, color=INK, align=PP_ALIGN.CENTER)
    add_text(slide, "Score weekly  →  Apply calibrated prior  →  Assign one dominant lever  →  Check EV > 0  →  Randomize 90/10  →  Measure incremental retention and margin", 0.9, 5.35, 11.55, 0.4, size=12.2, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_box(slide, 3.05, 6.0, 7.25, 0.58, fill=PALE_TEAL, line=PALE_TEAL, radius=True)
    add_text(slide, "Only EV-positive accounts enter the pilot.", 3.22, 6.15, 6.9, 0.22, size=13, color=TEAL, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, "Costs are explicit planning assumptions from the executed Phase 3 scenario model; they are not observed campaign costs")

    # 11. Financial impact
    slide = prs.slides.add_slide(blank)
    add_title(slide, "At a 3% prior and 20% win-back, the US pilot yields $23,460.08 net annual impact per 100k under the stated assumptions", 11)
    add_image(slide, next(figures.glob("fig9_*.png")), 0.6, 1.18, w=4.0)
    add_image(slide, next(figures.glob("fig10_*.png")), 4.75, 1.18, w=4.2)
    add_box(slide, 9.18, 1.18, 3.55, 4.95, fill=LIGHT, line=LIGHT, radius=True)
    add_text(slide, "US base case", 9.5, 1.48, 2.9, 0.3, size=16, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "3% prior / 20% incremental win-back", 9.45, 1.9, 3.0, 0.25, size=10.5, color=MUTED, align=PP_ALIGN.CENTER)
    add_bullets(slide, ["1,974 test accounts; 6,580 per 100k", "Lever mix: 3 handset · 1,073 care · 5,503 plan", "$49,780.08 retained margin", "$26,320 campaign cost", "$23,460.08 net impact", "ROI: 89.134%", "Break-even: 10.5745% win-back"], 9.42, 2.42, 2.95, 2.68, size=10.3, gap=4)
    add_text(slide, "Sensitivity at 3% prior: −$1,429.96 (10%), $23,460.08 (20%), $48,350.11 (30%).", 0.78, 5.9, 8.0, 0.42, size=11, color=INK, bold=True)
    add_footer(slide, "Scenario economics: 43% US EBITDA margin, 12-month retained margin, $45/$9/$3 unit costs | Executed Phase 3 output")

    # 12. Madagascar transfer
    slide = prs.slides.add_slide(blank)
    add_title(slide, "The US playbook does not yet clear the Madagascar value gate; local economics must be measured before scaling", 12)
    add_image(slide, next(figures.glob("fig11_*.png")), 0.6, 1.2, w=7.15)
    add_box(slide, 8.02, 1.2, 4.68, 4.95, fill=PALE_CORAL, line=PALE_CORAL, radius=True)
    add_text(slide, "Validation required", 8.34, 1.54, 4.05, 0.35, size=19, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    add_bullets(slide, ["Illustrative base: 5,000,000 accounts.", "Proxy ARPU: $2.17 mAccess or $4.00 Airtel Francophone comparator.", "44% EBITDA margin is regional, not Madagascar-specific.", "All 18 prior / win-back / ARPU combinations select 0 EV-positive accounts.", "Forced-treatment stress at 3% / 20%: −$8.632m at $2.17 ARPU; −$8.495m at $4.00."], 8.35, 2.2, 4.0, 2.65, size=10.8, gap=5)
    add_text(slide, "Decision: do not present the transfer as ROI-positive. Measure country-specific churn, ARPU, margin, costs, multi-SIM identity, and treatment response first.", 0.78, 6.1, 11.7, 0.4, size=12.5, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, "External context: [R2] [R3] [R6] [R7] [R8] [R9] | Financial outputs: executed Phase 3 transfer stress test")

    # 13. Risks
    slide = prs.slides.add_slide(blank)
    add_title(slide, "A controlled pilot protects the proposal from sample shift, treatment uncertainty, and operational data gaps", 13)
    headers = ["Risk / limitation", "Why it matters", "Mitigation before scale"]
    rows = [
        ("Artificially balanced sample", "49.562% churn is not a market forecast", "Re-estimate prior; monitor calibration"),
        ("No treatment labels", "Risk ranking is not incremental uplift", "Randomized 90/10 A/B test"),
        ("Non-nested model CV", "Training CV may be optimistic", "Keep held-out test untouched"),
        ("Sample / market shift", "US signals may not transfer", "Collect local features; retrain or recalibrate"),
        ("Loyal-user subsidy risk", "High value can still be unnecessary cost", "Require EV > 0 and exclusions"),
        ("Cost and margin assumptions", "$45/$9/$3, 43%, 12 months are scenarios", "Replace with finance-approved unit economics"),
        ("Missingness / seasonality", "Data and timing can distort action", "Monitor data quality, month, channel, fatigue"),
    ]
    add_table(slide, 0.65, 1.2, 12.05, 4.98, headers, rows, col_widths=[2.45, 3.85, 5.75], font_size=9.2)
    add_footer(slide, "Risk register derived from PROJECT_STATE.md and PHASE3_AUDIT.md | No hidden tutorial or OCR instructions inserted")

    # 14. Roadmap
    slide = prs.slides.add_slide(blank)
    add_title(slide, "A four-month 90/10 pilot can turn model evidence into a go/no-go retention decision", 14)
    months = [
        ("Month 1", "Prepare", ["Freeze features and data checks", "Validate costs with Finance", "Build scoring and consent workflow"], BLUE),
        ("Month 2", "Launch", ["Score eligible base weekly", "Apply EV > 0 rule", "Randomize 90% treatment / 10% control"], TEAL),
        ("Month 3", "Measure", ["Track retention, margin, cost, complaints", "Compare by lever and risk decile", "Recalibrate if prior shifts"], AMBER),
        ("Month 4", "Decide", ["Calculate realized incremental win-back", "Go if > 10.5745% and positive", "Otherwise redesign; then local discovery"], CORAL),
    ]
    for i, (month, title, bullets, color) in enumerate(months):
        x = 0.68 + i * 3.15
        add_box(slide, x, 1.35, 2.78, 4.2, fill=WHITE, line=color, radius=True)
        add_box(slide, x, 1.35, 2.78, 0.62, fill=color, line=color, radius=True)
        add_text(slide, month, x + 0.1, 1.5, 1.05, 0.2, size=10, color=WHITE, bold=True)
        add_text(slide, title, x + 0.1, 1.76, 2.58, 0.25, size=15, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
        add_bullets(slide, bullets, x + 0.18, 2.35, 2.35, 1.72, size=10.5, gap=5)
    add_box(slide, 3.48, 5.92, 6.3, 0.62, fill=PALE_AMBER, line=PALE_AMBER, radius=True)
    add_text(slide, "GO gate: realized incremental win-back > 10.5745% and unit economics remain positive", 3.68, 6.11, 5.9, 0.22, size=12, color=AMBER, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, "Owners: Data Science · CRM/Marketing · Network/Care · Finance · Country team | Four-month pilot roadmap")

    # 15. References
    slide = prs.slides.add_slide(blank)
    add_title(slide, "The proposal is reproducible, cited, and explicit about scenario assumptions", 15)
    add_box(slide, 0.65, 1.12, 5.42, 5.68, fill=LIGHT, line=LIGHT, radius=True)
    add_text(slide, "Methodology disclosure", 0.92, 1.4, 4.85, 0.28, size=15, color=NAVY, bold=True)
    add_bullets(slide, [
        "Source data: Client.csv and Record.csv from Google Drive Final Assignment/telecom.",
        "70/30 stratified split, random_state=42, train-only preprocessing, 5-fold CV, untouched 30,000-row test set.",
        "Champion: LightGBM (Tuned); test ROC-AUC 0.6999767124.",
        "Calibration: Elkan/Saerens prior shift from 49.56143% training prior to 2%, 3%, and 4% scenarios.",
        "Financial model: EV = P(real churn) × incremental win-back × retained annual EBITDA − intervention cost.",
        "Madagascar figures are transfer stress-test scenarios, not local model outputs.",
    ], 0.9, 1.92, 4.8, 2.7, size=10.1, gap=5)
    add_box(slide, 6.32, 1.12, 6.38, 5.68, fill=WHITE, line=PALE_BLUE, radius=True)
    add_text(slide, "Reference tags used on slides", 6.62, 1.4, 5.7, 0.28, size=15, color=NAVY, bold=True)
    refs = [
        "[R1] ARTEC — Chiffres d'affaires - Observatoire ARTEC",
        "[R2] DataReportal — Digital 2027: Madagascar",
        "[R3] ARTEC — Accueil (3G/4G coverage)",
        "[R4] ARTEC — Rapport d’activités 2024",
        "[R5] ARTEC — Interconnexion: nouveaux tarifs 2027",
        "[R6] GSMA — Affordable 4G smartphone requirements",
        "[R7] GSMA — Six-country $40 smartphone pilots",
        "[R8] Digital Development / mAccess — Madagascar",
        "[R9] Airtel Africa — H1 FY2027 results",
        "[R10] AXIAN Telecom — FY2025 consolidated statements",
        "[R11] Bain — Zero defections: Quality comes to services",
        "[R12] nPerf — Madagascar awards page (screened; no score used)",
    ]
    add_bullets(slide, refs, 6.6, 1.9, 5.6, 3.42, size=8.7, gap=2)
    add_box(slide, 6.62, 5.57, 5.7, 0.72, fill=PALE_AMBER, line=PALE_AMBER, radius=True)
    add_text(slide, "Generative-AI chat history URLs: [PASTE ACTUAL USER CHAT URLS BEFORE SUBMISSION]", 6.78, 5.77, 5.35, 0.28, size=9.3, color=AMBER, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, "Full canonical URLs are in docs/REFERENCES_MASTER.md | All slide tags must match the Omnicampus References field one-to-one")

    if len(prs.slides) != 15:
        raise AssertionError(f"Expected exactly 15 slides, got {len(prs.slides)}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output_path)
    print(f"Created {output_path} with {len(prs.slides)} slides.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=None,
                        help="Output .pptx path. Defaults to outputs/GCI_World_Telecom_Retention_PoC.pptx")
    args = parser.parse_args()
    root = args.project_root.resolve()
    output = (args.output or (root / "outputs" / "GCI_World_Telecom_Retention_PoC.pptx")).resolve()
    build_deck(root, output)


if __name__ == "__main__":
    main()
