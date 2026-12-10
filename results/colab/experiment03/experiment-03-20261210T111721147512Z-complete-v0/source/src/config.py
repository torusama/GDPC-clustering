"""Load project configuration independently of the working directory."""

import json
from pathlib import Path
from typing import Any, Dict

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = PROJECT_ROOT / "configs"
DATA_DIR = PROJECT_ROOT / "data"
RESULTS_DIR = PROJECT_ROOT / "results"
FIGURES_DIR = PROJECT_ROOT / "figures"


def load_config(filename: str) -> Dict[str, Any]:
    """Return a JSON configuration object from configs/ by filename."""
    if Path(filename).name != filename or not filename.endswith(".json"):
        raise ValueError("Provide a JSON filename, not a path.")
    with (CONFIG_DIR / filename).open(encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError("Configuration root must be an object.")
    return value


def get_dataset_config(name: str) -> Dict[str, Any]:
    """Return the registry entry for a dataset identifier."""
    return load_config("datasets.json")["datasets"][name]


def get_experiment_config(experiment_id: str) -> Dict[str, Any]:
    """Return the selected experiment's settings."""
    return load_config("experiments.json")["experiments"][experiment_id]
