"""Small reusable base utilities for reproducible experiments."""

import csv
import json
import logging
import platform
import random
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any, Dict, Iterable, Mapping

import numpy as np


def set_seed(seed: int) -> None:
    """Set Python and NumPy global seeds; pass seed to estimators as well."""
    random.seed(seed)
    np.random.seed(seed)


def get_logger(name: str) -> logging.Logger:
    """Return a named logger with a consistent console format."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    return logging.getLogger(name)


def environment_info() -> Dict[str, Any]:
    """Return Python, platform and installed dependency versions."""
    packages = {}
    for name in ("numpy", "scipy", "scikit-learn", "matplotlib", "pandas", "marimo", "wandb"):
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            packages[name] = None
    return {"python": sys.version.split()[0], "platform": platform.platform(), "processor": platform.processor(), "packages": packages}


def write_json(path: Path, value: Any) -> Path:
    """Write JSON to path, creating parent directories; return path."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    return path


def write_csv(path: Path, rows: Iterable[Mapping[str, Any]], fieldnames: Iterable[str]) -> Path:
    """Write records to CSV using an explicit column schema; return path."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(fieldnames))
        writer.writeheader()
        writer.writerows(rows)
    return path
