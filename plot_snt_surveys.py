#!/usr/bin/env python3
"""Compare monthly survey outputs for named SNT scenarios; no Docker required."""
from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
from snt_paths import DEFAULT_RUNS
# IDs from the SNT analyzer's measure dictionary. EIR is not age-stratified.
MEASURES = {
    "nHost": (0, "Hosts at survey"),
    "nPatent": (3, "Patent infections at survey"),
    "nTreatments1": (11, "First-line treatments / interval"),
    "nTreatments2": (12, "Second-line treatments / interval"),
    "nTreatments3": (13, "Third-line treatments / interval"),
    "nUncomp": (14, "Uncomplicated episodes / interval"),
    "nSevere": (15, "Severe episodes / interval"),
    "nIndDeaths": (18, "Indirect deaths / interval"),
    "nDirDeaths": (19, "Direct deaths / interval"),
    "inputEIR": (35, "Input EIR per timestep"),
    "simulatedEIR": (36, "Simulated EIR per timestep"),
}
DERIVED = {
    "prevalence": "Patent prevalence (%)",
    "uncomplicated_per_1000": "Uncomplicated episodes / 1,000 hosts",
    "severe_per_1000": "Severe episodes / 1,000 hosts",
}
DEFAULT_MEASURES = ("prevalence", "nUncomp", "nSevere", "nTreatments1")
ARM_LABELS = {
    "A": "A — Weak CM, no ITN", "B": "B — Weak CM, ITN",
    "C": "C — Strong CM, no ITN", "D": "D — Strong CM, ITN",
}


def canonical(name):
    """Accept case-insensitive measure names or the supported raw numeric IDs."""
    for key, (code, _) in MEASURES.items():
        if name.casefold() == key.casefold() or name == str(code):
            return key
    for key in DERIVED:
        if name.casefold() == key.casefold():
            return key
    raise ValueError(f"Unknown measure {name!r}. Choose from {', '.join((*MEASURES, *DERIVED))}.")


