"""Phase 2: leakage-aware feature engineering and model benchmarking."""
from __future__ import annotations

from pathlib import Path
import sys
import time

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import (
    RandomizedSearchCV,
    StratifiedKFold,
    cross_validate,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "telecom"
TABLE_DIR = ROOT / "outputs" / "tables"
FIGURE_DIR = ROOT / "outputs" / "figures"
RANDOM_STATE = 42

PALETTE = {
    "navy": "#0F2942",
    "blue": "#0072B2",
    "teal": "#009E73",
    "amber": "#E69F00",
    "coral": "#D55E00",
    "gray": "#7A8793",
    "light": "#E8EEF2",
}
PROFILE_COLUMNS = [
    "prizm_social_one", "area", "dualband", "refurb_new", "hnd_price",
    "hnd_webcap", "truck", "rv", "ownrent", "lor", "dwlltype", "marital",
    "adults", "infobase", "income", "numbcars", "HHstatin", "dwllsize",
    "forgntvl", "ethnic", "kid0_2", "kid3_5", "kid6_10", "kid11_15",
    "kid16_17", "creditcd",
]


def engineer_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Create only deterministic features derived from observation-period inputs."""
    data = frame.copy()
    data["eqpdays_invalid_flag"] = (data["eqpdays"] < 0).astype(int)
    data["eqpdays_clipped"] = data["eqpdays"].clip(lower=0)
    data["is_dormant"] = (data["attempt_Mean"] == 0).astype(int)
    data["drop_blk_rate"] = data["drop_blk_Mean"] / (data["attempt_Mean"] + 1.0)
    data["completion_rate"] = data["complete_Mean"] / (data["attempt_Mean"] + 1.0)
    data["overage_share"] = data["ovrrev_Mean"] / (data["rev_Mean"].clip(lower=0) + 1.0)
    data["mou_trend_3v6"] = (data["avg3mou"] - data["avg6mou"]) / (data["avg6mou"] + 1.0)
    data["rev_trend_3v6"] = (data["avg3rev"] - data["avg6rev"]) / (data["avg6rev"] + 1.0)
    data["mou_trend_cur_vs_3"] = (data["mou_Mean"] - data["avg3mou"]) / (data["avg3mou"] + 1.0)
    data["avg_cc_duration"] = data["cc_mou_Mean"] / (data["custcare_Mean"] + 0.01)
    data["eqp_tenure_ratio"] = data["eqpdays_clipped"] / (data["months"] * 30.4 + 1.0)
    data["rev_per_mou"] = data["rev_Mean"].clip(lower=0) / (data["mou_Mean"] + 1.0)
    profile_columns = [column for column in PROFILE_COLUMNS if column in data.columns]
    data["missing_profile_count"] = data[profile_columns].isna().sum(axis=1)
    data = data.replace([np.inf, -np.inf], np.nan)
    return data


def make_preprocessor(numeric_columns: list[str], categorical_columns: list[str]) -> ColumnTransformer:
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median", add_indicator=True)),
            ("scale", StandardScaler(with_mean=False)),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="constant", fill_value="Missing")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=True)),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("numeric", numeric_pipeline, numeric_columns),
            ("categorical", categorical_pipeline, categorical_columns),
        ],
        remainder="drop",
        sparse_threshold=0.3,
        verbose_feature_names_out=True,
    )


def make_pipeline(preprocessor: ColumnTransformer, classifier) -> Pipeline:
    return Pipeline(
        steps=[("preprocessor", preprocessor), ("classifier", classifier)]
    )


def style_axis(ax: plt.Axes) -> None:
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color=PALETTE["light"], linewidth=0.8)
    ax.set_axisbelow(True)


def main() -> None:
    start = time.time()
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="talk")
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.titleweight": "bold",
            "axes.labelcolor": PALETTE["navy"],
            "text.color": PALETTE["navy"],
            "figure.dpi": 120,
            "savefig.dpi": 300,
        }
    )

    client = pd.read_csv(DATA_DIR / "Client.csv")
    record = pd.read_csv(DATA_DIR / "Record.csv")
    source = record.merge(
        client, on="Customer_ID", how="inner", validate="one_to_one"
    )
    if source.shape != (100_000, 100):
        raise ValueError(f"Unexpected source shape: {source.shape}")
    target = source["churn"].astype(int)
    features = engineer_features(source.drop(columns=["churn"]))
    if "Customer_ID" in features:
        features = features.drop(columns=["Customer_ID"])
    if len(features) != len(target):
        raise ValueError("Feature/target row mismatch")
    if "churn" in features.columns:
        raise ValueError("Target leakage: churn is present in features")

    numeric_columns = features.select_dtypes(include=["number", "bool"]).columns.tolist()
    categorical_columns = [
        column for column in features.columns if column not in numeric_columns
    ]

    X_train, X_test, y_train, y_test = train_test_split(
        features,
        target,
        test_size=0.30,
        random_state=RANDOM_STATE,
        stratify=target,
    )
    if "Customer_ID" in X_train.columns or "Customer_ID" in X_test.columns:
        raise ValueError("Customer_ID must not be used as a predictor")
    print(
        f"Train/test split: train={X_train.shape}, test={X_test.shape}; "
        f"train churn={y_train.mean():.4%}, test churn={y_test.mean():.4%}",
        flush=True,
    )
    print(
        f"Predictors={X_train.shape[1]} (numeric={len(numeric_columns)}, "
        f"categorical={len(categorical_columns)}); target and Customer_ID excluded.",
        flush=True,
    )

    # Inspect pairwise collinearity among raw numeric inputs. L2 regularization
    # is retained for Logistic Regression; no predictor is dropped at this stage.
    raw_numeric = source.drop(columns=["churn", "Customer_ID"]).select_dtypes(
        include=["number", "bool"]
    )
    corr = raw_numeric.corr(method="pearson").abs()
    upper = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))
    pairs = [
        {"feature_1": column, "feature_2": row, "abs_pearson_r": float(upper.loc[row, column])}
        for column in upper.columns
        for row in upper.index
        if pd.notna(upper.loc[row, column]) and upper.loc[row, column] >= 0.95
    ]
    pd.DataFrame(pairs, columns=["feature_1", "feature_2", "abs_pearson_r"]).sort_values(
        "abs_pearson_r", ascending=False
    ).to_csv(TABLE_DIR / "numeric_high_correlation_pairs.csv", index=False)
    print(
        f"Raw numeric pairs with |Pearson r| >= 0.95: {len(pairs)}; "
        "no raw columns pruned; L2 regularization is used for the linear benchmark.",
        flush=True,
    )

    preprocessor = make_preprocessor(numeric_columns, categorical_columns)
    cv5 = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    cv3 = StratifiedKFold(n_splits=3, shuffle=True, random_state=RANDOM_STATE)

    models: dict[str, Pipeline | DummyClassifier] = {
        "Dummy Baseline": DummyClassifier(strategy="most_frequent"),
        "Logistic Regression": make_pipeline(
            preprocessor,
            LogisticRegression(
                alpha=2.0, l1_ratio=0.0, solver="newton-cd", max_iter=200,
                random_state=RANDOM_STATE,
            ),
        ),
        "Random Forest": make_pipeline(
            preprocessor,
            RandomForestClassifier(
                n_estimators=220, max_depth=18, min_samples_leaf=20,
                max_features="sqrt", n_jobs=3, random_state=RANDOM_STATE,
                class_weight=None,
            ),
        ),
    }

    xgb = XGBClassifier(
        n_estimators=300, max_depth=4, learning_rate=0.05,
        subsample=0.8, colsample_bytree=0.8, min_child_weight=10,
        reg_lambda=2.0, tree_method="hist", eval_metric="logloss",
        n_jobs=3, random_state=RANDOM_STATE, verbosity=0,
    )
    xgb_pipeline = make_pipeline(preprocessor, xgb)
    xgb_search = RandomizedSearchCV(
        xgb_pipeline,
        param_distributions={
            "classifier__n_estimators": [250, 350],
            "classifier__max_depth": [3, 5],
            "classifier__learning_rate": [0.03, 0.06],
        },
        n_iter=3,
        scoring="roc_auc",
        cv=cv3,
        random_state=RANDOM_STATE,
        n_jobs=1,
        refit=True,
        verbose=0,
        return_train_score=False,
    )
    print("Tuning XGBoost on training data only (3-fold stratified CV; 3 sampled settings)...", flush=True)
    xgb_search.fit(X_train, y_train)
    models["XGBoost (Tuned)"] = xgb_search.best_estimator_
    pd.DataFrame(xgb_search.cv_results_).to_csv(
        TABLE_DIR / "xgboost_search_results.csv", index=False
    )
    print(f"XGBoost selected training-CV parameters: {xgb_search.best_params_}", flush=True)

    lgbm = LGBMClassifier(
        n_estimators=300, max_depth=-1, num_leaves=31, learning_rate=0.05,
        subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
        min_child_samples=100, reg_lambda=2.0, n_jobs=3,
        random_state=RANDOM_STATE, importance_type="gain",
        deterministic=True, force_col_wise=True, verbosity=-1,
    )
    lgbm_pipeline = make_pipeline(preprocessor, lgbm)
    lgbm_search = RandomizedSearchCV(
        lgbm_pipeline,
        param_distributions={
            "classifier__n_estimators": [250, 350],
            "classifier__num_leaves": [15, 31],
            "classifier__learning_rate": [0.03, 0.06],
        },
        n_iter=3,
        scoring="roc_auc",
        cv=cv3,
        random_state=RANDOM_STATE,
        n_jobs=1,
        refit=True,
        verbose=0,
        return_train_score=False,
    )
    print("Tuning LightGBM on training data only (3-fold stratified CV; 3 sampled settings)...", flush=True)
    lgbm_search.fit(X_train, y_train)
    models["LightGBM (Tuned)"] = lgbm_search.best_estimator_
    pd.DataFrame(lgbm_search.cv_results_).to_csv(
        TABLE_DIR / "lightgbm_search_results.csv", index=False
    )
    print(f"LightGBM selected training-CV parameters: {lgbm_search.best_params_}", flush=True)

    cv_scores: dict[str, dict] = {}
    for name, estimator in models.items():
        print(f"Five-fold ROC-AUC CV: {name} ...", flush=True)
        scores = cross_validate(
            estimator,
            X_train,
            y_train,
            cv=cv5,
            scoring="roc_auc",
            return_train_score=False,
            n_jobs=1,
            error_score="raise",
        )["test_score"]
        cv_scores[name] = {
            "cv_roc_auc_mean": float(np.mean(scores)),
            "cv_roc_auc_std": float(np.std(scores, ddof=1)),
            "cv_fold_scores": ";".join(f"{value:.8f}" for value in scores),
        }
        print(
            f"  mean={np.mean(scores):.6f}, std={np.std(scores, ddof=1):.6f}; "
            f"folds={[round(float(value), 6) for value in scores]}",
            flush=True,
        )

    fitted: dict[str, object] = {}
    benchmark_rows: list[dict] = []
    probability_by_model: dict[str, np.ndarray] = {}
    for name, estimator in models.items():
        print(f"Fit/evaluate held-out test: {name} ...", flush=True)
        if name not in {"XGBoost (Tuned)", "LightGBM (Tuned)"}:
            estimator.fit(X_train, y_train)
        fitted[name] = estimator
        probabilities = estimator.predict_proba(X_test)[:, 1]
        probability_by_model[name] = probabilities
        predictions = (probabilities >= 0.5).astype(int)
        ranking = np.argsort(-probabilities, kind="mergesort")
        n_top10 = int(np.ceil(0.10 * len(y_test)))
        n_top20 = int(np.ceil(0.20 * len(y_test)))
        total_churners = int(y_test.sum())
        test_churn_rate = float(y_test.mean())
        if name == "Dummy Baseline":
            # All dummy scores are tied, so a row-order ranking is meaningless.
            # Use expected churn counts under random targeting instead.
            top10_churners = float(n_top10 * test_churn_rate)
            top20_churners = float(n_top20 * test_churn_rate)
            precision_top10 = test_churn_rate
            precision_top20 = test_churn_rate
        else:
            top10_churners = int(y_test.iloc[ranking[:n_top10]].sum())
            top20_churners = int(y_test.iloc[ranking[:n_top20]].sum())
            precision_top10 = float(y_test.iloc[ranking[:n_top10]].mean())
            precision_top20 = float(y_test.iloc[ranking[:n_top20]].mean())
        benchmark_rows.append(
            {
                "model": name,
                **cv_scores[name],
                "test_n": int(len(y_test)),
                "test_roc_auc": float(roc_auc_score(y_test, probabilities)),
                "test_accuracy_at_0_5": float(accuracy_score(y_test, predictions)),
                "test_precision_at_0_5": float(precision_score(y_test, predictions, zero_division=0)),
                "test_recall_at_0_5": float(recall_score(y_test, predictions, zero_division=0)),
                "test_f1_at_0_5": float(f1_score(y_test, predictions, zero_division=0)),
                "precision_at_top10_percent": precision_top10,
                "precision_at_top20_percent": precision_top20,
                "churners_captured_top20_percent": float(top20_churners / total_churners),
                "top10_count": n_top10,
                "top20_count": n_top20,
                "top10_churners": top10_churners,
                "top20_churners": top20_churners,
                "total_test_churners": total_churners,
            }
        )

    benchmark = pd.DataFrame(benchmark_rows).sort_values(
        "cv_roc_auc_mean", ascending=False
    )
    benchmark.to_csv(TABLE_DIR / "model_benchmark.csv", index=False)
    champion_name = str(benchmark.iloc[0]["model"])
    champion = fitted[champion_name]
    champion_probabilities = probability_by_model[champion_name]
    print(f"\nChampion selected by training five-fold CV ROC-AUC: {champion_name}", flush=True)
    print(benchmark.to_string(index=False), flush=True)

    # Test-set decile lift: decile 1 is highest predicted risk.
    test_scores = pd.DataFrame(
        {"probability": champion_probabilities, "churn": y_test.to_numpy()}
    )
    test_scores["risk_order"] = test_scores["probability"].rank(
        method="first", ascending=False
    ).astype(int)
    test_scores["risk_decile"] = pd.qcut(
        test_scores["risk_order"], q=10,
        labels=[f"Decile {i}" for i in range(1, 11)],
    )
    deciles = (
        test_scores.groupby("risk_decile", observed=True)
        .agg(n=("churn", "size"), churners=("churn", "sum"),
             mean_predicted_risk=("probability", "mean"), observed_churn_rate=("churn", "mean"))
        .reset_index()
    )
    deciles["cumulative_churn_capture"] = deciles["churners"].cumsum() / int(y_test.sum())
    deciles.to_csv(TABLE_DIR / "decile_lift.csv", index=False)

    # Figure 5: train-only CV vs held-out test ROC-AUC, plus test recall.
    plot_data = benchmark.sort_values("cv_roc_auc_mean", ascending=True).reset_index(drop=True)
    y_positions = np.arange(len(plot_data))
    height = 0.24
    fig, ax = plt.subplots(figsize=(12, 7.5))
    ax.barh(y_positions - height, plot_data["cv_roc_auc_mean"], height,
            color=PALETTE["navy"], label="5-fold CV ROC-AUC (train)")
    ax.barh(y_positions, plot_data["test_roc_auc"], height,
            color=PALETTE["blue"], label="Test ROC-AUC")
    ax.barh(y_positions + height, plot_data["test_recall_at_0_5"], height,
            color=PALETTE["amber"], label="Test recall at 0.50 threshold")
    ax.set_yticks(y_positions, plot_data["model"])
    ax.set_xlim(0.35, 1.0)
    ax.set_xlabel("Score")
    ax.set_title("Risk ranking separates models; held-out test stays untouched", loc="left", pad=18)
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    ax.grid(axis="x", color=PALETTE["light"])
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "fig5_model_comparison.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Figure 6: risk decile churn rate and cumulative capture.
    fig, ax1 = plt.subplots(figsize=(11, 7))
    x = np.arange(1, 11)
    bars = ax1.bar(x, deciles["observed_churn_rate"] * 100,
                    color=PALETTE["blue"], width=0.66, label="Observed churn rate")
    ax1.set_xlabel("Predicted-risk decile (1 = highest risk)")
    ax1.set_ylabel("Observed churn rate (%)")
    ax1.set_xticks(x)
    ax2 = ax1.twinx()
    ax2.plot(x, deciles["cumulative_churn_capture"] * 100,
             color=PALETTE["coral"], marker="o", linewidth=2.5,
             label="Cumulative churn captured")
    ax2.set_ylabel("Cumulative churn captured (%)", color=PALETTE["coral"])
    ax2.set_ylim(0, 105)
    for bar, count in zip(bars, deciles["n"]):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                 f"n={count:,}", ha="center", va="bottom", fontsize=8)
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    top20_capture = float(
        benchmark.loc[
            benchmark["model"] == champion_name,
            "churners_captured_top20_percent",
        ].iloc[0]
    )
    fig.suptitle(
        f"Highest-risk 20% captures {top20_capture:.1%} of test churners",
        x=0.08, y=0.98, ha="left", fontsize=16, fontweight="bold",
        color=PALETTE["navy"],
    )
    fig.legend(
        lines1 + lines2, labels1 + labels2, frameon=False,
        loc="upper center", bbox_to_anchor=(0.70, 0.91),
        ncol=2, fontsize=9,
    )
    style_axis(ax1)
    ax2.spines[["top"]].set_visible(False)
    fig.tight_layout(rect=(0, 0, 1, 0.83))
    fig.savefig(FIGURE_DIR / "fig6_decile_lift_chart.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Figure 8: threshold-0.50 confusion matrix, with counts and operational labels.
    champion_predictions = (champion_probabilities >= 0.5).astype(int)
    cm = confusion_matrix(y_test, champion_predictions, labels=[0, 1])
    fig, ax = plt.subplots(figsize=(8.5, 7))
    sns.heatmap(cm, annot=True, fmt=",d", cmap="Blues", cbar=False,
                linewidths=1, linecolor="white", ax=ax,
                annot_kws={"fontsize": 16, "fontweight": "bold"})
    ax.set_xticklabels(["Predicted stay", "Predicted churn"])
    ax.set_yticklabels(["Actual stay", "Actual churn"], rotation=0)
    ax.set_xlabel("Predicted label (threshold = 0.50)")
    ax.set_ylabel("Observed label")
    ax.set_title(f"{champion_name}: held-out test confusion matrix", loc="left", pad=18)
    ax.text(0.02, -0.17,
            f"False negatives (missed churners): {cm[1, 0]:,} | False positives (unnecessary offers): {cm[0, 1]:,}"
            "\nThreshold-based counts reflect the artificially balanced test sample; campaign decisions should use ranked risk and calibrated economics.",
            transform=ax.transAxes, fontsize=9, ha="left", va="top", color=PALETTE["navy"])
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "fig8_confusion_matrix_champion.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Model gain (tree importance) aggregated back to the original feature;
    # paired with permutation AUC-drop on a stratified 5,000-row test sample.
    fitted_preprocessor = champion.named_steps["preprocessor"]
    fitted_classifier = champion.named_steps["classifier"]
    transformed_names = fitted_preprocessor.get_feature_names_out()
    if hasattr(fitted_classifier, "feature_importances_"):
        raw_importance = np.asarray(fitted_classifier.feature_importances_, dtype=float)
    elif hasattr(fitted_classifier, "coef_"):
        raw_importance = np.abs(np.asarray(fitted_classifier.coef_).ravel())
    else:
        raw_importance = np.zeros(len(transformed_names), dtype=float)
    if len(raw_importance) != len(transformed_names):
        raise ValueError("Model importance length does not match transformed feature names")

    def root_feature(transformed_name: str) -> str:
        name = transformed_name.split("__", 1)[-1]
        if name.startswith("missingindicator_"):
            name = name[len("missingindicator_"):]
        candidates = sorted(X_train.columns, key=len, reverse=True)
        for feature in candidates:
            if name == feature or name.startswith(feature + "_") or name.startswith(feature + "="):
                return feature
        return name

    gain_table = pd.DataFrame(
        {"transformed_feature": transformed_names,
         "feature": [root_feature(str(name)) for name in transformed_names],
         "model_gain": raw_importance}
    ).groupby("feature", as_index=False)["model_gain"].sum().sort_values(
        "model_gain", ascending=False
    )
    top_features = gain_table.head(20)["feature"].tolist()

    X_perm, _, y_perm, _ = train_test_split(
        X_test, y_test, train_size=5_000, stratify=y_test,
        random_state=RANDOM_STATE,
    )
    rng = np.random.default_rng(RANDOM_STATE)
    baseline_auc = roc_auc_score(y_perm, champion.predict_proba(X_perm)[:, 1])
    permutation_rows: list[dict] = []
    print("Permutation importance on stratified 5,000-row test sample (top 20 gain features)...", flush=True)
    for feature in top_features:
        drops = []
        for _ in range(2):
            permuted = X_perm.copy()
            permuted[feature] = rng.permutation(permuted[feature].to_numpy())
            auc = roc_auc_score(y_perm, champion.predict_proba(permuted)[:, 1])
            drops.append(baseline_auc - auc)
        permutation_rows.append(
            {"feature": feature, "permutation_auc_drop_mean": float(np.mean(drops)),
             "permutation_auc_drop_std": float(np.std(drops, ddof=1))}
        )
    importance = gain_table.merge(pd.DataFrame(permutation_rows), on="feature", how="left")
    importance.to_csv(TABLE_DIR / "feature_importance_champion.csv", index=False)

    # Figure 7: scaled model gain and permutation AUC drop for actionable drivers.
    shown = importance.head(15).copy().sort_values("model_gain", ascending=True)
    gain_max = max(float(shown["model_gain"].max()), 1e-12)
    perm_values = shown["permutation_auc_drop_mean"].fillna(0).clip(lower=0)
    perm_max = max(float(perm_values.max()), 1e-12)
    fig, ax = plt.subplots(figsize=(12, 8))
    yy = np.arange(len(shown))
    bar_h = 0.36
    ax.barh(yy - bar_h/2, shown["model_gain"] / gain_max, height=bar_h,
            color=PALETTE["blue"], label="Model gain / importance (scaled)")
    ax.barh(yy + bar_h/2, perm_values / perm_max, height=bar_h,
            color=PALETTE["amber"], label="Permutation AUC drop (scaled)")
    ax.set_yticks(yy, shown["feature"])
    ax.set_xlim(0, 1.08)
    ax.set_xlabel("Relative importance (each series scaled to its maximum)")
    ax.set_title(f"{champion_name}: stable drivers merit business review", loc="left", pad=18)
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", color=PALETTE["light"])
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "fig7_feature_importance_shap.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    print("\nDecile lift:")
    print(deciles.to_string(index=False))
    print("\nTop 10 aggregated drivers:")
    print(importance.head(10).to_string(index=False))
    print(f"\nChampion top-20% precision: {benchmark.loc[benchmark.model == champion_name, 'precision_at_top20_percent'].iloc[0]:.6f}")
    print(f"Champion churners captured in top 20%: {benchmark.loc[benchmark.model == champion_name, 'churners_captured_top20_percent'].iloc[0]:.6%}")
    print(f"Phase 2 completed in {(time.time() - start) / 60:.1f} minutes.", flush=True)


if __name__ == "__main__":
    main()
