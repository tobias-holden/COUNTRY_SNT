"""Paths shared by the OpenMalaria SNT tutorial tools."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_RUNS = HERE / "runs"


def framework_root():
    """Prefer the pinned submodule; support a legacy sibling checkout."""
    nested = HERE / "snt_emod_template"
    if nested.exists() or (HERE / ".gitmodules").is_file():
        return nested
    return HERE.parent / "snt_emod_template"


def runner_dir(framework):
    return Path(framework) / "simulation_openmalaria" / "run_simulations" / "run_intervention_history"
