from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt


TEMPLATE = "templates_InnovateBusinessPlanbySlidesgo.pptx"
W, H = 10.0, 5.625
NAVY = RGBColor(20, 43, 73)
INK = RGBColor(38, 43, 54)
MUTED = RGBColor(105, 111, 125)
PURPLE = RGBColor(161, 114, 221)
VIOLET = RGBColor(201, 154, 241)
BLUE = RGBColor(97, 186, 232)
TEAL = RGBColor(61, 170, 167)
CORAL = RGBColor(213, 94, 82)
AMBER = RGBColor(235, 176, 67)
WHITE = RGBColor(255, 255, 255)
PALE_PURPLE = RGBColor(246, 239, 253)
PALE_BLUE = RGBColor(235, 247, 253)
PALE_TEAL = RGBColor(232, 248, 246)
PALE_CORAL = RGBColor(253, 239, 237)


def clear_slide_content(slide):
    """Remove layout placeholders while preserving the template's master design."""
    for shape in list(slide.shapes):
        if shape.is_placeholder:
            sp = shape._element
            sp.getparent().remove(sp)


def add_text(slide, value, x, y, w, h, size=15, color=INK, bold=False,
             font="Blinker", align=PP_ALIGN.LEFT, italic=False,
             valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear(); tf.word_wrap = True; tf.margin_left = 0; tf.margin_right = 0
    tf.margin_top = 0; tf.margin_bottom = 0; tf.vertical_anchor = valign
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = value
    r.font.name = font; r.font.size = Pt(size); r.font.bold = bold
    r.font.italic = italic; r.font.color.rgb = color
    return box


def title(slide, value, number, dark=False, size=25):
    add_text(slide, value, 1.05, 0.42, 7.9, 0.62, size=size,
             color=WHITE if dark else NAVY, bold=True, font="Righteous",
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(slide, f"{number:02d}", 9.15, 0.35, 0.42, 0.22, size=9,
             color=VIOLET if dark else PURPLE, bold=True, align=PP_ALIGN.RIGHT)


def footer(slide, value, dark=False):
    add_text(slide, value, 0.72, 5.28, 8.56, 0.16, size=7.5,
             color=RGBColor(195, 207, 221) if dark else MUTED,
             align=PP_ALIGN.CENTER)


def rect(slide, x, y, w, h, fill, line=None, radius=False):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line or fill
    return shape


def line(slide, x1, y1, x2, y2, color=PURPLE, width=1.5):
    shape = slide.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    shape.line.color.rgb = color; shape.line.width = Pt(width)
    return shape


def pill(slide, value, x, y, w, fill, color, size=10):
    rect(slide, x, y, w, 0.34, fill, fill, radius=True)
    add_text(slide, value, x + 0.08, y + 0.08, w - 0.16, 0.15, size=size,
             color=color, bold=True, align=PP_ALIGN.CENTER)


def card(slide, x, y, w, h, heading, body, accent=PURPLE):
    rect(slide, x, y, w, h, WHITE, RGBColor(224, 226, 233), radius=True)
    rect(slide, x, y, 0.08, h, accent, accent)
    add_text(slide, heading, x + 0.22, y + 0.2, w - 0.4, 0.22, size=12,
             color=accent, bold=True)
    add_text(slide, body, x + 0.22, y + 0.57, w - 0.4, h - 0.7, size=11.5,
             color=INK)


def image(slide, path, x, y, w=None, h=None):
    p = Path(path)
    if not p.exists(): raise FileNotFoundError(p)
    if w is None and h is None: w = 2.0
    if w is not None and h is None:
        with Image.open(p) as im: h = w * im.height / im.width
    slide.shapes.add_picture(str(p), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def bullets(slide, values: Iterable[str], x, y, w, size=12.5, color=INK, gap=0.28):
    for i, value in enumerate(values):
        add_text(slide, "•", x, y + i * gap, 0.16, 0.2, size=size, color=PURPLE, bold=True)
        add_text(slide, value, x + 0.22, y + i * gap, w - 0.22, 0.25, size=size, color=color)


def fig(root, n):
    names = {
        1: "fig1_data_audit_missingness.png", 2: "fig2_churn_by_equipment_age.png",
        3: "fig3_churn_by_usage_and_care.png", 4: "fig4_churn_by_overage_and_value.png",
        5: "fig5_model_comparison.png", 6: "fig6_decile_lift_chart.png",
        7: "fig7_feature_importance_shap.png", 9: "fig9_value_risk_matrix.png",
        10: "fig10_roi_sensitivity_breakeven.png", 11: "fig11_madagascar_market_bridge.png",
    }
    return root / "outputs/figures" / names[n]


def build(root: Path, output: Path):
    prs = Presentation(str(root / TEMPLATE))
    layouts = prs.slide_layouts
    # The template's first 20 layouts are the editable light-background business-plan pages.
    selected = [0, 3, 7, 8, 9, 13, 14, 15, 16, 17, 9, 7, 8, 14, 20]
    while len(prs.slides):
        rId = prs.slides._sldIdLst[-1].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[-1]

    # 1 — cover
    s = prs.slides.add_slide(layouts[selected[0]]); clear_slide_content(s)
    add_text(s, "GCI WORLD / COMPANY A", 0.78, 0.74, 8.4, 0.2, size=9, color=PURPLE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, "Turn churn risk into\na targeted retention pilot", 1.1, 1.52, 7.8, 1.18, size=30, color=NAVY, bold=True, font="Righteous", align=PP_ALIGN.CENTER)
    add_text(s, "Risk ranking, targeted interventions, and the Madagascar transfer result", 1.25, 3.0, 7.5, 0.32, size=14, color=INK, align=PP_ALIGN.CENTER)
    pill(s, "EXECUTED TELECOM RETENTION PoC", 3.25, 4.2, 3.5, PALE_PURPLE, PURPLE, 9)
    add_text(s, "Prepared for the GCI World Final Assignment", 2.5, 4.82, 5.0, 0.2, size=10, color=MUTED, align=PP_ALIGN.CENTER)
    footer(s, "Company A supplied sample | Executed notebook analysis | Phase 3 model economics")

    # 2 — executive summary
    s = prs.slides.add_slide(layouts[selected[1]]); clear_slide_content(s); title(s, "The US pilot clears the value gate; the Madagascar transfer fails it", 2)
    add_text(s, "One ranking model, one EV rule, one decision path.", 1.35, 1.18, 7.3, 0.3, size=17, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    cards = [("100,000", "merged customer records", BLUE), ("0.6999767124", "held-out ROC-AUC", TEAL), ("29.82715717%", "test churners in top 20%", PURPLE), ("$23,460.08", "net impact / 100k", CORAL)]
    for i,(v,l,c) in enumerate(cards):
        x=0.72+i*2.25; rect(s,x,2.0,2.02,1.18,PALE_BLUE if i==0 else PALE_PURPLE if i==2 else PALE_TEAL if i==1 else PALE_CORAL, WHITE, radius=True)
        add_text(s,v,x+0.1,2.28,1.82,0.32,size=18,color=c,bold=True,align=PP_ALIGN.CENTER)
        add_text(s,l,x+0.12,2.72,1.78,0.22,size=9.5,color=INK,align=PP_ALIGN.CENTER)
    line(s,1.15,4.0,8.85,4.0,BLUE,2)
    for x,lab,c in [(1.15,"Rank",BLUE),(3.55,"Target",TEAL),(5.95,"Test",AMBER),(8.0,"Decide",CORAL)]:
        pill(s,lab,x,3.82,1.0,PALE_BLUE if c==BLUE else PALE_TEAL if c==TEAL else PALE_PURPLE if c==AMBER else PALE_CORAL,c,9)
    add_text(s,"Decision: approve a 4-month US A/B pilot with a 10.5745% incremental win-back gate.",1.05,4.45,7.9,0.38,size=13,color=CORAL,bold=True,align=PP_ALIGN.CENTER)
    footer(s,"Source: executed notebook outputs and PROJECT_STATE.md | Base-case economics from the Phase 3 model")

    # 3 — market
    s = prs.slides.add_slide(layouts[selected[2]]); clear_slide_content(s); title(s,"Madagascar access is broad; retention economics are local",3)
    add_text(s,"The transfer decision uses local-input scope, not market-size optimism.",1.0,1.15,8.0,0.3,size=15,color=NAVY,bold=True,align=PP_ALIGN.CENTER)
    stats=[("18.7%","internet users",CORAL),("72.9%","cellular connections",BLUE),("80%","4G coverage",TEAL),("98%","3G coverage",AMBER)]
    for i,(v,l,c) in enumerate(stats):
        x=0.85+i*2.22; add_text(s,v,x,2.0,1.75,0.45,size=24,color=c,bold=True,align=PP_ALIGN.CENTER); add_text(s,l,x,2.58,1.75,0.28,size=10,color=INK,align=PP_ALIGN.CENTER); rect(s,x+0.25,3.05,1.25,0.07,c,c)
    card(s,1.05,3.68,3.55,1.1,"Market denominator","24.6m cellular connections and 6.30m internet users. Connections include multiple SIMs.",BLUE)
    card(s,5.05,3.68,3.9,1.1,"Decision input","Use active usage, unique identity, local ARPU, margin, and intervention cost.",PURPLE)
    footer(s,"External sources: [R2] [R3] [R6] [R7] | Denominators and source scope are explicit")

    # 4 — data audit
    s = prs.slides.add_slide(layouts[selected[3]]); clear_slide_content(s); title(s,"The supplied 50/50 balance requires prior adjustment",4)
    image(s,fig(root,1),0.65,1.42,w=5.0)
    add_text(s,"49.562%",6.3,1.58,3.0,0.6,size=32,color=CORAL,bold=True,align=PP_ALIGN.CENTER)
    add_text(s,"sample churn share",6.45,2.25,2.7,0.25,size=13,color=NAVY,bold=True,align=PP_ALIGN.CENTER)
    card(s,6.0,2.82,3.6,1.05,"Financial targeting","The model uses selected 2%, 3%, and 4% 60-day priors.",CORAL)
    pill(s,"100,000 × 100 merged records",6.18,4.32,3.2,PALE_BLUE,BLUE,9)
    add_text(s,"133 invalid eqpdays · 8,160 dormant accounts",5.82,4.9,3.9,0.22,size=10,color=MUTED,align=PP_ALIGN.CENTER)
    footer(s,"Company A supplied sample | Executed Phase 1 notebook output")

    # 5 — EDA
    s = prs.slides.add_slide(layouts[selected[4]]); clear_slide_content(s); title(s,"Four signals define four retention actions",5)
    add_text(s,"The analysis assigns one operating conversation to each observed signal.",1.0,1.15,8.0,0.3,size=15,color=NAVY,bold=True,align=PP_ALIGN.CENTER)
    for x,n,lab,c in [(0.58,2,"Upgrade aging handsets",BLUE),(3.48,3,"Recover usage & service",TEAL),(6.38,4,"Right-size costly plans",AMBER)]:
        image(s,fig(root,n),x,1.65,w=2.65); pill(s,lab,x+0.15,4.52,2.35,PALE_BLUE if c==BLUE else PALE_TEAL if c==TEAL else PALE_PURPLE,c,8.5)
    footer(s,"Company A supplied sample | Observed associations define operating actions; A/B testing measures treatment impact")

    # 6 — EV rule
    s = prs.slides.add_slide(layouts[selected[5]]); clear_slide_content(s); title(s,"One EV rule decides where the pilot spends",6)
    rect(s,1.0,1.75,8.0,1.35,PALE_PURPLE,PALE_PURPLE,radius=True)
    add_text(s,"EVᵢ = P(real churnᵢ) × win-back × retained EBITDAᵢ − costᵢ",1.3,2.13,7.4,0.45,size=21,color=NAVY,bold=True,font="Righteous",align=PP_ALIGN.CENTER)
    add_text(s,"Target only accounts with EVᵢ > 0 and one dominant actionable lever.",1.4,3.45,7.2,0.3,size=15,color=CORAL,bold=True,align=PP_ALIGN.CENTER)
    steps=[("RISK","calibrated prior",BLUE),("VALUE","retained EBITDA",TEAL),("COST","dominant lever",AMBER),("ACTION","EV > 0",CORAL)]
    for i,(h,b,c) in enumerate(steps):
        x=1.0+i*2.05; rect(s,x,4.28,1.65,0.72,WHITE,c,radius=True); add_text(s,h,x+0.08,4.44,1.5,0.18,size=10,color=c,bold=True,align=PP_ALIGN.CENTER); add_text(s,b,x+0.08,4.7,1.5,0.15,size=8.5,color=INK,align=PP_ALIGN.CENTER)
    footer(s,"Method: Elkan/Saerens prior-shift correction and account-level expected value | Executed Phase 3 output")

    # 7 — pipeline
    s = prs.slides.add_slide(layouts[selected[6]]); clear_slide_content(s); title(s,"Leakage controls make the ranking campaign-ready",7)
    labels=[("Observation\nfields",BLUE),("Domain\nsignals",TEAL),("Train-only\npreprocessing",CORAL),("Risk\nmodel",PURPLE),("Ranked\naction",AMBER)]
    for i,(lab,c) in enumerate(labels):
        x=0.7+i*1.85; rect(s,x,2.0,1.45,0.86,c,c,radius=True); add_text(s,lab,x+0.08,2.25,1.29,0.3,size=11,color=WHITE,bold=True,align=PP_ALIGN.CENTER);
        if i<4: add_text(s,"→",x+1.49,2.27,0.28,0.2,size=16,color=MUTED,bold=True,align=PP_ALIGN.CENTER)
    card(s,1.0,3.55,3.65,1.0,"Business signals","equipment age · usage trend · overage · care · value",TEAL)
    card(s,5.25,3.55,3.75,1.0,"Controls","70/30 split · random_state=42 · no Customer_ID · no target leakage",CORAL)
    footer(s,"Executed Phase 2 notebook output | 19 high-correlation pairs retained; L2 regularization preserved")

    # 8 — model
    s = prs.slides.add_slide(layouts[selected[7]]); clear_slide_content(s); title(s,"Tuned LightGBM is the strongest ranking model",8)
    add_text(s,"Selected model",0.85,1.45,2.0,0.2,size=11,color=TEAL,bold=True); add_text(s,"LightGBM (Tuned)",0.85,1.78,4.3,0.45,size=25,color=NAVY,bold=True,font="Righteous")
    add_text(s,"Primary metric: ROC-AUC on an untouched 30,000-row test set",0.85,2.42,4.4,0.4,size=13,color=INK)
    add_text(s,"0.6999767124",0.85,3.18,4.4,0.58,size=31,color=TEAL,bold=True)
    add_text(s,"exact held-out score",0.88,3.82,2.4,0.2,size=10,color=MUTED)
    image(s,fig(root,5),5.35,1.35,w=3.2)
    rows=[("LightGBM","0.699977",TEAL),("XGBoost","0.693775",BLUE),("Random Forest","0.680915",MUTED),("Logistic","0.641564",MUTED),("Dummy","0.500000",MUTED)]
    for i,(lab,val,c) in enumerate(rows):
        y=1.55+i*0.56; add_text(s,lab,8.65,y,0.85,0.17,size=8.5,color=c,bold=i==0); add_text(s,val,9.35,y,0.52,0.17,size=8.5,color=c,bold=True,align=PP_ALIGN.RIGHT)
    footer(s,"Company A supplied sample | Test set untouched during model selection | CV mean: 0.6984790878")

    # 9 — lift
    s = prs.slides.add_slide(layouts[selected[8]]); clear_slide_content(s); title(s,"The highest-risk 20% gives the pilot a focused cohort",9)
    image(s,fig(root,6),0.65,1.42,w=5.15); image(s,fig(root,7),6.15,1.48,w=3.05)
    rect(s,6.22,3.85,2.95,0.95,PALE_CORAL,PALE_CORAL,radius=True); add_text(s,"29.82715717%",6.35,4.08,2.7,0.33,size=21,color=CORAL,bold=True,align=PP_ALIGN.CENTER); add_text(s,"test churners captured in top 20%",6.42,4.5,2.55,0.16,size=8.5,color=INK,align=PP_ALIGN.CENTER)
    pill(s,"Top drivers: eqpdays · months · usage trend · totmrc · change_rev",1.0,5.0,5.0,PALE_BLUE,BLUE,8.5)
    footer(s,"Executed Phase 2 output | Drivers are predictive diagnostics; A/B testing measures treatment impact")

    # 10 — playbook
    s = prs.slides.add_slide(layouts[selected[9]]); clear_slide_content(s); title(s,"One ranked account, one dominant conversation",10)
    cards=[("UPGRADE","Equipment age + high value","$45","Refresh the handset",BLUE),("RECOVER","Drop/block rate + care friction","$9","Repair the experience",TEAL),("RIGHT-SIZE","Overage + usage decline","$3","Fit the plan",AMBER)]
    for i,(h,tr,cost,act,col) in enumerate(cards):
        x=0.72+i*3.05; card(s,x,1.72,2.55,2.3,h,tr+'\n\n'+cost+'  '+act,col)
    line(s,1.0,4.63,8.9,4.63,PURPLE,2);
    for x,lab,c in [(1.0,"Score",BLUE),(3.0,"EV > 0",CORAL),(5.0,"90/10 A/B",TEAL),(7.0,"Margin",AMBER)]: pill(s,lab,x,4.82,1.25,PALE_BLUE if c==BLUE else PALE_CORAL if c==CORAL else PALE_TEAL if c==TEAL else PALE_PURPLE,c,8.5)
    footer(s,"Phase 3 model inputs: $45 handset · $9 care/network · $3 plan | Costs are not observed campaign costs")

    # 11 — ROI
    s = prs.slides.add_slide(layouts[selected[10]]); clear_slide_content(s); title(s,"The US base case clears the value gate",11)
    add_text(s,"3% 60-day prior · 20% incremental win-back · 100,000-account operating base",1.0,1.15,8.0,0.28,size=14,color=NAVY,bold=True,align=PP_ALIGN.CENTER)
    image(s,fig(root,9),0.55,1.58,w=3.0); image(s,fig(root,10),3.7,1.58,w=3.2)
    rect(s,7.15,1.65,2.3,3.28,PALE_TEAL,PALE_TEAL,radius=True)
    add_text(s,"$23,460.08",7.32,2.0,1.96,0.42,size=20,color=TEAL,bold=True,align=PP_ALIGN.CENTER); add_text(s,"net annual impact / 100k",7.35,2.52,1.9,0.18,size=9,color=INK,align=PP_ALIGN.CENTER); line(s,7.48,2.95,9.12,2.95,TEAL,1); add_text(s,"89.134% ROI",7.48,3.2,1.64,0.25,size=14,color=NAVY,bold=True,align=PP_ALIGN.CENTER); add_text(s,"10.5745% break-even",7.42,3.72,1.75,0.2,size=10,color=CORAL,bold=True,align=PP_ALIGN.CENTER); add_text(s,"6,580 target accounts\n$49,780.08 retained margin\n$26,320 campaign cost",7.45,4.18,1.7,0.45,size=8.5,color=INK,align=PP_ALIGN.CENTER)
    footer(s,"Phase 3 model economics: 43% US EBITDA margin · 12-month horizon · executed output")

    # 12 — Madagascar
    s = prs.slides.add_slide(layouts[selected[11]]); clear_slide_content(s); title(s,"The Madagascar transfer fails the value gate",12)
    add_text(s,"Decision: measure local economics before any Madagascar launch.",1.0,1.15,8.0,0.28,size=14,color=NAVY,bold=True,align=PP_ALIGN.CENTER)
    image(s,fig(root,11),0.58,1.55,w=5.0)
    rect(s,6.2,1.72,3.0,3.1,PALE_CORAL,PALE_CORAL,radius=True); add_text(s,"LOCAL INPUTS REQUIRED",6.45,2.02,2.5,0.2,size=10,color=CORAL,bold=True,align=PP_ALIGN.CENTER); add_text(s,"0",6.8,2.45,1.8,0.55,size=34,color=CORAL,bold=True,align=PP_ALIGN.CENTER); add_text(s,"EV-positive accounts across all 18 tested combinations",6.55,3.18,2.3,0.42,size=10,color=INK,align=PP_ALIGN.CENTER); bullets(s,["$2.17 and $4.00 are regional or undated inputs.","Forced-treatment result: −$8.632m / −$8.495m."],6.55,4.0,2.35,size=9.5,gap=0.32)
    footer(s,"External context: [R2] [R3] [R6] [R7] [R8] [R9] | Transfer calculation from tested inputs")

    # 13 — pilot risks
    s = prs.slides.add_slide(layouts[selected[12]]); clear_slide_content(s); title(s,"The pilot measures incremental retention and margin",13)
    add_text(s,"The model ranks accounts; the A/B pilot measures treatment impact.",1.0,1.15,8.0,0.28,size=14,color=NAVY,bold=True,align=PP_ALIGN.CENTER)
    risks=[("Balanced sample","Use the selected prior",CORAL),("No treatment labels","Randomized 90/10 holdout",BLUE),("Market shift","Collect local signals; recalibrate",TEAL),("Cost inputs","Replace with Finance inputs",AMBER),("Seasonality / fatigue","Monitor by month and channel",PURPLE)]
    for i,(r,m,c) in enumerate(risks):
        y=1.75+i*0.63; rect(s,0.9,y,0.08,0.42,c,c); add_text(s,r,1.15,y+0.08,2.2,0.18,size=11,color=NAVY,bold=True); add_text(s,m,3.65,y+0.08,3.8,0.18,size=11,color=INK); line(s,1.15,y+0.48,8.7,y+0.48,RGBColor(224,226,233),0.6)
    pill(s,"Pilot guardrail: measure realized margin",2.75,5.12,4.2,PALE_BLUE,BLUE,10)
    footer(s,"Mitigations from PROJECT_STATE.md and PHASE3_AUDIT.md")

    # 14 — roadmap
    s = prs.slides.add_slide(layouts[selected[13]]); clear_slide_content(s); title(s,"Four months convert the ranking model into a measured decision",14)
    months=[("01","Prepare","Freeze features\nvalidate costs",BLUE),("02","Launch","Score weekly\napply EV > 0",TEAL),("03","Measure","Retention\nmargin\ncomplaints",AMBER),("04","Decide","Gate: >10.5745%\npositive economics",CORAL)]
    for i,(n,h,b,c) in enumerate(months):
        x=0.72+i*2.3; add_text(s,n,x,1.8,0.55,0.35,size=24,color=c,bold=True); add_text(s,h,x+0.7,1.92,1.25,0.2,size=14,color=NAVY,bold=True); rect(s,x,2.55,1.85,0.08,c,c); add_text(s,b,x,3.05,1.8,0.55,size=12,color=INK);
        if i<3: add_text(s,"→",x+1.92,2.45,0.28,0.25,size=18,color=MUTED,bold=True,align=PP_ALIGN.CENTER)
    rect(s,1.4,4.5,7.2,0.62,PALE_PURPLE,PALE_PURPLE,radius=True); add_text(s,"US A/B pilot → realized win-back → realized margin → go / no-go",1.62,4.7,6.75,0.2,size=11,color=PURPLE,bold=True,align=PP_ALIGN.CENTER)
    footer(s,"Owners: Data Science · CRM/Marketing · Network/Care · Finance · Country team")

    # 15 — references
    s = prs.slides.add_slide(layouts[selected[14]]); clear_slide_content(s); title(s,"Reproducible, cited, and ready for submission",15)
    card(s,0.72,1.35,4.0,3.55,"Method in one view","100,000 × 100 merged sample\n70/30 stratified split; random_state=42\nTrain-only preprocessing; 5-fold CV\nChampion: LightGBM (Tuned)\nROC-AUC: 0.6999767124\nMadagascar: zero EV-positive accounts",BLUE)
    card(s,5.28,1.35,4.0,3.55,"External reference tags","[R1] ARTEC — sector context\n[R2] DataReportal — Madagascar\n[R3–R5] ARTEC — coverage and regulation\n[R6–R7] GSMA — affordable 4G initiative\n[R8] mAccess — ARPU input\n[R9] Airtel Africa — regional comparator",PURPLE)
    pill(s,"Generative-AI chat URLs: paste before submission",2.75,5.1,4.5,PALE_PURPLE,PURPLE,9)
    footer(s,"Full canonical URLs: docs/REFERENCES_MASTER.md | All tags map one-to-one to the reference register")

    if len(prs.slides) != 15: raise AssertionError(len(prs.slides))
    output.parent.mkdir(parents=True, exist_ok=True); prs.save(str(output))
    print(f"Created {output} with {len(prs.slides)} slides from {root / TEMPLATE}.")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project-root',type=Path,default=Path(__file__).resolve().parents[1])
    ap.add_argument('--template',type=Path,default=None)
    ap.add_argument('--output',type=Path,default=None)
    args=ap.parse_args(); root=args.project_root.resolve()
    if args.template is not None:
        global TEMPLATE; TEMPLATE=str(args.template)
    out=(args.output or root/'outputs/submission/GCI_World_Telecom_Retention_PoC_Slidesgo.pptx').resolve()
    build(root,out)

if __name__ == '__main__': main()
