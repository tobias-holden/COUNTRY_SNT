# Synthetic input bundle

This directory holds four core inputs and the minimum additional native scenario-table files for two district mechanics tests. PLACEHOLDER_A and PLACEHOLDER_B are invented identifiers; all values are synthetic, not country estimates.

- `cm_history.csv`: one initial period per district, with artificial care-seeking values and a calendar-year duration for optional CM plan merging.
- `district_population.csv`: artificial population weights (100 under five, 1,000 total).
- `vector_abundance.csv`: one positive gambiae scale factor per district.
- `climate_daily.xlsx`: constant artificial daily rainfall for both districts.
- `scenarios/scenarios.csv`: BASELINE retains the shared histories; ITN_PLAN names a prospective campaign file.
- Six common `scenarios/*_2004_2025.csv` histories: explicit zero-coverage synthetic anchors. Their filenames follow the native framework's shared layout and do not represent observed historical coverage.
- `scenarios/itn/itn_plan.csv`: artificial 60% ITN coverage in each age group in July 2004.

Make a copy in `IO/simulation_inputs/<ISO3>/` and replace **all** placeholder records with documented country data or justified model assumptions. The baseline includes CM but no positive ITN, IRS, routine net, SMC or vaccine deployments. No unrelated intervention files or calibration data are provided. See [docs/INPUTS.md](../../../docs/INPUTS.md) and [docs/SCENARIOS.md](../../../docs/SCENARIOS.md).

The optional `district_eir.csv` supplies synthetic annual EIR values of 5 and 100 for PLACEHOLDER_A and PLACEHOLDER_B respectively. Use the patched runner's `--eir-file district_eir.csv` without `--annual-eir` to compare both districts in a single scenario run. Neither value represents a real district.
