# COUNTRY_SNT

**Purpose:** A country-level starter repository for subnational tailoring (SNT) of malaria interventions using the AHADI SNT-OpenMalaria framework. Replace or extend a small synthetic input bundle with the districts in your country, build one OpenMalaria scenario XML per district, run multiple scenario arms and analyze district-specific outcomes.

**The bundled data are entirely synthetic placeholders.** Neither district represents a real place. The example compares two intervention scenarios in two districts with different annual EIR inputs, using one native run per scenario. It is a one-year mechanics test, not a calibrated malaria model or a basis for intervention policy.

## 1. Prerequisites and repository setup

You need Git, Python 3.9 or newer (a supported recent Python 3 release is recommended), Docker Desktop or Docker Engine for live simulations, and access to the framework GitHub repository and OpenMalaria container.

### Clone the published repository (recommended)

Copy this repository's HTTPS URL from GitHub and replace the placeholder below. The local directory can be named COUNTRY_SNT even if the remote repository has a different name.

```bash
git clone REPOSITORY_HTTPS_URL COUNTRY_SNT
cd COUNTRY_SNT
git submodule update --init snt_emod_template
git submodule status snt_emod_template
```

The parent repository records the exact commit of the `snt_emod_template` framework containing the optional `--eir-file` implementation. That commit is published through the framework branch `glenn-om-case-management`; the parent gitlink, not the moving branch tip, controls reproducibility. This is independent of the pin used by other SNT projects. Do not substitute a different checkout, assume that an older tutorial project has the same pin, or use `git submodule update --remote` for normal operation.

GitHub's Download ZIP feature does not include the submodule contents. Use Git to clone the repository. The framework may have additional nested submodules for other workflows; initializing `snt_emod_template` itself is sufficient for the native OpenMalaria workflow.

### Update an existing clone

Commit or preserve any local changes before updating. From the COUNTRY_SNT root:

```bash
git switch main
git pull --ff-only origin main
git submodule update --init snt_emod_template
git submodule status snt_emod_template
```

The update checks out the commit recorded in the parent; it does not pull a newer framework branch into the model. Keep your country-owned inputs, previous simulation outputs and manifests. See Section 9 for instructions on deliberately updating to another reviewed framework commit.

### Initialize a new repository from the starter files (owner only)

This is only needed when creating a new independent Git repository from a copy of the starter, rather than cloning the published COUNTRY_SNT repository. Use a published framework commit that supports `--eir-file`, ideally the exact gitlink in an up-to-date COUNTRY_SNT reference checkout. Do not reference an older tutorial pin that lacks the new flag.

```bash
cd /path/to/new/COUNTRY_SNT
REFERENCE_REPO="/absolute/path/to/existing/COUNTRY_SNT"
python3 init_framework.py --reference-repo "$REFERENCE_REPO"
```

Alternatively, supply the full reviewed and published commit SHA explicitly:

```bash
python3 init_framework.py --commit YOUR_PUSHED_40_CHARACTER_FRAMEWORK_SHA
```

Run only one initializer command. The initializer reads the committed gitlink or supplied SHA, clones the framework from `https://github.com/tobias-holden/snt_emod_template.git`, checks out that exact commit, and stages a real Git submodule. It does not guess a commit, run simulations or push Git changes.

```bash
git submodule status snt_emod_template
git ls-files --stage snt_emod_template
git -C snt_emod_template rev-parse HEAD
```

The index entry begins with mode `160000` and the SHA must match the submodule checkout. Create an empty remote repository only if publishing a new independent project. Review and stage the starter files (not your private inputs or output directories), commit, then set the new remote and push. The example below assumes a newly initialized `main` branch:

```bash
git add -- .gitignore README.md requirements.txt \
  init_framework.py validate_inputs.py plot_district_results.py \
  plot_snt_grid.py plot_snt_surveys.py plot_snt_continuous.py snt_paths.py \
  docs/ tests/ IO/simulation_inputs/PLACEHOLDER/ \
  .gitmodules snt_emod_template

git status --short
git diff --cached --stat
git commit -m "Initialize country-level SNT model template"

git remote add origin NEW_REPOSITORY_HTTPS_URL
git push -u origin main
```

Replace NEW_REPOSITORY_HTTPS_URL with the URL of the actual empty repository. Use a private repository if you plan to work with non-public data, and review access permissions before publishing any such data. Refer to [docs/VALIDATION.md](docs/VALIDATION.md) for the validation record and framework change register.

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

Confirm the pinned framework supports district-specific EIR (after activating the environment):

```bash
python snt_emod_template/simulation_openmalaria/run_simulations/run_intervention_history/run_snt_om.py --help | grep -- --eir-file
```

