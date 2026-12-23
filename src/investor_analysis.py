"""Investor-screening analysis for the U.S. wind turbine register.

The analysis is historical screening evidence through installation year 2021.
It is not a valuation model: the supplied data contain no generation, price,
CAPEX, OPEX, financing, or tax-credit fields.

Every metric uses its own eligible population from
``data/processed/turbines_analysis.csv``. Known-capacity sums are always
reported with capacity coverage. The supplied complete-case subset is used
only as a sensitivity comparison.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REFERENCE_YEAR = 2021
RECENT_START = 2017
STATE_MIN_TURBINES = 500


def project_root() -> Path:
    here = Path(__file__).resolve()
    for candidate in [here.parent.parent, Path.cwd().resolve(), Path.cwd().resolve().parent]:
        if (candidate / "data" / "processed").exists():
            return candidate
    raise FileNotFoundError("Could not locate data/processed.")


def hhi(counts: pd.Series) -> float:
    """Herfindahl-Hirschman Index on the 0-10,000 scale."""
    counts = counts[counts > 0]
    if counts.empty:
        return np.nan
    shares = counts / counts.sum()
    return float((shares**2).sum() * 10_000)


def pct(numerator: float, denominator: float) -> float:
    return float(numerator / denominator * 100) if denominator else np.nan


def annual_deployment(df: pd.DataFrame) -> pd.DataFrame:
    eligible = df[df["eligible_deployment_count"]].copy()
    annual = eligible.groupby("p_year").agg(
        turbine_count=("case_id", "count"),
        known_capacity_mw=("capacity_mw", "sum"),
        capacity_coverage_pct=("t_cap", lambda x: x.notna().mean() * 100),
        manufacturer_coverage_pct=("t_manu", lambda x: x.notna().mean() * 100),
        mean_turbine_capacity_kw=("t_cap", "mean"),
        median_turbine_capacity_kw=("t_cap", "median"),
        median_hub_height_m=("t_hh", "median"),
        median_rotor_diameter_m=("t_rd", "median"),
        retrofitted_turbines=("is_retrofitted", "sum"),
    ).reset_index()
    annual["cumulative_turbines"] = annual["turbine_count"].cumsum()
    annual["cumulative_known_capacity_mw"] = annual["known_capacity_mw"].cumsum()
    return annual


def state_screen(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    total_known_mw = df["capacity_mw"].sum(skipna=True)
    for state, group in df.groupby("t_state"):
        known_year = group[group["p_year"].notna()]
        known_manufacturer = group[group["eligible_manufacturer"]]
        manufacturer_counts = known_manufacturer["manufacturer_family_name_based"].value_counts()
        top_manufacturer = manufacturer_counts.index[0] if len(manufacturer_counts) else pd.NA
        top_share = pct(manufacturer_counts.iloc[0], manufacturer_counts.sum()) if len(manufacturer_counts) else np.nan
        old15 = group[group["asset_age_at_2021"] >= 15]
        rows.append({
            "state": state,
            "turbine_count": len(group),
            "share_of_turbines_pct": pct(len(group), len(df)),
            "known_capacity_mw": group["capacity_mw"].sum(skipna=True),
            "share_of_known_capacity_pct": pct(group["capacity_mw"].sum(skipna=True), total_known_mw),
            "capacity_coverage_pct": group["t_cap"].notna().mean() * 100,
            "mean_turbine_capacity_kw": group["t_cap"].mean(),
            "median_installation_year": known_year["p_year"].median(),
            "median_age_at_2021": known_year["asset_age_at_2021"].median(),
            "recent_2017_2021_count": int(known_year["p_year"].between(RECENT_START, REFERENCE_YEAR).sum()),
            "recent_2017_2021_share_pct": known_year["p_year"].between(RECENT_START, REFERENCE_YEAR).mean() * 100,
            "age_15_plus_count": int((group["asset_age_at_2021"] >= 15).sum()),
            "age_20_plus_count": int((group["asset_age_at_2021"] >= 20).sum()),
            "age_20_plus_share_known_year_pct": (known_year["asset_age_at_2021"] >= 20).mean() * 100,
            "old_small_15_plus_le_1000kw_count": int(((group["asset_age_at_2021"] >= 15) & (group["t_cap"] <= 1000)).sum()),
            "old15_not_retrofitted_share_pct": (~old15["is_retrofitted"]).mean() * 100 if len(old15) else 0.0,
            "retrofitted_share_pct": group["is_retrofitted"].mean() * 100,
            "manufacturer_hhi_count": hhi(manufacturer_counts),
            "top_manufacturer_family": top_manufacturer,
            "top_manufacturer_share_known_pct": top_share,
            "eia_matched_share_pct": (group["eia_match_status"] == "matched").mean() * 100,
            "distinct_eia_ids": int(group["eia_id"].nunique(dropna=True)),
            "distinct_project_names": int(group["p_name"].nunique(dropna=True)),
        })
    states = pd.DataFrame(rows)

    # Transparent percentile screens among states with at least 500 turbines.
    scored = states["turbine_count"] >= STATE_MIN_TURBINES
    subset = states.loc[scored].copy()

    def percentile(column: str, ascending: bool = True) -> pd.Series:
        return subset[column].rank(pct=True, ascending=ascending) * 100

    subset["scale_percentile"] = percentile("known_capacity_mw")
    subset["momentum_percentile"] = (
        0.5 * percentile("recent_2017_2021_count")
        + 0.5 * percentile("recent_2017_2021_share_pct")
    )
    subset["manufacturer_diversification_percentile"] = percentile("manufacturer_hhi_count", ascending=False)
    subset["data_quality_percentile"] = (
        0.5 * percentile("capacity_coverage_pct")
        + 0.5 * percentile("eia_matched_share_pct")
    )
    subset["deployment_strength_score"] = (
        0.35 * subset["scale_percentile"]
        + 0.35 * subset["momentum_percentile"]
        + 0.15 * subset["manufacturer_diversification_percentile"]
        + 0.15 * subset["data_quality_percentile"]
    )
    subset["repowering_exposure_score"] = (
        0.40 * percentile("age_15_plus_count")
        + 0.30 * percentile("age_20_plus_share_known_year_pct")
        + 0.20 * percentile("old_small_15_plus_le_1000kw_count")
        + 0.10 * percentile("old15_not_retrofitted_share_pct")
    )
    subset["deployment_strength_rank"] = subset["deployment_strength_score"].rank(ascending=False, method="min").astype(int)
    subset["repowering_exposure_rank"] = subset["repowering_exposure_score"].rank(ascending=False, method="min").astype(int)

    score_columns = [
        "state", "scale_percentile", "momentum_percentile",
        "manufacturer_diversification_percentile", "data_quality_percentile",
        "deployment_strength_score", "deployment_strength_rank",
        "repowering_exposure_score", "repowering_exposure_rank",
    ]
    states = states.merge(subset[score_columns], on="state", how="left")
    return states.sort_values("known_capacity_mw", ascending=False).reset_index(drop=True)


def manufacturer_screen(df: pd.DataFrame, label_column: str) -> pd.DataFrame:
    known = df[df["eligible_manufacturer"]].copy()
    total_known_mw = df["capacity_mw"].sum(skipna=True)
    rows = []
    for manufacturer, group in known.groupby(label_column):
        known_year = group[group["p_year"].notna()]
        state_counts = group["t_state"].value_counts(normalize=True)
        rows.append({
            "manufacturer": manufacturer,
            "turbine_count": len(group),
            "share_of_known_manufacturer_count_pct": pct(len(group), len(known)),
            "known_capacity_mw": group["capacity_mw"].sum(skipna=True),
            "share_of_total_known_capacity_pct": pct(group["capacity_mw"].sum(skipna=True), total_known_mw),
            "capacity_coverage_pct": group["t_cap"].notna().mean() * 100,
            "mean_turbine_capacity_kw": group["t_cap"].mean(),
            "median_installation_year": known_year["p_year"].median(),
            "median_age_at_2021": known_year["asset_age_at_2021"].median(),
            "age_20_plus_share_known_year_pct": (known_year["asset_age_at_2021"] >= 20).mean() * 100,
            "recent_2017_2021_share_pct": known_year["p_year"].between(RECENT_START, REFERENCE_YEAR).mean() * 100,
            "retrofitted_share_pct": group["is_retrofitted"].mean() * 100,
            "states_present": int(group["t_state"].nunique()),
            "top_state": state_counts.index[0],
            "top_state_share_pct": state_counts.iloc[0] * 100,
        })
    return pd.DataFrame(rows).sort_values("known_capacity_mw", ascending=False).reset_index(drop=True)


def vintage_cohorts(df: pd.DataFrame) -> pd.DataFrame:
    order = ["≤1999", "2000–2004", "2005–2009", "2010–2014", "2015–2019", "2020–2021", "Unknown year"]
    work = df.copy()
    work["specific_power_w_per_m2"] = work["t_cap"] * 1000 / work["t_rsa"]
    cohorts = work.groupby("vintage_cohort").agg(
        turbine_count=("case_id", "count"),
        known_capacity_mw=("capacity_mw", "sum"),
        capacity_coverage_pct=("t_cap", lambda x: x.notna().mean() * 100),
        median_turbine_capacity_kw=("t_cap", "median"),
        median_hub_height_m=("t_hh", "median"),
        median_rotor_diameter_m=("t_rd", "median"),
        median_rotor_swept_area_m2=("t_rsa", "median"),
        median_specific_power_w_per_m2=("specific_power_w_per_m2", "median"),
        retrofitted_count=("is_retrofitted", "sum"),
        retrofitted_share_pct=("is_retrofitted", lambda x: x.mean() * 100),
    ).reindex(order).reset_index()
    return cohorts


def repowering_pools(df: pd.DataFrame) -> pd.DataFrame:
    definitions = [
        ("Age ≥20 at 2021", df["asset_age_at_2021"] >= 20),
        ("Age ≥15 at 2021", df["asset_age_at_2021"] >= 15),
        ("Age ≥20 and not retrofitted", (df["asset_age_at_2021"] >= 20) & ~df["is_retrofitted"]),
        ("Age ≥15 and not retrofitted", (df["asset_age_at_2021"] >= 15) & ~df["is_retrofitted"]),
        ("Age ≥15 and known capacity ≤1,000 kW", (df["asset_age_at_2021"] >= 15) & (df["t_cap"] <= 1000)),
        ("Age ≥20 and known capacity ≤1,000 kW", (df["asset_age_at_2021"] >= 20) & (df["t_cap"] <= 1000)),
        ("Installed ≤1999", df["p_year"] <= 1999),
        ("Installed ≤2004", df["p_year"] <= 2004),
    ]
    rows = []
    for label, mask in definitions:
        group = df[mask]
        top_states = group["t_state"].value_counts().head(5)
        rows.append({
            "pool_definition": label,
            "turbine_count": len(group),
            "share_of_all_turbines_pct": pct(len(group), len(df)),
            "known_capacity_mw": group["capacity_mw"].sum(skipna=True),
            "capacity_coverage_pct": group["t_cap"].notna().mean() * 100,
            "top_states": "; ".join(f"{state} ({count:,})" for state, count in top_states.items()),
        })
    return pd.DataFrame(rows)


def county_screen(df: pd.DataFrame) -> pd.DataFrame:
    counties = df.groupby(["t_state", "t_county"]).agg(
        turbine_count=("case_id", "count"),
        known_capacity_mw=("capacity_mw", "sum"),
        capacity_coverage_pct=("t_cap", lambda x: x.notna().mean() * 100),
        median_installation_year=("p_year", "median"),
        median_age_at_2021=("asset_age_at_2021", "median"),
        age_20_plus_count=("asset_age_at_2021", lambda x: int((x >= 20).sum())),
        retrofitted_share_pct=("is_retrofitted", lambda x: x.mean() * 100),
    ).reset_index()
    return counties.sort_values("known_capacity_mw", ascending=False).reset_index(drop=True)


def eia_project_screen(df: pd.DataFrame) -> pd.DataFrame:
    grouped = df[df["eia_id"].notna()].groupby("eia_id")
    projects = grouped.agg(
        turbine_count=("case_id", "count"),
        known_capacity_mw=("capacity_mw", "sum"),
        capacity_coverage_pct=("t_cap", lambda x: x.notna().mean() * 100),
        project_name_mode=("p_name", lambda x: x.mode().iat[0]),
        state_mode=("t_state", lambda x: x.mode().iat[0]),
        distinct_project_names=("p_name", "nunique"),
        distinct_states=("t_state", "nunique"),
        median_installation_year=("p_year", "median"),
        median_age_at_2021=("asset_age_at_2021", "median"),
        age_15_plus_count=("asset_age_at_2021", lambda x: int((x >= 15).sum())),
        age_20_plus_count=("asset_age_at_2021", lambda x: int((x >= 20).sum())),
        retrofitted_share_pct=("is_retrofitted", lambda x: x.mean() * 100),
        eia_match_status=("eia_match_status", lambda x: x.mode().iat[0]),
    ).reset_index()
    return projects.sort_values("known_capacity_mw", ascending=False).reset_index(drop=True)


def sensitivity(df: pd.DataFrame) -> pd.DataFrame:
    clean = df[df["in_supplied_clean_subset"]]
    known_year = df[df["p_year"].notna()]

    def manufacturer_share(frame: pd.DataFrame, label: str, denominator: int) -> float:
        return pct((frame["manufacturer_family_name_based"] == label).sum(), denominator)

    rows = [
        ("Turbines installed in 2021", int((df["p_year"] == 2021).sum()), int((clean["p_year"] == 2021).sum())),
        ("California turbines", int((df["t_state"] == "CA").sum()), int((clean["t_state"] == "CA").sum())),
        ("California share of turbines (%)", pct((df["t_state"] == "CA").sum(), len(df)), pct((clean["t_state"] == "CA").sum(), len(clean))),
        ("Age ≥20 share of known-year turbines (%)",
         (known_year["asset_age_at_2021"] >= 20).mean() * 100,
         (clean["asset_age_at_2021"] >= 20).mean() * 100),
        ("Known capacity (MW)", df["capacity_mw"].sum(skipna=True), clean["capacity_mw"].sum(skipna=True)),
        ("GE Wind share of known-manufacturer count (%)",
         manufacturer_share(df, "GE Wind", int(df["eligible_manufacturer"].sum())),
         manufacturer_share(clean, "GE Wind", len(clean))),
        ("Vestas share of known-manufacturer count (%)",
         manufacturer_share(df, "Vestas", int(df["eligible_manufacturer"].sum())),
         manufacturer_share(clean, "Vestas", len(clean))),
        ("Siemens Gamesa family share of known-manufacturer count (%)",
         manufacturer_share(df, "Siemens Gamesa family", int(df["eligible_manufacturer"].sum())),
         manufacturer_share(clean, "Siemens Gamesa family", len(clean))),
    ]
    result = pd.DataFrame(rows, columns=["metric", "raw_metric_specific", "complete_case_subset"])
    result["difference"] = result["complete_case_subset"] - result["raw_metric_specific"]
    return result


def make_figures(root: Path, annual: pd.DataFrame, states: pd.DataFrame,
                 manufacturers: pd.DataFrame, cohorts: pd.DataFrame) -> list[Path]:
    figure_dir = root / "reports" / "figures"
    figure_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#666666",
        "axes.labelcolor": "#222222",
        "xtick.color": "#333333",
        "ytick.color": "#333333",
        "font.size": 10,
    })
    paths = []

    # Annual deployment
    fig, ax1 = plt.subplots(figsize=(11, 5.2))
    ax1.bar(annual["p_year"], annual["turbine_count"], color="#4C78A8", alpha=0.82, label="Turbines")
    ax1.set_xlabel("Installation year")
    ax1.set_ylabel("Turbines installed")
    ax2 = ax1.twinx()
    ax2.plot(annual["p_year"], annual["known_capacity_mw"], color="#E45756", linewidth=2.2, marker="o", markersize=3, label="Known capacity")
    ax2.set_ylabel("Known capacity added (MW)")
    ax1.set_title("U.S. wind deployment in the supplied register, through 2021")
    ax1.grid(axis="y", alpha=0.22)
    ax1.annotate("2021 capacity coverage\nonly 46.9%", xy=(2021, 4713), xytext=(2012.2, 6100),
                 arrowprops={"arrowstyle": "->", "color": "#E45756"}, color="#8B1E1E", fontsize=9)
    fig.tight_layout()
    path = figure_dir / "annual_deployment.svg"
    fig.savefig(path)
    plt.close(fig)
    paths.append(path)

    # Top states by known capacity
    top_states = states.head(12).sort_values("known_capacity_mw")
    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    ax.barh(top_states["state"], top_states["known_capacity_mw"], color="#4C78A8")
    for _, row in top_states.iterrows():
        ax.text(row["known_capacity_mw"] + 450, row["state"],
                f"{row['known_capacity_mw']:,.0f} MW · cov. {row['capacity_coverage_pct']:.1f}%",
                va="center", fontsize=8.5)
    ax.set_xlim(0, top_states["known_capacity_mw"].max() * 1.28)
    ax.set_xlabel("Known capacity (MW)")
    ax.set_title("Largest state markets by known capacity")
    ax.grid(axis="x", alpha=0.22)
    fig.tight_layout()
    path = figure_dir / "state_known_capacity.svg"
    fig.savefig(path)
    plt.close(fig)
    paths.append(path)

    # Deployment vs repowering scores
    scored = states.dropna(subset=["deployment_strength_score"]).copy()
    fig, ax = plt.subplots(figsize=(9.5, 6))
    sizes = 45 + scored["turbine_count"] / scored["turbine_count"].max() * 260
    ax.scatter(scored["deployment_strength_score"], scored["repowering_exposure_score"],
               s=sizes, color="#4C78A8", alpha=0.68, edgecolors="white")
    for _, row in scored.iterrows():
        ax.annotate(row["state"], (row["deployment_strength_score"], row["repowering_exposure_score"]),
                    xytext=(4, 4), textcoords="offset points", fontsize=8.5)
    ax.set_xlabel("Deployment strength score (percentile composite, states ≥500 turbines)")
    ax.set_ylabel("Repowering exposure score (percentile composite)")
    ax.set_title("Deployment strength vs. repowering exposure by state")
    ax.grid(alpha=0.22)
    fig.tight_layout()
    path = figure_dir / "deployment_vs_repowering.svg"
    fig.savefig(path)
    plt.close(fig)
    paths.append(path)

    # Manufacturer known-capacity share
    top_manufacturers = manufacturers.head(8).sort_values("share_of_total_known_capacity_pct")
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    ax.barh(top_manufacturers["manufacturer"], top_manufacturers["share_of_total_known_capacity_pct"], color="#72B7B2")
    for _, row in top_manufacturers.iterrows():
        ax.text(row["share_of_total_known_capacity_pct"] + 0.7, row["manufacturer"],
                f"{row['share_of_total_known_capacity_pct']:.1f}%", va="center", fontsize=9)
    ax.set_xlim(0, top_manufacturers["share_of_total_known_capacity_pct"].max() * 1.18)
    ax.set_xlabel("Share of total known capacity (%)")
    ax.set_title("Manufacturer-family exposure by known capacity")
    ax.grid(axis="x", alpha=0.22)
    fig.tight_layout()
    path = figure_dir / "manufacturer_known_capacity_share.svg"
    fig.savefig(path)
    plt.close(fig)
    paths.append(path)

    # Vintage cohorts
    plot_cohorts = cohorts[cohorts["vintage_cohort"] != "Unknown year"].copy()
    x = np.arange(len(plot_cohorts))
    fig, ax1 = plt.subplots(figsize=(10, 5.2))
    ax1.bar(x - 0.19, plot_cohorts["turbine_count"], width=0.38, color="#4C78A8", label="Turbines")
    ax1.set_xticks(x, plot_cohorts["vintage_cohort"])
    ax1.set_ylabel("Turbines")
    ax2 = ax1.twinx()
    ax2.bar(x + 0.19, plot_cohorts["known_capacity_mw"], width=0.38, color="#F58518", label="Known MW")
    ax2.set_ylabel("Known capacity (MW)")
    ax1.set_title("Fleet vintage: many old turbines, far less known old capacity")
    ax1.grid(axis="y", alpha=0.22)
    fig.tight_layout()
    path = figure_dir / "vintage_cohorts.svg"
    fig.savefig(path)
    plt.close(fig)
    paths.append(path)

    # Technology evolution
    fig, ax1 = plt.subplots(figsize=(10, 5.2))
    ax1.plot(plot_cohorts["vintage_cohort"], plot_cohorts["median_turbine_capacity_kw"],
             marker="o", linewidth=2.4, color="#4C78A8", label="Median capacity")
    ax1.set_ylabel("Median turbine capacity (kW)")
    ax2 = ax1.twinx()
    ax2.plot(plot_cohorts["vintage_cohort"], plot_cohorts["median_rotor_diameter_m"],
             marker="s", linewidth=2.4, color="#E45756", label="Median rotor diameter")
    ax2.set_ylabel("Median rotor diameter (m)")
    ax1.set_title("Technology scale by installation cohort")
    ax1.grid(axis="y", alpha=0.22)
    fig.tight_layout()
    path = figure_dir / "technology_evolution.svg"
    fig.savefig(path)
    plt.close(fig)
    paths.append(path)

    return paths


def build_summary(df: pd.DataFrame, annual: pd.DataFrame, states: pd.DataFrame,
                  manufacturers: pd.DataFrame, cohorts: pd.DataFrame,
                  pools: pd.DataFrame) -> dict:
    scored = states.dropna(subset=["deployment_strength_score"])
    peak_count = annual.loc[annual["turbine_count"].idxmax()]
    peak_known_mw = annual.loc[annual["known_capacity_mw"].idxmax()]
    return {
        "reference_year": REFERENCE_YEAR,
        "turbines": int(len(df)),
        "known_year_turbines": int(df["p_year"].notna().sum()),
        "known_capacity_mw": round(float(df["capacity_mw"].sum(skipna=True)), 2),
        "capacity_coverage_pct": round(float(df["t_cap"].notna().mean() * 100), 2),
        "peak_installation_count_year": int(peak_count["p_year"]),
        "peak_installation_count": int(peak_count["turbine_count"]),
        "peak_known_capacity_year": int(peak_known_mw["p_year"]),
        "peak_known_capacity_mw": round(float(peak_known_mw["known_capacity_mw"]), 2),
        "top5_state_share_of_turbines_pct": round(float(states.sort_values("turbine_count", ascending=False).head(5)["share_of_turbines_pct"].sum()), 2),
        "top5_state_share_of_known_capacity_pct": round(float(states.head(5)["share_of_known_capacity_pct"].sum()), 2),
        "state_hhi_turbine_count": round(hhi(df["t_state"].value_counts()), 1),
        "manufacturer_family_hhi_known_count": round(hhi(df[df["eligible_manufacturer"]]["manufacturer_family_name_based"].value_counts()), 1),
        "top3_manufacturer_family_share_known_capacity_pct": round(float(manufacturers.head(3)["share_of_total_known_capacity_pct"].sum()), 2),
        "median_age_at_2021": float(df["asset_age_at_2021"].median()),
        "age_15_plus_turbines": int((df["asset_age_at_2021"] >= 15).sum()),
        "age_20_plus_turbines": int((df["asset_age_at_2021"] >= 20).sum()),
        "deployment_screen_top5": scored.sort_values("deployment_strength_score", ascending=False).head(5)["state"].tolist(),
        "repowering_screen_top5": scored.sort_values("repowering_exposure_score", ascending=False).head(5)["state"].tolist(),
        "largest_state_by_known_capacity": states.iloc[0]["state"],
        "largest_manufacturer_family_by_known_capacity": manufacturers.iloc[0]["manufacturer"],
    }


def run(root: Path | None = None) -> dict:
    root = root or project_root()
    dataset_path = root / "data" / "processed" / "turbines_analysis.csv"
    if not dataset_path.exists():
        from src.data_preparation import write_outputs
        write_outputs(root)
    df = pd.read_csv(dataset_path, low_memory=False)

    annual = annual_deployment(df)
    states = state_screen(df)
    manufacturers_family = manufacturer_screen(df, "manufacturer_family_name_based")
    manufacturers_standard = manufacturer_screen(df, "manufacturer_standard")
    cohorts = vintage_cohorts(df)
    pools = repowering_pools(df)
    counties = county_screen(df)
    projects = eia_project_screen(df)
    sensitivity_table = sensitivity(df)
    summary = build_summary(df, annual, states, manufacturers_family, cohorts, pools)

    table_dir = root / "data" / "processed" / "analysis_tables"
    table_dir.mkdir(parents=True, exist_ok=True)
    tables = {
        "annual_deployment.csv": annual,
        "state_screen.csv": states,
        "manufacturer_family_screen.csv": manufacturers_family,
        "manufacturer_standard_screen.csv": manufacturers_standard,
        "vintage_cohorts.csv": cohorts,
        "repowering_pools.csv": pools,
        "county_screen.csv": counties,
        "eia_project_screen.csv": projects,
        "sensitivity_complete_case.csv": sensitivity_table,
    }
    for filename, table in tables.items():
        table.to_csv(table_dir / filename, index=False, encoding="utf-8")

    summary_path = table_dir / "investor_analysis_summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    figure_paths = make_figures(root, annual, states, manufacturers_family, cohorts)
    summary["tables"] = sorted(tables)
    summary["figures"] = [path.name for path in figure_paths]
    return summary


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
