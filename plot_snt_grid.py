#!/usr/bin/env python3
"""Plot one SNT figure: districts in columns, measures in rows, scenarios in color.

Requires plot_snt_surveys.py (and, for continuous rows, plot_snt_continuous.py)
from the shared SNT plotters in the same directory. Run folders are selected
explicitly; native run manifests supply district and scenario labels.
"""
from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys
import textwrap
import xml.etree.ElementTree as ET

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

try:
    from plot_snt_surveys import canonical, load_run, MEASURES, DERIVED
except ModuleNotFoundError as exc:
    if exc.name == "snt_paths":
        raise SystemExit("Copy snt_paths.py from OpenMalariaTutorial alongside the plotters.") from exc
    raise

ROOT = Path(__file__).resolve().parent
DEFAULT_MEASURES = (
    "prevalence", "uncomplicated_per_1000", "severe_per_1000",
    "nTreatments1", "inputEIR", "simulatedEIR",
)
CONTINUOUS_LABELS = {
    "GVI_coverage": "GVI coverage\n(continuous)",
    "input_EIR": "Input EIR / timestep\n(continuous)",
    "simulated_EIR": "Simulated EIR / timestep\n(continuous)",
}


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runs-dir", type=Path, default=ROOT / "runs")
    p.add_argument("--runs", nargs="+", required=True, help="Exact run folder names")
    p.add_argument("--districts", nargs="+", help="District names in desired column order (default: manifest order)")
    p.add_argument("--scenarios", nargs="+", help="Scenario names in desired legend order (default: manifest order)")
    p.add_argument("--measures", nargs="+", help="Survey measures; defaults to prevalence, episodes/1,000, treatments and EIR")
    p.add_argument("--continuous-variables", nargs="+", help="Continuous output columns (default: measured GVI coverage if present)")
    p.add_argument("--no-continuous", action="store_true", help="Survey rows only")
    p.add_argument("--origin", type=date.fromisoformat, default=date(2004, 1, 1))
    p.add_argument("--days-per-timestep", type=int, default=5)
    p.add_argument("--intervention-date", type=date.fromisoformat, help="Optional vertical reference line")
    p.add_argument("--independent-y", action="store_true", help="Do not share y scales between districts")
    p.add_argument("--output", type=Path, default=ROOT / "plots" / "snt_grid.png")
    p.add_argument("--csv", type=Path, help="Optional long-form data export")
    p.add_argument("--dpi", type=int, default=160)
    p.add_argument("--title", default="SNT district comparison")
    args = p.parse_args(argv)
    if args.days_per_timestep <= 0 or args.dpi <= 0:
        p.error("Days per timestep and DPI must be positive")
    if args.no_continuous and args.continuous_variables:
        p.error("--no-continuous and --continuous-variables cannot be combined")
    if args.csv and args.csv.resolve() == args.output.resolve():
        p.error("CSV and output paths must differ")
    for items in (args.runs, args.districts, args.scenarios, args.continuous_variables):
        if items is not None and len(items) != len(set(items)):
            p.error("Run IDs, district names, scenario names and variables must be unique")
    return args


def map_runs(args):
    """Support both one run per scenario and one run per district/scenario."""
    mapping = {}
    for run_id in args.runs:
        if not run_id or Path(run_id).name != run_id or run_id in (".", ".."):
            raise ValueError(f"Invalid run ID: {run_id!r}")
        path = args.runs_dir / run_id / "run_manifest.json"
        obj = json.loads(path.read_text(encoding="utf-8"))
        settings = obj.get("settings", {})
        scenario = settings.get("scenario")
        if not isinstance(scenario, str) or not scenario.strip():
            raise ValueError(f"{path}: missing settings.scenario; use runs named with native --scenario")
        if args.scenarios and scenario not in args.scenarios:
            continue
        for record in obj.get("districts", []):
            district = record.get("district")
            if not district or (args.districts and district not in args.districts):
                continue
            if record.get("status") not in ("ran", "analyzed"):
                raise ValueError(f"{run_id}/{district}: simulation did not finish successfully")
            key = district, scenario
            if key in mapping:
                raise ValueError(f"Multiple runs for {key}: select one replicate per district/scenario")
            mapping[key] = (run_id, record, settings)
    districts = args.districts or list(dict.fromkeys(d for d, _ in mapping))
    scenarios = args.scenarios or list(dict.fromkeys(s for _, s in mapping))
    if not districts or not scenarios:
        raise ValueError("No matching districts or scenarios in manifests")
    missing = [(d, s) for d in districts for s in scenarios if (d, s) not in mapping]
    if missing:
        raise ValueError(f"Missing district/scenario combinations: {missing}")
    return districts, scenarios, mapping


