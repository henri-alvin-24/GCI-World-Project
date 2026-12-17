# %% [markdown]
# ÉTAPE 2 — EDA complète des 32 variables
# À exécuter dans Google Colab après validation de l’étape 1.
# Aucun outlier ni aucune ligne n’est supprimé ; les rapports décrivent train et test.

# %%
import gc
import os
import random
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from scipy.stats import ks_2samp

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

try:
    from google.colab import drive
except ImportError as exc:
    raise RuntimeError("Ce script doit être exécuté dans Google Colab.") from exc

drive.mount('/content/drive', force_remount=False)
MYDRIVE = Path('/content/drive/MyDrive')
REQUIRED_INPUT_FILES = ('train.csv', 'test.csv')
EXPECTED_TRAIN_COLUMNS = [
    'SK_ID_CURR', 'TARGET', 'NAME_CONTRACT_TYPE', 'CODE_GENDER',
    'CNT_CHILDREN', 'AMT_INCOME_TOTAL', 'AMT_CREDIT', 'AMT_ANNUITY',
    'AMT_GOODS_PRICE', 'NAME_INCOME_TYPE', 'NAME_EDUCATION_TYPE',
    'NAME_FAMILY_STATUS', 'NAME_HOUSING_TYPE', 'REGION_POPULATION_RELATIVE',
    'DAYS_BIRTH', 'DAYS_EMPLOYED', 'DAYS_REGISTRATION', 'DAYS_ID_PUBLISH',
    'OWN_CAR_AGE', 'FLAG_MOBIL', 'FLAG_EMP_PHONE', 'FLAG_WORK_PHONE',
    'OCCUPATION_TYPE', 'CNT_FAM_MEMBERS', 'REGION_RATING_CLIENT',
    'ORGANIZATION_TYPE', 'EXT_SOURCE_1', 'EXT_SOURCE_2', 'EXT_SOURCE_3',
    'DAYS_LAST_PHONE_CHANGE', 'AMT_REQ_CREDIT_BUREAU_HOUR',
    'AMT_REQ_CREDIT_BUREAU_MON', 'AMT_REQ_CREDIT_BUREAU_QRT',
    'AMT_REQ_CREDIT_BUREAU_YEAR',
]
FEATURE_COLUMNS = [column for column in EXPECTED_TRAIN_COLUMNS if column not in ('SK_ID_CURR', 'TARGET')]


def has_required_inputs(folder: Path) -> bool:
    input_dir = folder / 'input'
    return input_dir.is_dir() and all((input_dir / name).is_file() for name in REQUIRED_INPUT_FILES)


def find_project_dir(root: Path) -> Path:
    preferred = [
        root / 'Competition',
        root / '04. Competition' / 'Competition',
        root / '04. Competition' / 'competition',
        root / '04. Competition',
        root / 'competition',
    ]
    for folder in preferred:
        if has_required_inputs(folder):
            return folder
    root_depth = len(root.parts)
    skip_names = {'.trash', '.trashed', '.git', '__pycache__', '.ipynb_checkpoints'}
    for current, dirs, _files in os.walk(root):
        current_path = Path(current)
        depth = len(current_path.parts) - root_depth
        dirs[:] = sorted(
            name for name in dirs
            if not name.startswith('.') and name not in skip_names and depth < 7
        )
        if has_required_inputs(current_path):
            return current_path
    raise FileNotFoundError('Impossible de trouver input/train.csv et input/test.csv dans MyDrive.')


current_dir = find_project_dir(MYDRIVE)
input_dir = current_dir / 'input'
train = pd.read_csv(input_dir / 'train.csv')
test = pd.read_csv(input_dir / 'test.csv')

if set(train.columns) != set(EXPECTED_TRAIN_COLUMNS):
    raise ValueError(
        f'Schéma train inattendu. Manquantes={sorted(set(EXPECTED_TRAIN_COLUMNS) - set(train.columns))}; '
        f'en trop={sorted(set(train.columns) - set(EXPECTED_TRAIN_COLUMNS))}'
    )
expected_test = set(EXPECTED_TRAIN_COLUMNS) - {'TARGET'}
if set(test.columns) != expected_test:
    raise ValueError(
        f'Schéma test inattendu. Manquantes={sorted(expected_test - set(test.columns))}; '
        f'en trop={sorted(set(test.columns) - expected_test)}'
    )
if train['TARGET'].isna().any() or not set(pd.unique(train['TARGET'])).issubset({0, 1}):
    raise ValueError('TARGET doit être sans valeur manquante et ne contenir que 0 et 1.')

