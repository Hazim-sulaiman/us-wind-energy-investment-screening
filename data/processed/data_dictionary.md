# Data dictionary — `turbines_analysis.csv`

One row is one turbine record (`case_id`). The file preserves all 70,808 raw
turbine rows. Derived fields are appended after the 27 supplied fields.
Missing values remain missing; eligibility flags define the correct population
for each metric instead of deleting incomplete rows.

## Supplied turbine fields

| Column | Meaning / use |
|---|---|
| `case_id` | Unique turbine-record identifier. |
| `faa_ors` | FAA obstacle/repository identifier as supplied. |
| `faa_asn` | FAA aeronautical-study identifier as supplied. |
| `usgs_pr_id` | USGS project identifier as supplied; frequently missing. |
| `eia_id` | EIA plant identifier used for linkage to the 2020 plant frame. |
| `t_state` | Turbine state/territory code. Use this for turbine geography. |
| `t_county` | Turbine county name. |
| `t_fips` | County FIPS code. |
| `p_name` | Project name as supplied. Names are not guaranteed unique. |
| `p_year` | Project/turbine installation year. Missing for 613 rows. |
| `p_tnum` | Project turbine count repeated across turbine rows. **Do not sum.** |
| `p_cap` | Project capacity in MW repeated across turbine rows. **Do not sum across rows.** |
| `t_manu` | Manufacturer label as supplied. |
| `t_model` | Turbine model label as supplied. |
| `t_cap` | Turbine rated capacity in kW. |
| `t_hh` | Hub height in metres. |
| `t_rd` | Rotor diameter in metres. |
| `t_rsa` | Rotor swept area in square metres. |
| `t_ttlh` | Total turbine height in metres. |
| `retrofit` | Retrofit flag as supplied (1 = retrofitted). |
| `retrofit_year` | Retrofit year; expected to be missing when `retrofit = 0`. |
| `t_conf_atr` | Attribute-confidence code as supplied. Do not interpret the scale without source documentation. |
| `t_conf_loc` | Location-confidence code as supplied. Do not interpret the scale without source documentation. |
| `t_img_date` | Source imagery date, normalized to ISO `YYYY-MM-DD`. |
| `t_img_srce` | Source imagery provider/type. |
| `xlong` | Longitude in decimal degrees. |
| `ylat` | Latitude in decimal degrees. |

## Completeness and eligibility fields

| Column | Definition |
|---|---|
| `in_supplied_clean_subset` | Row appears in the supplied `turbine.csv` complete-case subset. Comparison flag only. |
| `core_complete` | All nine core fields are present: `p_year`, `p_cap`, `t_manu`, `t_model`, `t_cap`, `t_hh`, `t_rd`, `t_rsa`, `t_ttlh`. This exactly reproduces the supplied cleaned subset. |
| `missing_core_field_count` | Number of the nine core fields missing in the row. |
| `missing_core_fields` | Semicolon-separated names of missing core fields; blank when complete. |
| `eligible_deployment_count` | `p_year` and `t_state` are present. Use for deployment counts by year/state. |
| `eligible_capacity` | `t_cap` is present. Use for known-capacity sums and report coverage. |
| `eligible_manufacturer` | `t_manu` is present. |
| `model_is_unknown_label` | Model label starts with “Unknown”; the row is retained but excluded from model-specific analysis. |
| `eligible_model` | Model is present and is not an “Unknown …” label. |
| `eligible_technology` | Capacity and all four technology dimensions are present. |
| `eligible_vintage` | Installation year is present. |
| `eligible_geography` | State, county, and in-bounds coordinates are present. |

## Derived analysis fields

| Column | Definition |
|---|---|
| `capacity_mw` | `t_cap / 1000`. Sum only over `eligible_capacity` rows and label the result “known capacity.” |
| `asset_age_at_2021` | `2021 - p_year`; blank when installation year is missing. This is age at the data snapshot, not current age. |
| `vintage_cohort` | Installation cohort: ≤1999, 2000–2004, 2005–2009, 2010–2014, 2015–2019, 2020–2021, or Unknown year. |
| `is_retrofitted` | Boolean form of `retrofit = 1`. |
| `manufacturer_standard` | Conservative label standardization. Only `Goldwind Americas → Goldwind` and `Siemens Gamesa Renewable Energy → Siemens Gamesa` are changed. Historical manufacturers are not merged into later owners. |
| `manufacturer_family_name_based` | Analytical name-based family. Siemens, Gamesa, and Siemens Gamesa are grouped as “Siemens Gamesa family”; all other labels equal `manufacturer_standard`. This is not an ownership history for every year. |
| `model_standard` | Model label with whitespace and spacing variants normalized, e.g. `GE1.5-77 → GE 1.5-77`. Original remains in `t_model`. |
| `geometry_rsa_inconsistent` | `t_rsa` differs from `π × (t_rd/2)²` by more than 1 m². Flag only; source value is unchanged. |
| `geometry_ttlh_inconsistent` | `t_ttlh` differs from `t_hh + t_rd/2` by more than 0.2 m. Flag only; source value is unchanged. |

## EIA linkage fields

The 2020 EIA plant frame is left-joined many-to-one on `eia_id = Plant Id`.
All turbine rows are preserved.

| Column | Definition |
|---|---|
| `eia_plant_id` | Matched EIA plant identifier; blank when unmatched or missing. |
| `eia_reference_year` | Plant-frame reference year (2020 for matched rows). |
| `eia_plant_state` | State in the EIA plant frame. Do not replace `t_state` with this field. |
| `eia_plant_name` | Plant name in the EIA frame. |
| `eia_sector_number` | EIA sector number as supplied. |
| `eia_naics_code` | NAICS code as supplied. |
| `eia_balancing_authority_code` | Balancing-authority code from the EIA frame. |
| `eia_balancing_authority_state` | Balancing-authority state from the EIA frame. |
| `eia_balancing_authority_name` | Balancing-authority name from the EIA frame. |
| `eia_match_status` | `matched`, `unmatched_id`, or `missing_id`. |
| `eia_state_mismatch` | Matched row where `t_state` differs from `eia_plant_state`; investigate before using plant geography. |
| `project_key_eia` | `EIA-<eia_id>` when an EIA identifier exists. This groups by EIA plant, which may contain multiple project phases/names. |

## Rules for analysis

1. Start from all 70,808 rows, then filter with the eligibility flag for the metric.
2. Report the denominator/coverage beside every capacity, manufacturer, model, and technology result.
3. Never sum `p_cap` or `p_tnum` across turbine rows.
4. Use `in_supplied_clean_subset` only for sensitivity comparison against the old complete-case subset.
5. Preserve unmatched EIA rows; use `eia_match_status` to disclose linkage coverage.
6. Treat 2021 as the snapshot/reference year. The data do not describe the current fleet or support financial-return calculations without production, price, and cost data.