def load_run(runs_dir, run_id, district, measures, origin):
    if not run_id or Path(run_id).name != run_id or run_id in (".", ".."):
        raise ValueError(f"Invalid run ID: {run_id!r}")
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", district).strip("_")
    if not slug:
        raise ValueError("District must produce a nonempty filename")
    run = runs_dir / run_id
    manifest = run / "run_manifest.json"
    if manifest.is_file():
        record = next((d for d in json.loads(manifest.read_text(encoding="utf-8")).get("districts", [])
                       if d.get("district") == district.strip()), None)
        if not record or record.get("status") not in ("ran", "analyzed"):
            raise ValueError(f"{run_id}: no successful simulation for {district!r}; use --stage run/all")
    xml_path = run / "scenarios" / f"{slug}_scenario.xml"
    output = run / "outputs" / f"{slug}_output.txt"
    xml = ET.parse(xml_path).getroot()
    tokens = [(node.text or "").strip() for node in xml.findall("monitoring/surveys/surveyTime")]
    if len(tokens) < 2 or any(not re.fullmatch(r"\d+d", t) for t in tokens):
        raise ValueError(f"{xml_path}: explicit SNT survey days are required")
    days = np.array([int(t[:-1]) for t in tokens])
    if days[0] != 1 or np.any(np.diff(days) <= 0):
        raise ValueError(f"{xml_path}: expected increasing survey days starting at day 1")
    dates = pd.DatetimeIndex(pd.Timestamp(origin) + pd.to_timedelta(days - 1, unit="D"))
    if not dates.is_month_start.all() or not dates.equals(pd.date_range(dates[0], periods=len(dates), freq="MS")):
        raise ValueError(f"{xml_path}: expected consecutive monthly survey boundaries")
    raw = pd.read_csv(output, sep=r"\s+", header=None)
    if raw.shape[1] != 4:
        raise ValueError(f"{output}: expected four survey output columns")
    raw.columns = ["survey", "age_group", "measure_id", "value"]
    raw = raw.apply(pd.to_numeric, errors="raise")
    for col in ("survey", "age_group", "measure_id"):
        if not np.isfinite(raw[col]).all() or (raw[col] != np.floor(raw[col])).any():
            raise ValueError(f"{output}: invalid {col}")
    if set(raw.survey.unique()) != set(range(1, len(days)+1)):
        raise ValueError(f"{output}: survey IDs do not match XML schedule")
    # Exclude initial marker, so every row has a complete monthly interval.
    indices = pd.RangeIndex(2, len(days)+1)
    table = pd.DataFrame({"survey": indices, "interval_start": dates[:-1],
                          "survey_date": dates[1:]})
    cache = {}

    def values(key):
        if key not in cache:
            code, _ = MEASURES[key]
            age_mask = raw.age_group.eq(0) if code in (35, 36) else raw.age_group.gt(0)
            rows = raw.loc[raw.measure_id.eq(code) & age_mask & raw.survey.isin(indices)]
            if rows.empty or not np.isfinite(rows.value).all():
                raise ValueError(f"{output}: missing or invalid {key} ({code})")
            series = rows.groupby("survey").value.sum().reindex(indices)
            if series.isna().any():
                raise ValueError(f"{output}: incomplete {key} ({code}) across monthly surveys")
            cache[key] = series.to_numpy(dtype=float)
        return cache[key]

    for key in measures:
        if key in MEASURES:
            table[key] = values(key)
        else:
            hosts = values("nHost")
            if (hosts <= 0).any():
                raise ValueError(f"{output}: nonpositive host denominator")
            numerator, multiplier = {
                "prevalence": ("nPatent", 100),
                "uncomplicated_per_1000": ("nUncomp", 1000),
                "severe_per_1000": ("nSevere", 1000),
            }[key]
            table[key] = multiplier * values(numerator) / hosts
    return table


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scenarios", nargs="+", required=True)
    p.add_argument("--district", default="TUTORIAL DISTRICT")
    p.add_argument("--runs-dir", type=Path, default=DEFAULT_RUNS, help="Defaults to the tutorial repository runs/")
    p.add_argument("--run-prefix", default="factorial_")
    p.add_argument("--run-suffix", default="")
    p.add_argument("--measures", nargs="+", default=list(DEFAULT_MEASURES),
                   help="Names or supported raw measure IDs; default: %(default)s")
    p.add_argument("--origin", type=date.fromisoformat, default=date(2004, 1, 1))
    p.add_argument("--post-intervention", action="store_true",
                   help="Only intervals beginning on or after --intervention-date")
    p.add_argument("--intervention-date", type=date.fromisoformat,
                   help="Effective intervention date (YYYY-MM-DD); required for post-intervention "
                        "plots except the original factorial A–D runs, which default to 2004-12-31")
    p.add_argument("--title", default="SNT monthly survey outputs",
                   help="Figure title (district and period are appended)")
    p.add_argument("--output", type=Path, default=HERE / "output" / "snt_survey_comparison.png")
    p.add_argument("--csv", type=Path, help="Optional combined monthly data CSV")
    args = p.parse_args(argv)
    # Preserve the original Tutorial 7 factorial convention, without applying
    # the 2004 intervention date to unrelated SNT runs.
    if (args.intervention_date is None and args.run_prefix == "factorial_"
            and set(args.scenarios).issubset(ARM_LABELS)):
        args.intervention_date = date(2004, 12, 31)
    if args.post_intervention and args.intervention_date is None:
        p.error("--post-intervention requires --intervention-date YYYY-MM-DD for custom runs")
    try:
        measures = [canonical(m) for m in args.measures]
        if len(set(measures)) != len(measures) or len(set(args.scenarios)) != len(args.scenarios):
            raise ValueError("Select unique measures and scenarios")
        if args.csv and args.csv.resolve() == args.output.resolve():
            raise ValueError("CSV and plot paths must be different")
        runs = []
        for scenario in args.scenarios:
            run_id = args.run_prefix + scenario + args.run_suffix
            frame = load_run(args.runs_dir, run_id, args.district, measures, args.origin)
            if args.post_intervention:
                frame = frame.loc[frame.interval_start >= pd.Timestamp(args.intervention_date)].copy()
            if frame.empty:
                raise ValueError(f"{run_id}: no complete monthly intervals in requested period")
            frame.insert(0, "district", args.district)
            frame.insert(0, "run_id", run_id)
            frame.insert(0, "scenario", scenario)
            runs.append((scenario, frame))
    except (OSError, ValueError, ET.ParseError) as exc:
        p.error(str(exc))

    fig, axes = plt.subplots(len(measures), 1, figsize=(11, 2.7*len(measures)+1.1),
                             sharex=True, squeeze=False)
    # Match plot_snt_continuous.py: map colors to the supplied scenario order.
    colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    for key, ax in zip(measures, axes[:, 0]):
        for i, (scenario, frame) in enumerate(runs):
            label = ARM_LABELS.get(scenario, scenario) if args.run_prefix == "factorial_" else scenario
            ax.plot(frame.survey_date, frame[key], marker="o", markersize=3,
                    linewidth=1.7, label=label, color=colors[i % len(colors)],
                    linestyle="-")
        if not args.post_intervention and args.intervention_date is not None:
            ax.axvline(pd.Timestamp(args.intervention_date), color="0.45",
                       linestyle=":", linewidth=1.2)
        ax.set_ylabel(MEASURES[key][1] if key in MEASURES else DERIVED[key])
        ax.grid(axis="y", alpha=0.25)
    axes[0, 0].legend(ncol=2, fontsize=9)
    locator = mdates.AutoDateLocator(minticks=4, maxticks=9)
    axes[-1, 0].xaxis.set_major_locator(locator)
    axes[-1, 0].xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
    axes[-1, 0].set_xlabel("Survey date (end of preceding monthly interval)")
    period = "Post-intervention" if args.post_intervention else "All monthly intervals"
    fig.suptitle(f"{args.title} — {args.district} | {period}")
    fig.tight_layout()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved plot: {args.output}")
    if args.csv:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        pd.concat([frame for _, frame in runs], ignore_index=True).to_csv(args.csv, index=False)
        print(f"Saved data: {args.csv}")


if __name__ == "__main__":
    main()
