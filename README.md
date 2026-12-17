# GCI World 2026 — Home Credit Default Risk

Projet de compétition de classification binaire : prédire `TARGET`, avec ROC-AUC comme métrique. Les étapes d’analyse, de validation croisée, d’ingénierie de variables, de comparaison de modèles et de livraison sont pilotées progressivement à partir des résultats exécutés dans Google Colab.

## Étape 1

Exécuter `step_01_setup_baseline.py` dans Google Colab après avoir monté le Drive. Le script recherche automatiquement le dossier contenant `input/train.csv`, `input/test.csv` et `input/sample_submission.csv`, vérifie le schéma et l’alignement des identifiants, compare Logistic Regression et Random Forest sur un split stratifié reproductible (seed 42), puis écrit `output/submission.csv` dans le dossier du projet Drive.

Après l’exécution, reporter les scores et observations dans [`PROGRESS.md`](PROGRESS.md). Les étapes suivantes ne commencent qu’après examen des résultats Colab de l’étape en cours.

## Données et reproductibilité

Les fichiers de données restent dans le Google Drive du propriétaire et ne doivent pas être commités dans ce dépôt public. Les scripts utilisent uniquement les fichiers de compétition fournis. Les transformations apprises pour la validation de la baseline sont ajustées sur le sous-ensemble train correspondant, jamais sur le holdout.
