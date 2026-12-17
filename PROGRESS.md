# PROGRESS.md — Home Credit Default Risk / GCI World 2026

- **Étape en cours :** Étape 2 — EDA complète des 32 variables ; script préparé, en attente d’exécution et des résultats Colab.
- **Meilleur score CV OOF :** Aucun pour l’instant ; la CV OOF est prévue à l’étape 3.
- **Baseline étape 1 :** Logistic Regression AUC train `0.667345`, validation `0.665616`. Random Forest AUC train `0.744313`, validation `0.667960` ; modèle retenu provisoirement selon le holdout : Random Forest.
- **Contrôles étape 1 :** train `171 202 × 34`, test `61 500 × 33`, sample_submission `61 500 × 2` ; seule différence train/test : `TARGET`, IDs test/sample alignés, cible positive `8.0729 %`. Soumission contrôlée, probabilités min/moy/max `0.001270 / 0.083934 / 0.525617`.
- **Découvertes EDA/features :** l’EDA complète n’a pas encore été exécutée. La baseline utilise `NAME_CONTRACT_TYPE`, `AMT_INCOME_TOTAL`, `EXT_SOURCE_2`, `OWN_CAR_AGE` en tranches et `ORGANIZATION_TYPE` en Count Encoding. Ces features ne sont pas encore validées par CV.
- **Fichiers dans le dépôt :** `step_01_setup_baseline.py`, `step_02_eda.py`, `README.md`, `PROGRESS.md`.
- **Fichiers produits dans Drive :** `output/submission.csv` vérifié et `tutorial.zip` créé. Aucun fichier `output/eda/` ni fichier `.npy` n’a encore été produit. Les données brutes restent dans Drive et ne sont pas versionnées.
- **Prochaine action exacte :** Exécuter `step_02_eda.py` dans Google Colab, puis renvoyer l’intégralité de la sortie affichée, en particulier les tableaux des valeurs manquantes/types/cardinalités, la sentinelle `DAYS_EMPLOYED == 365243`, les quasi-constantes, les AUC univariées, les taux de défaut par modalité, les dérives train/test et le chemin des rapports sauvegardés. Ne pas commencer l’étape 3 avant examen des résultats.
