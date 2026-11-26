"""Dataset loading and preprocessing extension point (TASK 02)."""

from typing import Any
from .contracts import DatasetBundle
from .config import get_dataset_config


def load_dataset(name: str, **options: Any) -> DatasetBundle:
    """Load and preprocess a registered dataset; return X, y and provenance.

    Args:
        name: Dataset identifier in configs/datasets.json.
        **options: Dataset-specific settings, such as sample count and seed.
    Returns:
        DatasetBundle containing numeric features and evaluation-only labels.
    """
    get_dataset_config(name)
    raise NotImplementedError("TASK 02: implement verified dataset loaders.")
