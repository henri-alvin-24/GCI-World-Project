# Phase 3 audit: prior-shift calibration, retention economics, and Madagascar transfer

The US retention case is conditionally positive under the stated assumptions, while the Madagascar transfer has no eligible accounts under the required account-level expected-value rule. The prior claim that the modeled offers remain ROI-positive in Madagascar is not supported by the verified local proxies or by the corrected EV-filtered calculation.

## Reproduction and model check

`scripts/phase3_roi.py` reconstructs the fixed stratified 70/30 split (`random_state=42`), refits the selected LightGBM pipeline, and compares the held-out metrics with the Phase 2 benchmark. The independent reproduction returned test ROC-AUC **0.6999767124** and top-20% churner capture **29.82715717%**, matching the stored values. The held-out set contains 30,000 records from the artificially balanced sample; results are scaled linearly to 100,000 accounts and are not a separate 100,000-account forecast.

The training-sample churn share is **49.56143%**. For each prediction `p`, the script applies the Elkan/Saerens prior-shift odds correction:

`p_real = (p × pi_real / pi_sample) / [(p × pi_real / pi_sample) + ((1 − p) × (1 − pi_real) / (1 − pi_sample))]`.

The target 60-day priors are 2%, 3%, and 4%. The corrected test-set mean probability matches each assumed prior, giving 600, 900, and 1,200 expected churners per 30,000 records, respectively. This is a prior-shift adjustment, not empirical probability calibration against a representative market sample. It assumes that the class-conditional score distributions transfer while only the churn prior changes.

## US expected value and ROI scenarios

For each account, the model uses `EV = P(real churn) × assumed incremental win-back rate × 12-month retained EBITDA − one dominant lever cost`. Retained EBITDA is `max(rev_Mean, 0) × 12 × 43%`. Assumed intervention costs are USD 45 for a handset offer, USD 9 for proactive care/network relief, and USD 3 for plan right-sizing. Lever thresholds are estimated on training data. A single dominant lever is assigned by deterministic precedence. For each prior, the target cohort is selected using `EV > 0` at the 20% base win-back assumption; that cohort is held fixed across the 10%, 20%, and 30% sensitivity cases.

| Assumed 60-day prior | Selected test accounts | Scaled target / 100k | Break-even win-back | Net impact / 100k at 10% | Net impact / 100k at 20% | Net impact / 100k at 30% |
|---:|---:|---:|---:|---:|---:|---:|
| 2% | 1,114 | 3,713 | 11.3998% | −$1,652.80 | $10,154.40 | $21,961.60 |
| 3% | 1,974 | 6,580 | 10.5745% | −$1,429.96 | $23,460.08 | $48,350.11 |
| 4% | 2,805 | 9,350 | 9.9018% | $392.31 | $40,334.61 | $80,276.92 |

At the 3% prior and 20% win-back base case, the test cohort comprises **1,974 accounts** and scales to **6,580 per 100,000**. Independently rounded lever counts are 3 handset accounts, 1,073 care/network accounts, and 5,503 plan-right-sizing accounts per 100,000. Mean adjusted 60-day risk is 30.3428%, 10.9505%, and 8.6378% for those three levers, respectively. The test-set campaign cost is **$7,896**, equivalent to **$26,320 per 100,000**. Expected retained margin is **$49,780.08 per 100,000** at the 20% assumption, netting **$23,460.08** and an ROI of **89.134%**. These are scenario outputs, not measured campaign outcomes.

The break-even rate is the assumed win-back rate at which retained margin for the selected cohort equals its campaign cost. It does not establish that an intervention causes incremental retention. The dataset does not identify treatment effects, and the 10%, 20%, and 30% rates are unobserved assumptions. The estimates also assume 12 months of retained margin without discounting or post-win-back attrition.

## Value-by-risk segmentation

Revenue terciles use training-set cut points; risk terciles rank the held-out predictions corrected to a 3% prior. The displayed cell averages include all test accounts with a matched lever, before account-level `EV > 0` filtering. Every cell mean is negative:

| Monthly revenue tier | Low risk | Mid risk | High risk |
|---|---:|---:|---:|
| Low value | −$6.50 | −$5.63 | −$3.80 |
| Mid value | −$10.16 | −$14.77 | −$10.74 |
| High value | −$9.53 | −$12.65 | −$8.82 |

These negative cell averages do not contradict the 1,974 individually eligible test accounts: some accounts within each cell have positive EV, while the mean across all matched-lever accounts in that cell remains negative. The chart caption and title were corrected to make this distinction explicit. The segment averages do not establish that any broad segment is profitable.

## Madagascar transfer and market evidence

The transfer scales the US held-out score distribution to an illustrative base of 5 million accounts. It applies the same matched-lever and `EV > 0` rule, using a 44% regional EBITDA-margin proxy and two ARPU inputs: USD 2.17/month from the mAccess dashboard, whose page displays no reference date [8], and USD 4.00/month reported for Airtel Africa’s Francophone Africa segment in H1 FY2027 [9]. Neither ARPU is a Madagascar-specific operator disclosure; the 44% margin is also regional, not a verified country margin. The 5-million base is an illustration, not a measured subscriber base.

Across all **18 combinations** of 2%–4% priors, 10%–30% win-back rates, and the two ARPU proxies, the strict transfer selects **zero accounts**. Accordingly, the EV-qualified campaign cost and net impact are zero, and ROI is undefined. This result does not support an ROI-positive Madagascar offer using the current assumptions.

