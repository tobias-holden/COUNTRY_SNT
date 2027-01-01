# Designing country-level SNT scenarios

The native runner is the simulation entry point. Each row of the scenario table is an intervention scenario arm. The run ID identifies its resulting group of independent district simulations under a chosen output root. The model's global settings are supplied directly to the native runner; no JSON scenario configurations or simulation launcher are needed.

## 1. Native scenario table

The starter uses this table under `IO/simulation_inputs/PLACEHOLDER/scenarios/scenarios.csv`:

```csv
scen,ITN,ITN_BIRTH,ITN_ANC,IRS,SMC,RTSS,PMC,CM
BASELINE,,,,,,,,
ITN_PLAN,itn_plan,,,,,,,
```

The `scen` column contains unique scenario IDs. The other columns contain plain file names (with or without .csv, no directory prefix) identifying prospective plan files. Blank cells keep the shared history for that channel, rather than disabling the intervention. For CM, the blank cell keeps the core history and a named plan selects an additional CM plan file.

Both supplied arms use the same four core inputs, optional district EIR table and artificial model settings. In the recommended example, PLACEHOLDER_A has input annual EIR 5 and PLACEHOLDER_B has input annual EIR 100 in both arms. BASELINE includes the same CM history and zero-coverage intervention anchors. ITN_PLAN additionally brings in the synthetic `scenarios/itn/itn_plan.csv` for both districts. The July 2004 campaign includes nonzero coverage for all four age bins. Placeholders are strictly for mechanics testing, not observed or recommended intervention levels.

### Common histories

For countries not specifically registered in the framework's `scenario_table.py`, the expander uses this Ghana-style naming/layout convention:

```text
scenarios/
├── scenarios.csv
├── itn_2004_2025.csv
├── itn_births_2004_2025.csv
├── itn_anc_2004_2025.csv
├── irs_2004_2025.csv
├── smc_2004_2025.csv
├── vaccine_2004_2025.csv
├── itn/
│   └── itn_plan.csv
├── itn_birth/           # create only when needed
├── itn_anc/
├── irs/
├── smc/
├── vaccine/
├── cm/
└── pmc/
```

The six common histories are required by the current scenario-expansion code even if all plan cells are blank. Each of the starter's required histories has one zero-coverage row per district, with clock and loader-required fields. Several loaders reject empty/header-only histories; therefore the template uses explicit artificial anchors rather than malformed files. The native ITN and IRS builders still emit zero-coverage deployment blocks for those rows; they are not positive interventions. No placeholder PMC history is included because the fallback layout does not require one. Other channels and additional plans should be added only when the modeling experiment requires them.

The 2004_2025 suffixes are layout conventions. They do not mean the two-case artificial files represent 2004–2025 observations. For actual BAU and intervention experiments, replace the common histories with the reviewed country data covering the intended period, and ensure historical and prospective files do not overlap improperly. In an evidence-supported scenario without previous campaigns, retain documented zero-coverage anchors where needed by the loader. Do not equate missing history with evidence of no coverage.

The framework recognizes some country directory names (including GHA and TGO) and uses their registered layouts. Other countries fall back to the shared Ghana-style convention used here. In particular, TGO uses different history names and locations, so simply copying the fallback bundle into a folder named TGO without adapting the layout may fail. The validator runs the actual framework table expander and detects missing references or mismatched district IDs. Review the native module before any layout-specific framework change.

## 2. Run a table-defined scenario

Define RUNNER, INPUT, RUNS and COMMON from the main README, including the four core file flags, `--scenario-table scenarios/scenarios.csv`, `--through`, simulated population, seed and district selection. COMMON contains neither EIR flag. Select `--eir-file district_eir.csv` explicitly and choose a scenario ID exactly as it appears in the table:

```bash
python "$RUNNER" "${COMMON[@]}" \
  --input-dir "$INPUT" --out-root "$RUNS" \
  --eir-file district_eir.csv \
  --scenario ITN_PLAN --run-id district_eir_ITN_PLAN --stage check
```

Use `--stage build` to inspect the generated XMLs; after validating the deployments, `--stage all` runs and analyzes the simulations. The native table reader does not interpret arbitrary additional global-option columns such as EIR, popSize, seed or through. Apply those settings through the CLI; the optional EIR file is a separate district-level input, not a scenario-table column. Use a new run ID for another choice of seed or EIR.