If the option is missing, check that you have cloned or pulled the current parent repository and initialized its recorded submodule. Older framework commits retain the scalar-EIR workflow but cannot run the file-based example.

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

Keep country-specific input data under the parent project's `IO/`, not inside the submodule. This separates country data from the pinned model implementation. Use the native runner's `--input-dir`, `--out-root`, `--scenario-table`, `--scenario` and optional `--eir-file` flags. There is no simulation launcher or duplicate XML scaffold.

The repository tracks only the synthetic starter input bundle; new country datasets, simulation output, calibration output and plots are ignored by default. Review permissions before deliberately publishing real data or model outputs.

## 3. Required inputs and scenario definition

Four core files are required to specify district data. The optional fifth file, `district_eir.csv`, supplies district-specific annual EIR and is used in the recommended example. The common-EIR workflow does not require it.

| Input | Minimum content per district |
| --- | --- |
| `cm_history.csv` | One initial CM row on 2004-01-01, with year and duration for optional CM plan merging |
| `district_population.csv` | One row: under-five and all-age population |
| `vector_abundance.csv` | One row: recognized species scale factors, at least one positive |
| `climate_daily.xlsx` | One 365-day non-leap rainfall climatology |
| `district_eir.csv` (optional) | Exact district ID and one finite, strictly positive annual EIR |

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

### District-specific transmission settings

The example uses annual EIRs of 5 and 100 to distinguish two synthetic transmission settings while keeping vector composition, rainfall, population, case-management history and seed the same. Each row in the intervention scenario table applies to both districts. Annual EIR measures infectious mosquito bites over a year; the OpenMalaria entomology input uses an adult reference. These values are illustrative, not calibrated country estimates.

```csv
DS_Name,annual_eir
PLACEHOLDER_A,5
PLACEHOLDER_B,100
```

This file is supplied as `IO/simulation_inputs/PLACEHOLDER/district_eir.csv`.

| District | Input annual EIR | BASELINE | ITN_PLAN |
| --- | ---: | --- | --- |
| PLACEHOLDER_A | 5 | No positive campaign | 60% synthetic ITN campaign |
| PLACEHOLDER_B | 100 | No positive campaign | 60% synthetic ITN campaign |

The runner splits each district's annual EIR across its vector species in their relative abundance proportions. Seasonality is still derived from each district's climate and lag (unless another shape is specified). Rainfall magnitude and relative vector abundance do not set the total annual EIR. The actual simulated EIR can respond to interventions and differ from the input forcing.

### Configure shared parameters

From the COUNTRY_SNT root in Bash or Zsh, with the Python environment active, define the native runner, inputs, and outputs. The COMMON array intentionally contains **neither** `--annual-eir` nor `--eir-file`; choose the transmission input explicitly for each invocation. This preserves compatibility with the alternative workflows in Section 6. Recreate COMMON from this block if you used an earlier version containing a scalar override.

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
  --lag-days 30
  --seed 1
  --jobs 1
  --no-continuous
)
```

### Validate the inputs

```bash
python validate_inputs.py --input-dir "$INPUT" \
  --scenario-table scenarios/scenarios.csv \
  --eir-file district_eir.csv \
  --through 2004-12-31 --allow-placeholder
```

The validator checks the four core district sets, CM dates, population and vector rows, climate days, filename collisions, native scenario-table file references, and the optional EIR file. The stricter country-level validator requires this table to match the full country input bundle. Native preflight requires one unique finite positive value for each selected district and permits valid additional rows for unselected districts. Stop and fix any failure and review all warnings.

### Preflight and build (no Docker)

```bash
for scenario in BASELINE ITN_PLAN; do
  python "$RUNNER" "${COMMON[@]}" \
    --input-dir "$INPUT" --out-root "$RUNS" \
    --eir-file district_eir.csv \
    --scenario "$scenario" --run-id "district_eir_${scenario}" \
    --stage check || break
done

for scenario in BASELINE ITN_PLAN; do
  python "$RUNNER" "${COMMON[@]}" \
    --input-dir "$INPUT" --out-root "$RUNS" \
    --eir-file district_eir.csv \
    --scenario "$scenario" --run-id "district_eir_${scenario}" \
    --stage build || break
done
```

This produces two run folders, each containing one XML per district:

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

Both arms use 1,000 simulated hosts per district, seed 1, and a survey horizon through December 2004. Both BASELINE XMLs contain no positive campaign coverage; each ITN_PLAN XML adds four positive age-bin ITN deployments. The total annual EIR in each district's XML is checked against the EIR table. Distinct run IDs preserve any earlier common-EIR or separate-district simulations.

### Verify the generated XMLs and manifests

```bash
python - <<'PYTHON'
import json
from pathlib import Path
import xml.etree.ElementTree as ET

