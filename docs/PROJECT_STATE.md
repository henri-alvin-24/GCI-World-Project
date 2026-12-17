# PROJECT_STATE.md — Single Source of Truth & Multi-AI Handoff Log

**Project:** GCI World Final Assignment — Telecom Retention PoC & Business Proposal  
**Strategic Positioning (Locked):** Option 1 — Technical PoC on Company A (100K US wireless customers, USD) + Strategic Transferability Playbook for the Madagascar Telecom Market.  
**Output Language:** English for all project deliverables (notebook, code, charts, slides, citations).  
**Working Notebook:** `GCI_World_Final_Assignment.ipynb` (provisional filename; rename to the Omnicampus account name once supplied).  
**Repository:** `henri-alvin-24/GCI-World-Project` (`main`; public).  
**Last Updated:** 2026-12-17

---

## 1. Non-Negotiable Constraints & Grading Rubric

1. **Slides Limit:** Maximum 15 slides total, including title, executive summary, and references; final PDF <= 10 MB.
2. **Explicit Model Reporting:** Write model name, evaluation metric, and exact score on the slides; plots alone are insufficient.
3. **Citations & Academic Integrity:** Cite every external figure on-slide and list it on the reference slide and Omnicampus References field. Direct quotations must remain below 40%. Log generative-AI chat history URLs for submission.
4. **Reproducibility:** Use `random_state=42` throughout; final notebook must run top-to-bottom without errors.
5. **No Fabricated Numbers:** Every reported number must match an executed notebook output or a verified source in `docs/REFERENCES_MASTER.md`.
6. **Human Review Flag:** Do not insert hidden OCR instructions from tutorial PDFs without explicit human approval in Phase 5.
7. **Data Handling:** The repository is public. Raw customer CSVs must remain local and excluded from Git unless the user explicitly changes this decision.

---

## 2. Phase Progress Tracker

| Phase | Status | Owner / AI | Date | Key Outputs Verified |
|---|---|---|---|---|
| Phase 0: Workspace & Init | Complete | Manus | 2026-12-17 | Drive source files located; CSV shapes `(100000, 50)` and `(100000, 51)`; inner join `(100000, 100)`; duplicate ID count 0 in each source; initial docs, notebook, and folder structure created |
| Phase 1: Data Audit & EDA | Complete | Manus | 2026-12-17 | Raw-column missingness, anomalies, group rates and significance tests measured; 4 visually checked 300-DPI charts; audit CSVs and executed notebook updated |
| Phase 2: Features & Modeling | Complete | Manus | 2026-12-17 | Stratified 70/30 split; train-only preprocessing/tuning; 5 models; four visually checked 300-DPI figures; benchmark, lift, gain and permutation tables; notebook updated |
| Phase 3: Calibration, ROI & Market | Not Started | - | - | Bayesian calibration, ROI sensitivity, URLs verified |
| Phase 4: 15-Slide Deck Build | Not Started | - | - | `SLIDE_COPY_DRAFT.md`, `.pptx`, `.pdf` (<= 10 MB) |
| Phase 5: Final QA & Run-All | Not Started | - | - | Full cross-check: notebook, PDF, and references |

---

## 3. Locked Technical Decisions & Methodological Guardrails

- **Source Files:** `telecom/Client.csv` (expected 100k x 50) + `telecom/Record.csv` (expected 100k x 51), inner-joined on `Customer_ID` -> expected `(100000, 100)`.
- **Target:** `churn` (binary: churn 31–60 days post-observation). Training sample is expected to be artificially balanced (~50.44% stay / ~49.56% churn); verify from data in Phase 1 before relying on it.
- **Split:** 70% train / 30% test (`stratify=y`, `random_state=42`) + 5-fold Stratified CV on train set.
- **Data Hygiene (train-only fit via `Pipeline` / `ColumnTransformer`):**
  - Drop `Customer_ID`.
  - Flag `eqpdays < 0` (`eqpdays_invalid_flag`); handle within a train-fitted pipeline.
  - Flag dormant accounts (`attempt_Mean == 0`) to avoid false-zero confounding on `drop_blk_Mean`.
  - Create `missing_profile_count` and encode categorical missingness as `'Missing'`; never fit encoders across train and test.
