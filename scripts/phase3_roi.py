"""Phase 3: Bayesian prior-shift calibration and transparent retention ROI.

The Madagascar section is an explicitly illustrative transfer stress test. It
uses the US sample's risk ranking only as a distributional proxy; it is not a
locally trained or validated Madagascar churn model.
"""
from __future__ import annotations

from pathlib import Path
import sys
import time

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from lightgbm import LGBMClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "telecom"
TABLE_DIR = ROOT / "outputs" / "tables"
FIGURE_DIR = ROOT / "outputs" / "figures"
RANDOM_STATE = 42
REAL_PRIORS = (0.02, 0.03, 0.04)
WINBACK_RATES = (0.10, 0.20, 0.30)
EBITDA_MARGIN_US = 0.43
ANNUAL_RETENTION_MONTHS = 12
LEVER_COSTS_USD = {
    "Handset Upgrade Offer": 45.0,
    "VIP Care & Network Relief": 9.0,
    "Automated Plan Right-Sizing": 3.0,
}
MADAGASCAR_BASE = 5_000_000  # illustrative scale scenario, not a reported market count
MADAGASCAR_ARPU_PROXIES = {
    "mAccess dashboard proxy (undated; blended ARPU)": 2.17,
    "Airtel Africa Francophone region ARPU (H1 FY2027; regional comparator)": 4.00,
}
MADAGASCAR_EBITDA_MARGIN_ASSUMPTION = 0.44

PALETTE = {
    "navy": "#0F2942",
    "blue": "#0072B2",
    "teal": "#009E73",
    "amber": "#E69F00",
    "coral": "#D55E00",
    "gray": "#7A8793",
    "light": "#E8EEF2",
}


def calibrate_prior_shift(
    probabilities: np.ndarray, pi_sample: float, pi_real: float
) -> np.ndarray:
    """Apply Elkan/Saerens prior-shift correction to sample probabilities."""
    p = np.clip(np.asarray(probabilities, dtype=float), 1e-12, 1 - 1e-12)
    numerator = (pi_real / pi_sample) * p
    denominator = numerator + ((1 - pi_real) / (1 - pi_sample)) * (1 - p)
    return numerator / denominator


def assign_dominant_lever(
    data: pd.DataFrame, thresholds: dict[str, float]
) -> pd.Series:
    """Assign at most one intervention, using train-derived thresholds."""
    handset = (
        (data["eqpdays"] >= thresholds["eqpdays_q75"])
        & (data["rev_Mean"] >= thresholds["rev_median"])
    )
    care = (
        (data["drop_blk_rate"] >= thresholds["drop_blk_rate_q75"])
        | (data["custcare_Mean"] >= thresholds["custcare_q75"])
    )
    plan = (
        (data["overage_share"] >= thresholds["overage_positive_q75"])
        | (data["mou_trend_3v6"] <= thresholds["mou_trend_3v6_q25"])
    )
    lever = pd.Series("No matched lever", index=data.index, dtype="object")
    lever.loc[plan] = "Automated Plan Right-Sizing"
    lever.loc[care] = "VIP Care & Network Relief"
    lever.loc[handset] = "Handset Upgrade Offer"
    return lever


