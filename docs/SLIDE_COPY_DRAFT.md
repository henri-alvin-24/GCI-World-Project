# Slide copy draft — Telecom retention PoC and Madagascar transferability

**Project:** GCI World Final Assignment — Company A Telecom Retention PoC  
**Audience:** Telecom C-suite executives with no machine-learning background  
**Deck length:** Exactly 15 slides, including title and references  
**Output language:** English  
**Status:** Copy and visual specification only. The PowerPoint and PDF are intentionally not created in this phase.

## Narrative spine

The supplied customer sample is intentionally balanced between stay and churn, so the observed 49.562% churn share cannot be used as a financial forecast. The analysis therefore uses the data for risk ranking and then applies an explicit prior-shift scenario for a realistic 60-day churn rate. The selected LightGBM model ranks risk better than the other tested models, with a held-out ROC-AUC of 0.6999767124 and 29.82715717% of test churners captured in the highest-risk 20%. A targeted US retention pilot is conditionally attractive at the 3% prior and 20% incremental win-back scenario. The same offers are not financially eligible for the illustrative Madagascar transfer under the account-level expected-value rule, so local validation must precede any launch.

## Global design direction

- **Canvas:** 16:9 widescreen.
- **Palette:** Deep navy `#0F2942` for titles and structure; telecom blue `#0072B2` for positive model and volume signals; teal `#009E73` for operating actions; amber `#E69F00` for assumptions and break-even; coral `#D55E00` for churn, risk, losses, and warnings.
- **Typography:** A clean sans-serif family. Use one headline font and one body font at most. Keep titles large enough to read in a live room.
- **Layout:** One conclusion per slide. Use generous whitespace, large chart areas, and short text blocks. Avoid raw pandas tables except for a compact model scorecard on Slide 8.
- **Citation convention:** Put compact tags such as `[R2]` in the footer next to each external claim. Slide 15 contains the matching full references. Dataset-derived figures do not require external citations, but label them as `Company A supplied sample` or `Executed notebook output`.
- **Number discipline:** Copy every number exactly as written below. Do not round a metric on one slide and use a different precision on another slide unless the shorter display is clearly labeled as rounded.

---

## Slide 1 — Title

### Action title
**Turn churn risk into a targeted retention pilot with a measurable value gate**

### On-slide copy

**Company A Telecom Retention PoC**  
**Risk ranking, targeted interventions, and a Madagascar transferability test**

Prepared for: Company A executive team  
GCI World Final Assignment  
17 December 2026

### Visual direction

Use a restrained navy background with a simple customer-to-action flow: `Customer signals → Risk ranking → Targeted offer → A/B test`. Do not use a generic stock telecom image. Keep the title slide minimal.

### Footer
`Company A supplied sample | Executed notebook analysis | Scenario economics are explicitly labeled`

---

## Slide 2 — Executive summary

### Action title
**A ranked, calibrated pilot can create value in the US sample, but Madagascar requires local validation first**

### Executive message

Company A can start with a focused retention pilot rather than treating the full customer base. The model concentrates risk, the financial case is positive under a transparent base scenario, and the Madagascar transfer should remain a validation hypothesis rather than a launch recommendation.

### KPI cards

1. **100,000** supplied customer records  
   Inner join of `Client.csv` and `Record.csv`: `(100000, 100)`.

2. **0.6999767124** held-out ROC-AUC  
   Champion: **LightGBM (Tuned)**; primary metric: ROC-AUC.

3. **29.82715717%** of test churners captured  
   Highest-risk 20% of the held-out test set; 4,435 of 14,869 test churners.

4. **$23,460.08 net annual impact per 100k**  
   3% 60-day prior and 20% assumed incremental win-back, under stated costs and margin assumptions.

### Bottom-line callout

**Decision requested:** Approve a 4-month US A/B pilot with a break-even gate at **10.5745%** incremental win-back. Do not transfer the offer economics to Madagascar until local ARPU, costs, churn prior, and treatment response are measured.

### Visual direction

Four large KPI cards across the top. Under them, show a three-step decision path: `Rank → Target → Test`. Use coral only for the Madagascar validation warning.

### Footer
`Source: executed notebook outputs and PROJECT_STATE.md | Financial figures are conditional scenarios, not observed campaign effects`

