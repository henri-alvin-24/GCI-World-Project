# PROGRESS.md — Home Credit Default Risk / GCI World 2026

- **Étape en cours :** Étape 1 — Setup, contrôle des 3 fichiers et baseline corrigée. En attente de l’exécution Colab par Claire.
- **Meilleur score CV OOF :** Aucun pour l’instant. La validation de l’étape 1 est un holdout ; la CV OOF commence à l’étape 3.
- **Résultats baseline :** AUC train/validation à renseigner après exécution du script dans Colab.
- **Découvertes connues :** 34 colonnes train au total (ID, cible, 32 variables) ; cible fortement déséquilibrée ; `OWN_CAR_AGE` comporte beaucoup de valeurs manquantes et des valeurs >= 60 à traiter ; `ORGANIZATION_TYPE == "XNA"` est assimilé à une valeur manquante.
- **Features de la baseline :** `NAME_CONTRACT_TYPE`, `AMT_INCOME_TOTAL`, `EXT_SOURCE_2`, `OWN_CAR_AGE` regroupé par décennie, `ORGANIZATION_TYPE` en Count Encoding appris sur le sous-ensemble d’entraînement. Aucun feature engineering additionnel n’est encore validé.
- **Fichiers créés dans le dépôt :** `step_01_setup_baseline.py`, `PROGRESS.md`, `README.md`.
- **Fichiers de données/sorties Colab :** Aucun résultat Colab reçu. Le script créera `output/submission.csv` dans le dossier projet Drive ; les CSV de données ne sont pas versionnés dans GitHub.
- **Prochaine action exacte :** Exécuter le contenu de `step_01_setup_baseline.py` dans Google Colab, puis renvoyer toute la sortie affichée, en particulier les AUC train/validation, la confirmation des contrôles d’IDs et la confirmation de `output/submission.csv`. Ne pas passer à l’étape 2 avant ces résultats.