def collect_series(args, districts, scenarios, mapping):
    """Use the shared raw survey and continuous parsers; missing rows are explicit."""
    keys = [canonical(m) for m in (args.measures or DEFAULT_MEASURES)]
    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate survey measures")
    row_order = [("survey", key) for key in keys]
    labels = {("survey", key): MEASURES[key][1] if key in MEASURES else DERIVED[key] for key in keys}
    series = {}
    reference_dates = None
    # The baseline and intervention runs must use the same monthly boundaries
    # (different time ranges would otherwise be easy to mistake for an effect).
    for d in districts:
        for s in scenarios:
            run_id, _, _ = mapping[d, s]
            base = load_run(args.runs_dir, run_id, d, [], args.origin)
            dates = pd.DatetimeIndex(base["survey_date"])
            if reference_dates is None:
                reference_dates = dates
            elif not dates.equals(reference_dates):
                raise ValueError(f"{run_id}/{d}: survey dates differ; compare a common simulation horizon")
            # Read all measures in one pass in the usual case; if a measure is
            # unreported, isolate it using the existing reader rather than
            # dropping otherwise valid rows.
            try:
                table = load_run(args.runs_dir, run_id, d, keys, args.origin)
                for key in keys:
                    series[("survey", key), d, s] = (dates, table[key].to_numpy())
            except ValueError:
                for key in keys:
                    try:
                        table = load_run(args.runs_dir, run_id, d, [key], args.origin)
                        series[("survey", key), d, s] = (dates, table[key].to_numpy())
                    except ValueError as exc:
                        # Never turn unavailable observations into zeros.
                        print(f"[WARN] {run_id}/{d}: {key} unavailable: {exc}", file=sys.stderr)

    continuous_vars = args.continuous_variables or ["GVI_coverage"]
    if not args.no_continuous:
        available = []
        for d in districts:
            for s in scenarios:
                run_id, rec, _ = mapping[d, s]
                slug = rec.get("slug") or re.sub(r"[^A-Za-z0-9._-]+", "_", d).strip("_")
                path = args.runs_dir / run_id / "outputs" / f"{slug}_ctsout.txt"
                if rec.get("continuous_requested") is not False and path.is_file():
                    available.append((d, s, run_id))
        if available:
            from plot_snt_continuous import run_output, read_ctsout, find_column
            for key in continuous_vars:
                row = ("continuous", key)
                row_order.append(row)
                labels[row] = CONTINUOUS_LABELS.get(key, key.replace("_", " ") + " (continuous)")
            for d, s, run_id in available:
                path = run_output(args.runs_dir, run_id, d)
                frame = read_ctsout(path)
                dates = pd.Timestamp(args.origin) + pd.to_timedelta(
                    frame["timestep"] * args.days_per_timestep, unit="D"
                )
                for key in continuous_vars:
                    col = find_column(frame, key)
                    if col is not None and frame[col].notna().any():
                        series[("continuous", key), d, s] = (pd.DatetimeIndex(dates), frame[col].to_numpy())
        elif args.continuous_variables:
            raise ValueError("No retained continuous outputs; rerun without --no-continuous")

    rows = []
    for row in row_order:
        if any((row, d, s) in series for d in districts for s in scenarios):
            rows.append(row)
        else:
            if (row[0] == "survey" and args.measures) or (row[0] == "continuous" and args.continuous_variables):
                raise ValueError(f"Requested measure {row[1]!r} is unavailable in every selected run")
            print(f"[INFO] Omitting unavailable row: {row[1]}")
    if not rows:
        raise ValueError("No applicable output measures found")
    return rows, labels, series


