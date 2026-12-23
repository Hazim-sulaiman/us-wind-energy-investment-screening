"""Build the analysis-ready turbine dataset without deleting raw records.

Design principles
-----------------
* The raw register is the universe: every raw turbine row is preserved.
* The supplied ``turbine.csv`` is retained only as a comparison flag. It is a
  complete-case subset and must not be treated as the market universe.
* Missingness is handled with metric-specific eligibility flags, so a row
  missing rotor diameter can still count in deployment-by-state analysis.
* Original manufacturer/model labels are preserved beside standardized labels.
* EIA linkage is a validated many-to-one left join; unmatched rows are kept.

Run from the project root with either:
    python src/data_preparation.py
    python -m src.data_preparation
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

CORE_FIELDS = [
    "p_year",
    "p_cap",
    "t_manu",
    "t_model",
    "t_cap",
    "t_hh",
    "t_rd",
    "t_rsa",
    "t_ttlh",
]
REFERENCE_YEAR = 2021

# Conservative label standardization: spelling/brand-label variants only.
# Historical manufacturers are NOT merged into later owners here.
MANUFACTURER_STANDARD = {
    "Goldwind Americas": "Goldwind",
    "Siemens Gamesa Renewable Energy": "Siemens Gamesa",
}

# Name-based analytical family for the one clear multi-label family in the
# supplied data. This is not a claim about ownership in every historical year.
MANUFACTURER_FAMILY = {
    "Siemens": "Siemens Gamesa family",
    "Gamesa": "Siemens Gamesa family",
    "Siemens Gamesa": "Siemens Gamesa family",
}


def project_root() -> Path:
    """Return the project root whether run from root, src/, or notebooks/."""
    here = Path(__file__).resolve()
    for candidate in [here.parent.parent, Path.cwd().resolve(), Path.cwd().resolve().parent]:
        if (candidate / "data" / "raw").exists():
            return candidate
    raise FileNotFoundError("Could not locate data/raw from the script or working directory.")


def clean_text(series: pd.Series) -> pd.Series:
    """Trim/collapse whitespace and convert blank strings to missing."""
    cleaned = series.astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
    return cleaned.mask(cleaned.eq(""), pd.NA)


def standardize_model(value: object) -> object:
    """Normalize spacing variants such as GE1.5-77 and GE 1.5-77."""
    if pd.isna(value):
        return pd.NA
    text = re.sub(r"\s+", " ", str(value).strip())
    text = re.sub(r"^GE\s*-\s*", "GE ", text)
    text = re.sub(r"^GE(?=\d)", "GE ", text)
    text = re.sub(r"^SG\s*-\s*", "SG ", text)
    return text


def vintage_cohort(year: object) -> str:
    if pd.isna(year):
        return "Unknown year"
    year = int(year)
    if year <= 1999:
        return "≤1999"
    if year <= 2004:
        return "2000–2004"
    if year <= 2009:
        return "2005–2009"
    if year <= 2014:
        return "2010–2014"
    if year <= 2019:
        return "2015–2019"
    return "2020–2021"


def load_sources(root: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    raw_dir = root / "data" / "raw"
    # Encodings differ by file; using Latin-1 for turbine.csv corrupts names.
    raw = pd.read_csv(raw_dir / "wind_turbine_20220114.csv", encoding="latin1", low_memory=False)
    supplied_clean = pd.read_csv(raw_dir / "turbine.csv", encoding="utf-8-sig", low_memory=False)
    plants = pd.read_csv(raw_dir / "Plant Frame.csv", skiprows=4, encoding="utf-8-sig", low_memory=False)
    plants.columns = plants.columns.str.replace("\n", " ").str.strip()
    return raw, supplied_clean, plants


def build_analysis_dataset(root: Path | None = None) -> tuple[pd.DataFrame, dict]:
    root = root or project_root()
    raw, supplied_clean, plants = load_sources(root)
    df = raw.copy()

    # --- Type and text normalization (values otherwise preserved) ---
    text_columns = [
        "faa_ors", "faa_asn", "t_state", "t_county", "p_name",
        "t_manu", "t_model", "t_img_srce",
    ]
    for column in text_columns:
        df[column] = clean_text(df[column])
    df["t_state"] = df["t_state"].str.upper()

    integer_columns = ["case_id", "usgs_pr_id", "eia_id", "t_fips", "p_year", "p_tnum", "retrofit_year"]
    for column in integer_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce").astype("Int64")

    numeric_columns = ["p_cap", "t_cap", "t_hh", "t_rd", "t_rsa", "t_ttlh", "xlong", "ylat"]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df["retrofit"] = pd.to_numeric(df["retrofit"], errors="coerce").astype("Int64")
    df["t_conf_atr"] = pd.to_numeric(df["t_conf_atr"], errors="coerce").astype("Int64")
    df["t_conf_loc"] = pd.to_numeric(df["t_conf_loc"], errors="coerce").astype("Int64")
    image_dates = pd.to_datetime(df["t_img_date"], format="mixed", errors="coerce")
    df["t_img_date"] = image_dates.dt.strftime("%Y-%m-%d").astype("string").mask(image_dates.isna(), pd.NA)

    # --- Completeness and comparison with the supplied cleaned subset ---
    supplied_clean_ids = set(supplied_clean["case_id"].astype(int))
    df["in_supplied_clean_subset"] = df["case_id"].astype(int).isin(supplied_clean_ids)
    df["core_complete"] = df[CORE_FIELDS].notna().all(axis=1)
    df["missing_core_field_count"] = df[CORE_FIELDS].isna().sum(axis=1).astype(int)
    df["missing_core_fields"] = df[CORE_FIELDS].isna().apply(
        lambda row: ";".join(field for field, missing in row.items() if missing), axis=1
    ).astype("string").mask(df["missing_core_field_count"].eq(0), pd.NA)

    # --- Metric-specific eligibility: no blanket row deletion ---
    df["eligible_deployment_count"] = df["p_year"].notna() & df["t_state"].notna()
    df["eligible_capacity"] = df["t_cap"].notna()
    df["eligible_manufacturer"] = df["t_manu"].notna()
    df["model_is_unknown_label"] = df["t_model"].str.startswith("Unknown", na=False)
    df["eligible_model"] = df["t_model"].notna() & ~df["model_is_unknown_label"]
    df["eligible_technology"] = df[["t_cap", "t_hh", "t_rd", "t_rsa", "t_ttlh"]].notna().all(axis=1)
    df["eligible_vintage"] = df["p_year"].notna()
    df["eligible_geography"] = (
        df["t_state"].notna() & df["t_county"].notna()
        & df["xlong"].between(-180, 180) & df["ylat"].between(-90, 90)
    )

    # --- Derived analysis fields ---
    df["capacity_mw"] = df["t_cap"] / 1000.0
    df["asset_age_at_2021"] = (REFERENCE_YEAR - df["p_year"]).astype("Int64")
    df["vintage_cohort"] = df["p_year"].map(vintage_cohort).astype("string")
    df["is_retrofitted"] = df["retrofit"].eq(1)

    df["manufacturer_standard"] = df["t_manu"].replace(MANUFACTURER_STANDARD)
    df["manufacturer_family_name_based"] = df["manufacturer_standard"].replace(MANUFACTURER_FAMILY)
    df["model_standard"] = df["t_model"].map(standardize_model).astype("string")

    # Geometry consistency flags; values are flagged, never overwritten.
    expected_rsa = np.pi * (df["t_rd"] / 2) ** 2
    expected_ttlh = df["t_hh"] + df["t_rd"] / 2
    df["geometry_rsa_inconsistent"] = (
        df["t_rsa"].notna() & df["t_rd"].notna() & ((df["t_rsa"] - expected_rsa).abs() > 1)
    )
    df["geometry_ttlh_inconsistent"] = (
        df["t_ttlh"].notna() & df["t_hh"].notna() & df["t_rd"].notna()
        & ((df["t_ttlh"] - expected_ttlh).abs() > 0.2)
    )

    # --- EIA plant linkage: preserve every turbine row ---
    plant_columns = {
        "Plant Id": "eia_plant_id",
        "YEAR": "eia_reference_year",
        "Plant State": "eia_plant_state",
        "Plant Name": "eia_plant_name",
        "Sector Number": "eia_sector_number",
        "NAICS Code": "eia_naics_code",
        "Balancing Authority Code": "eia_balancing_authority_code",
        "Balancing Authority State": "eia_balancing_authority_state",
        "Balancing Authority Name": "eia_balancing_authority_name",
    }
    plant_lookup = plants[list(plant_columns)].rename(columns=plant_columns).copy()
    plant_lookup["eia_plant_id"] = pd.to_numeric(plant_lookup["eia_plant_id"], errors="coerce").astype("Int64")
    for column in ["eia_plant_state", "eia_plant_name", "eia_balancing_authority_code",
                   "eia_balancing_authority_state", "eia_balancing_authority_name"]:
        plant_lookup[column] = clean_text(plant_lookup[column])

    df = df.merge(
        plant_lookup,
        left_on="eia_id",
        right_on="eia_plant_id",
        how="left",
        validate="many_to_one",
        sort=False,
    )
    df["eia_match_status"] = np.select(
        [df["eia_id"].isna(), df["eia_plant_id"].notna()],
        ["missing_id", "matched"],
        default="unmatched_id",
    ).astype(object)
    df["eia_match_status"] = df["eia_match_status"].astype("string")
    df["eia_state_mismatch"] = (
        df["eia_plant_state"].notna() & df["t_state"].ne(df["eia_plant_state"])
    )
    df["project_key_eia"] = ("EIA-" + df["eia_id"].astype("string")).mask(df["eia_id"].isna(), pd.NA)

    # Keep original columns first, then derived columns in a stable order.
    original_columns = list(raw.columns)
    derived_columns = [column for column in df.columns if column not in original_columns]
    df = df[original_columns + derived_columns]

    summary = build_summary(df, raw, supplied_clean, plants)
    validate(df, raw, supplied_clean, summary)
    return df, summary


def build_summary(df: pd.DataFrame, raw: pd.DataFrame, supplied_clean: pd.DataFrame,
                  plants: pd.DataFrame) -> dict:
    eligibility_columns = [column for column in df.columns if column.startswith("eligible_")]
    return {
        "reference_year": REFERENCE_YEAR,
        "raw_rows": int(len(raw)),
        "analysis_rows": int(len(df)),
        "analysis_columns": int(df.shape[1]),
        "supplied_clean_rows": int(len(supplied_clean)),
        "core_complete_rows": int(df["core_complete"].sum()),
        "rows_excluded_from_supplied_clean": int((~df["in_supplied_clean_subset"]).sum()),
        "eligibility": {
            column: {
                "rows": int(df[column].sum()),
                "pct_of_raw": round(float(df[column].mean() * 100), 2),
            }
            for column in eligibility_columns
        },
        "known_capacity_mw": round(float(df["capacity_mw"].sum(skipna=True)), 2),
        "capacity_coverage_pct": round(float(df["t_cap"].notna().mean() * 100), 2),
        "manufacturer_labels_original": int(df["t_manu"].nunique(dropna=True)),
        "manufacturer_labels_standard": int(df["manufacturer_standard"].nunique(dropna=True)),
        "manufacturer_labels_family_name_based": int(df["manufacturer_family_name_based"].nunique(dropna=True)),
        "model_labels_original": int(df["t_model"].nunique(dropna=True)),
        "model_labels_standard": int(df["model_standard"].nunique(dropna=True)),
        "unknown_model_label_rows": int(df["model_is_unknown_label"].sum()),
        "eia_match_status": {str(k): int(v) for k, v in df["eia_match_status"].value_counts().items()},
        "eia_state_mismatches": int(df["eia_state_mismatch"].sum()),
        "geometry_rsa_inconsistent_rows": int(df["geometry_rsa_inconsistent"].sum()),
        "geometry_ttlh_inconsistent_rows": int(df["geometry_ttlh_inconsistent"].sum()),
        "plant_reference_rows": int(len(plants)),
        "plant_reference_years": sorted(int(year) for year in plants["YEAR"].dropna().unique()),
    }


def validate(df: pd.DataFrame, raw: pd.DataFrame, supplied_clean: pd.DataFrame, summary: dict) -> None:
    """Fail loudly if a transformation breaks a core audit invariant."""
    checks = {
        "all_raw_rows_preserved": bool(len(df) == len(raw)),
        "case_id_unique": bool(df["case_id"].is_unique),
        "case_id_complete": bool(df["case_id"].notna().all()),
        "case_ids_match_raw": bool(set(df["case_id"].astype(int)) == set(raw["case_id"].astype(int))),
        "core_complete_equals_supplied_clean": bool(
            (df["core_complete"] == df["in_supplied_clean_subset"]).all()
        ),
        "supplied_clean_count_matches": bool(int(df["in_supplied_clean_subset"].sum()) == len(supplied_clean)),
        "eia_status_covers_all_rows": bool(sum(summary["eia_match_status"].values()) == len(df)),
        "capacity_mw_consistent": bool(
            np.allclose(
                df.loc[df["t_cap"].notna(), "capacity_mw"],
                df.loc[df["t_cap"].notna(), "t_cap"] / 1000.0,
            )
        ),
    }
    summary["validation_checks"] = checks
    failed = [name for name, passed in checks.items() if not passed]
    if failed:
        raise ValueError(f"Validation failed: {', '.join(failed)}")


def write_outputs(root: Path | None = None) -> tuple[Path, Path, dict]:
    root = root or project_root()
    df, summary = build_analysis_dataset(root)
    processed_dir = root / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    dataset_path = processed_dir / "turbines_analysis.csv"
    summary_path = processed_dir / "cleaning_summary.json"
    df.to_csv(dataset_path, index=False, encoding="utf-8")
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return dataset_path, summary_path, summary


if __name__ == "__main__":
    dataset, summary_file, result = write_outputs()
    print(f"Wrote {dataset}")
    print(f"Wrote {summary_file}")
    print(json.dumps(result, ensure_ascii=False, indent=2))
