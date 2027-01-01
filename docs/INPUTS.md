# Country input data dictionary

Use the filenames in the native runner's explicit file flags. The filenames are relative to the supplied `--input-dir`. Four files are the core district inputs, with an optional fifth file for district-specific annual EIR. The scenario-table workflow also requires the table and its referenced common history and named plan files. Keep the framework's existing IO files separate from country-owned input data.

## District identifiers

Use one stable district name or ID throughout the bundle: `DS_Name` in the CSVs and `adm2` in the climate workbook. Use text identifiers; prefix numeric codes (for example, a code like 001 becomes ADM2_001). Preserve spelling, case and punctuation; no leading or trailing whitespace and no commas inside district names because the native selection flag uses comma separation. The native runner creates filesystem-safe slugs for district output filenames. Distinct IDs must not result in the same slug, including case-insensitive collisions on common filesystems.

One district may have many CM records, but it must have exactly one population row, one vector-abundance row and one climatology covering each day of the year. A district absent from population can otherwise be silently left out of the native runner's all-district selection; the supplied validator checks all district sets for equality.

## 1. Case-management history — cm_history.csv

Flag: `--cm-file`. Required columns:

| Column | Type | Definition |
| --- | --- | --- |
| `DS_Name` | Text | Exact district ID |
| `date` | ISO date | Calendar date that the coverage level takes effect |
| `simday` | Positive integer | Days since 2004-01-01 plus one |
| `coverage_u5` | Proportion 0–1 | Under-five uncomplicated care-seeking coverage |
| `coverage_o5` | Proportion 0–1 | Over-five uncomplicated care-seeking coverage |
| `severe_cov` | Proportion 0–1 | Severe care-seeking coverage |
| `year` | Integer | Optional for the basic history, supplied to support the plan merger and should agree with date |
| `duration` | Positive integer, days | Required for the native CM plan merger; supplied in the placeholder history |

Include exactly one initial row per district on 2004-01-01 (simday 1), and optionally additional rows when coverage changes. Use one row per activation date and district; rows at different dates define different periods. The earliest row becomes the initial health system, so leaving it implicit can inadvertently apply a later policy to earlier years. The runner joins population data to compute the clinical coverage weighted by under-five and over-five population. Severe coverage is passed separately. Do not enter percentages as whole numbers (30% is 0.30).

The native clock is fixed: **day 1 = 2004-01-01**. Calendar leap days are counted in event dates and survey boundaries even though rainfall climatologies use 365 days. This is not a five-day timestep count. For Excel or LibreOffice, calculate simday using an actual date cell: `=date_cell-DATE(2004,1,1)+1`. Export the date in YYYY-MM-DD format and simday as an integer. In Python:

```python
from datetime import date
simday = (date.fromisoformat("2026-01-01") - date(2004, 1, 1)).days + 1
```

Real histories may start later than 2004. For this version, either reconstruct the required earlier coverage history using documented, defensible assumptions and clearly label it, or propose a reviewed framework clock change. Do not silently relabel calendar dates to make them pass.

If you later use the native CM plan-merge feature (`--cm-plan-file`), the baseline history additionally requires a `duration` column, and the plan has its own required columns and clock checks. The supplied history includes year and duration to facilitate CM plan merging, while no CM alternative is included by default. The synthetic day-1 history spans the 366-day calendar year of 2004.

## 2. District population — district_population.csv

Flag: `--pop-file`. Required columns:

| Column | Type | Definition |
| --- | --- | --- |
| `DS_Name` | Text | Exact district ID |
| `population_u5` | Nonnegative count or estimate | Population below age 5 |
| `population_all_age` | Positive count or estimate | Total population, including those below age 5 |

The all-age count must be positive and no smaller than the under-five count. These are real district populations or explicitly documented estimates, not the model's simulated population. The runner uses the under-five fraction to weight care-seeking and may use counts for optional ANC and demographic approximations. `--pop-size` specifies simulated hosts per district and has a separate purpose. In this baseline, no actual district is represented by the arbitrary placeholder counts.

## 3. Vector distribution — vector_abundance.csv

Flag: `--abundance-file`. Include `DS_Name` and one or more of these recognized species columns:

```text
gambiae_scale_factor
funestus_scale_factor
nili_scale_factor
coluzzii_scale_factor
arabiensis_scale_factor
pharoensis_scale_factor
```

Use nonnegative relative scale factors. Include at least one positive value in each district. Zero means a species is absent from the modeled mix; missing values should not be used to imply zero. The factors are relative, not absolute mosquito population counts, and need not sum to one. The framework splits the district's total annual EIR among positive factors proportionally. One positive factor of 1 is enough for the synthetic baseline; real projects need an evidence-based mix.

**Country-specific caveat:** This framework version selects built-in vector metadata using the name of the input directory, uppercased. It has dedicated tables for GHA and TGO and otherwise uses shared bionomics (including Ghana-derived gambiae and funestus values). In a folder named GHA, the runner also remaps `coluzzii_scale_factor` to `pharoensis_scale_factor` for its legacy data convention. Verify that special case before using your own file. A new `vectors.csv` input alone does not change this hardcoded selection. Extending the supported species set and bionomics requires a reviewed framework change, not merely an extra CSV column.

