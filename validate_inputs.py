#!/usr/bin/env python3
"""Check a country input bundle before invoking the native model runner.

The checks are intentionally stricter than native preflight: no silent district
drops, missing vector rows, or rainfall fallback in the core country files.
This is a read-only structural check, not a scientific calibration.
"""
from __future__ import annotations

import argparse
import csv
from datetime import date
import importlib.util
from pathlib import Path
import re
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
ORIGIN = pd.Timestamp("2004-01-01")
FILES = {
    "cm_file": "cm_history.csv",
    "pop_file": "district_population.csv",
    "abundance_file": "vector_abundance.csv",
    "climate_file": "climate_daily.xlsx",
}
REQUIRED = {
    "cm_file": ["DS_Name", "date", "simday", "coverage_u5", "coverage_o5", "severe_cov"],
    "pop_file": ["DS_Name", "population_u5", "population_all_age"],
    "abundance_file": ["DS_Name"],
    "climate_file": ["adm2", "steps", "rainfall"],
}
VECTOR = {
    "funestus_scale_factor", "gambiae_scale_factor", "nili_scale_factor",
    "coluzzii_scale_factor", "arabiensis_scale_factor", "pharoensis_scale_factor",
}


def slugify(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("_")


def validate(folder: Path, files=None, through=None, allow_placeholder=False):
    files = {**FILES, **(files or {})}
    errors, warnings = [], []
    tables, names = {}, {}

    def fail(message):
        errors.append(message)

    def numeric(frame, col, title, low=None, high=None, integer=False):
        v = pd.to_numeric(frame[col], errors="coerce")
        bad = ~np.isfinite(v.astype(float))
        if low is not None:
            bad |= v < low
        if high is not None:
            bad |= v > high
        if integer:
            bad |= v % 1 != 0
        if bad.any():
            fail(f"{title}: {int(bad.sum())} invalid {col} value(s); check missing values and ranges.")
        return v

    for key, required in REQUIRED.items():
        path = folder / files[key]
        id_col = required[0]
        try:
            if key == "climate_file":
                df = pd.read_excel(path, dtype={id_col: "string"})
            else:
                df = pd.read_csv(path, dtype={id_col: "string"})
        except Exception as exc:
            fail(f"{path}: cannot read ({type(exc).__name__}: {exc})")
            continue
        missing = set(required) - set(df.columns)
        if missing:
            fail(f"{path.name}: missing columns {', '.join(sorted(missing))}")
            continue
        if df.empty:
            fail(f"{path.name}: no rows")
            continue
        col = df[id_col]
        invalid = col.isna() | col.str.strip().eq("") | col.ne(col.str.strip())
        if invalid.any():
            fail(f"{path.name}: {int(invalid.sum())} blank or whitespace-padded district identifier(s).")
        valid = col.dropna().astype(str)
        for name in sorted(set(valid)):
            slug = slugify(name)
            try:
                float(name)
                numeric_name = True
            except ValueError:
                numeric_name = False
            if "," in name or not slug or slug in {".", ".."} or numeric_name:
                fail(f"{path.name}: {name!r} is not a safe text district identifier. Prefix numeric IDs and avoid commas.")
        names[key] = set(valid)
        tables[key] = df

    if names:
        reference = names.get("pop_file", set().union(*names.values()))
        for key, district_names in names.items():
            missing = sorted(reference - district_names)
            extra = sorted(district_names - reference)
            if missing or extra:
                fail(f"{files[key]}: district mismatch versus population (missing={missing[:10]}, extra={extra[:10]}).")
        union = set().union(*names.values())
        slug_names = {}
        for name in sorted(union):
            slug_names.setdefault(slugify(name).casefold(), []).append(name)
        for slug, colliding in slug_names.items():
            if len(colliding) > 1:
                fail(f"District filename collision for {slug!r}: {colliding}.")
        placeholders = sorted(n for n in union if n.upper().startswith("PLACEHOLDER"))
        if placeholders:
            if not allow_placeholder:
                fail(f"Placeholder districts remain: {placeholders}. Replace them for a country run, or use --allow-placeholder for an explicit mechanics test.")
            else:
                warnings.append("SYNTHETIC PLACEHOLDER DATA ONLY. Do not interpret results as country estimates.")

    if "cm_file" in tables:
        df = tables["cm_file"]
        title = files["cm_file"]
        days = numeric(df, "simday", title, 1, integer=True)
        if "duration" in df.columns:
            numeric(df, "duration", title, 1, integer=True)
        for c in ("coverage_u5", "coverage_o5", "severe_cov"):
            numeric(df, c, title, 0, 1)
        dates = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
        invalid = dates.isna() | dates.lt(ORIGIN) | ((dates - ORIGIN).dt.days + 1).ne(days)
        if invalid.any():
            fail(f"{title}: {int(invalid.sum())} row(s) have invalid dates or a simday that is not days since 2004-01-01 + 1.")
        if "year" in df.columns:
            years = numeric(df, "year", title, 2004, integer=True)
            if years.ne(dates.dt.year).any():
                fail(f"{title}: year must agree with the date column.")
        if df.assign(simday=days).duplicated(["DS_Name", "simday"]).any():
            fail(f"{title}: repeat (DS_Name, simday) rows.")
        for district in sorted(names["cm_file"]):
            if int(((df["DS_Name"] == district) & days.eq(1)).sum()) != 1:
                fail(f"{title}: {district!r} must have exactly one initial day-1 row.")
        if through:
            end = pd.Timestamp(through) + pd.offsets.MonthEnd(0)
            late = dates.gt(end)
            if late.any():
                fail(f"{title}: {int(late.sum())} event(s) are after the configured final month. Extend --through or use a deliberately truncated history.")

    if "pop_file" in tables:
        df = tables["pop_file"]
        title = files["pop_file"]
        if df["DS_Name"].duplicated().any():
            fail(f"{title}: more than one row per district.")
        u5 = numeric(df, "population_u5", title, 0)
        all_ages = numeric(df, "population_all_age", title, 0)
        if ((all_ages <= 0) | (u5 > all_ages)).any():
            fail(f"{title}: all-age population must be positive and at least the under-five population.")

    if "abundance_file" in tables:
        df = tables["abundance_file"]
        title = files["abundance_file"]
        if df["DS_Name"].duplicated().any():
            fail(f"{title}: more than one row per district.")
        available = sorted(VECTOR & set(df.columns))
        unknown = sorted(c for c in df.columns if c.endswith("_scale_factor") and c not in VECTOR)
        if unknown:
            fail(f"{title}: unsupported vector columns {unknown}. Do not silently drop unknown species.")
        if not available:
            fail(f"{title}: include at least one recognized species scale-factor column.")
        else:
            numbers = pd.DataFrame({c: numeric(df, c, title, 0) for c in available})
            if numbers.sum(axis=1).le(0).any():
                fail(f"{title}: each district must have at least one positive vector abundance.")
        if folder.name.upper() == "GHA" and "coluzzii_scale_factor" in available:
            warnings.append("The pinned runner has a GHA-specific remap from coluzzii to pharoensis; verify your column semantics.")

    if "climate_file" in tables:
        df = tables["climate_file"]
        title = files["climate_file"]
        steps = numeric(df, "steps", title, 1, 365, integer=True)
        rain = numeric(df, "rainfall", title, 0)
        for district in sorted(names["climate_file"]):
            mask = df["adm2"] == district
            if len(steps[mask]) != 365 or set(steps[mask].dropna()) != set(range(1, 366)):
                fail(f"{title}: {district!r} must have exactly one row for each day 1–365 of a non-leap climatology.")
            if not float(rain[mask].sum()) > 0:
                fail(f"{title}: {district!r} must have positive total annual rainfall for the starter's rainfall seasonality.")

    return errors, warnings, len(names.get("pop_file", set()))


def validate_scenarios(folder: Path, table: str, framework: Path, files, selected=None):
    """Use the pinned framework's own table expander; check referenced district IDs."""
    errors, warnings = [], []
    scn_module = framework / "simulation_openmalaria/run_simulations/run_intervention_history/scenario_table.py"
    if not scn_module.is_file():
        return [f"Native scenario_table.py missing at {scn_module}. Initialize the pinned submodule."], [], 0
    try:
        spec = importlib.util.spec_from_file_location("native_scenario_table", scn_module)
        scn = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(scn)
        path = folder / table
        frame = scn.load_table(path)
        if "scen" not in frame:
            return [f"{path}: missing scen column."], [], 0
        names = frame["scen"].str.strip()
        if frame.empty or names.eq("").any() or names.str.casefold().duplicated().any():
            return [f"{path}: scenario names must be nonempty and unique (case-insensitive)."], [], 0
        choices = [selected] if selected else names.tolist()
        pop = pd.read_csv(folder / files["pop_file"], dtype={"DS_Name": str})
        districts = set(pop["DS_Name"].dropna())
        cm_columns = set(pd.read_csv(folder / files["cm_file"], nrows=0).columns)
        visited = set()
        for name in choices:
            expanded = scn.expand(str(path), name, str(folder))
            errors.extend(f"{name}: {msg}" for msg in expanded["problems"])
            warnings.extend(f"{name}: {msg}" for msg in expanded["warnings"])
            if expanded["problems"]:
                continue
            for setting, paths in expanded["files"].items():
                if setting == "cm_plan_file" and "duration" not in cm_columns:
                    errors.append(f"{name}: CM plan requires duration in the CM history.")
                for file in paths:
                    if file in visited:
                        continue
                    visited.add(file)
                    data = pd.read_csv(folder / file, dtype={"DS_Name": str})
                    if "DS_Name" not in data.columns:
                        errors.append(f"{file}: missing DS_Name.")
                        continue
                    if data.empty:
                        errors.append(f"{file}: header only; the starter's native table channels require nonempty records unless deliberately disabled.")
                        continue
                    ids = data["DS_Name"]
                    unexpected = sorted(set(ids.dropna()) - districts)
                    if ids.isna().any() or unexpected:
                        errors.append(f"{file}: blank or unknown district IDs (unknown={unexpected[:10]}).")
        return errors, list(dict.fromkeys(warnings)), len(choices)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return [f"Scenario-table validation failed: {exc}"], warnings, 0



def validate_eir_file(folder: Path, table: str, framework: Path, files):
    """Validate the native EIR table for the entire country input bundle."""
    module_path = framework / "simulation_openmalaria/run_simulations/run_intervention_history/district_eir.py"
    if not module_path.is_file():
        return ["Pinned framework does not support --eir-file; install the district EIR framework patch first."], 0
    try:
        spec = importlib.util.spec_from_file_location("native_district_eir", module_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        eirs, _ = module.load_eir_table(folder / table)
        districts = set(pd.read_csv(folder / files["pop_file"], dtype={"DS_Name": str})["DS_Name"])
        missing = sorted(districts - set(eirs))
        extra = sorted(set(eirs) - districts)
        if missing or extra:
            return [f"{table}: district mismatch versus population (missing={missing[:10]}, extra={extra[:10]})."], 0
        return [], len(eirs)
    except (OSError, UnicodeError, ValueError, csv.Error, KeyError, TypeError) as exc:
        return [f"{table}: {exc}"], 0

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input-dir", required=True, type=Path)
    for key, default in FILES.items():
        p.add_argument("--" + key.replace("_", "-"), default=default,
                       help=f"Input-relative filename (default: {default})")
    p.add_argument("--scenario-table", help="Input-relative native scenario table; validate all rows unless --scenario is supplied")
    p.add_argument("--scenario", help="Validate just this named scenario row")
    p.add_argument("--eir-file", help="Optional input-relative district annual EIR CSV; must cover the full country bundle")
    p.add_argument("--framework-dir", type=Path, default=ROOT / "snt_emod_template")
    p.add_argument("--through", help="End date (YYYY-MM-DD)")
    p.add_argument("--allow-placeholder", action="store_true", help="Explicitly allow synthetic placeholder names for mechanics tests")
    args = p.parse_args()
    if args.scenario and not args.scenario_table:
        p.error("--scenario requires --scenario-table")
    try:
        files = {key: getattr(args, key) for key in FILES}
        through = args.through
        if through:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", through):
                raise ValueError("through must use YYYY-MM-DD")
            date.fromisoformat(through)
        errors, warnings, n = validate(args.input_dir.resolve(), files, through, args.allow_placeholder)
        n_scenarios = 0
        n_eirs = 0
        if not errors and args.eir_file:
            eir_errors, n_eirs = validate_eir_file(args.input_dir.resolve(), args.eir_file, args.framework_dir.resolve(), files)
            errors.extend(eir_errors)
        if not errors and args.scenario_table:
            scn_errors, scn_warnings, n_scenarios = validate_scenarios(
                args.input_dir.resolve(), args.scenario_table, args.framework_dir.resolve(), files, args.scenario)
            errors.extend(scn_errors)
            warnings.extend(scn_warnings)
    except (OSError, ValueError, TypeError) as exc:
        p.error(str(exc))
    for message in warnings:
        print(f"[WARN] {message}")
    for message in errors:
        print(f"[FAIL] {message}")
    if errors:
        print(f"Validation failed ({len(errors)} problem(s)); no simulation was run.")
        return 2
    print(f"[OK] All four core inputs agree on {n} district(s).")
    if n_eirs:
        print(f"[OK] EIR table contains one finite positive annual EIR for each of {n_eirs} district(s).")
    if n_scenarios:
        print(f"[OK] Resolved {n_scenarios} scenario-table row(s) using the pinned framework; referenced district IDs match.")
    print("Structure passed. Run the native runner's --stage check next; intervention semantics and calibration need separate review.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
