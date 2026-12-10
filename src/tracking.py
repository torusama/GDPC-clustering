"""Optional W&B integration. No network access is performed by default."""

import os
from contextlib import contextmanager
from typing import Any, Iterator, Mapping, Optional


@contextmanager
def tracking_run(name: str, config: Mapping[str, Any], *, mode: Optional[str] = None) -> Iterator[Any]:
    """Yield a W&B run, or None in disabled mode; always finish opened runs.

    Args:
        name: Descriptive experiment run name.
        config: Serializable experiment settings (never secrets).
        mode: disabled (default), offline, or online; overrides WANDB_MODE.
    Returns:
        Context manager yielding a W&B run or None.
    """
    selected = mode or os.getenv("WANDB_MODE", "disabled")
    if selected not in {"disabled", "offline", "online"}:
        raise ValueError("Unsupported WANDB_MODE.")
    if selected == "disabled":
        yield None
        return
    if selected == "online":
        # Fail before wandb.init can fall back to an interactive login menu.
        # Notebook setup supplies the local .env through VS Code for Colab.
        from pathlib import Path
        from dotenv import dotenv_values

        for key, value in dotenv_values(Path(__file__).resolve().parents[1] / ".env").items():
            if key.startswith("WANDB_") and value and not os.getenv(key, "").strip():
                os.environ[key] = value
        if not os.getenv("WANDB_API_KEY", "").strip():
            raise RuntimeError(
                "WANDB_API_KEY is missing. Run the notebook setup to load the project's .env before online tracking."
            )
    import wandb

    run = wandb.init(project=os.getenv("WANDB_PROJECT", "gdpc-reproduction"), entity=os.getenv("WANDB_ENTITY") or None, name=name, config=dict(config), mode=selected)
    try:
        yield run
    finally:
        run.finish()


def log_metrics(run: Any, metrics: Mapping[str, Any]) -> None:
    """Log numeric results when tracking is enabled."""
    if run is not None:
        run.log(dict(metrics))
