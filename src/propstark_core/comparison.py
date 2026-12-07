"""Reproducible metrics for short-spacing method comparisons."""

from __future__ import annotations

from typing import Any

import numpy as np


class ComparisonError(ValueError):
    """Raised when comparison products are incompatible."""


def _validate_pair(data: np.ndarray, reference: np.ndarray, region: np.ndarray) -> None:
    if data.shape != reference.shape:
        raise ComparisonError("Compared cubes must have identical shapes")
    if region.shape != data.shape[-2:]:
        raise ComparisonError("Comparison region must match cube spatial dimensions")


def moment0(cube: np.ndarray, channel_width: float) -> np.ndarray:
    """Integrate a spectral cube along its channel axis."""
    if channel_width <= 0:
        raise ComparisonError("Channel width must be positive")
    return np.nansum(cube, axis=0) * channel_width


def compute_metrics(
    cube: np.ndarray,
    *,
    channel_width: float,
    region: np.ndarray,
    units: str,
) -> dict[str, Any]:
    """Compute the agreed peak and regional integrated-intensity metrics."""
    if cube.ndim != 3:
        raise ComparisonError("Cube must have shape (channel, y, x)")
    if region.shape != cube.shape[-2:]:
        raise ComparisonError("Comparison region must match cube spatial dimensions")
    if region.dtype != bool:
        region = region.astype(bool)
    integrated = moment0(cube, channel_width)
    regional = integrated[region]
    if regional.size == 0:
        raise ComparisonError("Comparison region contains no pixels")
    return {
        "peak_line_intensity": float(np.nanmax(cube)),
        "peak_integrated_intensity": float(np.nanmax(integrated)),
        "regional_integrated_sum": float(np.nansum(regional)),
        "units": units,
        "channel_width": float(channel_width),
        "region_pixels": int(region.sum()),
    }


def compare_to_gbt(
    product_cube: np.ndarray,
    gbt_cube: np.ndarray,
    *,
    channel_width: float,
    region: np.ndarray,
    units: str,
) -> dict[str, Any]:
    """Return product metrics and ratios relative to the GBT cube."""
    _validate_pair(product_cube, gbt_cube, region)
    product = compute_metrics(product_cube, channel_width=channel_width, region=region, units=units)
    gbt = compute_metrics(gbt_cube, channel_width=channel_width, region=region, units=units)
    ratios = {
        key: product[key] / gbt[key] if gbt[key] else np.nan
        for key in ("peak_line_intensity", "peak_integrated_intensity", "regional_integrated_sum")
    }
    return {"product": product, "gbt": gbt, "ratio_to_gbt": ratios}
