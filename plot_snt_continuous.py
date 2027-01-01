#!/usr/bin/env python3
"""Compare continuous OpenMalaria outputs from any set of named SNT runs.

Reads the district-specific *_ctsout.txt files preserved by run_snt_om.py.
By default plots measured GVI coverage and input/simulated EIR, not coverage
inferred from the intervention plan. No OpenMalaria/Docker required for plotting.
"""
from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
from snt_paths import DEFAULT_RUNS
DEFAULT_VARIABLES = ("GVI_coverage", "input_EIR", "simulated_EIR")


def slugify(value: str) -> str:
    """Same district-filename convention as run_snt_om.slug."""
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("_")


def normalize(name: str) -> str:
    return re.sub(r"\s+", "_", name.strip()).casefold()


def read_ctsout(path: Path) -> pd.DataFrame:
    """Read the verified schema-46 format (marker, tab header, numeric rows).

    Header labels may contain spaces; only the rows split on arbitrary
    whitespace. Reject malformed rows instead of silently shifting columns.
    """
    with path.open(encoding="utf-8-sig") as handle:
        marker = handle.readline()
        header = handle.readline().strip()
        if not marker.strip().startswith("##") or not header:
            raise ValueError(f"{path}: missing continuous-output marker/header")
        columns = [re.sub(r"\s+", "_", item.strip()) for item in header.split("\t")]
        if not all(columns) or len(set(map(normalize, columns))) != len(columns):
            raise ValueError(f"{path}: empty or duplicate header label")
        rows = []
        for line_no, line in enumerate(handle, 3):
            if not line.strip():
                continue
            row = line.split()
            if len(row) != len(columns):
                raise ValueError(f"{path}:{line_no}: expected {len(columns)} fields, got {len(row)}")
            try:
                rows.append([float(value) for value in row])
            except ValueError as exc:
                raise ValueError(f"{path}:{line_no}: non-numeric data") from exc
    if not rows:
        raise ValueError(f"{path}: no continuous data rows")
    frame = pd.DataFrame(rows, columns=columns)
    time_col = next((col for col in columns if normalize(col) == "timestep"), None)
    if time_col is None:
        raise ValueError(f"{path}: no timestep column; found {columns}")
    frame = frame.rename(columns={time_col: "timestep"})
    if "simulation_time" in {normalize(c) for c in columns}:
        raise ValueError(f"{path}: initialization reporting is not supported; use duringInit=false")
    times = frame["timestep"]
    if (not np.isfinite(times).all() or (times < 0).any()
            or (times != np.floor(times)).any() or (times.diff().dropna() <= 0).any()):
        raise ValueError(f"{path}: intervention timesteps must be nonnegative, unique, increasing integers")
    frame["timestep"] = times.astype("int64")
    # Keep unavailable values as gaps rather than interpreting them as zero.
    return frame.replace([np.inf, -np.inf], np.nan)


def find_column(frame: pd.DataFrame, name: str):
    return next((col for col in frame.columns if normalize(col) == normalize(name)), None)


def run_output(runs_dir: Path, run_id: str, district: str) -> Path:
    """Find a retained output, checking the manifest if one is available."""
    if not run_id or Path(run_id).name != run_id or run_id in (".", ".."):
        raise ValueError(f"Invalid run folder name: {run_id!r}")
    slug = slugify(district)
    if not slug:
        raise ValueError(f"Invalid district name: {district!r}")
    run = runs_dir / run_id
    path = run / "outputs" / f"{slug}_ctsout.txt"
    manifest = run / "run_manifest.json"
    if manifest.is_file():
        obj = json.loads(manifest.read_text(encoding="utf-8"))
        record = next((d for d in obj.get("districts", []) if d.get("district") == district.strip()), None)
        if not record or record.get("status") not in ("ran", "analyzed"):
            raise ValueError(f"{run_id}: no successful simulation recorded for {district!r}; rerun first")
        if record.get("continuous_requested") is False:
            raise ValueError(f"{run_id}: continuous monitoring was disabled; rerun without --no-continuous")
        if record.get("continuous_output") and (run / record["continuous_output"]).resolve() != path.resolve():
            raise ValueError(f"{run_id}: manifest continuous output differs from expected filename")
    if not path.is_file():
        raise FileNotFoundError(f"{path} not found. Run the patched SNT runner (stage run/all) first.")
    return path


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenarios", nargs="+", required=True,
                        help="Scenario IDs, e.g. T7_BASELINE T7_ITN (or run-folder names with an empty prefix)")
    parser.add_argument("--district", default="TUTORIAL DISTRICT", help="Exact district name")
    parser.add_argument("--runs-dir", type=Path, default=DEFAULT_RUNS,
                        help="Parent containing one run-id folder per scenario; defaults to the tutorial repository's runs/")
    parser.add_argument("--run-prefix", default="test_", help="Run ID = prefix + scenario + suffix (default: test_)")
    parser.add_argument("--run-suffix", default="", help="Optional suffix (e.g. _seed1)")
    parser.add_argument("--variables", nargs="+", help="Output column names (e.g. GVI_coverage simulated_EIR); "
                        "defaults to GVI coverage and both EIR variables")
    parser.add_argument("--origin", type=date.fromisoformat, default=date(2004, 1, 1),
                        help="Date at timestep 0 on the SNT scenario clock (default: 2004-01-01)")
    parser.add_argument("--days-per-timestep", type=int, default=5, help="Timestep duration in days (default: 5)")
    parser.add_argument("--x-axis", choices=("date", "timestep"), default="date")
    parser.add_argument("--deployment-timestep", type=int, action="append", default=[],
                        help="Optional vertical reference marker; repeat for multiple campaigns")
    parser.add_argument("--output", type=Path, default=HERE / "output" / "snt_continuous_comparison.png")
    parser.add_argument("--csv", type=Path, help="Optionally export chosen time series as a combined CSV")
    parser.add_argument("--title", default="SNT continuous intervention outputs")
    args = parser.parse_args(argv)
    if args.days_per_timestep <= 0 or any(t < 0 for t in args.deployment_timestep):
        parser.error("timestep length must be positive and reference timesteps nonnegative")
    if len(set(args.scenarios)) != len(args.scenarios):
        parser.error("scenario IDs must be unique")
    if args.variables and ("timestep" in map(normalize, args.variables)
                           or len(set(map(normalize, args.variables))) != len(args.variables)):
        parser.error("--variables must name unique data columns, not timestep")
    if args.csv and args.output.resolve() == args.csv.resolve():
        parser.error("--csv and --output must be different files")
    return args