---

## Slide 3 — Market context

### Action title
**Madagascar has broad mobile access but a large usage gap, making retention economics highly local**

### On-slide copy

- Madagascar reported **24.6m cellular connections**, equal to **72.9% of population**, in late 2026.
- It reported **6.30m internet users**, equal to **18.7% of population**, in late 2026.
- ARTEC reported **98% 3G population coverage** and **80% 4G population coverage** for 2024.
- The connection figure can include multiple SIMs and is not a unique-person count.
- The GSMA affordable-4G initiative targets an approximately **$40** entry-level smartphone across participating African markets; Madagascar was not among the six countries named for the initial 2026 pilots.

### Executive implication

The addressable opportunity is not simply “more connectivity.” It is retaining active data, care, and mobile-money usage while validating the economics of each intervention under local purchasing power and multi-SIM behavior.

### Visual direction

Left: a four-bar comparison using the verified percentages `18.7%`, `72.9%`, `80.0%`, and `98.0%`, with a clear note that the denominators differ. Right: a small callout for the continental `$40` handset initiative and the “not a Madagascar retail price” scope note.

### Citations

Use `[R2]` for DataReportal figures, `[R3]` for ARTEC population coverage, `[R6]` and `[R7]` for the GSMA handset initiative and pilot scope.

---

## Slide 4 — Data audit

### Action title
**The sample is analytically rich but financially misleading unless its artificial 50/50 balance is corrected**

### On-slide copy

- `Client.csv`: **100,000 × 50**; `Record.csv`: **100,000 × 51**.
- Inner join on `Customer_ID`: **100,000 × 100**.
- Duplicate IDs: **0** in each source file.
- Missing cells: **342,969** across the 100 original columns; **43 columns** contain missing values.
- Invalid equipment age: **133 records** with `eqpdays < 0`; **1** missing `eqpdays` value.
- Dormant accounts: **8,160 records**, or **8.16%**, with `attempt_Mean == 0`.
- Observed sample churn: **49,562 churners (49.562%)** versus **50,438 stayers (50.438%)**.

### Caveat box

**The 49.562% churn share is a supplied sampling balance, not a real-world churn prior.** Financial calculations therefore use explicit 2%, 3%, and 4% 60-day prior scenarios.

### Visual direction

Use `fig1_data_audit_missingness.png` as the main visual. Add three numeric callouts on the right: `133 invalid eqpdays`, `8,160 dormant accounts`, and `49.562% sample churn`. Do not show a dense missingness table.

### Footer
`Company A supplied sample | Executed Phase 1 notebook output`

---

## Slide 5 — EDA findings

### Action title
**Equipment age, usage decline, service friction, and overage each reveal a different retention conversation**

### On-slide copy

- Mean valid equipment age is **363.905503 days** for stayers versus **421.491548 days** for churners; the relationship is not monotonic across quintiles.
- The largest usage decline group (`change_mou < -50`) has a **52.2908%** sample churn rate versus **46.3202%** for usage growth (`change_mou >= 50`).
- Active-call drop/block risk reaches **52.0409%** in the highest quartile, compared with **47.5174%** in the lowest quartile.
- Positive overage share rises from **46.6685%** in Q1 to **53.9901%** in Q4.
- Revenue tiers show why value and risk must be evaluated together: the lowest revenue tercile has **51.3875%** sample churn versus **48.5126%** in the highest tercile.

### Interpretation line

These are associations in the balanced sample, not causal treatment effects. They support four operational hypotheses: upgrade aging handsets, intervene on service friction, right-size plans after usage change, and protect valuable accounts selectively.

### Visual direction

Place `fig2_churn_by_equipment_age.png`, `fig3_churn_by_usage_and_care.png`, and `fig4_churn_by_overage_and_value.png` as a three-panel visual sequence. Keep only one short annotation per figure.

### Footer
`Company A supplied sample | Executed Phase 1 notebook output | Association does not establish causality`

---

## Slide 6 — Problem definition and value-risk framework

### Action title
**The business problem is to rank avoidable churn and spend only where retained value can exceed intervention cost**

### On-slide copy

**Business objective**  
Identify customers whose churn risk and retained annual margin justify a targeted intervention.

