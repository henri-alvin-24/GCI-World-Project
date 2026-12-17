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
| Phase 1: Data Audit & EDA | Not Started | - | - | Anomalies quantified; 4 EDA charts (300 DPI) |
| Phase 2: Features & Modeling | Not Started | - | - | 4+ models benchmarked; Lift/importance charts |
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

- Client source shape: `(100000, 50)`.
- Record source shape: `(100000, 51)`.
- Inner-merged shape (Record joined to Client on `Customer_ID`): `(100000, 100)`.
- Duplicate `Customer_ID`s: 0 in Client; 0 in Record.
- Negative `eqpdays`, zero `attempt_Mean`, missingness, business group statistics, and statistical tests: **Not yet measured (Phase 1).**

### 4.2 Model Benchmark Table (held-out test set)

| Model | CV ROC-AUC | Test ROC-AUC | Test Accuracy | Test Recall | Test F1 | Precision@Top20% | Churners Captured in Top 20% |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dummy Baseline | - | - | - | - | - | - | - |
| Logistic Regression | - | - | - | - | - | - | - |
| Random Forest | - | - | - | - | - | - | - |
| XGBoost (Tuned) | - | - | - | - | - | - | - |
| LightGBM (Tuned) | - | - | - | - | - | - | - |

**Selected Champion Model:** TBD  
**Top 5 Drivers:** TBD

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

- **Last Completed Action:** Phase 0 initialization; confirmed data files and verified the dimensions and unique IDs.
- **Exact Next Action:** Execute Phase 1 data integrity audit and hypothesis-driven EDA in `GCI_World_Final_Assignment.ipynb`; save audit table and four requested figures; update this registry with measured facts only.
- **Open Issues / Decisions Needed:** Confirm the actual Omnicampus account name for final notebook/PDF filenames. The raw CSVs are intentionally excluded from the public Git history. All market claims remain unverified. Do not proceed beyond Phase 0 unless the user asks to continue.
