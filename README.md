# COUNTRY_SNT

**Purpose:** A country-level starter repository for subnational tailoring (SNT) of malaria interventions using the AHADI SNT-OpenMalaria framework. Replace or extend a small synthetic input bundle with the districts in your country, build one OpenMalaria scenario XML per district, run multiple scenario arms and analyze district-specific outcomes.

**The bundled data are entirely synthetic placeholders.** Neither district represents a real place. The two initial scenario-table arms are a one-year mechanics test, not a calibrated malaria model or a basis for intervention policy.

## 1. Prerequisites and repository setup

You need Git, Python 3.9 or newer (a supported recent Python 3 release is recommended), Docker Desktop or Docker Engine for live simulations, and access to the framework GitHub repository and OpenMalaria container.

### First-time setup for the repository owner

Extract the starter so the directory is named `COUNTRY_SNT`. From a Bash or Zsh terminal, open that directory. Use the exact framework commit recorded by your existing pinned SNT project. It must have been committed in its parent repository and pushed to the framework GitHub repository.

```bash
cd /path/to/COUNTRY_SNT

REFERENCE_REPO="/absolute/path/to/existing/pinned/project"
python3 init_framework.py --reference-repo "$REFERENCE_REPO"
```

Alternatively, supply the full commit SHA explicitly:

```bash
python3 init_framework.py --commit YOUR_PUSHED_40_CHARACTER_FRAMEWORK_SHA
```

Run **one** of the two initialization commands. Replace the placeholder path or SHA. The initializer reads only the committed framework gitlink from the reference repository, clones the framework from `https://github.com/tobias-holden/snt_emod_template.git`, checks out that exact commit in detached-HEAD mode, and stages a real Git submodule. It does not copy data from the reference project, run a simulation or push Git changes. It refuses to guess a commit from a branch or overwrite an existing, mismatched submodule.

```bash
git submodule status snt_emod_template
git ls-files --stage snt_emod_template
git -C snt_emod_template rev-parse HEAD
```

The `git ls-files` line should start with mode `160000`, followed by the same SHA reported for the submodule checkout. Only the URL and commit pointer are stored in the parent Git repository; the framework remains an independent dependency. The contents of the dependency itself are governed by its pinned commit.

When you are ready to publish, create an empty GitHub repository called **COUNTRY_SNT** (do not initialize it with a conflicting README). Use a private repository if you expect to handle non-public country data. Review the index and commit only the starter and gitlink:

```bash
git add -- .gitignore README.md requirements.txt \
  init_framework.py validate_inputs.py plot_district_results.py \
  plot_snt_grid.py plot_snt_surveys.py plot_snt_continuous.py snt_paths.py \
  docs/ tests/ IO/simulation_inputs/PLACEHOLDER/ \
  .gitmodules snt_emod_template

git status --short
git diff --cached --stat
git commit -m "Initialize country-level SNT model template"

# Replace YOUR_ACCOUNT with the owner of your newly created repository.
git remote add origin https://github.com/YOUR_ACCOUNT/COUNTRY_SNT.git
git push -u origin main
```

The template does not create a GitHub repository for you. No remote push occurs until you run the last command. See [docs/VALIDATION.md](docs/VALIDATION.md) for the validation record and framework change register.

### Updating an existing starter

If you already initialized an earlier release of COUNTRY_SNT, keep your existing Git metadata, submodule checkout and country inputs. Review and copy the updated scripts, documentation and synthetic scenario bundle into your existing project. Archive or remove the superseded JSON scenario definitions in `configs/` only after preserving any local edits. They are no longer needed because the CSV scenario table is now the authoritative definition of intervention arms. Do not reset or update the framework pin just to adopt this change.

### Setup for users after the owner publishes the repository

```bash
git clone https://github.com/YOUR_ACCOUNT/COUNTRY_SNT.git
cd COUNTRY_SNT
git submodule update --init snt_emod_template
git submodule status snt_emod_template
```

