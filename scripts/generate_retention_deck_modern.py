#!/usr/bin/env python3
"""Generate a modern, jury-ready 15-slide executive deck.

The script creates a .pptx only when executed. It uses the verified project
figures and tables already committed to the repository.

Install:
    pip install python-pptx Pillow

Run:
    python scripts/generate_retention_deck_modern.py \
        --output outputs/GCI_World_Telecom_Retention_PoC_Modern.pptx
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# Off-white paper surface, dark ink, one accent per slide.
PAPER = RGBColor(248, 247, 243)
WHITE = RGBColor(255, 255, 255)
NAVY = RGBColor(18, 42, 63)
INK = RGBColor(32, 43, 51)
MUTED = RGBColor(103, 112, 117)
LINE = RGBColor(218, 224, 225)
BLUE = RGBColor(0, 114, 178)
TEAL = RGBColor(0, 145, 112)
AMBER = RGBColor(213, 143, 0)
CORAL = RGBColor(195, 74, 43)
PALE_BLUE = RGBColor(231, 242, 248)
PALE_TEAL = RGBColor(229, 244, 238)
PALE_AMBER = RGBColor(252, 244, 218)
PALE_CORAL = RGBColor(250, 233, 226)
FONT = "Aptos"
W, H = 13.333, 7.5


def fig(root: Path, number: int) -> Path:
    matches = list((root / "outputs" / "figures").glob(f"fig{number}_*.png"))
    if not matches:
        raise FileNotFoundError(f"Missing verified figure fig{number}")
    return matches[0]


def box(slide, x, y, w, h, fill=WHITE, line=WHITE, radius=0.12):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line; shape.line.width = Pt(0.7)
    return shape


def rect(slide, x, y, w, h, fill, line=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line or fill
    return shape


def line(slide, x1, y1, x2, y2, color=LINE, width=1):
    shape = slide.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    shape.line.color.rgb = color; shape.line.width = Pt(width)
    return shape


def text(slide, value, x, y, w, h, *, size=16, color=INK, bold=False,
         align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, italic=False):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame; tf.clear(); tf.word_wrap = True
    tf.margin_left = Inches(0.03); tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02); tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]; p.alignment = align; p.space_after = Pt(0)
    run = p.add_run(); run.text = value
    run.font.name = FONT; run.font.size = Pt(size); run.font.bold = bold
    run.font.italic = italic; run.font.color.rgb = color
    return shape


def bullets(slide, values: Iterable[str], x, y, w, h, *, size=15, color=INK, gap=5):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame; tf.clear(); tf.word_wrap = True
    tf.margin_left = Inches(0.03); tf.margin_right = Inches(0.02)
    for i, value in enumerate(values):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = "• " + value; p.space_after = Pt(gap)
        for run in p.runs:
            run.font.name = FONT; run.font.size = Pt(size); run.font.color.rgb = color
    return shape


def title(slide, message, number, *, dark=False):
    color = WHITE if dark else NAVY
    text(slide, message, 0.62, 0.27, 11.75, 0.72, size=25, color=color, bold=True)
    text(slide, f"{number:02d}", 12.42, 0.3, 0.35, 0.25, size=10, color=AMBER if dark else MUTED, bold=True, align=PP_ALIGN.RIGHT)
    if not dark:
        line(slide, 0.62, 1.04, 12.7, 1.04, LINE, 1)


def footer(slide, value, *, dark=False):
    text(slide, value, 0.63, 7.17, 12.0, 0.17, size=8.4, color=RGBColor(208, 220, 228) if dark else MUTED, italic=True)


def image(slide, path: Path, x, y, w=None, h=None):
    kwargs = {}
    if w is not None: kwargs["width"] = Inches(w)
    if h is not None: kwargs["height"] = Inches(h)
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), **kwargs)


def pill(slide, value, x, y, w, fill, color):
    box(slide, x, y, w, 0.34, fill, fill)
    text(slide, value, x + 0.04, y + 0.045, w - 0.08, 0.22, size=9.5, color=color, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


def kpi(slide, x, y, w, value, label, fill, color):
    box(slide, x, y, w, 1.22, fill, fill)
    text(slide, value, x + 0.14, y + 0.15, w - 0.28, 0.46, size=22, color=color, bold=True)
    text(slide, label, x + 0.14, y + 0.71, w - 0.28, 0.32, size=10.5, color=INK)


def step(slide, x, label, fill, w=2.28):
    shape = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x), Inches(5.05), Inches(w), Inches(0.55))
    shape.fill.solid(); shape.fill.fore_color.rgb = fill; shape.line.color.rgb = PAPER
    text(slide, label, x + 0.05, 5.2, w - 0.1, 0.22, size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER)


def build(root: Path, output: Path):
    # Read the committed tables to fail early if the project outputs are absent.
    with (root / "outputs/tables/model_benchmark.csv").open(encoding="utf-8") as f:
        benchmark = list(csv.DictReader(f))
    if not benchmark:
        raise ValueError("model_benchmark.csv is empty")
    prs = Presentation(); prs.slide_width = Inches(W); prs.slide_height = Inches(H)
    blank = prs.slide_layouts[6]

    # 1 — Cover: quiet, editorial, no clutter.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, NAVY)
    rect(s, 0, 0, 0.18, H, CORAL)
    text(s, "COMPANY A / GCI WORLD", 0.82, 0.78, 4.0, 0.25, size=11, color=RGBColor(180, 208, 221), bold=True)
    text(s, "Turn churn risk into\na targeted retention pilot", 0.82, 1.55, 8.5, 1.25, size=31, color=WHITE, bold=True)
    text(s, "Risk ranking, targeted interventions, and a Madagascar transferability test", 0.86, 3.12, 8.0, 0.35, size=16, color=RGBColor(214, 228, 235))
    text(s, "A decision-ready proof of concept", 0.86, 3.72, 4.0, 0.25, size=12, color=AMBER, bold=True)
    for i, (label, fill) in enumerate([("Signals", BLUE), ("Rank", TEAL), ("Offer", AMBER), ("Test", CORAL)]):
        x = 0.95 + i * 2.35; box(s, x, 5.3, 1.92, 0.58, fill, fill)
        text(s, label, x, 5.48, 1.92, 0.18, size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        if i < 3: text(s, "→", x + 1.96, 5.44, 0.28, 0.22, size=17, color=RGBColor(175, 198, 208), bold=True, align=PP_ALIGN.CENTER)
    text(s, "Prepared for Company A executive team\n17 December 2026", 9.15, 5.95, 3.0, 0.5, size=11, color=RGBColor(208, 220, 228), align=PP_ALIGN.RIGHT)
    footer(s, "Company A supplied sample | Executed notebook analysis | Scenario economics explicitly labeled", dark=True)

    # 2 — Executive summary: one answer, four proof points.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, PAPER)
    title(s, "A focused pilot is attractive in the US sample — Madagascar remains a validation question", 2)
    text(s, "The model finds where to look; the value gate decides where to spend.", 0.68, 1.28, 8.5, 0.35, size=18, color=NAVY, bold=True)
    kpi(s, 0.68, 2.0, 2.85, "100,000", "supplied customer records", PALE_BLUE, BLUE)
    kpi(s, 3.65, 2.0, 2.85, "0.6999767124", "held-out ROC-AUC", PALE_TEAL, TEAL)
    kpi(s, 6.62, 2.0, 2.85, "29.82715717%", "test churners captured in top 20%", PALE_AMBER, AMBER)
    kpi(s, 9.59, 2.0, 2.85, "$23,460.08", "net annual impact / 100k", PALE_CORAL, CORAL)
    line(s, 0.8, 4.05, 12.35, 4.05, LINE, 1)
    step(s, 1.15, "Rank", BLUE); step(s, 4.05, "Target", TEAL); step(s, 6.95, "Test", AMBER); step(s, 9.85, "Scale only if proven", CORAL, 2.55)
    box(s, 1.15, 6.0, 11.0, 0.58, PALE_CORAL, PALE_CORAL)
    text(s, "Decision: approve a 4-month US A/B pilot. Break-even gate: 10.5745% incremental win-back.", 1.35, 6.18, 10.6, 0.2, size=13, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    footer(s, "Source: executed notebook outputs and PROJECT_STATE.md | Conditional financial scenario")

    # 3 — Market context: visual contrast and scope labels.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, PAPER)
    title(s, "Madagascar is connected at scale — but usage, identity, and affordability change the retention equation", 3)
    text(s, "Access is not the same as active, unique, profitable usage.", 0.68, 1.28, 8.0, 0.34, size=18, color=NAVY, bold=True)
    stats = [("18.7%", "internet users", CORAL), ("72.9%", "cellular connections", BLUE), ("80%", "4G population coverage", TEAL), ("98%", "3G population coverage", AMBER)]
    for i, (value, label, color) in enumerate(stats):
        x = 0.75 + i * 1.75
        text(s, value, x, 2.08, 1.55, 0.48, size=24, color=color, bold=True, align=PP_ALIGN.CENTER)
        text(s, label, x, 2.67, 1.55, 0.4, size=10.5, color=INK, align=PP_ALIGN.CENTER)
        rect(s, x + 0.1, 3.2, 1.35, 0.06, color)
    box(s, 0.78, 4.1, 5.9, 1.55, WHITE, LINE)
    text(s, "24.6m cellular connections\n6.30m internet users", 1.05, 4.4, 5.2, 0.65, size=21, color=NAVY, bold=True)
    text(s, "Late-2026 figures; connections may include multiple SIMs.", 1.08, 5.18, 5.2, 0.23, size=10.5, color=MUTED)
    box(s, 7.1, 1.95, 5.35, 3.7, PALE_AMBER, PALE_AMBER)
    text(s, "What this means for the pilot", 7.45, 2.32, 4.6, 0.3, size=16, color=AMBER, bold=True)
    bullets(s, ["Measure active usage, not only reach.", "Resolve multi-SIM identity before valuing a customer.", "Validate local handset, care, and plan costs.", "Treat the $40 handset initiative as a continental target, not a Madagascar price."], 7.45, 2.95, 4.45, 1.9, size=13, gap=7)
    pill(s, "Scope: context, not local model input", 7.55, 5.02, 3.75, PALE_CORAL, CORAL)
    footer(s, "External sources: [R2] [R3] [R6] [R7] | Denominators and proxy scope are explicit")

    # 4 — Audit: make caveat the hero.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, PAPER)
    title(s, "The sample is excellent for ranking — but its 49.562% churn share is not a financial forecast", 4)
    text(s, "The first control is to separate analytical signal from market reality.", 0.68, 1.28, 8.3, 0.34, size=18, color=NAVY, bold=True)
    image(s, fig(root, 1), 0.68, 1.85, w=6.15)
    text(s, "49.562%", 7.55, 1.92, 4.55, 0.72, size=36, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    text(s, "observed sample churn", 7.6, 2.7, 4.4, 0.3, size=15, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    box(s, 7.5, 3.45, 4.65, 1.55, PALE_CORAL, PALE_CORAL)
    text(s, "Not a real-world prior", 7.78, 3.75, 4.1, 0.28, size=16, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    text(s, "Finance uses explicit 2%, 3%, and 4% 60-day prior scenarios instead.", 7.82, 4.2, 4.0, 0.45, size=12.5, color=INK, align=PP_ALIGN.CENTER)
    pill(s, "100,000 × 100 merged records", 7.9, 5.42, 3.85, PALE_BLUE, BLUE)
    footer(s, "Company A supplied sample | Executed Phase 1 notebook output | 133 invalid eqpdays; 8,160 dormant accounts")

    # 5 — EDA: three conversations, not five bullets.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, PAPER)
    title(s, "Four signals point to four different retention conversations", 5)
    text(s, "The data does not prescribe one offer; it reveals where to investigate.", 0.68, 1.28, 8.3, 0.34, size=18, color=NAVY, bold=True)
    image(s, fig(root, 2), 0.68, 1.85, w=3.95)
    image(s, fig(root, 3), 4.7, 1.85, w=3.95)
    image(s, fig(root, 4), 8.72, 1.85, w=3.95)
    pill(s, "Upgrade aging handsets", 1.0, 5.55, 2.7, PALE_BLUE, BLUE)
    pill(s, "Recover usage & service", 4.98, 5.55, 2.85, PALE_TEAL, TEAL)
    pill(s, "Right-size costly plans", 9.02, 5.55, 2.6, PALE_AMBER, AMBER)
    footer(s, "Company A supplied sample | Executed Phase 1 output | Associations support hypotheses, not causal claims")

    # 6 — Decision rule: large formula, little text.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, NAVY)
    title(s, "High risk is not automatically high value", 6, dark=True)
    text(s, "The business decision is a value decision, not a probability contest.", 0.72, 1.35, 8.7, 0.38, size=19, color=RGBColor(214, 228, 235), bold=True)
    box(s, 0.78, 2.15, 7.25, 2.25, RGBColor(31, 62, 84), RGBColor(31, 62, 84))
    text(s, "EVᵢ = P(real churnᵢ) × win-back × retained EBITDAᵢ − costᵢ", 1.12, 2.75, 6.55, 0.65, size=22, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    text(s, "Target only when EVᵢ > 0", 1.15, 3.75, 6.5, 0.3, size=16, color=AMBER, bold=True, align=PP_ALIGN.CENTER)
    text(s, "RISK", 8.55, 2.2, 1.2, 0.25, size=11, color=RGBColor(170, 198, 211), bold=True, align=PP_ALIGN.CENTER)
    rect(s, 8.6, 2.72, 3.4, 0.6, RGBColor(35, 91, 101)); rect(s, 8.6, 3.32, 3.4, 0.6, RGBColor(45, 66, 84))
    text(s, "PRIORITIZE", 8.6, 2.9, 3.4, 0.2, size=15, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    text(s, "NURTURE / WAIT", 8.6, 3.5, 3.4, 0.2, size=13, color=RGBColor(214, 228, 235), bold=True, align=PP_ALIGN.CENTER)
    text(s, "low value  →  high value", 8.55, 4.2, 3.5, 0.25, size=12, color=RGBColor(190, 210, 220), align=PP_ALIGN.CENTER)
    footer(s, "Method: Elkan/Saerens prior-shift correction and account-level expected value | Executed Phase 3 output", dark=True)

    # 7 — Pipeline: use a simple horizontal system map.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, PAPER)
    title(s, "Leakage controls turn a retrospective score into a usable campaign input", 7)
    text(s, "Every transformation is fitted on training data only.", 0.68, 1.28, 7.5, 0.34, size=18, color=NAVY, bold=True)
    labels = [("Observation\nfields", BLUE), ("Domain\nsignals", TEAL), ("Train-only\npreprocessing", CORAL), ("Risk\nmodel", BLUE), ("Actionable\nrank", AMBER)]
    for i, (label, color) in enumerate(labels):
        x = 0.75 + i * 2.48
        box(s, x, 2.3, 1.95, 1.0, color, color)
        text(s, label, x + 0.08, 2.55, 1.79, 0.42, size=13, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        if i < 4: text(s, "→", x + 2.0, 2.62, 0.43, 0.25, size=21, color=MUTED, bold=True, align=PP_ALIGN.CENTER)
    box(s, 0.78, 4.35, 5.65, 1.25, PALE_BLUE, PALE_BLUE)
    text(s, "Business signals", 1.05, 4.65, 1.8, 0.25, size=14, color=BLUE, bold=True)
    text(s, "equipment age · usage trend · overage · care intensity · value · missingness", 1.05, 5.04, 4.95, 0.27, size=12.5, color=INK)
    box(s, 6.75, 4.35, 5.7, 1.25, PALE_CORAL, PALE_CORAL)
    text(s, "Controls", 7.02, 4.65, 1.2, 0.25, size=14, color=CORAL, bold=True)
    text(s, "70/30 stratified split · random_state=42 · no Customer_ID · no target leakage", 7.02, 5.04, 5.0, 0.27, size=12.5, color=INK)
    footer(s, "Executed Phase 2 notebook output | 19 high-correlation pairs retained; L2 regularization preserved")

    # 8 — Model: champion clearly wins, no dense table.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, PAPER)
    title(s, "Tuned LightGBM is the strongest ranking model", 8)
    text(s, "Selected model", 0.72, 1.35, 2.1, 0.25, size=13, color=TEAL, bold=True)
    text(s, "LightGBM (Tuned)", 0.72, 1.72, 5.3, 0.55, size=29, color=NAVY, bold=True)
    text(s, "Primary metric: ROC-AUC on an untouched 30,000-row test set", 0.75, 2.45, 5.2, 0.42, size=15, color=INK)
    text(s, "0.6999767124", 0.72, 3.22, 5.1, 0.82, size=38, color=TEAL, bold=True)
    text(s, "exact held-out score", 0.78, 4.03, 3.1, 0.25, size=12, color=MUTED)
    image(s, fig(root, 5), 6.1, 1.28, w=3.75)
    rows = [("LightGBM", "0.699977", TEAL), ("XGBoost", "0.693775", BLUE), ("Random Forest", "0.680915", MUTED), ("Logistic", "0.641564", MUTED), ("Dummy", "0.500000", MUTED)]
    for i, (label, value, color) in enumerate(rows):
        y = 1.55 + i * 0.67
        if i == 0: box(s, 10.03, y - 0.12, 2.42, 0.53, PALE_TEAL, PALE_TEAL)
        text(s, label, 10.18, y, 1.22, 0.2, size=11.5, color=color, bold=i == 0)
        text(s, value, 11.62, y, 0.68, 0.2, size=11.5, color=color, bold=True, align=PP_ALIGN.RIGHT)
    pill(s, "Model name + metric + exact score", 0.78, 5.15, 3.55, PALE_TEAL, TEAL)
    footer(s, "Company A supplied sample | Test set untouched during model selection | CV mean: 0.6984790878")

    # 9 — Lift: visual proof plus drivers.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, PAPER)
    title(s, "The highest-risk 20% gives the pilot a focused starting cohort", 9)
    text(s, "The model concentrates observed churners before any treatment is deployed.", 0.68, 1.28, 8.7, 0.34, size=18, color=NAVY, bold=True)
    image(s, fig(root, 6), 0.68, 1.85, w=6.35)
    box(s, 7.5, 1.85, 4.95, 1.58, PALE_CORAL, PALE_CORAL)
    text(s, "29.82715717%", 7.82, 2.12, 4.3, 0.52, size=29, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    text(s, "of test churners captured in top 20%", 7.85, 2.78, 4.2, 0.25, size=12, color=INK, align=PP_ALIGN.CENTER)
    image(s, fig(root, 7), 7.5, 3.75, w=4.95)
    pill(s, "Top drivers: eqpdays · months · usage trend · totmrc · change_rev", 0.9, 5.9, 6.25, PALE_BLUE, BLUE)
    footer(s, "Executed Phase 2 output | Drivers are predictive diagnostics, not causal effects")

    # 10 — Playbook: three clean lanes.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, PAPER)
    title(s, "One ranked account, one dominant conversation", 10)
    text(s, "The operating model is deliberately simple enough to test.", 0.68, 1.28, 8.0, 0.34, size=18, color=NAVY, bold=True)
    cards = [(0.75, "UPGRADE", "Equipment age\n+ high value", "$45", BLUE, "Refresh the handset"), (4.48, "RECOVER", "Drop/block rate\n+ care friction", "$9", TEAL, "Repair the experience"), (8.21, "RIGHT-SIZE", "Overage\n+ usage decline", "$3", AMBER, "Fit the plan")]
    for x, heading, trigger, cost, color, action in cards:
        box(s, x, 2.05, 3.15, 2.75, WHITE, LINE)
        rect(s, x, 2.05, 3.15, 0.13, color)
        text(s, heading, x + 0.22, 2.4, 2.7, 0.26, size=14, color=color, bold=True)
        text(s, trigger, x + 0.22, 2.9, 2.65, 0.62, size=19, color=NAVY, bold=True)
        text(s, cost, x + 0.22, 4.05, 0.75, 0.42, size=22, color=color, bold=True)
        text(s, action, x + 1.02, 4.12, 1.8, 0.22, size=12, color=INK)
    line(s, 0.95, 5.65, 12.35, 5.65, LINE, 1)
    text(s, "Score", 1.0, 5.92, 0.85, 0.25, size=13, color=BLUE, bold=True); text(s, "→", 1.85, 5.9, 0.32, 0.25, size=17, color=MUTED)
    text(s, "EV > 0", 2.5, 5.92, 0.85, 0.25, size=13, color=CORAL, bold=True); text(s, "→", 3.35, 5.9, 0.32, 0.25, size=17, color=MUTED)
    text(s, "90/10 A/B", 4.0, 5.92, 1.15, 0.25, size=13, color=TEAL, bold=True); text(s, "→", 5.2, 5.9, 0.32, 0.25, size=17, color=MUTED)
    text(s, "Incremental margin", 5.85, 5.92, 1.85, 0.25, size=13, color=AMBER, bold=True)
    pill(s, "Only EV-positive accounts enter", 9.35, 5.84, 2.95, PALE_CORAL, CORAL)
    footer(s, "Planning assumptions: $45 handset · $9 care/network · $3 plan | Costs are not observed campaign costs")

    # 11 — ROI: make the decision number dominant.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, PAPER)
    title(s, "The US base case clears the value gate — conditionally", 11)
    text(s, "3% 60-day prior · 20% incremental win-back · 100,000-account operating base", 0.68, 1.28, 10.0, 0.34, size=18, color=NAVY, bold=True)
    image(s, fig(root, 9), 0.7, 1.95, w=3.75)
    image(s, fig(root, 10), 4.72, 1.95, w=4.2)
    box(s, 9.25, 1.95, 3.25, 3.76, PALE_TEAL, PALE_TEAL)
    text(s, "$23,460.08", 9.48, 2.35, 2.8, 0.62, size=27, color=TEAL, bold=True, align=PP_ALIGN.CENTER)
    text(s, "net annual impact / 100k", 9.58, 3.05, 2.6, 0.25, size=12, color=INK, align=PP_ALIGN.CENTER)
    line(s, 9.7, 3.55, 12.05, 3.55, RGBColor(190, 220, 208), 1)
    text(s, "89.134% ROI", 9.65, 3.82, 2.45, 0.33, size=18, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    text(s, "10.5745% break-even win-back", 9.47, 4.38, 2.8, 0.3, size=13, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    text(s, "6,580 target accounts\n$49,780.08 retained margin\n$26,320 campaign cost", 9.7, 4.9, 2.35, 0.55, size=11, color=INK, align=PP_ALIGN.CENTER)
    pill(s, "10% case: −$1,429.96", 1.1, 5.95, 2.25, PALE_CORAL, CORAL); pill(s, "20% case: $23,460.08", 3.8, 5.95, 2.5, PALE_TEAL, TEAL); pill(s, "30% case: $48,350.11", 6.75, 5.95, 2.55, PALE_BLUE, BLUE)
    footer(s, "Scenario economics: 43% US EBITDA margin · 12-month horizon · executed Phase 3 output")

    # 12 — Madagascar: red boundary, not a false opportunity slide.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, PAPER)
    title(s, "The Madagascar transfer does not yet clear the value gate", 12)
    text(s, "The honest recommendation is local measurement before local scaling.", 0.68, 1.28, 8.7, 0.34, size=18, color=NAVY, bold=True)
    image(s, fig(root, 11), 0.68, 1.92, w=6.3)
    box(s, 7.45, 1.92, 5.0, 3.95, PALE_CORAL, PALE_CORAL)
    text(s, "VALIDATION REQUIRED", 7.82, 2.25, 4.3, 0.3, size=16, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    text(s, "0", 8.2, 2.75, 3.5, 0.7, size=42, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    text(s, "EV-positive accounts across all 18 tested combinations", 7.92, 3.45, 4.1, 0.45, size=12.5, color=INK, align=PP_ALIGN.CENTER)
    bullets(s, ["$2.17 and $4.00 are proxy ARPUs, not Madagascar operator disclosures.", "Forced-treatment stress is negative: −$8.632m / −$8.495m.", "Measure local churn, ARPU, margin, cost, identity, and response."], 7.85, 4.25, 4.1, 1.25, size=11.5, gap=5)
    pill(s, "Do not present as ROI-positive", 1.15, 6.08, 3.15, PALE_CORAL, CORAL)
    footer(s, "External context: [R2] [R3] [R6] [R7] [R8] [R9] | Transfer is a stress test, not a local model")

    # 13 — Risks: structured, short, readable.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, PAPER)
    title(s, "The pilot is designed to learn what the model cannot know", 13)
    text(s, "Risk ranking is evidence — not proof of incremental treatment impact.", 0.68, 1.28, 8.5, 0.34, size=18, color=NAVY, bold=True)
    risks = [("Balanced sample", "Re-estimate the local prior", CORAL), ("No treatment labels", "Randomized 90/10 holdout", BLUE), ("Market shift", "Collect local signals; recalibrate", TEAL), ("Cost assumptions", "Replace with Finance inputs", AMBER), ("Seasonality / fatigue", "Monitor by month, channel, contact", NAVY)]
    for i, (risk, mitigation, color) in enumerate(risks):
        y = 2.0 + i * 0.78
        rect(s, 0.78, y, 0.12, 0.54, color)
        text(s, risk, 1.08, y + 0.07, 2.45, 0.24, size=14, color=NAVY, bold=True)
        text(s, mitigation, 4.05, y + 0.07, 4.8, 0.24, size=14, color=INK)
        line(s, 1.08, y + 0.58, 11.9, y + 0.58, LINE, 0.7)
    box(s, 9.0, 2.0, 3.45, 3.88, PALE_BLUE, PALE_BLUE)
    text(s, "Pilot guardrail", 9.35, 2.38, 2.75, 0.28, size=16, color=BLUE, bold=True, align=PP_ALIGN.CENTER)
    text(s, "Measure incremental retention and margin — not model accuracy alone.", 9.35, 3.05, 2.75, 1.0, size=20, color=NAVY, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    pill(s, "Go / no-go is empirical", 9.45, 4.72, 2.5, WHITE, BLUE)
    footer(s, "Mitigations from PROJECT_STATE.md and PHASE3_AUDIT.md | No hidden tutorial or OCR instructions")

    # 14 — Roadmap: one line of motion.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, PAPER)
    title(s, "Four months converts a ranking model into a measured decision", 14)
    text(s, "Build → launch → learn → decide", 0.68, 1.28, 8.0, 0.34, size=18, color=NAVY, bold=True)
    months = [("01", "Prepare", "Freeze features\nvalidate costs\nset consent rules", BLUE), ("02", "Launch", "Score weekly\napply EV > 0\nrandomize 90/10", TEAL), ("03", "Measure", "Retention\nmargin\ncomplaints", AMBER), ("04", "Decide", "Go if > 10.5745%\notherwise redesign", CORAL)]
    for i, (num, heading, copy, color) in enumerate(months):
        x = 0.75 + i * 3.05
        text(s, num, x, 2.12, 0.75, 0.52, size=30, color=color, bold=True)
        text(s, heading, x + 0.85, 2.2, 1.85, 0.3, size=17, color=NAVY, bold=True)
        rect(s, x, 2.95, 2.5, 0.09, color)
        text(s, copy, x, 3.45, 2.45, 0.9, size=15, color=INK)
        if i < 3: text(s, "→", x + 2.58, 2.9, 0.35, 0.3, size=22, color=MUTED, bold=True, align=PP_ALIGN.CENTER)
    box(s, 2.05, 5.35, 9.2, 0.72, PALE_AMBER, PALE_AMBER)
    text(s, "GO GATE  /  realized incremental win-back > 10.5745%  +  positive realized unit economics", 2.25, 5.59, 8.8, 0.22, size=13, color=AMBER, bold=True, align=PP_ALIGN.CENTER)
    footer(s, "Owners: Data Science · CRM/Marketing · Network/Care · Finance · Country team")

    # 15 — References: readable and not a URL wall.
    s = prs.slides.add_slide(blank); rect(s, 0, 0, W, H, PAPER)
    title(s, "Reproducible, cited, and explicit about what remains a scenario", 15)
    box(s, 0.68, 1.3, 5.55, 4.95, PALE_BLUE, PALE_BLUE)
    text(s, "Method in one view", 1.0, 1.65, 4.8, 0.28, size=16, color=NAVY, bold=True)
    bullets(s, ["100,000 × 100 merged Company A sample.", "70/30 stratified split; random_state=42.", "Train-only preprocessing; 5-fold CV.", "Champion: LightGBM (Tuned); ROC-AUC 0.6999767124.", "Prior shift: 49.56143% sample prior → 2%, 3%, 4% scenarios.", "Madagascar outputs are transfer stress tests, not local model results."], 1.0, 2.18, 4.85, 2.55, size=12.5, gap=7)
    pill(s, "Generative-AI chat URLs: paste before submission", 1.03, 5.5, 4.7, PALE_AMBER, AMBER)
    box(s, 6.58, 1.3, 6.08, 4.95, WHITE, LINE)
    text(s, "External reference tags", 6.9, 1.65, 5.2, 0.28, size=16, color=NAVY, bold=True)
    refs = ["[R1] ARTEC — digital-sector turnover", "[R2] DataReportal — Digital 2027: Madagascar", "[R3–R5] ARTEC — coverage and regulation", "[R6–R7] GSMA — affordable 4G handset initiative", "[R8] mAccess — Madagascar ARPU proxy", "[R9] Airtel Africa — regional ARPU / margin comparator", "[R10–R12] AXIAN, Bain, nPerf — scope checks"]
    bullets(s, refs, 6.9, 2.2, 5.25, 2.35, size=11.5, gap=6)
    text(s, "Full canonical URLs: docs/REFERENCES_MASTER.md", 6.92, 5.15, 5.1, 0.25, size=11.5, color=BLUE, bold=True)
    footer(s, "All on-slide tags map one-to-one to docs/REFERENCES_MASTER.md")

    if len(prs.slides) != 15:
        raise AssertionError(f"Expected 15 slides, got {len(prs.slides)}")
    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output)
    print(f"Created {output} with {len(prs.slides)} slides.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    root = args.project_root.resolve()
    output = (args.output or root / "outputs/GCI_World_Telecom_Retention_PoC_Modern.pptx").resolve()
    build(root, output)


if __name__ == "__main__":
    main()
