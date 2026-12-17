# %% [markdown]
# ÉTAPE 1 — Setup, contrôle des fichiers et baseline corrigée
# À exécuter dans Google Colab. Le script ne téléverse ni ne copie les données vers GitHub.

# %%
import gc
import os
import random
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

# Monte Google Drive.
try:
    from google.colab import drive
except ImportError as exc:
    raise RuntimeError("Ce script doit être exécuté dans Google Colab.") from exc

drive.mount('/content/drive', force_remount=False)
MYDRIVE = Path('/content/drive/MyDrive')

REQUIRED_INPUT_FILES = (
    'train.csv',
    'test.csv',
    'sample_submission.csv',
)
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
EXPECTED_TEST_COLUMNS = [column for column in EXPECTED_TRAIN_COLUMNS if column != 'TARGET']
EXPECTED_SAMPLE_COLUMNS = ['SK_ID_CURR', 'TARGET']


def has_required_inputs(folder: Path) -> bool:
    input_dir = folder / 'input'
    return input_dir.is_dir() and all((input_dir / name).is_file() for name in REQUIRED_INPUT_FILES)


def find_project_dir(root: Path) -> Path:
    """Cherche d'abord les emplacements usuels, puis parcourt MyDrive (profondeur limitée)."""
    preferred = [
        root / 'Competition',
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

    raise FileNotFoundError(
        'Aucun dossier contenant input/train.csv, input/test.csv et '
        'input/sample_submission.csv n’a été trouvé dans MyDrive.'
    )


current_dir = find_project_dir(MYDRIVE)
input_dir = current_dir / 'input'
print(f'Dossier du projet détecté : {current_dir}')

# Chargement des trois fichiers attendus.
train = pd.read_csv(input_dir / 'train.csv')
test = pd.read_csv(input_dir / 'test.csv')
sample_sub = pd.read_csv(input_dir / 'sample_submission.csv')

# Contrôles de schéma : exactement les 34 colonnes train et les 33 colonnes test connues.
if set(train.columns) != set(EXPECTED_TRAIN_COLUMNS):
    missing = sorted(set(EXPECTED_TRAIN_COLUMNS) - set(train.columns))
    extra = sorted(set(train.columns) - set(EXPECTED_TRAIN_COLUMNS))
    raise ValueError(f'Schéma train inattendu. Colonnes manquantes={missing}; en trop={extra}')
if set(test.columns) != set(EXPECTED_TEST_COLUMNS):
    missing = sorted(set(EXPECTED_TEST_COLUMNS) - set(test.columns))
    extra = sorted(set(test.columns) - set(EXPECTED_TEST_COLUMNS))
    raise ValueError(f'Schéma test inattendu. Colonnes manquantes={missing}; en trop={extra}')
if set(train.columns) - set(test.columns) != {'TARGET'}:
    raise ValueError('La seule différence attendue entre train et test est la colonne TARGET.')
if list(sample_sub.columns) != EXPECTED_SAMPLE_COLUMNS:
    raise ValueError(
        f'Colonnes sample_submission inattendues : {list(sample_sub.columns)} '
        f'(attendu : {EXPECTED_SAMPLE_COLUMNS}).'
    )

# Les identifiants doivent être présents, uniques, et alignés dans le même ordre.
for label, frame in [('train', train), ('test', test), ('sample_submission', sample_sub)]:
    if frame['SK_ID_CURR'].isna().any():
        raise ValueError(f'{label}: SK_ID_CURR contient des valeurs manquantes.')
    duplicate_count = int(frame['SK_ID_CURR'].duplicated().sum())
    if duplicate_count:
        raise ValueError(f'{label}: {duplicate_count} identifiants SK_ID_CURR en doublon.')

if not np.array_equal(test['SK_ID_CURR'].to_numpy(), sample_sub['SK_ID_CURR'].to_numpy()):
    raise ValueError('Les IDs test et sample_submission ne sont pas identiques dans le même ordre.')
if train['TARGET'].isna().any() or not set(pd.unique(train['TARGET'])).issubset({0, 1}):
    raise ValueError('TARGET doit être sans valeur manquante et ne contenir que 0 et 1.')

print('\nContrôle des données :')
print(f'  train : {train.shape[0]:,} lignes × {train.shape[1]} colonnes')
print(f'  test : {test.shape[0]:,} lignes × {test.shape[1]} colonnes')
print(f'  sample_submission : {sample_sub.shape[0]:,} lignes × {sample_sub.shape[1]} colonnes')
print(f'  différence de colonnes train/test : {sorted(set(train.columns) - set(test.columns))}')
print(f'  taux TARGET=1 : {train["TARGET"].mean():.6f}')
if train.shape[0] != 171_202:
    warnings.warn(f"Le nombre de lignes train ({train.shape[0]:,}) diffère des 171 202 annoncées.")

# Baseline corrigée sur les cinq variables demandées :
# NAME_CONTRACT_TYPE, AMT_INCOME_TOTAL, EXT_SOURCE_2, OWN_CAR_AGE,
# ORGANIZATION_TYPE. Les statistiques/counts/scaler sont appris exclusivement
# sur le sous-ensemble fit fourni à la fonction, puis appliqués à l'autre.
BASELINE_COLUMNS = [
    'NAME_CONTRACT_TYPE',
    'AMT_INCOME_TOTAL',
    'EXT_SOURCE_2',
    'OWN_CAR_AGE',
    'ORGANIZATION_TYPE',
]


def prepare_baseline_pair(fit_frame: pd.DataFrame, apply_frame: pd.DataFrame):
    fit_raw = fit_frame.loc[:, BASELINE_COLUMNS].copy()
    apply_raw = apply_frame.loc[:, BASELINE_COLUMNS].copy()

    # Les valeurs numériques sont converties explicitement, sans ajuster sur apply_frame.
    fit_income = pd.to_numeric(fit_raw['AMT_INCOME_TOTAL'], errors='coerce')
    apply_income = pd.to_numeric(apply_raw['AMT_INCOME_TOTAL'], errors='coerce')
    fit_ext2 = pd.to_numeric(fit_raw['EXT_SOURCE_2'], errors='coerce')
    apply_ext2 = pd.to_numeric(apply_raw['EXT_SOURCE_2'], errors='coerce')
    income_median = fit_income.median()
    ext2_mean = fit_ext2.mean()
    income_median = float(income_median) if pd.notna(income_median) else 0.0
    ext2_mean = float(ext2_mean) if pd.notna(ext2_mean) else 0.0

    # XNA est traité comme manquant ; fréquence calculée sur le seul fit_frame.
    fit_org = fit_raw['ORGANIZATION_TYPE'].astype('string').str.strip()
    apply_org = apply_raw['ORGANIZATION_TYPE'].astype('string').str.strip()
    fit_org = fit_org.replace({'XNA': pd.NA, '': pd.NA})
    apply_org = apply_org.replace({'XNA': pd.NA, '': pd.NA})
    org_counts = fit_org.value_counts(dropna=True)
    fit_org_count = fit_org.map(org_counts).fillna(0.0).astype(float)
    apply_org_count = apply_org.map(org_counts).fillna(0.0).astype(float)

    # Encodage de contrat en catégorie ; les modalités inconnues de validation/test
    # ne créent pas de colonnes nouvelles et sont représentées par des zéros.
    fit_contract = fit_raw['NAME_CONTRACT_TYPE'].astype('string').fillna('__MISSING__')
    apply_contract = apply_raw['NAME_CONTRACT_TYPE'].astype('string').fillna('__MISSING__')

    # Les âges de voiture >= 60 sont invalidés, puis regroupés par décennie.
    fit_car_age = pd.to_numeric(fit_raw['OWN_CAR_AGE'], errors='coerce')
    apply_car_age = pd.to_numeric(apply_raw['OWN_CAR_AGE'], errors='coerce')
    fit_car_age = fit_car_age.where(fit_car_age < 60)
    apply_car_age = apply_car_age.where(apply_car_age < 60)
    fit_car_bin = np.floor(fit_car_age / 10).astype('Int64').astype('string').fillna('__MISSING__')
    apply_car_bin = np.floor(apply_car_age / 10).astype('Int64').astype('string').fillna('__MISSING__')

    fit_categories = pd.DataFrame(
        {'NAME_CONTRACT_TYPE': fit_contract, 'OWN_CAR_AGE_BIN': fit_car_bin},
        index=fit_frame.index,
    )
    apply_categories = pd.DataFrame(
        {'NAME_CONTRACT_TYPE': apply_contract, 'OWN_CAR_AGE_BIN': apply_car_bin},
        index=apply_frame.index,
    )
    fit_ohe = pd.get_dummies(fit_categories, dtype=np.float64)
    apply_ohe = pd.get_dummies(apply_categories, dtype=np.float64)
    apply_ohe = apply_ohe.reindex(columns=fit_ohe.columns, fill_value=0.0)

    fit_numeric = pd.DataFrame(
        {
            'AMT_INCOME_TOTAL': fit_income.fillna(income_median),
            'EXT_SOURCE_2': fit_ext2.fillna(ext2_mean),
            'ORGANIZATION_TYPE_COUNT': fit_org_count,
        },
        index=fit_frame.index,
    )
    apply_numeric = pd.DataFrame(
        {
            'AMT_INCOME_TOTAL': apply_income.fillna(income_median),
            'EXT_SOURCE_2': apply_ext2.fillna(ext2_mean),
            'ORGANIZATION_TYPE_COUNT': apply_org_count,
        },
        index=apply_frame.index,
    )

    # Le scaler est appris seulement après le split, sur fit_numeric uniquement.
    scaler = StandardScaler()
    fit_scaled = pd.DataFrame(
        scaler.fit_transform(fit_numeric),
        columns=[f'NUM__{column}' for column in fit_numeric.columns],
        index=fit_frame.index,
    )
    apply_scaled = pd.DataFrame(
        scaler.transform(apply_numeric),
        columns=fit_scaled.columns,
        index=apply_frame.index,
    )
    fit_features = pd.concat([fit_scaled, fit_ohe], axis=1).astype(np.float32)
    apply_features = pd.concat([apply_scaled, apply_ohe], axis=1).astype(np.float32)
    apply_features = apply_features.reindex(columns=fit_features.columns, fill_value=0.0)
    return fit_features, apply_features


# Séparation stratifiée reproductible ; aucun prétraitement n'est appris avant ce split.
y = train['TARGET'].astype('int8')
train_idx, valid_idx = train_test_split(
    np.arange(len(train)),
    test_size=0.30,
    random_state=SEED,
    stratify=y,
)
train_part = train.iloc[train_idx]
valid_part = train.iloc[valid_idx]
y_train = y.iloc[train_idx]
y_valid = y.iloc[valid_idx]
X_train, X_valid = prepare_baseline_pair(train_part, valid_part)

models = {
    'LogisticRegression': LogisticRegression(
        random_state=SEED,
        max_iter=1500,
        solver='liblinear',
    ),
    'RandomForestClassifier': RandomForestClassifier(
        random_state=SEED,
        max_depth=10,
        n_estimators=250,
        n_jobs=-1,
    ),
}

scores = {}
for model_name, model in models.items():
    model.fit(X_train, y_train)
    train_probability = model.predict_proba(X_train)[:, 1]
    valid_probability = model.predict_proba(X_valid)[:, 1]
    train_auc = roc_auc_score(y_train, train_probability)
    valid_auc = roc_auc_score(y_valid, valid_probability)
    scores[model_name] = {'train_auc': train_auc, 'valid_auc': valid_auc}
    print(f'\n{model_name}')
    print(f'  AUC train : {train_auc:.6f}')
    print(f'  AUC valid : {valid_auc:.6f}')
    gc.collect()

best_model_name = max(scores, key=lambda name: scores[name]['valid_auc'])
print(f"\nModèle retenu pour cette baseline (AUC validation la plus élevée) : {best_model_name}")

# Réentraînement du modèle retenu sur tout le train ; tous les prétraitements sont
# alors ajustés uniquement sur train, puis appliqués à test.
X_full, X_test = prepare_baseline_pair(train, test)
final_model = models[best_model_name]
final_model.fit(X_full, y)
pred = final_model.predict_proba(X_test)[:, 1]

# Section 6.2 [DO NOT CHANGE]
sample_sub['TARGET'] = pred
output_dir = current_dir / "output"
os.makedirs(output_dir, exist_ok=True)
output_file = output_dir / "submission.csv"
sample_sub.to_csv(output_file, index=False)

# Contrôle indépendant du CSV qui vient d'être sauvegardé.
submission_check = pd.read_csv(output_file)
if list(submission_check.columns) != EXPECTED_SAMPLE_COLUMNS:
    raise ValueError('Le CSV de soumission ne contient pas exactement les colonnes attendues.')
if not np.array_equal(submission_check['SK_ID_CURR'].to_numpy(), test['SK_ID_CURR'].to_numpy()):
    raise ValueError('Les IDs du CSV de soumission ne correspondent pas à test.csv dans le même ordre.')
submission_values = submission_check['TARGET'].to_numpy(dtype=float)
if not np.isfinite(submission_values).all():
    raise ValueError('Le CSV de soumission contient des valeurs TARGET NaN ou infinies.')
if ((submission_values < 0.0) | (submission_values > 1.0)).any():
    raise ValueError('Les prédictions TARGET doivent être comprises entre 0 et 1.')
print(f'\nSoumission vérifiée : {output_file}')
print(f'  lignes : {len(submission_check):,}')
print(f'  colonnes : {list(submission_check.columns)}')
print(f'  min / moyenne / max des probabilités : {submission_values.min():.6f} / '
      f'{submission_values.mean():.6f} / {submission_values.max():.6f}')

# Section 6.3 (Génération ZIP pour Honors/Outstanding)
import zipfile
notebook_filename = "tutorial.ipynb"
zip_filename = "tutorial.zip"
notebook_path = current_dir / notebook_filename
zip_output_path = current_dir / zip_filename
if notebook_path.exists():
    with zipfile.ZipFile(zip_output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(notebook_path, arcname=notebook_filename)
    print(f'Archive créée : {zip_output_path}')
else:
    print(f'Archive non créée : {notebook_path} n’existe pas encore.')

del X_train, X_valid, X_full, X_test, train_probability, valid_probability
_ = gc.collect()