GitHub's Download ZIP feature does not include submodule contents. Use Git to clone the project. The framework may have additional nested submodules for other workflows; initialization of `snt_emod_template` itself is sufficient for this native OpenMalaria workflow. After pulling parent-project updates, repeat `git submodule update --init snt_emod_template`. Do not use `git submodule update --remote` for normal reproducible runs.

### Python and Docker

From the COUNTRY_SNT root, create a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`; the remaining path examples use Bash/Zsh. Start Docker before simulation and pull the framework's existing container image:

```bash
docker info
docker pull multimalmodpy/mmmpy_local:rocky8
```

Input validation, native preflight, XML generation, analysis of completed runs and plotting do not require Docker. Only the actual simulation stages do.

## 2. Repository layout

```text
COUNTRY_SNT/
├── README.md
├── .gitignore
├── .gitmodules                         # generated during initialization
├── requirements.txt
├── init_framework.py                   # one-time Git setup only
├── validate_inputs.py                  # read-only country/scenario input checks
├── plot_district_results.py            # per-district analyzer comparisons
├── plot_snt_grid.py                    # grid of district/measure panels
├── plot_snt_surveys.py                 # shared survey reader and plotter
├── plot_snt_continuous.py              # shared continuous-output reader and plotter
├── snt_paths.py                        # shared plotting paths
├── docs/
│   ├── INPUTS.md
│   ├── SCENARIOS.md
│   └── VALIDATION.md
├── IO/
│   └── simulation_inputs/
│       ├── PLACEHOLDER/                # versioned, synthetic only
│       │   ├── README.md
│       │   ├── cm_history.csv
│       │   ├── district_population.csv
│       │   ├── district_eir.csv        # optional; one annual EIR per district
│       │   ├── vector_abundance.csv
│       │   ├── climate_daily.xlsx
│       │   └── scenarios/
│       │       ├── scenarios.csv
│       │       ├── itn_2004_2025.csv
│       │       ├── itn_births_2004_2025.csv
│       │       ├── itn_anc_2004_2025.csv
│       │       ├── irs_2004_2025.csv
│       │       ├── smc_2004_2025.csv
│       │       ├── vaccine_2004_2025.csv
│       │       └── itn/
│       │           └── itn_plan.csv
│       └── ISO3/                       # your own country data; local by default
├── snt_emod_template/                   # pinned Git submodule
│   ├── IO/                             # framework's own inputs left unchanged
│   └── simulation_openmalaria/
│       └── run_simulations/
│           └── run_intervention_history/
│               ├── run_snt_om.py
│               └── scaffold_snt_om.xml
├── runs/                               # generated, ignored by Git
├── plots/                              # generated, ignored by Git
└── tests/
```

Keep country-specific input data under the parent project's `IO/`, not inside the submodule. This separates country data from the pinned model implementation. Use the native runner's existing `--input-dir`, `--out-root`, `--scenario-table` and `--scenario` flags. There is no simulation launcher or duplicate XML scaffold.

The repository tracks only the synthetic starter input bundle; new country datasets, simulation output, calibration output and plots are ignored by default. Review permissions before deliberately publishing real data or model outputs.

## 3. Required inputs and scenario definition

Four core inputs specify district data. The optional `district_eir.csv` supplies district-specific annual EIR as described in Section 6; it is not required for the original shared-EIR workflow.

| Input | Minimum content per district |
| --- | --- |
| `cm_history.csv` | One initial CM row on 2004-01-01, with year and duration for optional CM plan merging |
| `district_population.csv` | One row: under-five and all-age population |
| `vector_abundance.csv` | One row: recognized species scale factors, at least one positive |
| `climate_daily.xlsx` | One 365-day non-leap rainfall climatology |

The native scenario-table workflow additionally requires the scenario table and, for the shared Ghana-style input layout used by unregistered country codes, six channel history files. The supplied placeholder histories contain one explicit **zero-coverage record per district per channel**. Empty history files are not a reliable substitute because the current loaders need valid rows to infer clocks or calculate year ranges. Some zero-coverage ITN and IRS rows still appear as zero-coverage deployments in generated XML. No positive campaign is delivered in the BASELINE arm. The file names ending in 2004_2025 are native layout conventions; the synthetic histories contain only one record per district in 2004, not an observed twenty-two-year history.

The supplied `scenarios/scenarios.csv` is the authoritative scenario table:

```csv
scen,ITN,ITN_BIRTH,ITN_ANC,IRS,SMC,RTSS,PMC,CM
BASELINE,,,,,,,,
ITN_PLAN,itn_plan,,,,,,,
```

A blank plan cell retains the corresponding shared history; it does not disable the intervention or mean zero observed coverage. In the ITN_PLAN arm, `itn_plan` resolves to `scenarios/itn/itn_plan.csv` and is combined with the shared ITN history. This synthetic plan adds a 60% coverage campaign in all four age bins on 2004-07-01 for both placeholder districts. Neither the campaign effects nor its coverage are country estimates. Other channels have no positive deployment, and both arms share the same CM history.

The baseline needs no observed incidence or calibration file. The climate workbook must still exist at this framework version even if an explicit seasonality override is used. See [docs/INPUTS.md](docs/INPUTS.md) and [docs/SCENARIOS.md](docs/SCENARIOS.md) for the field definitions, paths and clock conventions.

## 4. Build and simulate the placeholder districts

From the COUNTRY_SNT root in Bash or Zsh, with the Python environment active, define the native runner and shared settings:

```bash
FRAMEWORK="$PWD/snt_emod_template"
RUNNER="$FRAMEWORK/simulation_openmalaria/run_simulations/run_intervention_history/run_snt_om.py"
INPUT="$PWD/IO/simulation_inputs/PLACEHOLDER"
RUNS="$PWD/runs"
COMMON=(
  --cm-file cm_history.csv
  --pop-file district_population.csv
  --abundance-file vector_abundance.csv
  --climate-file climate_daily.xlsx
  --scenario-table scenarios/scenarios.csv
  --districts all
  --through 2004-12-31
  --pop-size 1000
  --annual-eir 100
  --lag-days 30
  --seed 1
  --jobs 1
  --no-continuous
)