A separately labeled forced-treatment stress test ignores the EV filter and treats matched-lever accounts in the US top-20% risk cohort. At 3% prior and 20% win-back, it scales **4,614 test accounts** to **769,000** illustrative targets. Estimated costs are **$8.795 million**. The net impact is **−$8.632 million** with the mAccess ARPU proxy and **−$8.495 million** with the Airtel Francophone comparator. The corresponding ROI values are **−98.151%** and **−96.592%**. Break-even win-back rates would be 1,081.799% and 586.876%. This is a counterfactual loss sensitivity, not an eligible or recommended campaign.

The market chart keeps denominators separate. DataReportal reports 6.30 million internet users, equal to 18.7% of the population, and 24.6 million cellular connections, equal to 72.9%, for late 2026; connections can include multiple SIMs and are not unique people [2]. ARTEC reports 2024 population coverage of 98% for 3G and 80% for 4G [3]. Its separate site-based statistics—94.70% for 3G and 70.73% for 4G across 4,042 mobile sites—are not population coverage [4]. ARTEC’s 2023 sector turnover of MGA 1,727 billion and growth of 12.26% are contextual sector figures, not inputs to the retention model [1]. Its 2026 interconnection tariff decision is likewise not a model input [5].

The GSMA’s approximately USD 40 handset affordability estimate and coalition proposal are continental in scope, not a Madagascar retail price or confirmed subsidy [6]. Madagascar is absent from the six countries named in the initial 2026 affordable-phone pilots [7]. No nPerf score is used because the dynamic country page did not expose an operator score in the reviewed content [12].

## Reassessment of inherited claims

The inherited instruction to show that care, plan-right-sizing, and USD 30–40 handset offers remain ROI-positive at a USD 3.90 ARPU is not validated. No dated Madagascar-specific USD 3.90 ARPU was established in the reference ledger. The verified transfer proxies produce no EV-positive accounts under the stated costs and 44% regional margin assumption. The GSMA handset range is not evidence of a locally available USD 30–40 subsidy.

The prior top-20% Madagascar calculation was not an EV-filtered transfer. It included matched-lever accounts regardless of local EV. That cohort is now reported only as the explicitly forced-treatment stress test above. The EV-qualified model is separate and selects zero accounts.

AXIAN’s FY2025 audited statements are consolidated group statements, not a Madagascar-only profitability disclosure; a 43.1% group or brand figure is therefore not used as a local margin [10]. Bain’s summary of the 1990 Reichheld and Sasser article describes company- and sector-specific retention examples. It does not justify a universal acquisition-cost multiple or profit uplift, so no universal `5×–25×` or `+25%–95%` factor enters the calculations [11].

## Reproducible artifacts

The notebook contains an executed Phase 3 cell that reruns `scripts/phase3_roi.py`, displays the seven result tables, and embeds the three 300-DPI charts. The raw customer CSV files remain local and Git-ignored. The full source titles, canonical URLs, dates, and scope notes are recorded in `docs/REFERENCES_MASTER.md`.

## References

[1]: https://www.artec.mg/observatoire/chiffre.php "Chiffres d'affaires - Observatoire ARTEC"
[2]: https://datareportal.com/reports/digital-2027-madagascar "Digital 2027: Madagascar"
[3]: https://www.artec.mg/ "ARTEC: Accueil"
[4]: https://www.artec.mg/wp-content/uploads/2025/11/RAPPORT-DACTIVITES-2024_FINAL.pdf "Rapport d’activités 2024"
[5]: https://www.artec.mg/2026/12/08/interconnexion-de-nouveaux-tarifs-applicables-en-2027/ "INTERCONNEXION : DE NOUVEAUX TARIFS APPLICABLES EN 2027"
[6]: https://www.gsma.com/newsroom/press-release/gsma-and-leading-african-operators-propose-minimum-requirements-for-affordable-4g-smartphones/ "GSMA and Leading African Operators Propose Minimum Requirements for Affordable 4G Smartphones"
[7]: https://www.gsma.com/newsroom/press-release/pioneering-affordable-access-in-africa-gsma-and-handset-affordability-coalition-members-identify-six-african-countries-to-pilot-affordable-40-smartphones/ "Pioneering Affordable Access in Africa: GSMA and Handset Affordability Coalition Members Identify Six African Countries to Pilot Affordable $40 Smartphones"
[8]: https://www.digitaldevelopment.org/countries/madagascar/ "Madagascar"
[9]: https://cdn-webportal.airtelstream.net/website/investor/main/pdf/Q2-2027/Investor-presentation_HY27_FINAL.pdf "Airtel Africa plc: Results for half-year ended 30 September 2026"
[10]: https://www.axian-telecom.com/ac-content/uploads/2026/04/AXIAN-Telecom-FY-2025-Audited-Financial-Statements.pdf "AXIAN TELECOM HOLDING AND MANAGEMENT PLC — Consolidated Financial Statements for the year ended 31 December 2025"
[11]: https://www.bain.com/insights/zero-defections-quality-comes-to-services-harvard-business-review-hbr/ "Zero defections: Quality comes to services"
[12]: https://www.nperf.com/en/awards/mg/2026/mobile/madagascar "Award for the best performances — Madagascar"