def plot(args, districts, scenarios, mapping, rows, labels, series):
    # A common y-axis per measure makes differences between districts visible.
    ncols, nrows = len(districts), len(rows)
    colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    # Unique colors even if the caller selects more than the default cycle.
    if len(scenarios) > len(colors):
        colors = plt.get_cmap("turbo")(np.linspace(0.05, 0.95, len(scenarios)))
    legend_cols = min(len(scenarios), 4)
    legend_rows = (len(scenarios) + legend_cols - 1) // legend_cols
    height = max(4.0, 2.35 * nrows + 1.05 + 0.26 * (legend_rows - 1))
    fig, axes = plt.subplots(
        nrows, ncols, squeeze=False, sharex=True,
        sharey=False if args.independent_y else "row",
        figsize=(max(6.5, 4.3 * ncols + 0.9), height),
    )
    export = []
    for j, district in enumerate(districts):
        # The new native file-based path stores actual values on each district
        # record; fall back to the older scalar-only manifest for legacy runs.
        eirs = [mapping[district, s][1].get("annual_eir", mapping[district, s][2].get("annual_eir"))
                for s in scenarios]
        title = district
        if eirs[0] is not None and all(eir == eirs[0] for eir in eirs):
            title += f"\nAnnual EIR: {float(eirs[0]):g}"
        axes[0, j].set_title(title, fontweight="semibold", fontsize=11)
        for i, row in enumerate(rows):
            ax = axes[i, j]
            missing = []
            for k, scenario in enumerate(scenarios):
                item = series.get((row, district, scenario))
                if item is None:
                    missing.append(scenario)
                    continue
                dates, values = item
                run_id = mapping[district, scenario][0]
                ax.plot(dates, values, color=colors[k], linewidth=1.6, linestyle="-",
                        marker="o" if row[0] == "survey" else None, markersize=2.5)
                if args.csv:
                    export.append(pd.DataFrame({
                        "district": district, "scenario": scenario, "run_id": run_id,
                        "source": row[0], "measure": row[1], "date": dates, "value": values,
                    }))
            if missing:
                ax.text(0.02, 0.02, "Unavailable: " + ", ".join(missing),
                        transform=ax.transAxes, fontsize=8, va="bottom",
                        bbox=dict(facecolor="white", edgecolor="none", alpha=0.85))
            if args.intervention_date:
                ax.axvline(pd.Timestamp(args.intervention_date), color="0.5",
                           linewidth=1, linestyle=":", zorder=0)
            ax.grid(axis="y", alpha=0.22)
            ax.spines[["top", "right"]].set_visible(False)
            if j == 0:
                ax.set_ylabel("\n".join(textwrap.fill(line, 25) for line in labels[row].split("\n")))
            ax.tick_params(labelsize=9)
            if i == nrows - 1:
                ax.set_xlabel("Scenario date")
                locator = mdates.AutoDateLocator(minticks=3, maxticks=6)
                ax.xaxis.set_major_locator(locator)
                ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
    # Shared legend avoids repeating the same labels in every panel.
    handles = [Line2D([0], [0], color=colors[k], linewidth=2, label=s)
               for k, s in enumerate(scenarios)]
    fig.suptitle(args.title, y=1 - 0.12 / height, fontsize=15)
    fig.legend(handles=handles, loc="upper center",
               bbox_to_anchor=(0.5, 1 - 0.40 / height), ncol=legend_cols, frameon=False)
    fig.tight_layout(rect=(0.01, 0.01, 0.995, 1 - (0.68 + 0.26 * legend_rows) / height))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=args.dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {nrows} rows × {ncols} districts: {args.output}")
    if args.csv:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        pd.concat(export, ignore_index=True).to_csv(args.csv, index=False)
        print(f"Saved plot data: {args.csv}")


def main(argv=None):
    args = parse_args(argv)
    try:
        districts, scenarios, mapping = map_runs(args)
        rows, labels, series = collect_series(args, districts, scenarios, mapping)
        plot(args, districts, scenarios, mapping, rows, labels, series)
    except (OSError, ValueError, KeyError, ET.ParseError) as exc:
        raise SystemExit(f"ERROR: {exc}") from exc


if __name__ == "__main__":
    main()