python validate_inputs.py --input-dir "$INPUT" \
  --scenario-table scenarios/scenarios.csv \
  --through 2004-12-31 --allow-placeholder
```

The validator checks the four core district sets, CM dates, population and vector rows, climate days, filename collisions, and the native scenario-table file references for both arms. Optional channels may target a subset of districts; any referenced district must appear in the core bundle. Stop and fix any failure and review all warnings.

### Preflight and build (no Docker)

```bash
for scenario in BASELINE ITN_PLAN; do
  python "$RUNNER" "${COMMON[@]}" \
    --input-dir "$INPUT" --out-root "$RUNS" \
    --scenario "$scenario" --run-id "placeholder_$scenario" --stage check || break
done

for scenario in BASELINE ITN_PLAN; do
  python "$RUNNER" "${COMMON[@]}" \
    --input-dir "$INPUT" --out-root "$RUNS" \
    --scenario "$scenario" --run-id "placeholder_$scenario" --stage build || break
done
```

Inspect `runs/placeholder_BASELINE/scenarios/` and `runs/placeholder_ITN_PLAN/scenarios/`. Each has one XML per district. For this initial workflow check, both districts intentionally have identical core inputs and both arms use 1,000 simulated hosts per district, annual EIR 100, seed 1 and a survey horizon through December 2004. Section 6 shows how to assign different annual EIRs to districts while retaining the same scenario table. These are explicit CLI settings, **not scenario-table columns**. Both baseline XMLs contain no positive intervention coverage, while each ITN_PLAN XML adds four positive age-bin ITN deployments.

### Run and analyze

With Docker running:

```bash
for scenario in BASELINE ITN_PLAN; do
  python "$RUNNER" "${COMMON[@]}" \
    --input-dir "$INPUT" --out-root "$RUNS" \
    --scenario "$scenario" --run-id "placeholder_$scenario" --stage all || break