Run the input validator with `--scenario-table scenarios/scenarios.csv` to resolve every named row and `--eir-file district_eir.csv` to validate the complete district EIR table. Add `--scenario ITN_PLAN` to resolve only one row. It checks core files, paths and referenced district identifiers, but not every channel's scientific semantics. Targeted intervention plans may legitimately contain a subset of districts. For real data, no residual PLACEHOLDER identifiers should remain in core or referenced plan/history data.

## 3. Add a case-management alternative

To add a native CM plan, prepare historical CM data with `DS_Name,simday,duration,coverage_u5,coverage_o5,severe_cov` plus `date` for native preflight. The starter already supplies `year` and `duration`. Its single history period spans the 366-day year 2004; the next contiguous period would begin on 2005-01-01. The separate CM plan file needs `DS_Name,year,simday,duration,coverage_u5,coverage_o5,severe_cov` (its file clock is inferred and aligned to history). Name it, for example, `scenarios/cm/cm_alternative.csv` and add a row to the scenario table:

```csv
scen,ITN,ITN_BIRTH,ITN_ANC,IRS,SMC,RTSS,PMC,CM
BASELINE,,,,,,,,
ITN_PLAN,itn_plan,,,,,,,
CM_ALTERNATIVE,,,,,,,,cm_alternative
```

This third row is **illustrative**; do not add it until the named plan exists and contains the actual proposed coverage. Extend the simulation horizon to cover the intended plan (e.g., through the end of the relevant prospective period); the default placeholder horizon is December 2004. Review the contiguous/nonoverlapping history and plan periods, the clock, and generated changeHS entries. The native merger reports coverage jumps, gaps and district exclusions; consult `cm_plan.py` in the submodule. PDMC in a CM plan is reported but not simulated.

## 4. Add actual intervention plans

Add the corresponding named file to the country scenario directory and fill the relevant scenario-table column. For example, the ITN cell `itn_plan` points to `scenarios/itn/itn_plan.csv`. A plan may be used by multiple scenario rows, making controlled comparisons straightforward.

| Intervention | Native flag | Minimum columns / checks |
| --- | --- | --- |
| Mass ITN campaign | `--itn-file` | `DS_Name,date,simday,U05,U10,U20,A20,blocking_initial_effect,killing_initial_effect` |
| Indoor residual spraying | `--irs-file` | `DS_Name,date,simday,coverage,killing_initial_effect,killing_box_duration,killing_decay_time_constant` |
| Routine nets at birth | `--birth-file` | `DS_Name,year,coverage,blocking_initial_effect,killing_initial_effect,itn_birth_touchpoint` (touchpoint can instead be provided as a flag) |
| Antenatal net delivery | `--anc-file` | `DS_Name,year,coverage,blocking_initial_effect,killing_initial_effect`; additional population/age assumptions apply |
| SMC | `--smc-file` | `DS_Name,year,coverage_u5,cycle,simday` |
| RTS,S | `--rtss-file` | `DS_Name,year,coverage,round,rtss_touchpoints,RTSS_day,initial_killing,decay_time_constant,vaccine,decay_class,deploy_type,distribution_name,listening_duration` |
| PMC | `--pmc-file` | `DS_Name,year,simday,dose,age_days,coverage` |
| LSM | `--lsm-file` | `DS_Name,year,simday,coverage,efficacy,decay_half_life_days` (framework representation based on dummy data) |
| IPTp age-band stand-in | `--iptp-file` | `DS_Name,year,band_min,band_max,dose,coverage,weeks` |
| IPTp subpopulation relay | `--iptp-subpop-file` | `DS_Name,year,dose,coverage`; mutually exclusive with the age-band stand-in |

These are the current loader headers, not full intervention protocols or validated epidemiologic parameters. Check the pinned framework modules and user guide for timing, optional columns, implementation caveats and channel-specific constraints. Coverage and effect fractions are proportions where the channel expects probabilities. Dates and day fields must agree with the framework's applicable clock: CM is on the fixed 2004 clock; some campaign loaders align their file clock from dates or years. Inspect native preflight and the generated deployments to verify that each intended event actually fires before the last survey. Do not invent missing history or unvalidated treatment effects.