**ML task**  
Rank customers by churn risk during the 31–60 day post-observation churn window.

**Decision rule**  
`EVᵢ = P(real churnᵢ) × incremental win-back × retained annual EBITDAᵢ − intervention costᵢ`  
Target only accounts with `EVᵢ > 0` and one dominant actionable lever.

**Why this matters**  
A high-risk customer is not automatically a profitable target. The campaign must combine calibrated risk, customer value, expected response, and treatment cost.

### Visual direction

Use a 2×2 value-versus-risk matrix. Highlight the upper-right quadrant as “prioritize only after EV filter.” Put a small red note below: `Cell averages can remain negative even when individual accounts qualify.`

### Footer
`Method: Elkan/Saerens prior-shift correction and account-level expected value | Executed Phase 3 notebook output`

---

## Slide 7 — Feature engineering and pipeline

### Action title
**Leakage controls make the risk ranking usable for a real campaign rather than a retrospective score**

### On-slide copy

**Observation-period signals translated into business language**

- `eqpdays_invalid_flag` and clipped equipment age → identify data quality and handset tenure.
- `is_dormant` and `drop_blk_rate` → separate no-attempt accounts from genuine service friction.
- `completion_rate` → identify failed or incomplete usage.
- `overage_share` → flag possible billing pressure.
- `mou_trend_3v6`, `rev_trend_3v6`, and `mou_trend_cur_vs_3` → detect usage and revenue deterioration.
- `avg_cc_duration` → capture intensity of care interactions.
- `eqp_tenure_ratio` and `rev_per_mou` → normalize handset age and customer value.
- `missing_profile_count` → preserve missingness as a measurable data-quality signal.

### Pipeline guardrails

- Stratified **70% / 30%** train/test split with `random_state=42`.
- All imputers, missing indicators, scalers, and encoders fit inside train-only pipelines.
- `Customer_ID` and `churn` excluded from predictors.
- **19** raw numeric pairs had `|Pearson r| >= 0.95`; none were silently removed, and L2 regularization was retained for the linear benchmark.

### Visual direction

Draw a left-to-right pipeline: `Raw observation fields → Domain signals → Train-only preprocessing → Risk model → Ranked action list`. Use a red lock icon or border around the train-only step.

### Footer
`Executed Phase 2 notebook output | No post-observation target leakage used`

---

## Slide 8 — Model experiments and selection

### Action title
**Tuned LightGBM is the strongest ranking model, with an exact held-out ROC-AUC of 0.6999767124**

### Required explicit model statement

**Selected model:** LightGBM (Tuned)  
**Primary evaluation metric:** ROC-AUC on an untouched 30,000-row test set  
**Exact score:** **0.6999767124**  
**Selection basis:** Highest mean 5-fold training ROC-AUC, **0.6984790878** (SD **0.0020066621**)

### Compact scorecard

| Model | 5-fold CV ROC-AUC | Test ROC-AUC | Test recall at 0.50 |
|---|---:|---:|---:|
| LightGBM (Tuned) | 0.698479 | 0.699977 | 0.645639 |
| XGBoost (Tuned) | 0.692807 | 0.693775 | 0.639653 |
| Random Forest | 0.680381 | 0.680915 | 0.641200 |
| Logistic Regression | 0.639284 | 0.641564 | 0.591365 |
| Dummy Baseline | 0.500000 | 0.500000 | 0.000000 |

### Executive interpretation

The model is useful for prioritization, not for treating its raw probability as a real-world churn rate. Threshold counts and test capture are properties of the artificially balanced sample.

### Visual direction

Use `fig5_model_comparison.png` on the left and a concise scorecard on the right. Display the model name, metric, and exact score as large text above the chart so the requirement is visible without reading the plot.

### Footer
`Company A supplied sample | Executed Phase 2 notebook output | Test set untouched during model selection`

---

## Slide 9 — Explainability and targeting

### Action title
**Targeting the highest-risk 20% captures 29.82715717% of test churners, creating a practical starting cohort**

### On-slide copy

**Risk concentration**

- Highest-risk decile: **80.6333%** observed churn rate; **16.2687%** cumulative churn capture.
- Highest-risk 20%: **4,435 of 14,869** test churners; **29.82715717%** captured.
- Highest-risk 20% contains **6,000 of 30,000** test customers.
- Random targeting would capture approximately **20.0000%** of churners in a 20% cohort.