expected = {"PLACEHOLDER_A": 5, "PLACEHOLDER_B": 100}

for scenario in ("BASELINE", "ITN_PLAN"):
    folder = Path("runs") / f"district_eir_{scenario}"
    manifest = json.loads((folder / "run_manifest.json").read_text())
    assert manifest["exit_code"] == 0
    assert {d["district"] for d in manifest["districts"]} == set(expected)
    print(scenario, manifest["eir_input"])
    for district in manifest["districts"]:
        tree = ET.parse(folder / district["scenario"])
        total = sum(float(node.attrib["annualEIR"])
                    for node in tree.iter("seasonality")
                    if "annualEIR" in node.attrib)
        assert abs(total - expected[district["district"]]) < 1e-6
        assert abs(total - district["annual_eir"]) < 1e-6
        assert district["annual_eir_source"] == "file"
        print(district["district"], total, district["status"])
PYTHON
```

The EIR totals should be 5 and 100 in both arms. The native manifest records the applied annual EIR and its source in each district record, and the absolute input file path and its SHA-256 under `eir_input`. The recorded values are the configured input EIR, not measurements of realized transmission. Retain the manifest and original table to make the experiment reproducible.

### Run and analyze

After both preflight and build pass, start Docker and run:

```bash
for scenario in BASELINE ITN_PLAN; do
  python "$RUNNER" "${COMMON[@]}" \
    --input-dir "$INPUT" --out-root "$RUNS" \
    --eir-file district_eir.csv \
    --scenario "$scenario" --run-id "district_eir_${scenario}" \
    --stage all || break
done
```

Always specify `--stage check`, `build`, `run`, `analyze` or `all` explicitly; the native default is not a safe preflight-only mode. To request continuous monitoring, remove `--no-continuous` from COMMON and use new run IDs. To analyze existing outputs, use `--stage analyze` with the same scenario, settings, run ID and output root as the earlier run. Do not reuse a run ID for different input data or model settings. See Section 7 for the grid comparison.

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

Replace every placeholder district and value in the four core inputs, the optional district EIR table (if using it), and all applicable scenario-history and plan files. Use only country-specific district IDs, sources and documented assumptions. The zero histories are mechanics-test anchors, not instructions to assume that any country's historical coverage was zero. For a channel with no actual historical deployments, retain explicit zero-coverage anchors only if the modeling assumption is justified and documented. Update the named scenario rows and add plan CSVs according to [docs/SCENARIOS.md](docs/SCENARIOS.md). Do not use the supplied synthetic transmission levels as country calibration.

The native expander selects its layout by the country input directory's name: new country codes use the supplied Ghana-style history filenames, whereas registered layouts such as TGO may require different names and folders. Review the pinned framework's `scenario_table.py` if a country layout differs; the validator uses the same native expansion logic.

Adjust COMMON first for the country's survey horizon, simulated population, seed, district selection and other global settings. The following commands use the country directory and assume you prepared a district-specific EIR table; replace the illustrative validator horizon with the same final date as in COMMON. If you change any filenames, pass the corresponding file flags to both the validator and native runner.

```bash
python validate_inputs.py --input-dir "$INPUT" \
  --scenario-table scenarios/scenarios.csv \
  --eir-file district_eir.csv \
  --through 2004-12-31

python "$RUNNER" "${COMMON[@]}" \
  --input-dir "$INPUT" --out-root "$RUNS/$ISO3" \
  --eir-file district_eir.csv \
  --scenario BASELINE --run-id baseline_seed1 --stage check
```

Do not pass `--allow-placeholder` for real country data. Replace the starter horizon and every synthetic setting with reviewed country choices. Passing structural validation does not establish scientific accuracy; check provenance, district selection, native preflight and scenario XMLs. `--districts all` selects CM districts joined with population, not a national registry. For a pilot subset, edit COMMON to specify an exact comma-separated list of district identifiers instead. The complete country EIR table may still contain other districts. If you choose a common EIR instead, omit `--eir-file` from both commands and pass only the common scalar to the runner.

## 6. Optional transmission modes, additional scenarios and replicates

Each row of the scenario table selects shared histories plus named intervention plans. Add rows and plan files for additional country strategies, with a distinct run ID per scenario and replicate. EIR, population size, seed and horizon are native runner settings, not scenario-table columns.

### Select the appropriate EIR mode

| Runner arguments | Behavior |
| --- | --- |
| `--eir-file district_eir.csv` | One configured annual input EIR per selected district (recommended) |
| `--annual-eir 100` | One common annual input EIR across all selected districts |
| Neither flag | Original framework placeholder EIR |
| Both flags | Configuration error; the flags are mutually exclusive |

The optional EIR input requires `DS_Name,annual_eir` with one exact district identifier and a finite number greater than zero per row. Duplicate names, invalid values or missing selected districts fail native preflight. No missing value is imputed, zero is not a supported input, and a configured annual EIR is constant for a district during the run. Additional valid rows for unselected districts are permitted. Read [docs/INPUTS.md](docs/INPUTS.md) for the data dictionary. The file and any supporting calibration records should be preserved alongside the scenario table and other inputs.

### Alternative: common EIR for all districts

To reproduce the original common-EIR example, rerun the Section 4 COMMON definition (with neither EIR flag), then select a scalar instead of a file. If you previously selected a real country directory, reset INPUT for this example.

```bash
INPUT="$PWD/IO/simulation_inputs/PLACEHOLDER"

