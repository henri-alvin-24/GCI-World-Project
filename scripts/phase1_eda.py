"""Phase 1: data integrity audit and business-driven exploratory analysis."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.special import gammaln
from scipy.stats import chi2, chi2_contingency, mannwhitneyu, norm

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "telecom"
TABLE_DIR = ROOT / "outputs" / "tables"
FIGURE_DIR = ROOT / "outputs" / "figures"
RANDOM_STATE = 42

COLORS = {
    "navy": "#0F2942",
    "blue": "#0072B2",
    "teal": "#009E73",
    "amber": "#E69F00",
    "coral": "#D55E00",
    "gray": "#7A8793",
    "light": "#E8EEF2",
}


def safe_qcut(series: pd.Series, q: int, prefix: str) -> pd.Series:
    """Create quantile labels while tolerating tied values and missing data."""
    valid = series.dropna()
    result = pd.Series(index=series.index, dtype="object")
    if valid.empty:
        return result
    codes = pd.qcut(valid, q=q, labels=False, duplicates="drop")
    n_bins = int(codes.max()) + 1 if codes.notna().any() else 0
    labels = {i: f"{prefix}{i + 1}" for i in range(n_bins)}
    result.loc[valid.index] = codes.map(labels)
    return result


def group_churn(frame: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Summarize sample size, churn count, and churn rate for each group."""
    grouped = frame.dropna(subset=[group_col]).groupby(group_col, observed=True)["churn"]
    summary = grouped.agg(n="size", churners="sum", churn_rate="mean").reset_index()
    return summary


def add_mann_whitney(rows: list[dict], frame: pd.DataFrame, feature: str, note: str) -> None:
    """Append a two-sided Mann-Whitney U test comparing feature by churn status."""
    stay = frame.loc[frame["churn"] == 0, feature].dropna()
    churn = frame.loc[frame["churn"] == 1, feature].dropna()
    if stay.empty or churn.empty:
        return
    test = mannwhitneyu(stay, churn, alternative="two-sided", method="asymptotic")
    pooled = pd.concat([stay, churn], ignore_index=True)
    tie_counts = pooled.value_counts().to_numpy(dtype=float)
    n_stay, n_churn = len(stay), len(churn)
    total = n_stay + n_churn
    tie_term = np.sum(tie_counts**3 - tie_counts)
    variance = n_stay * n_churn / 12 * (
        (total + 1) - tie_term / (total * (total - 1))
    )
    u_distance = abs(float(test.statistic) - n_stay * n_churn / 2)
    z_value = max(0.0, u_distance - 0.5) / np.sqrt(variance)
    log_p_value = float(np.log(2) + norm.logsf(z_value))
    rows.append(
        {
            "test": "Mann-Whitney U",
            "feature_or_grouping": feature,
            "statistic": float(test.statistic),
            "p_value": float(test.pvalue),
            "log10_p_value": log_p_value / np.log(10),
            "p_value_reporting": f"<1e-300 (log10 p={log_p_value / np.log(10):.2f})" if log_p_value < np.log(1e-300) else f"{np.exp(log_p_value):.6e}",
            "n_stay": int(n_stay),
            "n_churn": int(n_churn),
            "stay_mean": float(stay.mean()),
            "churn_mean": float(churn.mean()),
            "stay_median": float(stay.median()),
            "churn_median": float(churn.median()),
            "interpretation_note": note,
        }
    )