**Top five predictive drivers**

1. `eqpdays`
2. `months`
3. `mou_trend_cur_vs_3`
4. `totmrc_Mean`
5. `change_rev`

These are predictive diagnostics. They are not claims that changing a feature will cause retention.

### Visual direction

Use `fig6_decile_lift_chart.png` as the dominant visual and `fig7_feature_importance_shap.png` as a smaller companion. Add a single badge: `29.82715717% captured in top 20%`.

### Footer
`Executed Phase 2 notebook output | Gain and permutation importance are predictive diagnostics`

---

## Slide 10 — Business proposal: operating playbook

### Action title
**A three-lever playbook converts ranked risk into one clear customer intervention per account**

### On-slide copy

| Lever | Trigger pattern | Illustrative unit cost | Operating action |
|---|---|---:|---|
| **Handset Upgrade Offer** | High equipment age and high revenue | **$45** | Offer a targeted handset upgrade or subsidy; confirm eligibility and affordability. |
| **VIP Care & Network Relief** | High active-call drop/block rate or high care contact | **$9** | Proactive care, service recovery, and targeted data goodwill. |
| **Automated Plan Right-Sizing** | High overage share or declining usage trend | **$3** | Recommend a better-fit plan and automate the offer where possible. |

### Workflow

`Score weekly → Apply calibrated prior → Assign one dominant lever → Check EV > 0 → Randomize 90/10 → Measure incremental retention and margin`

### Guardrail

The offer assignment is deterministic for the PoC. A production system should add contact policy, consent, affordability, exclusion rules, and treatment-level monitoring.

### Visual direction

Use three vertical offer cards with a common input arrow from “Ranked risk + customer value.” Finish with a green gate labeled `Only EV-positive accounts enter the pilot.`

### Footer
`Costs are explicit planning assumptions from the executed Phase 3 scenario model; they are not observed campaign costs`

---

## Slide 11 — Business proposal: calibrated financial impact

### Action title
**At a 3% prior and 20% win-back, the US pilot yields $23,460.08 net annual impact per 100k under the stated assumptions**

### On-slide copy

**Base case: 3% 60-day prior / 20% incremental win-back**

- EV-qualified test cohort: **1,974 accounts**.
- Scaled target: **6,580 accounts per 100,000**.
- Lever mix per 100,000: **3** handset, **1,073** care/network, and **5,503** plan-right-sizing accounts.
- Expected retained margin: **$49,780.08 per 100,000**.
- Campaign cost: **$26,320 per 100,000**.
- Net annual impact: **$23,460.08 per 100,000**.
- ROI: **89.134%**.
- Break-even incremental win-back: **10.5745%**.

### Sensitivity line

At the 3% prior, net annual impact is **−$1,429.96** at 10% win-back, **$23,460.08** at 20%, and **$48,350.11** at 30%. The 10% case is below the break-even gate.

### Visual direction

Use `fig9_value_risk_matrix.png` on the left with its caption that cell means are before individual EV filtering. Use `fig10_roi_sensitivity_breakeven.png` on the right. Put `10.5745%` on the break-even line in large amber text.

### Footer
`Scenario economics: 43% US EBITDA margin, 12-month retained margin, $45/$9/$3 unit costs | Executed Phase 3 output`

---

## Slide 12 — Strategic transfer to Madagascar

### Action title
**The US playbook does not yet clear the Madagascar value gate; local economics must be measured before scaling**

### On-slide copy

- Illustrative base: **5,000,000 accounts**. This is a planning scale assumption, not a reported national subscriber count.
- Verified transfer proxies: **$2.17/month** mAccess blended ARPU proxy and **$4.00/month** Airtel Francophone regional comparator.
- Regional EBITDA-margin proxy: **44%**; it is not a Madagascar country disclosure.
- Under all **18** combinations of 2%–4% prior, 10%–30% win-back, and the two ARPU proxies, the strict account-level `EV > 0` rule selects **0 accounts**.
- A forced-treatment stress test at 3% prior / 20% win-back would target **769,000** illustrative accounts and produce **−$8.632 million** net impact at $2.17 ARPU or **−$8.495 million** at $4.00 ARPU.

