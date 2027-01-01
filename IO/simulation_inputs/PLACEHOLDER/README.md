# Synthetic input bundle

This directory holds four core inputs, an optional district EIR table, and the minimum additional native scenario-table files for two district mechanics tests. PLACEHOLDER_A and PLACEHOLDER_B are invented identifiers; all values are synthetic, not country estimates.

- `cm_history.csv`: one initial period per district, with artificial care-seeking values and a calendar-year duration for optional CM plan merging.
- `district_population.csv`: artificial population weights (100 under five, 1,000 total).
- `vector_abundance.csv`: one positive gambiae scale factor per district.
- `climate_daily.xlsx`: constant artificial daily rainfall for both districts.
- `district_eir.csv` (optional): synthetic annual EIR 5 for PLACEHOLDER_A and 100 for PLACEHOLDER_B.
- `scenarios/scenarios.csv`: BASELINE retains the shared histories; ITN_PLAN names a prospective campaign file.
- Six common `scenarios/*_2004_2025.csv` histories: explicit zero-coverage synthetic anchors. Their filenames follow the native framework's shared layout and do not represent observed historical coverage.
- `scenarios/itn/itn_plan.csv`: artificial 60% ITN coverage in each age group in July 2004.

Make a copy in `IO/simulation_inputs/<ISO3>/` and replace **all** placeholder records with documented country data or justified model assumptions. The baseline includes CM but no positive ITN, IRS, routine net, SMC or vaccine deployments. No unrelated intervention files or calibration data are provided. See [docs/INPUTS.md](../../../docs/INPUTS.md) and [docs/SCENARIOS.md](../../../docs/SCENARIOS.md).

## District-specific EIR example

```csv
DS_Name,annual_eir
PLACEHOLDER_A,5
PLACEHOLDER_B,100
```

Select the file with the native runner's `--eir-file district_eir.csv` argument in each scenario invocation. The filename is relative to `--input-dir`. Each of BASELINE and ITN_PLAN then contains both districts at their respective EIRs, so only two run directories are required. No changes to the scenario table are necessary; the intervention contrast remains the artificial July 2004 ITN campaign.

The file is optional, not automatically loaded. Use `--annual-eir` instead to give all selected districts one common value; omit both flags to retain the original framework default. Do not supply both simultaneously. EIR values must be finite and positive, with one row per exact district identifier and complete coverage of the districts being simulated. Neither supplied EIR represents a real district. See the [main README](../../../README.md) for the full validation, simulation and grid plotting workflow.