def add_chi_square(rows: list[dict], frame: pd.DataFrame, group_col: str, note: str) -> None:
    """Append Pearson chi-square test of independence between group and churn."""
    data = frame.dropna(subset=[group_col, "churn"])
    table = pd.crosstab(data[group_col], data["churn"])
    if table.shape[0] < 2 or table.shape[1] < 2:
        return
    statistic, p_value, dof, _ = chi2_contingency(table)
    log_p_value = float(chi2.logsf(statistic, dof))
    if not np.isfinite(log_p_value):
        # Stable asymptotic expansion for Q(a, x), avoiding an artificial zero.
        a = dof / 2
        x = statistic / 2
        term = 1.0
        series = 1.0
        for k in range(1, 30):
            term *= (a - k) / x
            series += term
            if abs(term) < 1e-16 * abs(series):
                break
        log_p_value = -x + (a - 1) * np.log(x) - gammaln(a) + np.log(series)
    rows.append(
        {
            "test": "Chi-square independence",
            "feature_or_grouping": group_col,
            "statistic": float(statistic),
            "p_value": float(p_value),
            "log10_p_value": log_p_value / np.log(10),
            "p_value_reporting": f"<1e-300 (log10 p={log_p_value / np.log(10):.2f})" if log_p_value < np.log(1e-300) else f"{np.exp(log_p_value):.6e}",
            "degrees_of_freedom": int(dof),
            "n_stay": int(table[0].sum()),
            "n_churn": int(table[1].sum()),
            "stay_median": np.nan,
            "churn_median": np.nan,
            "stay_mean": np.nan,
            "churn_mean": np.nan,
            "interpretation_note": note,
        }
    )


def style_axes(ax: plt.Axes) -> None:
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color=COLORS["light"], linewidth=0.8)
    ax.set_axisbelow(True)


