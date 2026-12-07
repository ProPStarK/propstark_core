"""Structured provenance for imaging steps and RMS/mask products."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml


def load_manifest(path: str | Path) -> dict[str, Any]:
    """Load an existing manifest or return an empty manifest."""
    path = Path(path)
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as stream:
        value = yaml.safe_load(stream)
    return value if isinstance(value, dict) else {}


def record_noise_mask(manifest: dict[str, Any], *, rms: dict[str, Any], mask_method: str, mask_threshold: float, final_clean_threshold: float, mask_path: str | Path, warnings: list[str] | None = None) -> dict[str, Any]:
    """Return a manifest copy containing reproducible RMS/mask provenance."""
    result = dict(manifest)
    result["noise"] = dict(rms)
    result["mask"] = {"method": mask_method, "threshold": float(mask_threshold), "path": str(mask_path)}
    result["cleaning"] = {**dict(result.get("cleaning", {})), "final_threshold": float(final_clean_threshold)}
    result["warnings"] = list(dict.fromkeys([*(result.get("warnings", [])), *(warnings or [])]))
    result["updated_at"] = datetime.now(timezone.utc).isoformat()
    return result


def save_manifest(path: str | Path, manifest: dict[str, Any]) -> Path:
    """Write a manifest as YAML."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as stream:
        yaml.safe_dump(manifest, stream, sort_keys=False)
    return path
