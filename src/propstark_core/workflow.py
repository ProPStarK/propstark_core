"""Local batch execution, logging, and restartability helpers."""

from __future__ import annotations

import hashlib
import json
import logging
from collections.abc import Callable, Iterable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .imaging_inventory import InventoryError


def configure_job_logger(log_path: str | Path, name: str = "propstark") -> logging.Logger:
    """Create a file-backed job logger."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.FileHandler(log_path)
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger.addHandler(handler)
    return logger


def fingerprint(value: Any) -> str:
    """Return a stable fingerprint for step inputs and configuration."""
    payload = json.dumps(value, sort_keys=True, default=str).encode()
    return hashlib.sha256(payload).hexdigest()


def step_is_valid(manifest: dict[str, Any], step: str, inputs: Any) -> bool:
    """Return whether a recorded step matches its current fingerprint."""
    record = manifest.get("steps", {}).get(step, {})
    return record.get("status") == "done" and record.get("fingerprint") == fingerprint(inputs)


def record_step(manifest: dict[str, Any], step: str, inputs: Any, *, status: str, error: str | None = None) -> dict[str, Any]:
    """Record step state and the input/configuration fingerprint."""
    result = dict(manifest)
    result.setdefault("steps", {})[step] = {
        "status": status,
        "fingerprint": fingerprint(inputs),
        "updated_at": datetime.now(timezone.utc).isoformat(),
        **({"error": error} if error else {}),
    }
    return result


def run_source_line_jobs(
    jobs: Iterable[dict[str, Any]],
    runner: Callable[[dict[str, Any]], Any],
    *,
    logger: logging.Logger | None = None,
) -> list[dict[str, Any]]:
    """Run independent jobs, warning and continuing after missing MS inputs."""
    results = []
    for job in jobs:
        try:
            value = runner(job)
            results.append({"job": job, "status": "done", "result": value})
        except InventoryError as error:
            if logger:
                logger.warning("Skipping %s/%s: %s", job.get("source"), job.get("line"), error)
            results.append({"job": job, "status": "warning", "error": str(error)})
        except Exception as error:  # noqa: BLE001 - batch jobs must isolate failures
            if logger:
                logger.exception("Failed %s/%s", job.get("source"), job.get("line"))
            results.append({"job": job, "status": "failed", "error": str(error)})
    return results