done
```

Always specify `--stage check`, `build`, `run`, `analyze` or `all` explicitly; the native default is not a safe preflight-only mode. To request continuous monitoring, remove `--no-continuous` from COMMON, then use new run IDs. For analysis of existing simulations, use `--stage analyze` with the exact previously used run ID and output root.

## 5. Add your country and districts

Copy the starter bundle to your own country directory (replace XXX with the country's code):

```bash
ISO3=XXX
INPUT="$PWD/IO/simulation_inputs/$ISO3"

if [ ! -e "$INPUT" ]; then
  cp -R "$PWD/IO/simulation_inputs/PLACEHOLDER" "$INPUT"
else
  echo "Country folder already exists: $INPUT"
fi
```

Replace every placeholder district and value in the four core inputs, the optional district EIR table if using it, **and** review all scenario history and plan files. Use only country-specific district IDs, sources and documented assumptions. The zero histories are mechanics-test anchors, not instructions to assume that any country's historical coverage was zero. For a channel with no actual historical deployments, retain explicit zero-coverage anchors only if the modeling assumption is justified and documented. Update the named scenario rows and add plan CSVs according to [docs/SCENARIOS.md](docs/SCENARIOS.md).

The native expander selects its layout by the country input directory's name: new country codes use the supplied Ghana-style history filenames, whereas registered layouts such as TGO may require different file names and folders. Review the pinned framework's `scenario_table.py` if a country layout differs; the validator uses the same native expansion logic.

Review and adjust COMMON for the country's survey horizon, calibrated forcing, simulated population, seed and other global settings. If you change a filename or horizon, pass the same settings to the validator. Use country-specific output folders and run IDs:

```bash
python validate_inputs.py --input-dir "$INPUT" \
  --scenario-table scenarios/scenarios.csv

python "$RUNNER" "${COMMON[@]}" \
  --input-dir "$INPUT" --out-root "$RUNS/$ISO3" \
  --scenario BASELINE --run-id baseline_seed1 --stage check
```

Do not pass `--allow-placeholder` for real country data. Replace COMMON's synthetic settings before using the command for a real country. Passing structural validation does not establish scientific accuracy; check provenance, district selection, native preflight and scenario XMLs. `--districts all` selects CM districts joined with population, not a national registry. For a pilot subset, edit the COMMON array to specify an exact comma-separated list of district identifiers instead.

## 6. Multiple scenarios, district-specific EIR and replicates

Each row of the scenario table selects the shared histories plus its named intervention plans. Add rows and plan files to represent your country's business-as-usual and alternative intervention strategies. When districts share the same global settings, use one native invocation per scenario, with distinct run IDs for each replicate. When districts need different transmission intensities, supply the optional EIR table while preserving one native invocation per scenario. Avoid embedding CLI-only settings (EIR, seed, popSize, simulation horizon) as arbitrary columns in the scenario table; the pinned framework does not read those columns as overrides.

### District-specific transmission intensity

Annual entomological inoculation rate (EIR) measures infectious mosquito bites over a year; the OpenMalaria entomology input uses an adult reference. The framework accepts either one positive `--annual-eir` value applied to every selected district or an optional district-keyed `--eir-file`. If neither is supplied, the original placeholder EIR is used. The two flags are mutually exclusive, and neither belongs in the intervention scenario table. Different rainfall profiles can change the timing of transmission, and vector abundance scale factors determine the relative species composition; neither is an absolute EIR input. Increasing rainfall equally throughout the year or multiplying all vector scale factors by the same constant does not increase the total annual EIR.

For a clearer synthetic comparison, keep the district populations, case-management coverage, vector composition, rainfall profiles, scenario table, simulated host counts and seed unchanged, but use different annual EIR settings:

| District | Annual EIR | BASELINE | ITN_PLAN |
| --- | ---: | --- | --- |
| PLACEHOLDER_A | 5 | No positive campaign | 60% synthetic ITN campaign |
| PLACEHOLDER_B | 100 | No positive campaign | 60% synthetic ITN campaign |

These values are illustrative lower- and higher-transmission settings, not calibrated estimates. For country modeling, use appropriate calibrated EIRs and report the associated uncertainties.

#### Preferred workflow: one EIR input table, one run per scenario

The synthetic bundle includes `IO/simulation_inputs/PLACEHOLDER/district_eir.csv`:

```csv
DS_Name,annual_eir
PLACEHOLDER_A,5
PLACEHOLDER_B,100
```

Use one row per district, the exact existing DS_Name and a finite positive annual EIR. Extra unselected district rows are allowed by the native preflight, but every selected district must have a unique entry. The country-level validator checks the full country bundle, including missing and extra district IDs. The patched builder splits each district's total annual EIR across that district's species using the existing relative abundances and retains the existing seasonality rules. This is an optional model input, not automatic calibration; the actual simulated EIR can differ from the input.

From the COUNTRY_SNT root, activate the Python environment and define FRAMEWORK, RUNNER, RUNS and COMMON as in Section 4. Use the following alternative shared settings without the common `--annual-eir 100` override. Keep the same population size, scenario table, lag, seed and horizon:

```bash
INPUT="$PWD/IO/simulation_inputs/PLACEHOLDER"
EIR_COMMON=(
  --cm-file cm_history.csv
  --pop-file district_population.csv
  --abundance-file vector_abundance.csv
  --climate-file climate_daily.xlsx
  --scenario-table scenarios/scenarios.csv
  --eir-file district_eir.csv
  --districts all
  --through 2004-12-31
  --pop-size 1000
  --lag-days 30
  --seed 1
  --jobs 1
  --no-continuous
)

