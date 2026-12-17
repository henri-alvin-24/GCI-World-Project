# GCI World 2026 — Home Credit Default Risk

Projet de compétition de classification binaire : prédire `TARGET`, avec ROC-AUC comme métrique. Les étapes d’analyse, de validation croisée, d’ingénierie de variables, de comparaison de modèles et de livraison sont pilotées progressivement à partir des résultats exécutés dans Google Colab.

## Étape 1 — Setup et baseline

Exécuter `step_01_setup_baseline.py` dans Google Colab après le montage de Drive. Le script recherche les fichiers d’entrée, vérifie le schéma et l’alignement des identifiants, compare Logistic Regression et Random Forest sur un split stratifié reproductible (seed 42), puis écrit `output/submission.csv` dans le dossier du projet Drive. Le résultat de cette étape et ses scores de holdout sont consignés dans [`PROGRESS.md`](PROGRESS.md).

## Étape 2 — EDA

Exécuter `step_02_eda.py` dans Colab. Le script audite les types, valeurs manquantes, cardinalités, marqueurs `XNA` et sentinelle `DAYS_EMPLOYED == 365243`, variables quasi constantes, AUC numériques univariées, taux de défaut par modalité et dérives train/test. Il ne supprime aucune ligne ni aucun outlier. Les rapports sont enregistrés dans `output/eda/` sur Drive.

Après chaque étape, reporter les résultats et la prochaine action dans [`PROGRESS.md`](PROGRESS.md). Les étapes suivantes ne commencent qu’après examen des résultats Colab de l’étape en cours.

## Données et reproductibilité

Les données brutes restent dans le Google Drive du propriétaire et ne doivent pas être commités dans ce dépôt public. Les scripts utilisent uniquement les fichiers de compétition fournis. Les transformations apprises pour la validation de la baseline sont ajustées sur le sous-ensemble train correspondant, jamais sur le holdout.