print(f'Dossier : {current_dir}')
print(f'Train : {train.shape[0]:,} lignes × {train.shape[1]} colonnes')
print(f'Test : {test.shape[0]:,} lignes × {test.shape[1]} colonnes')
print(f'Taux de défaut train : {train["TARGET"].mean():.6f}')

# 1) Types, cardinalités et valeurs manquantes dans train/test.
audit_rows = []
for column in FEATURE_COLUMNS:
    train_series = train[column]
    test_series = test[column]
    train_string = train_series.astype('string')
    test_string = test_series.astype('string')
    train_xna = int(train_string.eq('XNA').fillna(False).sum())
    test_xna = int(test_string.eq('XNA').fillna(False).sum())
    audit_rows.append({
        'feature': column,
        'train_dtype': str(train_series.dtype),
        'test_dtype': str(test_series.dtype),
        'train_missing_count': int(train_series.isna().sum()),
        'train_missing_pct': float(train_series.isna().mean() * 100),
        'test_missing_count': int(test_series.isna().sum()),
        'test_missing_pct': float(test_series.isna().mean() * 100),
        'train_nunique': int(train_series.nunique(dropna=True)),
        'test_nunique': int(test_series.nunique(dropna=True)),
        'train_XNA_count': train_xna,
        'test_XNA_count': test_xna,
        'train_DAYS_EMPLOYED_365243_count': (
            int(pd.to_numeric(train_series, errors='coerce').eq(365243).sum())
            if column == 'DAYS_EMPLOYED' else np.nan
        ),
        'test_DAYS_EMPLOYED_365243_count': (
            int(pd.to_numeric(test_series, errors='coerce').eq(365243).sum())
            if column == 'DAYS_EMPLOYED' else np.nan
        ),
    })
feature_audit = pd.DataFrame(audit_rows)

# 2) Variables quasi constantes, mesurées sur train sans retirer aucune colonne.
quasi_rows = []
for column in FEATURE_COLUMNS:
    values = train[column]
    counts = values.value_counts(dropna=False)
    top_count = int(counts.iloc[0]) if len(counts) else 0
    top_value = str(counts.index[0]) if len(counts) else ''
    top_pct = top_count / len(train) if len(train) else np.nan
    quasi_rows.append({
        'feature': column,
        'train_nunique': int(values.nunique(dropna=True)),
        'most_common_value': top_value,
        'most_common_count': top_count,
        'most_common_pct': top_pct * 100,
        'quasi_constant_ge_99pct': bool(top_pct >= 0.99) if len(train) else False,
    })
quasi = pd.DataFrame(quasi_rows).sort_values(
    ['quasi_constant_ge_99pct', 'most_common_pct'], ascending=[False, False]
)

# 3) AUC univariée des variables numériques. Imputation médiane descriptive sur train ;
# aucun résultat de cette EDA ne sert à entraîner ni sélectionner un modèle final.
y = train['TARGET'].astype('int8')
numeric_columns = [
    column for column in FEATURE_COLUMNS
    if pd.api.types.is_numeric_dtype(train[column])
]
auc_rows = []
for column in numeric_columns:
    values = pd.to_numeric(train[column], errors='coerce')
    median = values.median()
    if values.notna().sum() < 2 or values.nunique(dropna=True) < 2:
        raw_auc = np.nan
    else:
        filled = values.fillna(float(median) if pd.notna(median) else 0.0)
        try:
            raw_auc = float(roc_auc_score(y, filled))
        except ValueError:
            raw_auc = np.nan
    missing_auc = np.nan
    missing_flag = values.isna().astype('int8')
    if missing_flag.nunique() > 1:
        try:
            missing_auc = float(roc_auc_score(y, missing_flag))
        except ValueError:
            pass
    auc_rows.append({
        'feature': column,
        'auc_raw': raw_auc,
        'auc_oriented': max(raw_auc, 1 - raw_auc) if pd.notna(raw_auc) else np.nan,
        'missing_indicator_auc': missing_auc,
        'train_missing_pct': float(values.isna().mean() * 100),
        'train_nunique': int(values.nunique(dropna=True)),
    })
univariate_auc = pd.DataFrame(auc_rows).sort_values('auc_oriented', ascending=False, na_position='last')

# 4) Taux de défaut par modalité catégorielle, y compris variables numériques à faible cardinalité.
categorical_columns = []
for column in FEATURE_COLUMNS:
    values = train[column]
    is_categorical_dtype = (
        pd.api.types.is_object_dtype(values)
        or isinstance(values.dtype, pd.CategoricalDtype)
        or pd.api.types.is_bool_dtype(values)
    )
    if is_categorical_dtype or values.nunique(dropna=True) <= 20:
        categorical_columns.append(column)