python validate_inputs.py --input-dir "$INPUT" \
  --scenario-table scenarios/scenarios.csv \
  --eir-file district_eir.csv --through 2004-12-31 --allow-placeholder
```

Set STAGE to `check`, then `build`, then `all` with Docker running. Rerun the loop for each stage after the preceding stage succeeds.

```bash
STAGE=check

for scenario in BASELINE ITN_PLAN; do
  python "$RUNNER" "${EIR_COMMON[@]}" \
    --input-dir "$INPUT" --out-root "$RUNS" \
    --scenario "$scenario" --run-id "district_eir_${scenario}" \
    --stage "$STAGE" || break
done
```

This generates two run folders, each with both districts:

```text
runs/
├── district_eir_BASELINE/
│   └── scenarios/
│       ├── PLACEHOLDER_A_scenario.xml
│       └── PLACEHOLDER_B_scenario.xml
└── district_eir_ITN_PLAN/
    └── scenarios/
        ├── PLACEHOLDER_A_scenario.xml
        └── PLACEHOLDER_B_scenario.xml
```

The native runner verifies the sum of the annualEIR attributes across species in each generated district XML against its table value. Each successful district manifest record contains `annual_eir` and `annual_eir_source`, and the run manifest records the absolute file path and SHA-256 of the loaded EIR CSV under `eir_input`. Keep run IDs distinct when changing data, monitoring settings or framework versions.

#### Alternative workflow: separate runs (compatible with the earlier scalar-only framework)

Run each district/scenario pair as a separate native invocation without using the EIR table or changing the scenario table. From the COUNTRY_SNT root, activate the Python environment and define FRAMEWORK, RUNNER, RUNS and COMMON as in Section 4. Return INPUT to the synthetic bundle if you previously selected a country directory. Set STAGE to `check` for preflight and `build` to inspect the generated XMLs; after both stages pass, set it to `all` and rerun the loop with Docker running to simulate and analyze the four arms.

```bash
INPUT="$PWD/IO/simulation_inputs/PLACEHOLDER"
STAGE=check