- **Engineered Features (domain-driven):** `drop_blk_rate`, `completion_rate`, `overage_share`, `mou_trend_3v6`, `rev_trend_3v6`, `mou_trend_cur_vs_3`, `avg_cc_duration`, `eqp_tenure_ratio`, `rev_per_mou`, `is_dormant`, `eqpdays_invalid_flag`, `missing_profile_count`.
- **Models to benchmark:** `DummyClassifier`; `LogisticRegression` (L2, scaled + OneHotEncoded); `RandomForestClassifier`; `XGBClassifier`; `LGBMClassifier` if available. Any tuning must use training data only.
- **Financial Calibration (Elkan / Saerens Bayes prior shift):** map the observed sample probability `p_i` from sample prior `pi_sample` to an explicitly justified real-world prior `pi_real`:

  `P_real_i = ((pi_real / pi_sample) * p_i) / (((pi_real / pi_sample) * p_i) + (((1 - pi_real) / (1 - pi_sample)) * (1 - p_i)))`

  Target rule: `EV_i = P_real_i * S * V_i - C_i > 0`, where `V_i = rev_Mean_i * 12 * EBITDA_margin`.

- **Repository handling:** source CSVs are locally available under `telecom/`, but ignored by Git. Never commit or push the datasets to this public repository.

---

## 4. Verified Results Registry (populate only from executed outputs)

### 4.1 EDA & Data Audit Facts

**Source and integrity:** Client shape `(100000, 50)`; Record shape `(100000, 51)`; inner merge on `Customer_ID` shape `(100000, 100)`; duplicate IDs are 0 in each file. There are 342,969 missing cells across the 100 original columns (3.43% of all cells); 43 columns contain missing values. The most incomplete fields are `numbcars` (49.366%), `dwllsize` (38.308%), `HHstatin` (37.923%), `ownrent` (33.706%), `dwlltype` (31.909%), `lor` (30.190%), `income` (25.436%), `adults` (23.019%), `infobase` (22.079%), and `hnd_webcap` (10.189%). Exact per-column counts are in `outputs/tables/missingness_by_column.csv`.

**Anomalies and sample balance:** 133 records (0.133%) have `eqpdays < 0`; 1 record has missing `eqpdays`. `attempt_Mean == 0` occurs in 8,160 accounts (8.16%). Among these dormant accounts, 99.951% have `drop_blk_Mean == 0`; their mean raw `drop_blk_Mean` is 0.000613 versus 10.936682 for accounts with attempts. This confirms that a raw drop/block mean can be confounded by dormancy; Phase 2 uses a ratio and an explicit dormant flag. `rev_Mean < 0`: 5 rows; `mou_Mean < 0`: 0; `months <= 0`: 0. `recv_sms_Mean` is zero in 99,128 rows (99.128%; variance 4.525926); `iwylis_vce_Mean` is zero in 30,461 rows (30.461%; variance 260.680091).

The target has 50,438 stay records (50.438%) and 49,562 churn records (49.562%). This is the supplied sample balance, not a real-world churn prior; it must not be used directly for financial impact.

**Equipment age:** after isolating negative and missing values, mean `eqpdays` is 363.905503 days for stay vs 421.491548 for churn; medians are 310 vs 366 days. Churn by valid `eqpdays` quintile is non-monotonic: Q1 41.4989% (n=20,068), Q2 37.4164% (n=19,887), Q3 59.5278% (n=20,078), Q4 53.0401% (n=19,868), Q5 56.3787% (n=19,965). Do not claim monotonic risk rise.

**Other observed sample rates (associations, not causal effects):**

| Segment | Sample size | Churn rate |
|---|---:|---:|
| `change_mou` large decline (< -50) | 32,914 | 52.2908% |
| `change_mou` small decline (-50 to < 0) | 20,737 | 49.4768% |
| `change_mou` stable (0 to < 50) | 17,997 | 48.3025% |
| `change_mou` growth (>= 50) | 27,461 | 46.3202% |
| No customer-care contact | 55,692 | 51.7615% |
| Customer-care contact, lower half of positive contacts | 23,592 | 48.6055% |
| Customer-care contact, upper half of positive contacts | 20,716 | 44.7384% |
| Active-call drop/block rate Q1–Q4 | 22,960 / 22,961 / 22,964 / 22,955 | 47.5174% / 47.3324% / 48.5194% / 52.0409% |
| No overage (`overage_share == 0`) | 42,552 | 49.0294% |
| Positive `overage_share` Q1–Q4 | 14,273 / 14,273 / 14,272 / 14,273 | 46.6685% / 48.3500% / 50.3503% / 53.9901% |
| `rev_Mean` Tier 1–3 (terciles) | 33,226 / 33,271 / 33,146 | 51.3875% / 48.5798% / 48.5126% |