def main() -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="talk")
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.titleweight": "bold",
            "axes.labelcolor": COLORS["navy"],
            "text.color": COLORS["navy"],
            "figure.dpi": 120,
            "savefig.dpi": 300,
        }
    )

    client = pd.read_csv(DATA_DIR / "Client.csv")
    record = pd.read_csv(DATA_DIR / "Record.csv")
    df = record.merge(
        client, on="Customer_ID", how="inner", validate="one_to_one"
    )
    required = {
        "churn", "eqpdays", "attempt_Mean", "drop_blk_Mean", "recv_sms_Mean",
        "iwylis_vce_Mean", "rev_Mean", "mou_Mean", "months", "change_mou",
        "custcare_Mean", "complete_Mean", "ovrrev_Mean", "avg3mou", "avg6mou",
        "avg3rev", "avg6rev",
    }
    missing_required = sorted(required - set(df.columns))
    if missing_required:
        raise KeyError(f"Required Phase 1 columns are missing: {missing_required}")
    raw_df = df.copy()

    df["eqpdays_invalid"] = df["eqpdays"] < 0
    df["is_dormant"] = df["attempt_Mean"] == 0
    df["drop_blk_rate"] = df["drop_blk_Mean"] / (df["attempt_Mean"] + 1.0)
    df["overage_share"] = df["ovrrev_Mean"] / (df["rev_Mean"].clip(lower=0) + 1.0)
    valid_eqp = df.loc[df["eqpdays"].notna() & (df["eqpdays"] >= 0)].copy()
    valid_eqp["eqpdays_quintile"] = safe_qcut(valid_eqp["eqpdays"], 5, "Q")
    df["change_mou_band"] = pd.cut(
        df["change_mou"],
        bins=[-np.inf, -50, 0, 50, np.inf],
        labels=["Large decline (< -50)", "Small decline (-50 to < 0)",
                "Stable (0 to < 50)", "Growth (>= 50)"],
        right=False,
    )
    # Overage share has a large point mass at zero; separate that group, then
    # form quartiles only among positive values to avoid misleading quantiles.
    df["overage_band"] = pd.Series(index=df.index, dtype="object")
    no_overage = df["overage_share"].notna() & (df["overage_share"] <= 0)
    positive_overage = df["overage_share"] > 0
    df.loc[no_overage, "overage_band"] = "No overage (zero)"
    df.loc[positive_overage, "overage_band"] = safe_qcut(
        df.loc[positive_overage, "overage_share"], 4, "Positive Q"
    )
    df["arpu_tier"] = safe_qcut(df["rev_Mean"], 3, "Tier ")

    # Missingness registry for every merged column (exact counts and percentages).
    missingness = pd.DataFrame(
        {
            "column": raw_df.columns,
            "missing_count": raw_df.isna().sum().values,
            "missing_percent": (raw_df.isna().mean().values * 100),
            "dtype": raw_df.dtypes.astype(str).values,
        }
    ).sort_values(["missing_count", "column"], ascending=[False, True])
    missingness.to_csv(TABLE_DIR / "missingness_by_column.csv", index=False)

    churn_counts = df["churn"].value_counts().sort_index()
    dormant_mask = df["is_dormant"]
    active_mask = ~dormant_mask
    summary_rows: list[dict] = []

    def record_metric(metric: str, value: float | int | str, unit: str, definition: str) -> None:
        summary_rows.append(
            {"metric": metric, "value": value, "unit": unit, "definition": definition}
        )

    record_metric("client_source_rows", len(client), "rows", "Rows in Client.csv")
    record_metric("client_source_columns", client.shape[1], "columns", "Columns in Client.csv")
    record_metric("record_source_rows", len(record), "rows", "Rows in Record.csv")
    record_metric("record_source_columns", record.shape[1], "columns", "Columns in Record.csv")
    record_metric("merged_rows", df.shape[0], "rows", "Inner merge on Customer_ID")
    record_metric("merged_columns", 100, "columns", "Merged columns including the shared Customer_ID once")
    record_metric("duplicate_client_ids", int(client["Customer_ID"].duplicated().sum()), "records", "Duplicate IDs in Client.csv")
    record_metric("duplicate_record_ids", int(record["Customer_ID"].duplicated().sum()), "records", "Duplicate IDs in Record.csv")
    record_metric("churn_count_0_stay", int(churn_counts.get(0, 0)), "records", "Rows where churn == 0")
    record_metric("churn_count_1_churn", int(churn_counts.get(1, 0)), "records", "Rows where churn == 1")
    record_metric("stay_share", float((df["churn"] == 0).mean() * 100), "%", "Observed sample share where churn == 0")
    record_metric("churn_share", float((df["churn"] == 1).mean() * 100), "%", "Observed sample share where churn == 1")
    record_metric("negative_eqpdays_count", int((df["eqpdays"] < 0).sum()), "records", "eqpdays < 0; flagged as invalid and excluded from equipment-age buckets")
    record_metric("negative_eqpdays_percent", float((df["eqpdays"] < 0).mean() * 100), "%", "Negative eqpdays divided by merged rows")
    record_metric("eqpdays_missing_count", int(df["eqpdays"].isna().sum()), "records", "Missing equipment-age values")
    record_metric("attempt_zero_count", int(dormant_mask.sum()), "records", "attempt_Mean == 0")
    record_metric("attempt_zero_percent", float(dormant_mask.mean() * 100), "%", "Zero-attempt accounts divided by merged rows")
    record_metric("overage_zero_count", int((df["overage_share"] == 0).sum()), "records", "overage_share == 0; zero-heavy values separated from positive-value quantiles")
    record_metric("overage_positive_count", int((df["overage_share"] > 0).sum()), "records", "Positive overage_share values included in positive-only quartiles")
    record_metric("drop_blk_mean_dormant_mean", float(df.loc[dormant_mask, "drop_blk_Mean"].mean()), "raw metric units", "Mean drop_blk_Mean when attempt_Mean == 0")
    record_metric("drop_blk_mean_active_mean", float(df.loc[active_mask, "drop_blk_Mean"].mean()), "raw metric units", "Mean drop_blk_Mean when attempt_Mean > 0")
    record_metric("drop_blk_mean_dormant_zero_share", float((df.loc[dormant_mask, "drop_blk_Mean"] == 0).mean() * 100), "%", "Share of dormant accounts with drop_blk_Mean == 0")
    record_metric("rev_mean_negative_count", int((df["rev_Mean"] < 0).sum()), "records", "rev_Mean < 0; missing values excluded")
    record_metric("mou_mean_negative_count", int((df["mou_Mean"] < 0).sum()), "records", "mou_Mean < 0; missing values excluded")
    record_metric("months_nonpositive_count", int((df["months"] <= 0).sum()), "records", "months <= 0")
    for column in ["recv_sms_Mean", "iwylis_vce_Mean"]:
        record_metric(f"{column}_zero_count", int((df[column] == 0).sum()), "records", f"Exact zero count in {column}")
        record_metric(f"{column}_zero_percent", float((df[column] == 0).mean() * 100), "%", f"Share of exact zero values in {column}")
        record_metric(f"{column}_variance", float(df[column].var()), "squared units", f"Sample variance in {column}")
    for churn_value, label in [(0, "stay"), (1, "churn")]:
        values = valid_eqp.loc[valid_eqp["churn"] == churn_value, "eqpdays"]
        record_metric(f"eqpdays_valid_mean_{label}", float(values.mean()), "days", f"Mean eqpdays for churn={churn_value}; excludes negative and missing values")
        record_metric(f"eqpdays_valid_median_{label}", float(values.median()), "days", f"Median eqpdays for churn={churn_value}; excludes negative and missing values")
    record_metric("missing_cells_total", int(raw_df.isna().sum().sum()), "cells", "Total missing cells across the 100 original merged source columns")
    record_metric("missing_columns_count", int((raw_df.isna().sum() > 0).sum()), "columns", "Original source columns containing at least one missing value")
    audit_summary = pd.DataFrame(summary_rows)
    audit_summary.to_csv(TABLE_DIR / "eda_audit_summary.csv", index=False)

    # Category summaries and tests used by the four charts.
    eqp_summary = group_churn(valid_eqp, "eqpdays_quintile")
    change_summary = group_churn(df, "change_mou_band")
    overage_summary = group_churn(df, "overage_band")
    arpu_summary = group_churn(df, "arpu_tier")
    for name, table in [
        ("churn_by_eqpdays_quintile.csv", eqp_summary),
        ("churn_by_change_mou_band.csv", change_summary),
        ("churn_by_overage_band.csv", overage_summary),
        ("churn_by_arpu_tier.csv", arpu_summary),
    ]:
        table.to_csv(TABLE_DIR / name, index=False)

    # Care activity and drop/block ratio bands for the second EDA visual.
    care_positive = df.loc[df["custcare_Mean"] > 0, "custcare_Mean"]
    care_median = float(care_positive.median()) if not care_positive.empty else 0.0
    df["care_band"] = np.select(
        [df["custcare_Mean"] == 0, df["custcare_Mean"] <= care_median],
        ["No care contact", "Care contact: lower half"],
        default="Care contact: upper half",
    )
    active = df.loc[df["attempt_Mean"] > 0].copy()
    active["drop_blk_quartile"] = safe_qcut(active["drop_blk_rate"], 4, "Drop-block Q")
    care_summary = group_churn(df, "care_band")
    care_summary = care_summary.rename(columns={"care_band": "group"})
    drop_summary = group_churn(active, "drop_blk_quartile").rename(
        columns={"drop_blk_quartile": "group"}
    )
    service_summary = pd.concat([care_summary, drop_summary], ignore_index=True)
    service_summary.to_csv(TABLE_DIR / "churn_by_care_and_drop_block.csv", index=False)

    # Statistical tests with exact p-values; significance is association, not causality.
    tests: list[dict] = []
    add_mann_whitney(tests, valid_eqp, "eqpdays", "Valid non-negative equipment age; association only.")
    add_mann_whitney(tests, df, "change_mou", "Change in usage; missing values excluded.")
    add_mann_whitney(tests, df, "custcare_Mean", "Customer-care contacts; zero-inflated.")
    add_mann_whitney(tests, active, "drop_blk_rate", "Active accounts only (attempt_Mean > 0); denominator uses attempt_Mean + 1.")
    add_mann_whitney(tests, df, "overage_share", "Defined as ovrrev_Mean / (max(rev_Mean, 0) + 1).")
    add_mann_whitney(tests, df, "rev_Mean", "Revenue per month proxy; missing values excluded.")
    add_chi_square(tests, valid_eqp, "eqpdays_quintile", "Pearson chi-square across non-negative eqpdays quintiles.")
    add_chi_square(tests, df, "change_mou_band", "Pearson chi-square across change_mou bands.")
    add_chi_square(tests, df, "overage_band", "Pearson chi-square: zero-overage group versus positive-overage quartiles.")
    add_chi_square(tests, df, "arpu_tier", "Pearson chi-square across rev_Mean terciles.")
    tests_df = pd.DataFrame(tests)
    tests_df.to_csv(TABLE_DIR / "eda_statistical_tests.csv", index=False)

    # Figure 1: missingness ranked with verified anomaly callout.
    top_missing = missingness.loc[missingness["missing_count"] > 0].head(12).sort_values("missing_percent")
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.barh(top_missing["column"], top_missing["missing_percent"], color=COLORS["blue"])
    ax.set_xlabel("Missing values (% of 100,000 records)")
    ax.set_title("Missingness is concentrated in customer-profile fields", loc="left", pad=18, color=COLORS["navy"])
    for y, value in enumerate(top_missing["missing_percent"]):
        ax.text(value + 0.35, y, f"{value:.2f}%", va="center", fontsize=9, color=COLORS["navy"])
    ax.set_xlim(0, max(1, top_missing["missing_percent"].max() * 1.22))
    style_axes(ax)
    callout = (
        f"Sample: {df.shape[0]:,} records | {int(raw_df.isna().sum().sum()):,} missing cells across 100 source columns\n"
        f"Negative eqpdays: {int((df['eqpdays'] < 0).sum()):,} | Zero attempts: {int(dormant_mask.sum()):,}\n"
        f"Observed churn: {df['churn'].mean() * 100:.2f}% (sampling balance, not a real-world prior)"
    )
    fig.text(0.125, 0.02, callout, fontsize=10, color=COLORS["navy"],
             bbox={"boxstyle": "round,pad=0.6", "facecolor": "#F2F6F8", "edgecolor": COLORS["light"]})
    fig.tight_layout(rect=[0, 0.13, 1, 1])
    fig.savefig(FIGURE_DIR / "fig1_data_audit_missingness.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Figure 2: churn by valid equipment-age quintile, with invalid values isolated.
    fig, ax = plt.subplots(figsize=(11, 7))
    x = np.arange(len(eqp_summary))
    rates = eqp_summary["churn_rate"].to_numpy() * 100
    bars = ax.bar(x, rates, color=COLORS["blue"], width=0.68)
    ax.set_xticks(x, eqp_summary["eqpdays_quintile"].astype(str))
    ax.set_xlabel("Equipment age quintile (valid eqpdays >= 0; Q1 = youngest)")
    ax.set_ylabel("Observed churn rate (%)")
    ax.set_title("Equipment age separates risk, but not monotonically", loc="left", pad=18)
    for bar, n, rate in zip(bars, eqp_summary["n"], rates):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.4,
                f"{rate:.1f}%\nn={n:,}", ha="center", va="bottom", fontsize=9)
    means = valid_eqp.groupby("churn")["eqpdays"].mean()
    mean_stay = float(means.get(0, np.nan))
    mean_churn = float(means.get(1, np.nan))
    fig.text(0.13, 0.01,
             f"Mean equipment age: {mean_stay:.1f} days (stay) vs {mean_churn:.1f} days (churn)"
             f" | Negative values isolated: {int((df['eqpdays'] < 0).sum()):,}",
             ha="left", va="bottom", fontsize=10, color=COLORS["navy"])
    style_axes(ax)
    fig.tight_layout(rect=[0, 0.06, 1, 1])
    fig.savefig(FIGURE_DIR / "fig2_churn_by_equipment_age.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Figure 3: usage trend and service/network friction in two panels.
    fig, axes = plt.subplots(1, 2, figsize=(17, 7))
    for ax, summary, group_col, title, color in [
        (axes[0], change_summary, "change_mou_band", "Usage change", COLORS["teal"]),
        (axes[1], service_summary, "group", "Care contact & active-call drop/block", COLORS["coral"]),
    ]:
        x = np.arange(len(summary))
        values = summary["churn_rate"].to_numpy() * 100
        bars = ax.bar(x, values, color=color, width=0.72)
        ax.set_xticks(x, summary[group_col].astype(str), rotation=30, ha="right", fontsize=9)
        ax.set_ylabel("Observed churn rate (%)")
        ax.set_title(title, loc="left", fontsize=15)
        for bar, n, rate in zip(bars, summary["n"], values):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                    f"{rate:.1f}%\nn={n:,}", ha="center", va="bottom", fontsize=8)
        style_axes(ax)
    fig.suptitle("Usage decline and service friction identify distinct retention signals", x=0.04, ha="left", y=1.03, fontsize=19, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "fig3_churn_by_usage_and_care.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Figure 4: billing shock proxy and revenue tiers; both are observational.
    fig, axes = plt.subplots(1, 2, figsize=(14, 6.5))
    for ax, summary, group_col, title, color in [
        (axes[0], overage_summary, "overage_band", "Zero overage vs. positive-overage quartiles", COLORS["amber"]),
        (axes[1], arpu_summary, "arpu_tier", "Monthly revenue tier", COLORS["blue"]),
    ]:
        x = np.arange(len(summary))
        rates = summary["churn_rate"].to_numpy() * 100
        bars = ax.bar(x, rates, color=color, width=0.68)
        ax.set_xticks(x, summary[group_col].astype(str))
        ax.set_ylabel("Observed churn rate (%)")
        ax.set_title(title, loc="left", fontsize=15)
        ax.tick_params(axis="x", labelrotation=25, labelsize=9)
        for label in ax.get_xticklabels():
            label.set_horizontalalignment("right")
        for bar, n, rate in zip(bars, summary["n"], rates):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.4,
                    f"{rate:.1f}%\nn={n:,}", ha="center", va="bottom", fontsize=9)
        style_axes(ax)
    fig.suptitle("Billing pressure and customer value should be evaluated together", x=0.04, ha="left", y=1.03, fontsize=18, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "fig4_churn_by_overage_and_value.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    print("Phase 1 data audit summary:")
    print(audit_summary.to_string(index=False, formatters={"value": lambda x: f"{x:,.6g}" if isinstance(x, (int, float, np.integer, np.floating)) else str(x)}))
    print("\nTop missingness by column:")
    print(missingness.head(12).to_string(index=False, formatters={"missing_percent": "{:.4f}".format}))
    print("\nBusiness-group churn summaries:")
    churn_rate_formatter = {"churn_rate": "{:.4%}".format}
    for name, table in [("eqpdays quintiles", eqp_summary), ("change_mou bands", change_summary),
                        ("overage bands", overage_summary), ("ARPU tiers", arpu_summary),
                        ("care/drop-block", service_summary)]:
        print(f"\n{name}:")
        print(table.to_string(index=False, formatters=churn_rate_formatter))
    print("\nStatistical tests (p-values):")
    print(tests_df[["test", "feature_or_grouping", "statistic", "p_value_reporting",
                    "n_stay", "n_churn", "stay_mean", "churn_mean",
                    "stay_median", "churn_median", "interpretation_note"]].to_string(
        index=False, formatters={"statistic": "{:.6g}".format,
                                 "stay_mean": "{:.4f}".format,
                                 "churn_mean": "{:.4f}".format,
                                 "stay_median": "{:.4f}".format,
                                 "churn_median": "{:.4f}".format}
    ))
    print("\nSaved 4 figures at 300 DPI and audit/statistical tables under outputs/.")


if __name__ == "__main__":
    main()