for district in PLACEHOLDER_A PLACEHOLDER_B; do
  case "$district" in
    PLACEHOLDER_A) eir=5 ;;
    PLACEHOLDER_B) eir=100 ;;
  esac

  for scenario in BASELINE ITN_PLAN; do
    python "$RUNNER" "${COMMON[@]}" \
      --input-dir "$INPUT" --out-root "$RUNS" \
      --districts "$district" --annual-eir "$eir" \
      --scenario "$scenario" \
      --run-id "${district}_${scenario}_eir${eir}" \
      --stage "$STAGE" || break 2
  done
done
```

The later `--districts` and `--annual-eir` values override those in COMMON. The scenario table still controls intervention schedules; the annual EIR input override is held constant across the two scenarios for a given district, while realized simulated EIR can change in response to interventions. Keep all run IDs distinct from the common-EIR runs in Section 4:

```text
runs/
├── PLACEHOLDER_A_BASELINE_eir5/
├── PLACEHOLDER_A_ITN_PLAN_eir5/
├── PLACEHOLDER_B_BASELINE_eir100/
└── PLACEHOLDER_B_ITN_PLAN_eir100/
```

Each folder contains one district's simulation, a manifest with its settings and district status, and analysis outputs after the `all` stage. Check that the district's XML has the intended total annual EIR (the sum across vector species), and that every manifest completes successfully. Use new run IDs when changing model settings, inputs or monitoring options so the runner cannot reuse incompatible previous results.

For a larger country, group districts with the same appropriate EIR or invoke the runner separately for each district with its calibrated EIR and scenario ID. Keep the mapping of district to EIR and other calibration inputs under versioned, appropriate access controls. This separate-run method remains useful with older framework commits or when districts also require other distinct CLI settings. With the EIR-table feature installed, prefer the one-run-per-scenario workflow above.

### Other scenario comparisons and replicates

For EIR sensitivity, retain the same scenario row and use a separate `--annual-eir` argument after COMMON (the later CLI override wins). This isolates the sensitivity experiment from the underlying intervention strategy. Choose separate run IDs for different random seeds, population sizes and other settings. See [docs/SCENARIOS.md](docs/SCENARIOS.md) for detailed table semantics, optional channels, multiple seeds and district-specific EIR.

## 7. Inspect results and plot district comparisons

Each run folder contains its manifest, XMLs, raw outputs and logs. The analyzer writes `analysis/analyzer_monthly.csv` and `analysis/summary_by_year.csv`. The district field is `DS_Name`; one row per district, month and selected age group is available in the monthly table. If continuous reporting is enabled, per-district continuous output is retained in `outputs/`.

### Separate plots for each district

After completing both common-EIR synthetic scenario arms in Section 4, plot and export a comparison:

```bash
python plot_district_results.py \
  --runs-dir "$RUNS" \
  --runs placeholder_BASELINE placeholder_ITN_PLAN \
  --districts all --age 0-90 --measure prevalence \
  --output-dir "$PWD/plots/placeholder_comparison"
```

The script reads the monthly analyzer output, checks that compared runs contain the requested districts and identical dates, produces a separate plot for each district, and exports the combined district-month-run values. Prevalence is a proportion. Other supported measures include clinical incidence, severe incidence and death incidence as events per person per year. A completely unavailable measure is reported rather than filled with zero. Partial missing values are retained as gaps. The framework's own comparison utility is also available, for example:

```bash
python "$FRAMEWORK/simulation_openmalaria/run_simulations/run_intervention_history/compare_prevalence.py" \
  "$RUNS/placeholder_BASELINE" "$RUNS/placeholder_ITN_PLAN" \
  --district "PLACEHOLDER_A" --age 0-90 --monthly
```

For the separate district-specific EIR runs in Section 6, compare one district's two scenario arms at a time. For example, the prevalence comparison for PLACEHOLDER_A is:

```bash
python plot_district_results.py \
  --runs-dir "$RUNS" \
  --runs PLACEHOLDER_A_BASELINE_eir5 PLACEHOLDER_A_ITN_PLAN_eir5 \
  --districts PLACEHOLDER_A --age 0-90 --measure prevalence \
  --output-dir "$PWD/plots/PLACEHOLDER_A"