rate_frames = []
for column in categorical_columns:
    categories = train[column].astype('string').fillna('__MISSING__').astype(str)
    grouped = pd.DataFrame({'category': categories, 'TARGET': y}).groupby(
        'category', dropna=False, sort=False
    )['TARGET'].agg(['size', 'mean']).reset_index()
    grouped = grouped.rename(columns={'size': 'count', 'mean': 'default_rate'})
    grouped.insert(0, 'feature', column)
    grouped['share_of_train_pct'] = grouped['count'] / len(train) * 100
    rate_frames.append(grouped)
categorical_default_rates = (
    pd.concat(rate_frames, ignore_index=True)
    if rate_frames else pd.DataFrame(columns=['feature', 'category', 'count', 'default_rate', 'share_of_train_pct'])
)

# 5) Dérive train/test : KS pour variables numériques ; distance de variation totale pour catégories.
drift_rows = []
for column in FEATURE_COLUMNS:
    train_values = train[column]
    test_values = test[column]
    row = {
        'feature': column,
        'train_missing_pct': float(train_values.isna().mean() * 100),
        'test_missing_pct': float(test_values.isna().mean() * 100),
        'missing_pct_difference_test_minus_train': float((test_values.isna().mean() - train_values.isna().mean()) * 100),
        'train_nunique': int(train_values.nunique(dropna=True)),
        'test_nunique': int(test_values.nunique(dropna=True)),
    }
    if column in numeric_columns:
        train_num = pd.to_numeric(train_values, errors='coerce').dropna()
        test_num = pd.to_numeric(test_values, errors='coerce').dropna()
        row.update({
            'comparison_type': 'numeric_KS',
            'train_mean': float(train_num.mean()) if len(train_num) else np.nan,
            'test_mean': float(test_num.mean()) if len(test_num) else np.nan,
            'train_std': float(train_num.std()) if len(train_num) else np.nan,
            'test_std': float(test_num.std()) if len(test_num) else np.nan,
            'ks_statistic': np.nan,
            'ks_pvalue': np.nan,
            'total_variation_distance': np.nan,
            'unseen_test_category_count': np.nan,
            'unseen_test_row_pct': np.nan,
        })
        if len(train_num) and len(test_num):
            ks = ks_2samp(train_num, test_num, alternative='two-sided', method='auto')
            row['ks_statistic'] = float(ks.statistic)
            row['ks_pvalue'] = float(ks.pvalue)
    else:
        train_cat = train_values.astype('string').fillna('__MISSING__').astype(str)
        test_cat = test_values.astype('string').fillna('__MISSING__').astype(str)
        train_dist = train_cat.value_counts(normalize=True)
        test_dist = test_cat.value_counts(normalize=True)
        categories = train_dist.index.union(test_dist.index)
        tv_distance = 0.5 * float(
            (train_dist.reindex(categories, fill_value=0.0) - test_dist.reindex(categories, fill_value=0.0))
            .abs().sum()
        )
        unseen_mask = ~test_cat.isin(set(train_cat.unique()))
        row.update({
            'comparison_type': 'categorical_TV',
            'train_mean': np.nan,
            'test_mean': np.nan,
            'train_std': np.nan,
            'test_std': np.nan,
            'ks_statistic': np.nan,
            'ks_pvalue': np.nan,
            'total_variation_distance': tv_distance,
            'unseen_test_category_count': int(test_cat[unseen_mask].nunique()),
            'unseen_test_row_pct': float(unseen_mask.mean() * 100),
        })
    drift_rows.append(row)
drift = pd.DataFrame(drift_rows)

# Pistes à tester ultérieurement, pas des conclusions ni des transformations appliquées ici.
feature_ideas = [
    'Financier : ratios crédit/revenu, annuité/revenu, crédit/prix du bien, revenu et crédit par membre de famille.',
    'Temporel : âge en années, ancienneté d’emploi, ratios des durées à l’âge ; isoler DAYS_EMPLOYED == 365243 avant remplacement par NaN.',
    'EXT_SOURCE : moyenne, minimum, maximum, écart-type, produits et différences entre EXT_SOURCE_1/2/3.',
    'Manquants : compteurs globaux et compteurs EXT_SOURCE, en conservant aussi les indicateurs de valeurs manquantes.',
    'Catégories : vérifier les taux/modalités rares et les valeurs XNA avant tout encodage dans la CV.',
    'Ne supprimer aucune ligne ni aucun outlier sur la base de la seule EDA ; mesurer chaque lot en CV à l’étape 4.',
]

