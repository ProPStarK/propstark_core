"""Noise estimation and reproducible clean-mask utilities."""

from __future__ import annotations

import warnings
from pathlib import Path
from typing import Any

import numpy as np
from astropy.io import fits


class NoiseMaskWarning(UserWarning):
    """Warning for unusable line-free channels or mask inputs."""


def estimate_rms(
    cube: np.ndarray,
    line_free_channels: list[int] | tuple[int, ...],
    *,
    initial_rms: float,
    manual_override: float | None = None,
) -> dict[str, Any]:
    """Estimate RMS from explicit line-free channels with safe fallback."""
    if manual_override is not None:
        return {
            "value": float(manual_override),
            "units": "Jy/beam",
            "method": "manual_override",
            "channels": list(line_free_channels),
            "used_fallback": False,
        }

    channels = [index for index in line_free_channels if 0 <= index < cube.shape[0]]
    values = np.asarray(cube[channels], dtype=float) if channels else np.array([])
    values = values[np.isfinite(values)]
    if values.size == 0:
        warnings.warn(
            "Line-free channels contain no usable data; using initial RMS",
            NoiseMaskWarning,
            stacklevel=2,
        )
        return {
            "value": float(initial_rms),
            "units": "Jy/beam",
            "method": "initial_fallback",
            "channels": list(line_free_channels),
            "used_fallback": True,
        }

    return {
        "value": float(np.std(values)),
        "units": "Jy/beam",
        "method": "line_free_channels",
        "channels": list(line_free_channels),
        "used_fallback": False,
    }


def clean_threshold(rms: float, sigma: float) -> float:
    """Return a clean threshold while keeping RMS and sigma separate."""
    if rms < 0 or sigma <= 0:
        raise ValueError("RMS must be non-negative and sigma must be positive")
    return float(rms * sigma)


def generate_mask(cube: np.ndarray, threshold: float) -> np.ndarray:
    """Generate a reproducible Boolean mask from a shallow-clean cube."""
    if threshold < 0:
        raise ValueError("Mask threshold must be non-negative")
    return np.isfinite(cube) & (np.abs(cube) >= threshold)


def export_mask_fits(mask: np.ndarray, output_path: str | Path, header=None) -> Path:
    """Export a Boolean mask as a FITS image with optional source header."""
    output_path = Path(output_path)
    fits.PrimaryHDU(data=np.asarray(mask, dtype=np.uint8), header=header).writeto(
        output_path, overwrite=True
    )
    return output_path
