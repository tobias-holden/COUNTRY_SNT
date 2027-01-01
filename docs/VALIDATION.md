# Validation and framework change register

The repository is a country-specific workflow starter. All supplied district inputs, zero-coverage history anchors and the positive ITN mechanics-test plan are artificial, not estimates of real coverage. No generated run artifacts or observed country data are distributed.

## Tested behavior

The project retains its pinned Git submodule setup. The optional EIR-file implementation is part of the updated native framework, published through the framework branch `glenn-om-case-management`. COUNTRY_SNT must record the exact reviewed framework commit in its parent Git tree. The initializer uses a committed reference-project gitlink (or an explicitly supplied published SHA); no new framework commit is guessed or hardcoded.

The following record summarizes the automated checks performed during the scenario-table and district EIR implementation against archived compatible local framework checkouts and the synthetic COUNTRY_SNT bundle. During this documentation update, the main README's file-based input validation, native check/build loops and XML/manifest audit were also executed successfully on the archived framework checkout. The current remote gitlink and live Docker simulation results were not independently verified.

| Check | Result |
| --- | --- |
| Native table resolution | Both BASELINE and ITN_PLAN rows resolve through the pinned scenario table implementation |
| Required channel histories | Six common histories load; each contains only artificial zero-coverage rows |
| Native `check` and `build` | Succeeded for two districts in each named arm |
| Schema 46 | All four newly built XMLs validated |
| Positive deployment audit | BASELINE has zero positive deployments in both districts; ITN_PLAN adds exactly four positive ITN age-bin deployments in each district |
| Global controls | Both arms generated with 1,000 simulated hosts per district and thirteen survey boundaries; scalar mode uses EIR 100 for both districts and file mode uses 5 and 100 |
| Structural validator | 18 tests passed, including the original 15 tests and three tests for complete, missing/extra, invalid and duplicate EIR data |
| District EIR file mode | Both named scenarios passed native check/build with both districts in one invocation; all four schema-46 XMLs have the requested totals of 5 and 100 |
| XML compatibility | Four file-mode XMLs byte-identical to the previous four separate scalar EIR runs; four common-EIR XMLs byte-identical to the earlier common-EIR runs |
| Framework regression | 19 targeted tests passed (six new EIR tests plus Fourier seasonality, continuous outputs and missing species mix) |
| Plotting | District-specific plotter preserved; validated against artificial analysis-table fixtures |
| Country data/results ignored by Git | Only the supplied input bundle is deliberately unignored |

The baseline XMLs have zero-coverage ITN and IRS deployment blocks because the current builders do not omit every zero-coverage row. This is not delivery of a positive campaign. Positive and zero-coverage blocks were checked directly; live Docker simulation was not performed. Follow the native check/build/run stages in the main README after installing the exact published framework pin. The template is not calibrated or intended to support policy decisions without further data and analysis.

## Reproduce the checks

From the COUNTRY_SNT root, confirm that the recorded gitlink and checked-out framework SHA match and that the native flag is present:

```bash
git ls-tree HEAD -- snt_emod_template
git -C snt_emod_template rev-parse HEAD
python snt_emod_template/simulation_openmalaria/run_simulations/run_intervention_history/run_snt_om.py --help | grep -- --eir-file
```

Run the structural tests after initializing the pinned submodule (the native scenario and EIR table tests are skipped when the corresponding dependency is absent):

```bash
python -m unittest discover -s tests -v
```

For the new example, follow Section 4 of the [main README](../README.md). Validate the bundle including the EIR input, run native preflight and build for BASELINE and ITN_PLAN, and inspect the four generated XMLs. Check that PLACEHOLDER_A receives annual EIR 5, PLACEHOLDER_B receives 100, and that both arms share the same district EIR values and survey boundaries. The manifests should record `annual_eir_source` as file, each district's `annual_eir`, and the EIR input path and checksum. Then run the simulations and generate the two-district grid using the resulting run IDs. Do not treat a successful build or structural validation as a scientific calibration.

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