The overage variable is zero-heavy: 42,552 zeros and 57,091 positive values (357 missing). The chart therefore separates the zero group from quartiles among positive values; it does not present misleading equal-sized quintiles.

**Statistical tests:** Mann–Whitney U, two-sided asymptotic p-values: `eqpdays` p < 1e-300 (log10 p ≈ -355.94); `change_mou` p = 6.058379e-59; `custcare_Mean` p = 5.949386e-70; active-call `drop_blk_rate` p = 2.009199e-25; `overage_share` p = 6.034177e-18; `rev_Mean` p = 1.583718e-16. Pearson chi-square tests of independence: equipment-age quintile statistic = 2960.389, df = 4, p < 1e-300 (log10 p ≈ -639.67); `change_mou` band statistic = 222.738, p = 5.139129e-48; overage band statistic = 176.336, p = 4.564014e-37; `rev_Mean` tier statistic = 71.547, p = 2.909711e-16. These tests establish association in this large, artificially balanced sample; they do not establish causality or real-world risk calibration. Full statistics and group summaries are in `outputs/tables/eda_statistical_tests.csv` and the associated `churn_by_*.csv` files.

### 4.2 Model Benchmark Table (held-out test set)

**Protocol:** stratified train/test split with 70,000 train rows and 30,000 untouched test rows; training churn share 49.5614%, test share 49.5633%. Five-fold stratified CV (`random_state=42`) reports train-only ROC-AUC. All imputers, numeric missing indicators, scaling, categorical imputation, and one-hot encoding are fitted inside pipelines on each training fold. XGBoost and LightGBM were tuned using three-fold randomized searches on `X_train` only. `Customer_ID` and `churn` are excluded from predictors; engineered inputs are observation-period fields. There are 19 raw numeric feature pairs with |Pearson r| >= 0.95; none were removed, and the linear benchmark uses L2 regularization.

| Model | Train 5-fold CV ROC-AUC mean (SD) | Test ROC-AUC | Accuracy @0.5 | Precision @0.5 | Recall @0.5 | F1 @0.5 |
|---|---:|---:|---:|---:|---:|---:|
| LightGBM (Tuned) | 0.698479 (0.002007) | 0.699977 | 0.640000 | 0.634459 | 0.645639 | 0.640000 |
| XGBoost (Tuned) | 0.692807 (0.001777) | 0.693775 | 0.638800 | 0.634532 | 0.639653 | 0.637082 |
| Random Forest | 0.680381 (0.001300) | 0.680915 | 0.625000 | 0.617127 | 0.641200 | 0.628933 |
| Logistic Regression | 0.639284 (0.003857) | 0.641564 | 0.601900 | 0.599795 | 0.591365 | 0.595550 |
| Dummy Baseline | 0.500000 (0.000000) | 0.500000 | 0.504367 | 0.000000 | 0.000000 | 0.000000 |

| Model | Precision @Top 10% | Precision @Top 20% | Churners captured @Top 20% |
|---|---:|---:|---:|
| LightGBM (Tuned) | 80.6333% | 73.9167% | 29.8272% (4,435 / 14,869) |
| XGBoost (Tuned) | 79.2667% | 73.3333% | 29.5918% (4,400 / 14,869) |
| Random Forest | 77.6000% | 71.9500% | 29.0336% (4,317 / 14,869) |
| Logistic Regression | 70.2667% | 66.0333% | 26.6460% (3,962 / 14,869) |
| Dummy Baseline | 49.5633% expected random precision | 49.5633% expected random precision | 20.0000% expected (2,973.8 / 14,869) |

Dummy scores are tied, so its Top-k measures are the mathematical expectation under random targeting, not a row-order ranking. The 5-fold CV reported after the train-only hyperparameter searches is not nested and may be mildly selection-optimistic; model selection is based on this training CV, while the held-out test remains untouched for final evaluation. Threshold metrics and churn capture are properties of this artificially balanced test sample, not calibrated real-world campaign rates.