for scenario in BASELINE ITN_PLAN; do
  python "$RUNNER" "${COMMON[@]}" \
    --input-dir "$INPUT" --out-root "$RUNS" \
    --annual-eir 100 \
    --scenario "$scenario" --run-id "placeholder_${scenario}" \
    --stage check || break
done
```

Replace `check` with `build` and then `all` after verification and with Docker running for the simulation stage. The common-EIR run IDs are distinct from the recommended district EIR file runs.

### Alternative: separate runs for each district

For an older scalar-only framework, or when districts require differing global CLI settings beyond EIR, use a separate invocation for each district/scenario pair. This is no longer necessary for a district-specific EIR input alone.

```bash
INPUT="$PWD/IO/simulation_inputs/PLACEHOLDER"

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
      --stage check || break 2
  done
done
```

Run the same stages as above. The later `--districts` option overrides the original district selection in COMMON. The four run IDs remain useful for comparison with existing outputs from the earlier workflow:

```text
runs/
├── PLACEHOLDER_A_BASELINE_eir5/
├── PLACEHOLDER_A_ITN_PLAN_eir5/
├── PLACEHOLDER_B_BASELINE_eir100/
└── PLACEHOLDER_B_ITN_PLAN_eir100/
```

### Sensitivities and replicates

For an EIR sensitivity analysis, use a different input EIR table (or a different scalar) and new run IDs, keeping the intervention strategy fixed. For comparing intervention scenarios across the same districts, preserve the district-specific EIRs and match the seed design between arms. For stochastic replicates, use a separate run ID for every seed and scenario. See [docs/SCENARIOS.md](docs/SCENARIOS.md) for concrete commands and guidance on control settings and replicate comparisons.

## 7. Inspect results and plot district comparisons

Each run folder contains its manifest, XMLs, raw outputs and logs. The analyzer writes `analysis/analyzer_monthly.csv` and `analysis/summary_by_year.csv`. The district field is `DS_Name`; one row per district, month and selected age group is available in the monthly table. If continuous reporting is enabled, per-district continuous output is retained in `outputs/`.

### Separate plots for each district

After completing the file-based EIR scenario arms in Section 4, plot and export a comparison:

```bash
python plot_district_results.py \
  --runs-dir "$RUNS" \
  --runs district_eir_BASELINE district_eir_ITN_PLAN \
  --districts all --age 0-90 --measure prevalence \
  --output-dir "$PWD/plots/district_eir_comparison"
```

The script reads the monthly analyzer output, checks that compared runs contain the requested districts and identical dates, produces a separate plot for each district, and exports the combined district-month-run values. Prevalence is a proportion. Other supported measures include clinical incidence, severe incidence and death incidence as events per person per year. A completely unavailable measure is reported rather than filled with zero. Partial missing values are retained as gaps. The framework's own comparison utility is also available, for example:

```bash
python "$FRAMEWORK/simulation_openmalaria/run_simulations/run_intervention_history/compare_prevalence.py" \
  "$RUNS/district_eir_BASELINE" "$RUNS/district_eir_ITN_PLAN" \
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

#### Recommended: district-specific EIR runs using the input table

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

#### Alternative: common-EIR multi-district runs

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
  --runs district_eir_BASELINE district_eir_ITN_PLAN \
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

Replace the SHA placeholder with the intended published framework commit, which may be a merge commit on `glenn-om-case-management`. Do not pin the moving branch itself or an unpublished local commit. Verify that `git ls-tree HEAD -- snt_emod_template` and `git -C snt_emod_template rev-parse HEAD` report the intended SHA. Revalidate the country configuration, remake XMLs and rerun relevant experiments after changing the framework version. Preserve prior run manifests and data provenance.