def main(argv=None):
    args = parse_args(argv)
    requested = args.variables or DEFAULT_VARIABLES
    # Default layout mirrors the original tutorial: coverage over EIR.
    # If users select both EIR measures, keep them on a common EIR axis.
    variables = [name for name in requested]
    panels = []
    for name in variables:
        if normalize(name) in ("input_eir", "simulated_eir"):
            pair = next((p for p in panels if normalize(p[0]) in ("input_eir", "simulated_eir")), None)
            if pair is not None:
                pair.append(name)
                continue
        panels.append([name])

    runs = []
    exported = []
    warnings = []
    try:
        for scenario in args.scenarios:
            run_id = f"{args.run_prefix}{scenario}{args.run_suffix}"
            path = run_output(args.runs_dir, run_id, args.district)
            frame = read_ctsout(path)
            dates = pd.Timestamp(args.origin) + pd.to_timedelta(frame["timestep"] * args.days_per_timestep, unit="D")
            export = pd.DataFrame({"scenario": scenario, "run_id": run_id, "district": args.district,
                                   "timestep": frame["timestep"], "date": dates})
            for name in variables:
                col = find_column(frame, name)
                if col is None or not frame[col].notna().any():
                    msg = f"{scenario}: {name} missing or contains no finite values in {path}"
                    # Coverage may be omitted by a build when the district has
                    # no GVI components. Do not fabricate a zero baseline.
                    if args.variables is None and normalize(name) == "gvi_coverage":
                        warnings.append(msg)
                        export[name] = np.nan
                        continue
                    raise ValueError(msg + f"; available columns: {list(frame.columns)}")
                export[name] = frame[col]
            exported.append(export)
            runs.append((scenario, path, export))
    except (OSError, ValueError, OverflowError) as exc:
        raise SystemExit(f"ERROR: {exc}") from exc

    fig, axes = plt.subplots(len(panels), 1, figsize=(11, max(4, 3 * len(panels) + 1)),
                             sharex=True, squeeze=False)
    colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    for group, ax in zip(panels, axes[:, 0]):
        is_eir = all(normalize(n) in ("input_eir", "simulated_eir") for n in group)
        is_coverage = len(group) == 1 and normalize(group[0]) in ("gvi_coverage", "itn_coverage")
        any_line = False
        missing = []
        for i, (scenario, _, export) in enumerate(runs):
            x = export["date" if args.x_axis == "date" else "timestep"]
            for name in group:
                if not export[name].notna().any():
                    missing.append(scenario)
                    continue
                style = ":" if normalize(name) == "input_eir" and len(group) > 1 else "-"
                label = f"{scenario} — {name.replace('_', ' ')}" if len(group) > 1 else scenario
                ax.plot(x, export[name], color=colors[i % len(colors)], linestyle=style,
                        linewidth=1.6, label=label)
                any_line = True
        for t in args.deployment_timestep:
            x = pd.Timestamp(args.origin) + pd.Timedelta(days=t * args.days_per_timestep) if args.x_axis == "date" else t
            ax.axvline(x, color="0.45", linestyle="--", linewidth=1)
        if is_eir:
            ax.set_ylabel("EIR per timestep")
            ax.set_title("Continuous EIR")
        else:
            ax.set_ylabel(group[0].replace("_", " "))
            if is_coverage:
                lower, upper = ax.get_ylim()
                ax.set_ylim(min(0, lower), max(1.02, upper))
        if any_line:
            ax.legend(fontsize=8, ncol=2, loc="best")
        if missing:
            ax.text(0.01, 0.02, "Unavailable: " + ", ".join(dict.fromkeys(missing)),
                    transform=ax.transAxes, fontsize=8, va="bottom",
                    bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "none"})
        ax.grid(axis="y", alpha=0.25)
    bottom = axes[-1, 0]
    if args.x_axis == "date":
        locator = mdates.AutoDateLocator(minticks=4, maxticks=10)
        bottom.xaxis.set_major_locator(locator)
        bottom.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
        bottom.set_xlabel("Scenario date")
    else:
        bottom.set_xlabel("OpenMalaria timestep")
    fig.suptitle(f"{args.title} — {args.district}")
    fig.tight_layout()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=160, bbox_inches="tight")
    plt.close(fig)
    if args.csv:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        pd.concat(exported, ignore_index=True).to_csv(args.csv, index=False)
        print(f"Saved data: {args.csv}")
    print(f"Saved plot: {args.output}")
    for scenario, path, _ in runs:
        print(f"{scenario}: {path}")
    for msg in warnings:
        print("WARNING: " + msg + " (not treated as zero).", file=sys.stderr)


if __name__ == "__main__":
    main()