# Sauvegarde des rapports dans Drive ; aucune donnée brute n’est copiée dans le dépôt GitHub.
eda_dir = current_dir / 'output' / 'eda'
eda_dir.mkdir(parents=True, exist_ok=True)
feature_audit.to_csv(eda_dir / 'feature_audit.csv', index=False)
quasi.to_csv(eda_dir / 'quasi_constant_features.csv', index=False)
univariate_auc.to_csv(eda_dir / 'numeric_univariate_auc.csv', index=False)
categorical_default_rates.to_csv(eda_dir / 'categorical_default_rates.csv', index=False)
drift.to_csv(eda_dir / 'train_test_drift.csv', index=False)

summary_path = eda_dir / 'summary.txt'
with open(summary_path, 'w', encoding='utf-8') as report:
    report.write('ÉTAPE 2 — RÉSUMÉ EDA\n')
    report.write(f'Dossier projet : {current_dir}\n')
    report.write(f'Train : {train.shape[0]} lignes ; test : {test.shape[0]} lignes\n')
    report.write(f'Taux de TARGET=1 : {y.mean():.6f}\n\n')
    report.write('AUC univariées numériques (tri par AUC orientée) :\n')
    report.write(univariate_auc.head(15).to_string(index=False) + '\n\n')
    report.write('Modalités catégorielles à taux de défaut élevé (groupes de 100 lignes ou plus) :\n')
    eligible = categorical_default_rates[categorical_default_rates['count'] >= 100]
    report.write(
        eligible.sort_values('default_rate', ascending=False).head(20).to_string(index=False)
        if len(eligible) else 'Aucun groupe ne satisfait le seuil de 100 lignes.'
    )
    report.write('\n\nVariables quasi constantes (>=99 % même valeur) :\n')
    selected_quasi = quasi[quasi['quasi_constant_ge_99pct']]
    report.write(selected_quasi.to_string(index=False) if len(selected_quasi) else 'Aucune.')
    report.write('\n\nPistes à tester ensuite :\n')
    report.write('\n'.join(f'- {idea}' for idea in feature_ideas))
    report.write('\n')

print('\nAudit des 32 variables :')
print(feature_audit[['feature', 'train_dtype', 'train_missing_pct', 'test_missing_pct', 'train_nunique', 'test_nunique']].to_string(index=False))
print('\nSentinelle DAYS_EMPLOYED == 365243 :')
print(feature_audit.loc[feature_audit['feature'] == 'DAYS_EMPLOYED', [
    'train_DAYS_EMPLOYED_365243_count', 'test_DAYS_EMPLOYED_365243_count'
]].to_string(index=False))
print('\nVariables quasi constantes (seuil >=99 %) :')
print(quasi.loc[quasi['quasi_constant_ge_99pct'], ['feature', 'most_common_value', 'most_common_pct']].to_string(index=False))
print('\nAUC univariées numériques les plus discriminantes :')
print(univariate_auc.head(15).to_string(index=False))
print('\nModalités à taux de défaut élevé (minimum 100 observations) :')
eligible = categorical_default_rates[categorical_default_rates['count'] >= 100]
print(eligible.sort_values('default_rate', ascending=False).head(20).to_string(index=False))
print('\nPlus fortes dérives numériques (KS) :')
print(drift[drift['comparison_type'] == 'numeric_KS'].sort_values('ks_statistic', ascending=False)[
    ['feature', 'train_mean', 'test_mean', 'ks_statistic', 'ks_pvalue']
].head(15).to_string(index=False))
print('\nPlus fortes dérives catégorielles (distance TV) :')
print(drift[drift['comparison_type'] == 'categorical_TV'].sort_values('total_variation_distance', ascending=False)[
    ['feature', 'total_variation_distance', 'unseen_test_category_count', 'unseen_test_row_pct']
].head(15).to_string(index=False))
print('\nPistes de features à tester plus tard :')
for idea in feature_ideas:
    print(f'  - {idea}')
print(f'\nRapports sauvegardés dans : {eda_dir}')
print(f'Résumé : {summary_path}')
print('Rapports : feature_audit.csv, quasi_constant_features.csv, numeric_univariate_auc.csv,')
print('           categorical_default_rates.csv, train_test_drift.csv, summary.txt')

del train, test, feature_audit, quasi, univariate_auc, categorical_default_rates, drift
gc.collect()