## 4. Climate — climate_daily.xlsx

Flag: `--climate-file`. The first worksheet must contain these headers (additional metadata columns are not required):

| Column | Type | Definition |
| --- | --- | --- |
| `adm2` | Text | Identical to DS_Name |
| `steps` | Integer 1–365 | Day of a non-leap climatological year, not simday |
| `rainfall` | Nonnegative finite number | Daily rainfall in a consistent unit (prefer mm/day if available) |

Use exactly one row per day and district for this starter's strict validator. If real records cover multiple years, construct a documented common non-leap daily climatology before running the validator. Handle missing observations and leap-day treatment deliberately; do not silently fill missing days with zero. The annual total for each district must be positive when deriving rainfall seasonality. The runner sums daily values into monthly totals and shifts the resulting shape by the rainfall-to-EIR lag, normalizing to monthly shares; it does **not** derive annual EIR from rainfall magnitude. The default lag of 30 days is an assumption to calibrate, not a universal truth.

The pinned runner requires the workbook and its columns even when using a supplied monthly shape or Fourier override. For an evidence-based monthly shape, provide a separate `--season-file` CSV with `DS_Name,share_1,...,share_12` and nonnegative monthly shares that sum to a positive number for each included district. For a district-specific rainfall lag, `--lag-file` accepts `DS_Name,lag_days`, with whole-day values 0–365. Do not use missing-rainfall fallback as if it represents local measurements. The starter validator intentionally requires a complete climatology even if a separate monthly shape is later specified; if a project deliberately uses another forcing method, retain a clearly documented compatible climate file and review native preflight.

## 5. Optional annual EIR — district_eir.csv

Native flag: `--eir-file`. This optional CSV defines a constant annual input entomological inoculation rate (EIR) for each district, on the OpenMalaria input scale (infectious bites per person per year). The filename is relative to `--input-dir`; it does not belong in the scenario-table cells.

| Column | Type | Definition |
| --- | --- | --- |
| `DS_Name` | Text | Exact district ID, matching the other district input files |
| `annual_eir` | Finite number greater than zero | Total annual input EIR for that district |

The supplied synthetic example is:

```csv
DS_Name,annual_eir
PLACEHOLDER_A,5
PLACEHOLDER_B,100
```

Provide exactly one row for each district. Duplicate identifiers, missing selected districts, blank values, nonnumeric values, zero, negative values, NaN and infinity are rejected. Additional valid rows for unselected districts are allowed by the native runner, so a complete country table can be reused for a district subset. The COUNTRY_SNT structural validator checks equality of the full district sets, so the complete bundle should have an EIR row for every district whenever file mode is used.

Pass `--eir-file district_eir.csv` to both intervention arms in the example. Do not combine it with `--annual-eir`; that scalar option instead applies one value to every selected district. When neither is passed, the original framework default is retained. The file is not read automatically merely because it exists in the input directory.

Annual EIR sets the total input transmission magnitude, the relative species scale factors split that total, and rainfall or explicit seasonal shares control its within-year shape. Changing rainfall magnitude or multiplying all relative vector factors by a constant is not a substitute for specifying different annual EIRs. The annual input EIR is not necessarily the realized simulated EIR; inspect the simulation outcomes separately.

For the bundled example, after defining INPUT in the main README:

```bash
python validate_inputs.py --input-dir "$INPUT" \
  --scenario-table scenarios/scenarios.csv \
  --eir-file district_eir.csv \
  --through 2004-12-31 --allow-placeholder
```

Omit `--allow-placeholder` and set the appropriate end date for real country data. At the native runner's build stage, check each district's generated vector XML and run manifest. The manifest records each district's `annual_eir` and `annual_eir_source` (file in this mode), and the top-level `eir_input` records the resolved input path and SHA-256 checksum.

The values 5 and 100 are artificial mechanics-test values, not calibrated transmission estimates. Replace both with defensible district estimates and record their provenance, calibration assumptions and uncertainty. Keep transmission inputs matched across intervention arms unless transmission itself is the experimental factor.

## 6. Add a district

1. Choose its stable text district ID.
2. Add a day-1 CM row and later history if available.
3. Add one population row.
4. Add one vector row with the district's positive species mix.
5. Add a complete 365-row rainfall climatology in the workbook with matching `adm2`.
6. If using the optional EIR table, add the exact district identifier and its calibrated annual EIR. Review every scenario-history and named plan file. Add the district where the real history or prospective plan applies; explicitly document justified zero coverage rather than copying placeholder values. Remove all references to leftover placeholder districts.
7. Run the structural validator on the entire country bundle with `--scenario-table scenarios/scenarios.csv` and, if using the EIR table, `--eir-file district_eir.csv`. Then run native `--stage check` with the intended district selection and EIR mode.
8. Inspect the district list and generated XML. If adding districts to a previously simulated scenario, use a new run ID to avoid mixing old and new country compositions.

The input validator checks core structure and ranges and, when a scenario table is specified, native file expansion and referenced district IDs. It does not establish scientific accuracy or validate all intervention schedule semantics. Record sources, geographic boundary versions, years, transformations, missingness and uncertainty with the real data under suitable access controls. Never identify artificial placeholder values as observations or a calibrated model.