### Decision statement

**Do not present the Madagascar transfer as ROI-positive.** Use it to define the local data and experiment requirements: country-specific churn prior, ARPU, margin, intervention costs, multi-SIM identity resolution, and measured treatment response.

### Visual direction

Use `fig11_madagascar_market_bridge.png` with a red “validation required” panel. Keep the forced-treatment loss numbers visually separate from the EV-qualified result so the audience does not confuse the counterfactual stress test with a recommendation.

### Citations

Use `[R2]`, `[R3]`, `[R6]`, `[R7]`, `[R8]`, and `[R9]` for external market context. Label all financial outputs as `Executed Phase 3 transfer stress test`.

---

## Slide 13 — Risks, limitations, and mitigations

### Action title
**A controlled pilot protects the proposal from sample shift, treatment uncertainty, and operational data gaps**

| Risk or limitation | Why it matters | Mitigation before scale |
|---|---|---|
| Artificially balanced sample | Raw 49.562% churn is not a market forecast. | Re-estimate local prior and monitor calibration by cohort. |
| No treatment labels | The model identifies risk, not incremental treatment effect. | Run randomized 90/10 A/B testing with a holdout group. |
| Non-nested model-selection CV | Training CV may be mildly selection-optimistic. | Keep the held-out test untouched and validate prospectively. |
| Sample and market shift | US signals may not transfer to Madagascar. | Collect local features and retrain or recalibrate locally. |
| Loyal-user subsidy risk | High-value customers may receive unnecessary cost. | Require `EV > 0`, affordability rules, and offer exclusions. |
| Cost and margin assumptions | `$45`, `$9`, `$3`, 43%, and 12 months are scenarios. | Replace assumptions with finance-approved unit economics. |
| Missingness and ambiguous fields | Data quality can distort customer-level actions. | Add data-quality monitoring and document feature definitions. |
| Seasonality and campaign fatigue | Effects may vary over time and channel. | Track results by month, channel, segment, and contact frequency. |

### Visual direction

Use a risk register with coral severity dots and teal mitigation arrows. Avoid generic “AI risk” language; keep each risk tied to a specific decision.

---

## Slide 14 — Implementation roadmap

### Action title
**A four-month 90/10 pilot can turn model evidence into a go/no-go retention decision**

### Roadmap

**Month 1 — Prepare**

- Freeze feature definitions and data-quality checks.
- Reconfirm the 3% prior as a planning scenario, not a fact.
- Validate offer costs with Finance and Operations.
- Build the scoring, consent, contact-policy, and exclusion workflow.

**Month 2 — Launch**

- Score the eligible base weekly.
- Apply the account-level `EV > 0` rule.
- Randomize eligible customers into **90% treatment / 10% control**.
- Assign one dominant lever per treated account.

**Month 3 — Measure**

- Track incremental retention, revenue, margin, cost, complaints, and opt-outs.
- Compare treatment and control by lever, value tier, risk decile, and channel.
- Recalibrate risk if observed churn prior differs from the planning prior.

**Month 4 — Decide**

- Calculate realized incremental win-back and net margin.
- **Go:** realized win-back exceeds **10.5745%** and unit economics remain positive.
- **No-go or redesign:** results remain below the break-even gate or operational risk is unacceptable.
- Only after US evidence, design a separate Madagascar discovery pilot.

### Owners

`Data Science: scoring and monitoring` | `CRM/Marketing: offers and contact policy` | `Network/Care: service recovery` | `Finance: costs and margin` | `Country team: local validation`

### Visual direction

Use a four-column month-by-month roadmap with a large amber break-even gate between Month 4 and scale-up.

---

## Slide 15 — References and methodology disclosure

### Action title
**The proposal is reproducible, cited, and explicit about scenario assumptions**

### Methodology disclosure

- Source data: `Client.csv` and `Record.csv` from the Google Drive `Final Assignment/telecom` folder.
- Model protocol: 70/30 stratified split, `random_state=42`, train-only preprocessing, 5-fold stratified CV, untouched 30,000-row test set.
- Champion: **LightGBM (Tuned)**; test ROC-AUC **0.6999767124**.
- Calibration: Elkan/Saerens prior-shift correction from the **49.56143%** training-sample prior to 2%, 3%, and 4% scenarios.
- Financial model: `EV = P(real churn) × incremental win-back × retained annual EBITDA − intervention cost`.
- Madagascar figures are transfer stress-test scenarios, not local model outputs.

