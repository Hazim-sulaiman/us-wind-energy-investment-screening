# Raw data (not committed)

The supplied source files are not redistributed in this repository. To
reproduce the analysis, place these three files in this folder with exactly
these names, then run `python src/data_preparation.py` from the repository
root:

| File | Rows | Description |
|---|---:|---|
| `wind_turbine_20220114.csv` | 70,808 | Raw U.S. turbine register through 2021 (Latin-1 encoded) |
| `turbine.csv` | 64,478 | Supplied "cleaned" complete-case subset, used only as a comparison flag (UTF-8) |
| `Plant Frame.csv` | 10,569 | 2020 EIA plant frame; header begins on line 5 |

SHA-256 of the files used for the published results:

- `wind_turbine_20220114.csv`: `103512c48bd09b8b7a2aef92df7fdea39433cb5f1504368a08f05a09868e2a81`
- `turbine.csv`: `4b57317699bbac165a4acb5c543f33aca2b818044ed11a35142eb89040e08a3e`
- `Plant Frame.csv`: `b4e5324ffb5ae8477365f8a460e2e9cf092c10de8f9bab3ee583ee38790f6617`
