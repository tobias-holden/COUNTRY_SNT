# Validation and framework change register

The repository is a country-specific workflow starter. All supplied district inputs, zero-coverage history anchors and the positive ITN mechanics-test plan are artificial, not estimates of real coverage. No generated run artifacts or observed country data are distributed.

## Tested behavior

The project retains its existing pinned Git submodule setup. The initializer uses the committed reference-project gitlink (or an explicitly supplied pushed SHA); no framework commit is guessed or hardcoded. The previous local initialization and clean-clone tests used the archived compatible source. The scenario-table revision was tested against that same compatible local framework. The opt-in district EIR extension was tested on a separate local framework checkout and against the COUNTRY_SNT synthetic bundle; it must be committed and pushed in the independent framework repository before the updated parent gitlink is published.

| Check | Result |
| --- | --- |
| Native table resolution | Both BASELINE and ITN_PLAN rows resolve through the pinned scenario table implementation |
| Required channel histories | Six common histories load; each contains only artificial zero-coverage rows |
| Native `check` and `build` | Succeeded for two districts in each named arm |
| Schema 46 | All four newly built XMLs validated |
| Positive deployment audit | BASELINE has zero positive deployments in both districts; ITN_PLAN adds exactly four positive ITN age-bin deployments in each district |
| Global controls | Both arms generated with 1,000 simulated hosts, annual EIR 100 and thirteen survey boundaries |
| Structural validator | 18 tests passed, including the original 15 tests and three tests for complete, missing/extra, invalid and duplicate EIR data |
| District EIR file mode | Both named scenarios passed native check/build with both districts in one invocation; all four schema-46 XMLs have the requested totals of 5 and 100 |
| XML compatibility | Four file-mode XMLs byte-identical to the previous four separate scalar EIR runs; four common-EIR XMLs byte-identical to the earlier common-EIR runs |
| Framework regression | 19 targeted tests passed (six new EIR tests plus Fourier seasonality, continuous outputs and missing species mix) |
| Plotting | District-specific plotter preserved; validated against artificial analysis-table fixtures |
| Country data/results ignored by Git | Only the supplied input bundle is deliberately unignored |

The baseline XMLs have zero-coverage ITN and IRS deployment blocks because the current builders do not omit every zero-coverage row. This is not delivery of a positive campaign. Positive and zero-coverage blocks were checked directly; live Docker simulation was not performed. Follow the native check/build/run stages after installing the exact published framework pin. The template is not calibrated or intended to support policy decisions without further data and analysis.

Run the structural tests after initializing the pinned submodule (the native scenario and EIR table tests are skipped when the corresponding dependency is absent):

```bash
python -m unittest discover -s tests -v
```

## Framework change register

**Framework change: optional district-specific annual EIR.** The district EIR extension adds the native CSV reader `district_eir.py`, extends `run_snt_om.py` with preflight, per-district metadata and manifest input hashing, and adds an optional EIR argument to `task_and_builders.py`. The default and scalar EIR XML behavior is unchanged. The two EIR flags are mutually exclusive, and file mode rejects missing selected districts, duplicate IDs and nonpositive/nonfinite values. The scenario table uses the existing native `--scenario` and `--scenario-table` options; input and output paths use the existing `--input-dir` and `--out-root` options. The JSON configurations were removed from the parent project. The scenario-table resolver's current country-specific history layout, empty-file limitations, and zero-coverage builder behavior are retained. The strict validator uses the framework's own table resolver without changing source files.

| Current limitation | Possible future framework change (not implemented) |
| --- | --- |
| Six common histories are expected by the shared layout; some loaders reject empty data | Explicit support for disabled channels or intentional empty histories |
| EIR file is one constant input annual EIR per district; no automatic calibration | Develop and validate calibrated district-specific EIR estimates, with uncertainty |
| Fixed 2004-01-01 simulation clock | Generalize start date and synchronize all clocks |
| Fixed species map and built-in country bionomics | Read validated country-specific metadata |
| Named scenario expansion uses country-specific directory conventions | Register country layouts or generalize layout configuration |
| Independent district simulations | Explicit population-weighted aggregation or coupled spatial modeling if justified |
