# Cleaning notes

## Output

`data/processed/turbines_analysis.csv` contains **70,808 rows and 60 columns**:
all raw turbine records, the 27 supplied fields with normalized types/text,
and 33 derived completeness, eligibility, analysis, and EIA-linkage fields.

Reproduce it from the project root:

```bash
python src/data_preparation.py
```

The script also writes `data/processed/cleaning_summary.json` and fails if any
core validation check breaks. Column definitions and analysis rules are in
`data/processed/data_dictionary.md`.

## Decisions

- No raw rows were deleted. The supplied complete-case subset (64,478 rows)
  is retained only as `in_supplied_clean_subset` / `core_complete` for
  sensitivity analysis.
- Missingness is handled by metric-specific eligibility flags rather than
  blanket deletion.
- Original manufacturer and model labels are preserved. Standardized labels
  are added beside them; historical manufacturers are not merged into later
  owners. Siemens/Gamesa/Siemens Gamesa are additionally available as a
  clearly labelled name-based analytical family.
- EIA linkage is a validated many-to-one left join. Every row is labelled
  `matched`, `unmatched_id`, or `missing_id`.
- Geometry inconsistencies are flagged, not overwritten.
- `p_cap` and `p_tnum` remain project-level repeated fields and must not be
  summed across turbine rows.

## Validation

- Analysis rows: 70,808; `case_id` unique and complete.
- Deployment-count eligible: 70,195 (99.13%).
- Capacity eligible: 65,328 (92.26%); known capacity 128,273.76 MW.
- Manufacturer eligible: 65,168 (92.03%).
- Model eligible: 65,004 (91.80%), excluding 27 “Unknown …” model labels.
- Technology eligible: 64,625 (91.27%).
- Geography eligible: 70,808 (100%).
- EIA matched: 62,250; unmatched ID: 2,765; missing ID: 5,793.
- Manufacturer labels: 63 original → 62 standardized → 60 name-based family.
- Model labels: 315 original → 299 standardized.

## Next step

Run investor analysis from this dataset with explicit denominators and compare
headline findings with the complete-case subset, especially for 2021,
California, early vintages, manufacturer shares, and known capacity.