```

Use the corresponding two EIR-100 run IDs, district name and output directory to plot PLACEHOLDER_B. The analyzer-based plotter expects the requested districts to appear in every compared run and cannot create a single grid from separate district runs.

### Grid of district and measure comparisons

Use `plot_snt_grid.py` to compare multiple districts and intervention scenarios in a single figure. It uses the native run manifests to associate each run with its scenario and district(s); run names do not need to follow a specific naming pattern. It reuses the shared readers in `plot_snt_surveys.py` and `plot_snt_continuous.py`. Keep both shared plotters and their common `snt_paths.py` helper alongside the grid plotter in the COUNTRY_SNT root. No simulation or Docker is required to plot completed runs.

Each column represents a district, each row a measure, and each scenario is shown in a consistent color. Y-axis scales are shared within each row by default, allowing direct comparison of transmission and disease burden across districts. The column heading uses the applied annual EIR in the district's manifest record (or the common scalar setting in older manifests) when all selected scenarios for the district share that value. The shared survey reader uses all-age raw survey outputs, excluding the initial survey marker, and labels complete monthly intervals by their ending survey dates.

The default grid includes the following rows when they are available:

| Measure argument | Y-axis variable |
| --- | --- |
| `prevalence` | Patent prevalence (%) |
| `uncomplicated_per_1000` | Uncomplicated episodes per 1,000 hosts per monthly interval |
| `severe_per_1000` | Severe episodes per 1,000 hosts per monthly interval |
| `nTreatments1` | First-line treatments per monthly interval |
| `inputEIR` | Survey input EIR per timestep |
| `simulatedEIR` | Survey simulated EIR per timestep |
| `GVI_coverage` | Continuous GVI coverage, when retained |

Continuous monitoring is disabled by COMMON in Section 4, so the default mechanics test has six survey rows (12 panels for two districts) rather than a seventh GVI coverage row. The grid does not invent missing measures or assume that missing continuous coverage means zero. An unavailable default row is omitted if it has no observations in any selected run; partial availability is annotated. Explicitly requested measures that are unavailable in every run raise an error.

#### Common-EIR multi-district runs

```bash
python plot_snt_grid.py \
  --runs-dir "$RUNS" \
  --runs placeholder_BASELINE placeholder_ITN_PLAN \
  --districts PLACEHOLDER_A PLACEHOLDER_B \
  --scenarios BASELINE ITN_PLAN \
  --intervention-date 2004-07-01 \
  --output "$PWD/plots/common_eir_grid.png" \
  --csv "$PWD/plots/common_eir_grid.csv"
```

#### District-specific EIR runs using the input table

```bash
python plot_snt_grid.py \
  --runs-dir "$RUNS" \
  --runs district_eir_BASELINE district_eir_ITN_PLAN \
  --districts PLACEHOLDER_A PLACEHOLDER_B \
  --scenarios BASELINE ITN_PLAN \
  --intervention-date 2004-07-01 \
  --output "$PWD/plots/district_eir_grid.png" \
  --csv "$PWD/plots/district_eir_grid.csv"
```

#### Separate district-specific EIR runs (scalar-only alternative)

```bash
python plot_snt_grid.py \
  --runs-dir "$RUNS" \
  --runs \
    PLACEHOLDER_A_BASELINE_eir5 \
    PLACEHOLDER_A_ITN_PLAN_eir5 \
    PLACEHOLDER_B_BASELINE_eir100 \
    PLACEHOLDER_B_ITN_PLAN_eir100 \
  --districts PLACEHOLDER_A PLACEHOLDER_B \
  --scenarios BASELINE ITN_PLAN \
  --intervention-date 2004-07-01 \
  --output "$PWD/plots/district_comparison.png" \
  --csv "$PWD/plots/district_comparison.csv"