def save_roi_chart(roi: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10.5, 6.5))
    rates_pct = roi["assumed_winback_rate"].to_numpy() * 100
    bars = ax.bar(rates_pct, roi["net_annual_impact_usd_per_100k"], color=PALETTE["blue"], width=5.8)
    ax.axhline(0, color=PALETTE["coral"], linewidth=1.8, linestyle="--", label="Break-even net impact")
    break_even_pct = float(roi["break_even_winback_rate"].iloc[0] * 100)
    ax.axvline(break_even_pct, color=PALETTE["teal"], linewidth=1.5, linestyle=":", label=f"Break-even win-back: {break_even_pct:.1f}%")
    for bar, value in zip(bars, roi["net_annual_impact_usd_per_100k"]):
        y = bar.get_height()
        ax.annotate(
            f"${value:,.0f}",
            (bar.get_x() + bar.get_width() / 2, y),
            xytext=(0, 6 if y >= 0 else -16),
            textcoords="offset points",
            ha="center",
            va="bottom" if y >= 0 else "top",
            fontsize=9,
            color=PALETTE["navy"],
        )
    ax.set_title("Annual net impact at 3% 60-day churn prior", loc="left", pad=16, color=PALETTE["navy"], weight="bold", fontsize=14)
    ax.set_xlabel("Assumed incremental win-back rate", fontsize=11)
    ax.set_xticks(rates_pct, [f"{value:.0f}%" for value in rates_pct])
    ax.set_ylabel("Annual net impact (USD per 100k accounts)", fontsize=11)
    ax.tick_params(axis="both", labelsize=10)
    ax.grid(axis="y", color=PALETTE["light"])
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    fig.text(
        0.02, 0.02,
        "Fixed cohort: matched-lever accounts with EV > 0 at 3% prior / 20% win-back. Campaign costs and 12-month margin are scenario assumptions.",
        fontsize=8, color=PALETTE["gray"],
    )
    fig.subplots_adjust(left=0.17, bottom=0.20, right=0.97, top=0.86)
    fig.savefig(FIGURE_DIR / "fig10_roi_sensitivity_breakeven.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def save_value_risk_chart(matrix: pd.DataFrame) -> None:
    pivot = matrix.pivot(index="value_tier", columns="risk_tier", values="mean_net_ev_usd")
    pivot = pivot.reindex(index=["Low value", "Mid value", "High value"], columns=["Low risk", "Mid risk", "High risk"])
    counts = matrix.pivot(index="value_tier", columns="risk_tier", values="n_accounts")
    counts = counts.reindex(index=pivot.index, columns=pivot.columns)
    annot = np.empty(pivot.shape, dtype=object)
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            val = pivot.iloc[i, j]
            n = counts.iloc[i, j]
            annot[i, j] = "n/a" if pd.isna(val) else f"${val:.2f}\n(n={int(n):,})"
    fig, ax = plt.subplots(figsize=(9, 6.5))
    sns.heatmap(
        pivot,
        annot=annot,
        fmt="",
        cmap="RdYlGn",
        center=0,
        linewidths=1,
        linecolor="white",
        cbar_kws={"label": "Mean net EV (USD/account)"},
        ax=ax,
    )
    ax.set_title("Expected net EV by revenue and risk tier", loc="left", pad=12, color=PALETTE["navy"], weight="bold", fontsize=14)
    ax.set_xlabel("Calibrated risk tier (within held-out test set)")
    ax.set_ylabel("Monthly revenue tier (thresholds from training data)")
    fig.text(
        0.12, 0.015,
        "Cell means include matched-lever accounts before individual EV filtering; only individual accounts with EV > 0 qualify.",
        fontsize=8, color=PALETTE["gray"],
    )
    fig.tight_layout(rect=(0.05, 0.11, 0.95, 0.92))
    fig.savefig(FIGURE_DIR / "fig9_value_risk_matrix.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def save_madagascar_bridge_chart() -> None:
    # Source facts: DataReportal Digital 2027 (late-2026 population rates),
    # and ARTEC's 2024 coverage statement. Denominators are explained below.
    labels = [
        "Internet users\n(individuals / population)",
        "Mobile connections\n(connections / population)",
        "4G population\ncoverage (2024)",
        "3G population\ncoverage (2024)",
    ]
    values = [18.7, 72.9, 80.0, 98.0]
    colors = [PALETTE["coral"], PALETTE["blue"], PALETTE["teal"], PALETTE["teal"]]
    fig, ax = plt.subplots(figsize=(11, 6.2))
    bars = ax.barh(labels, values, color=colors, height=0.58)
    ax.invert_yaxis()
    ax.set_xlim(0, 108)
    ax.set_xlabel("Reported percentage (%)")
    ax.set_title("Madagascar’s connectivity context: access does not equal internet use", loc="left", pad=16, color=PALETTE["navy"], weight="bold")
    ax.grid(axis="x", color=PALETTE["light"])
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    for bar, val in zip(bars, values):
        ax.text(val + 1, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%", va="center", fontsize=10, color=PALETTE["navy"])
    fig.text(
        0.01, 0.01,
        "DataReportal: Oct 2026; mobile connections may include multiple SIMs and are not unique people. ARTEC: 2024 population coverage. Measures have distinct definitions. A $40 4G device was a continental coalition target; Madagascar was not among the six announced pilot countries.",
        fontsize=7.5, color=PALETTE["gray"],
    )
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(FIGURE_DIR / "fig11_madagascar_market_bridge.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    started = time.time()
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="talk")
    plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.dpi": 300})

    sys.path.insert(0, str(ROOT / "scripts"))
    from phase2_modeling import engineer_features, make_preprocessor

    client = pd.read_csv(DATA_DIR / "Client.csv")
    record = pd.read_csv(DATA_DIR / "Record.csv")
    source = record.merge(client, on="Customer_ID", how="inner", validate="one_to_one")
    if source.shape != (100_000, 100):
        raise ValueError(f"Unexpected merged source shape: {source.shape}")

    y = source["churn"].astype(int)
    X = engineer_features(source.drop(columns=["churn", "Customer_ID"]))
    if "Customer_ID" in X or "churn" in X:
        raise ValueError("Customer_ID/target leakage detected in predictors")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.30, random_state=RANDOM_STATE, stratify=y
    )
    pi_sample = float(y_train.mean())

    numeric = X.select_dtypes(include=["number", "bool"]).columns.tolist()
    categorical = [column for column in X.columns if column not in numeric]
    preprocessor = make_preprocessor(numeric, categorical)
    model = LGBMClassifier(
        n_estimators=250,
        max_depth=-1,
        num_leaves=31,
        learning_rate=0.06,
        subsample=0.8,
        subsample_freq=1,
        colsample_bytree=0.8,
        min_child_samples=100,
        reg_lambda=2.0,
        n_jobs=3,
        random_state=RANDOM_STATE,
        importance_type="gain",
        deterministic=True,
        force_col_wise=True,
        verbosity=-1,
    )
    pipeline = __import__("sklearn.pipeline", fromlist=["Pipeline"]).Pipeline(
        [("preprocessor", preprocessor), ("classifier", model)]
    )
    print("Fitting selected LightGBM on the fixed 70% training split; test remains held out.", flush=True)
    pipeline.fit(X_train, y_train)
    p_sample = pipeline.predict_proba(X_test)[:, 1]
    auc = float(roc_auc_score(y_test, p_sample))
    benchmark_path = TABLE_DIR / "model_benchmark.csv"
    benchmark = pd.read_csv(benchmark_path)
    stored_auc = float(benchmark.loc[benchmark["model"] == "LightGBM (Tuned)", "test_roc_auc"].iloc[0])
    stored_top20 = float(benchmark.loc[benchmark["model"] == "LightGBM (Tuned)", "churners_captured_top20_percent"].iloc[0])
    ranking = np.argsort(-p_sample, kind="mergesort")
    n_top20 = int(np.ceil(0.20 * len(y_test)))
    top20_capture = float(y_test.iloc[ranking[:n_top20]].sum() / y_test.sum())
    print(f"Rebuilt champion check: test ROC-AUC={auc:.10f} (stored {stored_auc:.10f}); top-20% capture={top20_capture:.8%} (stored {stored_top20:.8%}).", flush=True)

    # Thresholds come from training data only, maintaining the split boundary.
    positive_overage = X_train.loc[X_train["overage_share"] > 0, "overage_share"]
    thresholds = {
        "eqpdays_q75": float(X_train["eqpdays"].quantile(0.75)),
        "rev_median": float(X_train["rev_Mean"].median()),
        "drop_blk_rate_q75": float(X_train["drop_blk_rate"].quantile(0.75)),
        "custcare_q75": float(X_train["custcare_Mean"].quantile(0.75)),
        "overage_positive_q75": float(positive_overage.quantile(0.75)) if len(positive_overage) else float("inf"),
        "mou_trend_3v6_q25": float(X_train["mou_trend_3v6"].quantile(0.25)),
        "rev_q33": float(X_train["rev_Mean"].quantile(1 / 3)),
        "rev_q67": float(X_train["rev_Mean"].quantile(2 / 3)),
    }
    actions = assign_dominant_lever(X_test, thresholds)
    costs = actions.map(LEVER_COSTS_USD).fillna(0.0).astype(float).to_numpy()
    annual_margin_us = X_test["rev_Mean"].clip(lower=0).to_numpy() * ANNUAL_RETENTION_MONTHS * EBITDA_MARGIN_US

    calibrated = {
        prior: calibrate_prior_shift(p_sample, pi_sample, prior)
        for prior in REAL_PRIORS
    }
    calibration_summary = pd.DataFrame([
        {
            "calibration_method": "Elkan/Saerens prior-shift correction",
            "training_sample_prior": pi_sample,
            "heldout_test_observed_churn_share_diagnostic_only": float(y_test.mean()),
            "target_real_60d_churn_prior": prior,
            "mean_raw_model_probability_test": float(np.mean(p_sample)),
            "mean_calibrated_probability_test": float(np.mean(calibrated[prior])),
            "expected_churners_from_calibrated_probability_test": float(np.sum(calibrated[prior])),
        }
        for prior in REAL_PRIORS
    ])
    calibration_summary.to_csv(TABLE_DIR / "calibration_prior_diagnostics.csv", index=False)
    primary_prior = 0.03
    p_real = calibrated[primary_prior]
    base_winback = 0.20
    ev_base = p_real * base_winback * annual_margin_us - costs
    selected = (actions != "No matched lever").to_numpy() & (ev_base > 0)
    scale_100k = 100_000 / len(X_test)
    cohort_rows = []
    selected_actions = actions.to_numpy()[selected]
    for lever, unit_cost in LEVER_COSTS_USD.items():
        count = int(np.sum(selected_actions == lever))
        cohort_rows.append({
            "lever": lever,
            "unit_cost_usd": unit_cost,
            "selected_accounts_test": count,
            "selected_share_test": count / len(X_test),
            "scaled_accounts_per_100k": int(round(count * scale_100k)),
            "mean_calibrated_60d_churn_risk": float(np.mean(p_real[selected & (actions.to_numpy() == lever)])) if count else np.nan,
        })
    cohort = pd.DataFrame(cohort_rows)
    cohort.to_csv(TABLE_DIR / "roi_target_cohort_by_lever.csv", index=False)

    roi_rows = []
    for prior in REAL_PRIORS:
        prior_probs = calibrated[prior]
        selection_ev = prior_probs * base_winback * annual_margin_us - costs
        selected_prior = (actions != "No matched lever").to_numpy() & (selection_ev > 0)
        base_expected_margin = float(np.sum(prior_probs[selected_prior] * annual_margin_us[selected_prior]))
        for winback in WINBACK_RATES:
            gross_test = float(np.sum(prior_probs[selected_prior] * winback * annual_margin_us[selected_prior]))
            cost_test = float(np.sum(costs[selected_prior]))
            net_test = gross_test - cost_test
            breakeven = cost_test / base_expected_margin if selected_prior.any() and base_expected_margin > 0 else np.nan
            roi_rows.append({
                "scenario": f"{prior:.0%} prior / {winback:.0%} incremental win-back",
                "real_churn_prior_60d": prior,
                "assumed_winback_rate": winback,
                "selection_rule": f"matched lever and EV > 0 at {prior:.0%} prior / 20% win-back",
                "selected_test_accounts": int(selected_prior.sum()),
                "scaled_target_accounts_per_100k": int(round(selected_prior.sum() * scale_100k)),
                "gross_margin_retained_usd_test": gross_test,
                "campaign_cost_usd_test": cost_test,
                "net_annual_impact_usd_test": net_test,
                "roi_percent": (net_test / cost_test * 100) if cost_test else np.nan,
                "break_even_winback_rate": breakeven,
                "gross_margin_retained_usd_per_100k": gross_test * scale_100k,
                "campaign_cost_usd_per_100k": cost_test * scale_100k,
                "net_annual_impact_usd_per_100k": net_test * scale_100k,
            })
    roi = pd.DataFrame(roi_rows)
    roi.to_csv(TABLE_DIR / "roi_simulation.csv", index=False)

    # Value x risk matrix: average EV for matched levers across test cells.
    value_cuts = [-np.inf, thresholds["rev_q33"], thresholds["rev_q67"], np.inf]
    value_tier = pd.cut(X_test["rev_Mean"], value_cuts, labels=["Low value", "Mid value", "High value"], include_lowest=True)
    risk_tier = pd.qcut(pd.Series(p_real, index=X_test.index).rank(method="first"), q=3, labels=["Low risk", "Mid risk", "High risk"])
    matrix_work = pd.DataFrame({
        "value_tier": value_tier.astype(str).to_numpy(),
        "risk_tier": risk_tier.astype(str).to_numpy(),
        "action": actions.to_numpy(),
        "net_ev_usd": ev_base,
    })
    matrix_work = matrix_work[matrix_work["action"] != "No matched lever"]
    matrix = matrix_work.groupby(["value_tier", "risk_tier"], observed=True).agg(
        n_accounts=("net_ev_usd", "size"), mean_net_ev_usd=("net_ev_usd", "mean"),
        median_net_ev_usd=("net_ev_usd", "median"), positive_ev_share=("net_ev_usd", lambda x: float((x > 0).mean()))
    ).reset_index()
    matrix.to_csv(TABLE_DIR / "value_risk_matrix.csv", index=False)

    # Transfer stress test: apply the same EV > 0 targeting rule to the US
    # held-out score distribution, then scale the eligible cohort illustratively.
    # A separate forced-top-risk cohort quantifies the loss if the EV rule is ignored.
    top20_idx = ranking[:n_top20]
    transfer_rows = []
    forced_rows = []
    for prior in REAL_PRIORS:
        pr = calibrated[prior]
        for arpu_label, arpu in MADAGASCAR_ARPU_PROXIES.items():
            value = arpu * ANNUAL_RETENTION_MONTHS * MADAGASCAR_EBITDA_MARGIN_ASSUMPTION
            for winback in WINBACK_RATES:
                scale_mg = MADAGASCAR_BASE / len(X_test)
                ev_local = pr * winback * value - costs
                eligible = (actions != "No matched lever").to_numpy() & (ev_local > 0)
                gross_sample = float(np.sum(pr[eligible] * winback * value))
                cost_sample = float(np.sum(costs[eligible]))
                net_sample = gross_sample - cost_sample
                denominator = float(np.sum(pr[eligible] * value))
                be = cost_sample / denominator if eligible.any() and denominator > 0 else np.nan
                target_scaled = int(round(int(eligible.sum()) * scale_mg))
                transfer_rows.append({
                    "scenario": f"{prior:.0%} prior / {winback:.0%} win-back",
                    "real_churn_prior_60d": prior,
                    "assumed_winback_rate": winback,
                    "subscriber_base_illustration": MADAGASCAR_BASE,
                    "targeting_rule": "matched lever and Madagascar-proxy EV > 0 across held-out US accounts",
                    "selected_test_accounts": int(eligible.sum()),
                    "targeted_accounts_scaled": target_scaled,
                    "monthly_arpu_usd_proxy": arpu,
                    "arpu_proxy_scope": arpu_label,
                    "ebitda_margin_proxy": MADAGASCAR_EBITDA_MARGIN_ASSUMPTION,
                    "retention_value_months": ANNUAL_RETENTION_MONTHS,
                    "gross_margin_retained_usd": gross_sample * scale_mg,
                    "campaign_cost_usd": cost_sample * scale_mg,
                    "net_annual_impact_usd": net_sample * scale_mg,
                    "roi_percent": (net_sample / cost_sample * 100) if cost_sample else np.nan,
                    "break_even_winback_rate": be,
                    "lever_mix": "; ".join(f"{k}={int(np.sum(eligible & (actions.to_numpy() == k)) * scale_mg):,}" for k in LEVER_COSTS_USD),
                })

                # Counterfactual loss if all matched-lever accounts in the US
                # top-20% risk cohort were treated, despite negative local EV.
                forced = np.zeros(len(X_test), dtype=bool)
                forced[top20_idx] = True
                forced &= (actions != "No matched lever").to_numpy()
                forced_gross = float(np.sum(pr[forced] * winback * value))
                forced_cost = float(np.sum(costs[forced]))
                forced_net = forced_gross - forced_cost
                forced_margin_base = float(np.sum(pr[forced] * value))
                forced_rows.append({
                    "scenario": f"{prior:.0%} prior / {winback:.0%} win-back",
                    "real_churn_prior_60d": prior,
                    "assumed_winback_rate": winback,
                    "subscriber_base_illustration": MADAGASCAR_BASE,
                    "targeting_rule": "forced treatment of matched-lever accounts inside top 20% US risk ranking; ignores EV filter",
                    "selected_test_accounts": int(forced.sum()),
                    "targeted_accounts_scaled": int(round(int(forced.sum()) * scale_mg)),
                    "monthly_arpu_usd_proxy": arpu,
                    "arpu_proxy_scope": arpu_label,
                    "ebitda_margin_proxy": MADAGASCAR_EBITDA_MARGIN_ASSUMPTION,
                    "retention_value_months": ANNUAL_RETENTION_MONTHS,
                    "gross_margin_retained_usd": forced_gross * scale_mg,
                    "campaign_cost_usd": forced_cost * scale_mg,
                    "net_annual_impact_usd": forced_net * scale_mg,
                    "roi_percent": (forced_net / forced_cost * 100) if forced_cost else np.nan,
                    "break_even_winback_rate": forced_cost / forced_margin_base if forced_margin_base > 0 else np.nan,
                })
    transfer = pd.DataFrame(transfer_rows)
    transfer.to_csv(TABLE_DIR / "madagascar_transfer_model.csv", index=False)
    pd.DataFrame(forced_rows).to_csv(TABLE_DIR / "madagascar_forced_top20_stress.csv", index=False)

    # Cell-level assumptions support explicit prioritisation of local validation.
    assumptions = pd.DataFrame([
        {"parameter": "US sample churn prior", "value": pi_sample, "unit": "share", "status": "measured on training split"},
        {"parameter": "Madagascar 60-day churn prior", "value": primary_prior, "unit": "share", "status": "planning assumption; sensitivity 2%-4%"},
        {"parameter": "US EBITDA margin", "value": EBITDA_MARGIN_US, "unit": "share", "status": "scenario assumption from user-provided plan"},
        {"parameter": "Madagascar EBITDA margin proxy", "value": MADAGASCAR_EBITDA_MARGIN_ASSUMPTION, "unit": "share", "status": "Airtel Francophone region H1 FY2027; regional comparator, not Madagascar-specific"},
        {"parameter": "Madagascar blended ARPU proxy", "value": 2.17, "unit": "USD per month", "status": "mAccess dashboard proxy; page does not show a reference date"},
        {"parameter": "Airtel Africa Francophone region ARPU proxy", "value": 4.00, "unit": "USD per month", "status": "Airtel Francophone region H1 FY2027; regional comparator, not Madagascar-specific"},
        {"parameter": "Madagascar operator base", "value": MADAGASCAR_BASE, "unit": "subscribers", "status": "illustrative scale assumption, not a national market fact"},
        {"parameter": "Retention value duration", "value": ANNUAL_RETENTION_MONTHS, "unit": "months", "status": "scenario assumption"},
        {"parameter": "Handset upgrade offer cost", "value": LEVER_COSTS_USD["Handset Upgrade Offer"], "unit": "USD per targeted account", "status": "scenario assumption"},
        {"parameter": "VIP care/network relief cost", "value": LEVER_COSTS_USD["VIP Care & Network Relief"], "unit": "USD per targeted account", "status": "scenario assumption"},
        {"parameter": "Plan right-sizing cost", "value": LEVER_COSTS_USD["Automated Plan Right-Sizing"], "unit": "USD per targeted account", "status": "scenario assumption"},
    ])
    assumptions.to_csv(TABLE_DIR / "phase3_assumptions.csv", index=False)

    save_value_risk_chart(matrix)
    save_roi_chart(roi[roi["real_churn_prior_60d"] == primary_prior])
    save_madagascar_bridge_chart()

    print("\nPhase 3 cohort by lever (at 3% prior, 20% win-back):")
    print(cohort.to_string(index=False))
    print("\nROI sensitivity (scaled to 100,000 accounts):")
    print(roi.to_string(index=False))
    print("\nMadagascar EV-qualified transfer sample (3% prior, 20% win-back):")
    print(transfer[(transfer.real_churn_prior_60d == 0.03) & (transfer.assumed_winback_rate == 0.20)].to_string(index=False))
    print("\nMadagascar forced top-20% stress sample (3% prior, 20% win-back):")
    forced = pd.read_csv(TABLE_DIR / "madagascar_forced_top20_stress.csv")
    print(forced[(forced.real_churn_prior_60d == 0.03) & (forced.assumed_winback_rate == 0.20)].to_string(index=False))
    print(f"\nPhase 3 completed in {(time.time() - started) / 60:.1f} minutes.", flush=True)


if __name__ == "__main__":
    main()