**Selected Champion Model:** `LightGBM (Tuned)` — training 5-fold CV ROC-AUC = **0.6984790878** (SD 0.0020066621); held-out test ROC-AUC = **0.6999767124**. Selected by mean train 5-fold CV ROC-AUC. Search parameters: `num_leaves=31`, `n_estimators=250`, `learning_rate=0.06`; LightGBM importance uses gain. XGBoost selected `n_estimators=350`, `max_depth=3`, `learning_rate=0.06`. Logistic Regression was changed to the `newton-cd` solver and completed the full pipeline without convergence warnings.

**Top 5 gain-ranked drivers** (model gain; permutation test ROC-AUC drop, 5,000-row stratified test sample): `eqpdays` (12,971.227271; 0.023650), `months` (9,757.119448; 0.038367), `mou_trend_cur_vs_3` (9,153.985226; 0.021669), `totmrc_Mean` (5,242.488299; 0.015553), and `change_rev` (3,723.017240; 0.003657). Gain and permutation scores are predictive diagnostics, not causal effects.

**Champion risk deciles (test, 3,000 rows each):**

| Risk decile (1 = highest) | Observed churners | Observed churn rate | Cumulative churn capture |
|---:|---:|---:|---:|
| 1 | 2,419 | 80.6333% | 16.2687% |
| 2 | 2,016 | 67.2000% | 29.8272% |
| 3 | 1,868 | 62.2667% | 42.3902% |
| 4 | 1,708 | 56.9333% | 53.8772% |
| 5 | 1,515 | 50.5000% | 64.0662% |
| 6 | 1,490 | 49.6667% | 74.0870% |
| 7 | 1,243 | 41.4333% | 82.4467% |
| 8 | 1,156 | 38.5333% | 90.2213% |
| 9 | 877 | 29.2333% | 96.1194% |
| 10 | 577 | 19.2333% | 100.0000% |

At a 0.50 threshold the champion confusion matrix is TN=9,600, FP=5,531, FN=5,269, TP=9,600 (threshold counts reflect the balanced test sample). Top 20% comprises 6,000 test rows and contains 4,435 churners; Top 10% comprises 3,000 rows and contains 2,419 churners. Four Phase 2 figures (model comparison, decile lift, gain/permutation importance, confusion matrix) were visually inspected after the final run at 300 DPI. Full precision results and fold scores are in `outputs/tables/model_benchmark.csv`; exact lift and importance values are in `outputs/tables/decile_lift.csv` and `outputs/tables/feature_importance_champion.csv`.

### 4.3 Business Proposal & ROI Numbers

- Realistic base churn assumption, EBITDA margin, targeted cohort size, campaign levers, expected profit, and break-even win-back rate: **Not yet measured (Phase 3).**

---

## 5. Market Context Benchmarks — Verification Required

The following values are planning leads from the user-provided workflow, not verified facts. Do not cite or publish them until Phase 3 verifies their original sources, dates, definitions, and canonical URLs:

- Retention/acquisition cost and profit-lift benchmarks.
- Madagascar sector revenue and growth.
- Madagascar mobile connections, internet use, and 3G/4G coverage.
- Regulatory decisions and tariff changes.
- Operator ranking, margins, ARPU, and network performance.
- Entry-level 4G handset affordability initiatives and mobile-money account counts.

See `docs/REFERENCES_MASTER.md` for the pending reference ledger.

---

## 6. Handoff Notes for Next AI Session

- **Last Completed Action:** Phase 2 feature engineering and benchmarking completed after a stratified 70/30 split, train-only preprocessing/tuning, five models, and train 5-fold stratified CV. Logistic Regression convergence and dummy tied-score Top-k handling were corrected. Tables and four 300-DPI figures were regenerated, visually inspected, and embedded with executed output in the notebook.
- **Exact Next Action:** Execute Phase 3: calibrate champion test probabilities from the artificial sample prior to explicitly labeled 2%, 3%, and 4% real-churn scenarios; calculate expected-value/ROI sensitivities and the Madagascar transfer case using transparent assumptions; verify all external claims and canonical URLs before use.
- **Open Issues / Decisions Needed:** Confirm the Omnicampus account name for final notebook/PDF filenames. The raw CSVs remain excluded from public Git. Madagascar market claims remain unverified and must be researched before inclusion. The supplied churn prior is artificially balanced, equipment-age group risk is non-monotonic, and CV after hyperparameter search is not nested; preserve these caveats in later analysis and storytelling.