```

The grid requires a successful run for each requested district/scenario combination, with matching survey boundaries and one replicate per combination. It supports one multi-district run per scenario or separate runs for each district/scenario pair. If multiple replicates are available, select a matched seed for the displayed comparison; this plotter does not pool replicates or estimate uncertainty.

#### Select variables and output options

```bash
python plot_snt_grid.py \
  --runs-dir "$RUNS" \
  --runs \
    PLACEHOLDER_A_BASELINE_eir5 \
    PLACEHOLDER_A_ITN_PLAN_eir5 \
    PLACEHOLDER_B_BASELINE_eir100 \
    PLACEHOLDER_B_ITN_PLAN_eir100 \
  --measures prevalence nUncomp nSevere simulatedEIR \
  --no-continuous \
  --output "$PWD/plots/district_comparison_compact.png"
```

Additional supported survey variables are `nHost`, `nPatent`, `nTreatments2`, `nTreatments3`, `nIndDeaths` and `nDirDeaths`, together with the default measures and the raw episode counts `nUncomp` and `nSevere`. When comparing countries or districts with different simulated population sizes, use normalized measures or appropriately justified rates instead of absolute counts. The survey grid's prevalence is a percentage and its episode measures are per interval (or per 1,000 hosts per interval), not the same units as the analyzer-based plotter's prevalence proportion and annualized incidence.

| Option | Use |
| --- | --- |
| `--districts` | Select district names and column order (quote names with spaces) |
| `--scenarios` | Select scenario IDs and color/legend order |
| `--measures` | Select survey variables in row order |
| `--continuous-variables GVI_coverage input_EIR simulated_EIR` | Include specified continuous variables when monitoring was enabled; survey and continuous EIR are separate rows |
| `--no-continuous` | Omit continuous rows |
| `--independent-y` | Allow independent y-axis scales, rather than sharing scales across districts |
| `--intervention-date 2004-07-01` | Mark the example campaign date (change this to match the actual experiment) |
| `--dpi 300` | Increase raster export resolution |
| `--output plots/district_comparison.pdf` | Export the grid as PDF |
| `--csv plots/district_comparison.csv` | Export plotted data in long form, with source, date, district, scenario, run ID, measure and value |

For the native command help:

```bash
python plot_snt_grid.py --help
```

For country-specific runs under `runs/$ISO3/`, pass that directory as `--runs-dir` (and the correct IDs). Each model is an independent district simulation; this repository does not implement human movement or transmission coupling. Do not sum district prevalence or assume that simulated host counts represent district populations. For national aggregation, use calibrated district- and age-specific results, independent appropriate population denominators and an explicitly justified weighting method.

## 8. What needs to change before a credible country analysis?

The minimal template tests the workflow. It is not a calibrated country model. The pinned runner supports an optional district-specific annual EIR table or a common override per invocation, but uses a fixed 2004-01-01 scenario-clock origin, shared scaffold demography and a finite set of vector species and bionomics. New country codes without dedicated metadata use the framework's shared vector parameters, which are not country estimates. Supplying a `vectors.csv` alone does not register new bionomics in this framework version. Review these limitations and calibrate each district before using model results for intervention decisions.

All framework implementation stays at the recorded commit. If a country requires additional species, country-specific bionomics, a different model start clock or new scenario-table conventions, propose and test those changes in the independent framework repository before updating the parent project's submodule pin. See [docs/INPUTS.md](docs/INPUTS.md) and [docs/SCENARIOS.md](docs/SCENARIOS.md).

## 9. Update the framework deliberately

After framework maintainers push a reviewed new commit, update the pin only if you intend to change the model version:

```bash
git -C snt_emod_template fetch origin
git -C snt_emod_template checkout --detach NEW_PUSHED_FRAMEWORK_SHA
git add -- snt_emod_template
git diff --cached --submodule=short
git commit -m "Update pinned SNT framework"
git push origin main
```

Replace the SHA placeholder before running the command. Revalidate the country configuration, remake XMLs and rerun relevant experiments after changing the framework version. Preserve prior run manifests and data provenance.