Do not use `--no-itn` or `--no-irs` in the shared command if a scenario row is meant to control those interventions. Such flags override intervention delivery, while the scenario-table expander may still require its history paths. The supplied table creates a no-positive-intervention reference arm from explicit synthetic zero anchors and leaves the ITN and IRS flags enabled so the named table plans control delivery.

For the shared layout, an IRS plan belongs under `scenarios/irs/`, SMC under `scenarios/smc/`, birth nets under `scenarios/itn_birth/`, ANC under `scenarios/itn_anc/`, RTS,S under `scenarios/vaccine/`, and PMC under `scenarios/pmc/`. The native table does not provide columns for every newer channel: for IPTp, IPTp relay or LSM, review the direct native CLI flags and their constraints. Do not invent unsupported plan columns.

Review dates and timing against the 2004-01-01 scenario clock and extend the explicit `--through` setting when needed. Inspect native preflight and every generated scenario's positive deployments. Header names alone do not establish scientific validity.

## 5. District-specific transmission and multiple random seeds

For district-specific transmission, pass the optional native `--eir-file district_eir.csv` with columns `DS_Name,annual_eir`. In the starter, both scenarios use the same table:

```csv
DS_Name,annual_eir
PLACEHOLDER_A,5
PLACEHOLDER_B,100
```

The scenario table remains unchanged. A single invocation now builds both district XMLs for each scenario, using each district's own EIR. This produces two run directories and four district simulations. From the project root, using the main README's shared variables:

```bash
for scenario in BASELINE ITN_PLAN; do
  python "$RUNNER" "${COMMON[@]}" \
    --input-dir "$INPUT" --out-root "$RUNS" \
    --eir-file district_eir.csv \
    --scenario "$scenario" --run-id "district_eir_${scenario}" \
    --stage check || break
done
```

Use the main README's build and simulation stages for these run IDs, then compare them with `plot_snt_grid.py --runs district_eir_BASELINE district_eir_ITN_PLAN --runs-dir "$RUNS"`. Each column represents a district and each row a measure; the two intervention arms appear within each panel. For intervention comparisons, use the same EIR file and shared settings across both arms.

For a common-EIR sensitivity instead, use `--annual-eir` with a separate run ID. Do not include the file flag:

```bash
python "$RUNNER" "${COMMON[@]}" \
  --input-dir "$INPUT" --out-root "$RUNS" \
  --annual-eir 50 --scenario BASELINE \
  --run-id baseline_eir50_seed1 --stage check
```

The two flags are mutually exclusive. Omit both to use the original framework default. The value 50 is an illustrative sensitivity, not country evidence. Separate scalar-EIR runs by district remain an alternative for older framework commits or other differing global settings, but are unnecessary for district-specific EIR alone.

The framework includes district calibration and seasonal-shape tools. Inspect their assumptions and required observed incidence, disease surveillance and other country data. The baseline has no calibration data and no claims of accuracy. Groups with different local transmission levels should compare each district to its own matched reference arm, using the same district-specific forcing and seed design.

Use replicate seeds for stochastic uncertainty. For a reviewed two-arm country comparison over all selected districts, for example:

```bash
for seed in 1 2 3; do
  for scenario in BASELINE ITN_PLAN; do
    python "$RUNNER" "${COMMON[@]}" \
      --input-dir "$INPUT" --out-root "$RUNS" \
      --eir-file district_eir.csv \
      --scenario "$scenario" --seed "$seed" \
      --run-id "${scenario}_seed${seed}" --stage all || break 2
  done
done
```

Three seeds are an illustration of the workflow, not a recommendation for sufficient uncertainty analysis. Choose and document the number of replicates, simulated population sizes, scenarios, district selection, validation data and uncertainty analysis before drawing conclusions. Repeat the same seed design consistently across intervention arms. The `--jobs` flag controls concurrent district simulations, not statistical replication; start with one and increase after checking memory, disk and CPU capacity.

Keep each run's manifest, its framework commit, input/config versions and generated scenarios for reproducibility. Output directories may be large; the starter ignores all generated data in Git. Published comparisons should preserve the district and replicate dimensions. The bundled plotter compares run-level monthly outcomes, not replicate uncertainty intervals or pooled national estimates. For a grid, select one matched seed per district/scenario combination (for example, BASELINE_seed1 and ITN_PLAN_seed1).