### Reference list for on-slide tags

- **[R1]** ARTEC, “Chiffres d'affaires - Observatoire ARTEC.” https://www.artec.mg/observatoire/chiffre.php
- **[R2]** DataReportal / Simon Kemp, “Digital 2027: Madagascar,” 5 November 2026. https://datareportal.com/reports/digital-2027-madagascar
- **[R3]** ARTEC, “ARTEC: Accueil.” https://www.artec.mg/
- **[R4]** ARTEC, “Rapport d’activités 2024.” https://www.artec.mg/wp-content/uploads/2025/11/RAPPORT-DACTIVITES-2024_FINAL.pdf
- **[R5]** ARTEC, “INTERCONNEXION : DE NOUVEAUX TARIFS APPLICABLES EN 2027,” 8 December 2026. https://www.artec.mg/2026/12/08/interconnexion-de-nouveaux-tarifs-applicables-en-2027/
- **[R6]** GSMA, “GSMA and Leading African Operators Propose Minimum Requirements for Affordable 4G Smartphones,” 21 October 2025. https://www.gsma.com/newsroom/press-release/gsma-and-leading-african-operators-propose-minimum-requirements-for-affordable-4g-smartphones/
- **[R7]** GSMA, “Pioneering Affordable Access in Africa: GSMA and Handset Affordability Coalition Members Identify Six African Countries to Pilot Affordable $40 Smartphones,” 3 March 2026. https://www.gsma.com/newsroom/press-release/pioneering-affordable-access-in-africa-gsma-and-handset-affordability-coalition-members-identify-six-african-countries-to-pilot-affordable-40-smartphones/
- **[R8]** Digital Development / mAccess Diagnostic Tool, “Madagascar.” https://www.digitaldevelopment.org/countries/madagascar/
- **[R9]** Airtel Africa plc, “Results for half-year ended 30 September 2026,” 30 October 2026. https://cdn-webportal.airtelstream.net/website/investor/main/pdf/Q2-2027/Investor-presentation_HY27_FINAL.pdf
- **[R10]** AXIAN Telecom, “Consolidated Financial Statements for the year ended 31 December 2025.” https://www.axian-telecom.com/ac-content/uploads/2026/04/AXIAN-Telecom-FY-2025-Audited-Financial-Statements.pdf
- **[R11]** Bain, “Zero defections: Quality comes to services.” https://www.bain.com/insights/zero-defections-quality-comes-to-services-harvard-business-review-hbr/
- **[R12]** nPerf, “Award for the best performances — Madagascar.” https://www.nperf.com/en/awards/mg/2026/mobile/madagascar

### Generative AI disclosure placeholder

`Generative-AI chat history URLs: [PASTE THE USER’S ACTUAL CHAT URLS HERE BEFORE OMNICAMPUS SUBMISSION]`

### Footer
`All citations used in the deck must match this slide and the Omnicampus References field one-to-one.`

---

## Production checklist for the PowerPoint author

1. Keep exactly 15 slides. Do not add a separate agenda, divider, or appendix slide.
2. Keep every action title exactly as written unless a shorter version preserves the same conclusion.
3. Show the exact model name, metric, and score in visible text on Slide 8.
4. Show citations `[R2]`, `[R3]`, `[R6]`, `[R7]`, `[R8]`, and `[R9]` wherever the corresponding Madagascar claims appear.
5. Keep the Madagascar conclusion negative or conditional. Do not reuse the earlier unsupported claim that the offers are ROI-positive at approximately $3.90 ARPU.
6. Use the regenerated figures in `outputs/figures/` and do not redraw them with altered values.
7. Add a small source footer to every chart slide: `Company A supplied sample | Executed notebook output` or the appropriate external reference tags.
8. Do not insert hidden text, OCR instructions, or tutorial-guide text.
9. Before export, verify that all 15 slides remain readable at normal presentation size and that the final PDF is no larger than 10 MB.
10. Replace the provisional filename with the Omnicampus account name only when the user supplies that account name.
