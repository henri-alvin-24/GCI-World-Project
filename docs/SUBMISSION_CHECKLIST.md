# Final submission checklist — GCI World Telecom Retention PoC

**Audit date:** 17 December 2026  
**Repository:** `henri-alvin-24/GCI-World-Project`  
**Status:** Phase 5 code-level and reproducibility audit complete; final Omnicampus upload remains a user action.

## 1. Reproducibility audit

- [x] `Client.csv` downloaded from Google Drive `Final Assignment/telecom`.
- [x] `Record.csv` downloaded from Google Drive `Final Assignment/telecom`.
- [x] Full notebook executed top-to-bottom in a temporary copy with `nbclient`.
- [x] Ten notebook cells executed successfully.
- [x] No notebook cell returned an execution error.
- [x] `Client.csv` shape verified as `(100000, 50)`.
- [x] `Record.csv` shape verified as `(100000, 51)`.
- [x] Inner-merged shape verified as `(100000, 100)`.
- [x] Raw CSV files remain Git-ignored and are not committed to the public repository.

## 2. Critical metric cross-check

The following values match the executed outputs, `outputs/tables/`, `docs/PROJECT_STATE.md`, `docs/PHASE3_AUDIT.md`, and the slide generator copy:

| Check | Verified value | Status |
|---|---:|---|
| Champion model | LightGBM (Tuned) | PASS |
| Primary metric | ROC-AUC | PASS |
| Held-out test ROC-AUC | `0.6999767124` | PASS |
| Training 5-fold CV ROC-AUC | `0.6984790878` | PASS |
| Top-20% churner capture | `29.82715717%` | PASS |
| Test churners captured in top 20% | `4,435 / 14,869` | PASS |
| Base prior | `3%` 60-day selected case | PASS |
| Base incremental win-back | `20%` selected case | PASS |
| Net annual impact per 100k | `$23,460.08` | PASS |
| Base ROI | `89.134%` | PASS |
| Break-even incremental win-back | `10.5745%` | PASS |
| Madagascar EV-positive accounts | `0` across 18 tested combinations | PASS |

## 3. Presentation-generation audit

- [x] `scripts/generate_retention_deck_modern.py` passes Python syntax validation.
- [x] The generator executes successfully with the repository figures and tables.
- [x] The generated PowerPoint contains exactly 15 slides.
- [x] The generated deck is 16:9 widescreen.
- [x] Temporary LibreOffice conversion produced exactly 15 PDF pages.
- [x] Temporary PDF size was `1,694,249` bytes, below the 10 MB requirement.
- [x] The slide contact sheet was visually inspected for clipping, excessive density, and layout imbalance.
- [x] Figures `fig1`–`fig11` are integrated by the generator.
- [x] Slide 8 visibly states model name, metric, and exact score.
- [x] Madagascar is presented with a direct negative decision: zero EV-positive accounts across the 18 tested combinations.
- [x] No hidden OCR/tutorial instructions were inserted.

- [x] `scripts/generate_retention_deck_slidesgo.py` passes Python syntax validation and uses the supplied Slidesgo template as its visual base.
- [x] The Slidesgo-based deck contains exactly 15 slides, uses 16:9 widescreen, and exports to exactly 15 PDF pages.
- [x] The Slidesgo-based PDF is `1,844,604` bytes, below the 10 MB requirement.
- [x] The Slidesgo-based contact sheet was visually inspected for clipping, overlap, excessive density, and layout imbalance.
- [x] The Slidesgo-based slide 8 visibly states `LightGBM (Tuned)`, ROC-AUC, and the exact score `0.6999767124`.

## 4. Remaining user actions before Omnicampus upload

1. Use the Slidesgo-based generator for the final presentation output:

   ```bash
   python scripts/generate_retention_deck_slidesgo.py \\
       --output outputs/[OmnicampusAccountName]_Slidesgo.pptx
   libreoffice --headless --convert-to pdf \
       --outdir outputs outputs/[OmnicampusAccountName]_Slidesgo.pptx
   ```

2. Confirm the exported PDF has 15 pages and is below 10 MB.
3. Replace the placeholder on Slide 15 with the actual Generative-AI chat history URLs required by Omnicampus. The URLs were not supplied in the project files.
4. Run PowerPoint's Accessibility Checker after opening the generated deck, especially for reading order and alternative text on figures.
5. Perform a final human rehearsal: deliver the single decision path shown in the 15-slide sequence and state the selected financial-model inputs clearly.
6. Paste the full reference block from `docs/REFERENCES_MASTER.md` into the Omnicampus References field.

## 5. Important scope disclosure

The final audit validates reproducibility, numerical consistency, deck generation, slide count, PDF conversion, and visual layout. The notebook delivers a risk-ranking PoC on the supplied balanced sample. The financial outputs follow the selected Phase 3 model inputs. The A/B pilot measures realized treatment impact. The Madagascar transfer returns zero EV-positive accounts under the tested regional and undated local-input proxies.
