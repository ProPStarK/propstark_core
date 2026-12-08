"""GBT cube preparation interfaces and validation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import astropy.units as u


class GbtPreparationError(ValueError):
    """Raised when a prepared GBT cube is not suitable for combination."""


def find_gbt_combination_cube(root: str | Path, gas_region: str, line: str) -> Path:
    """Find the GAS cube reserved for short-spacing combination."""
    root = Path(root)
    expected = root / f"{gas_region}_{line}_all_rebase3_trim.fits"
    if expected.is_file():
        return expected
    raise FileNotFoundError(
        f"No GAS combination cube found for region={gas_region!r}, line={line!r}: {expected}"
    )


def resolve_gbt_input(
    root: str | Path,
    gas_region: str,
    line: str,
    *,
    explicit_path: str | Path | None = None,
) -> tuple[Path, str]:
    """Resolve an explicit GBT override before the default GAS filename."""
    if explicit_path is not None:
        path = Path(explicit_path)
        if not path.is_file():
            raise FileNotFoundError(f"Configured GBT override does not exist: {path}")
        return path, "explicit_override"
    return find_gbt_combination_cube(root, gas_region, line), "default_gas_filename"


@dataclass(frozen=True)
class GbtPreparationConfig:
    source: str
    line: str
    target_geometry: str
    spectral_axis: str
    output_directory: Path
    input_path: Path
    preserve_original: bool = True
    input_selection_method: str = "default_gas_filename"


def convert_brightness_unit(value: Any, from_unit: str, to_unit: str) -> Any:
    """Convert brightness values using Astropy units."""
    try:
        return (value * u.Unit(from_unit)).to_value(u.Unit(to_unit))
    except (ValueError, u.UnitConversionError) as error:
        raise GbtPreparationError(
            f"Cannot convert GBT data from {from_unit!r} to {to_unit!r}"
        ) from error


def validate_prepared_cube(metadata: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize required prepared-cube metadata."""
    required = ("beam", "spectral_axis", "units", "target_geometry", "shape")
    missing = [key for key in required if key not in metadata]
    if missing:
        raise GbtPreparationError(f"Prepared GBT metadata missing: {', '.join(missing)}")
    if metadata["units"] not in ("Jy/beam", "Jy/pixel"):
        raise GbtPreparationError("Prepared GBT units must be Jy/beam or Jy/pixel")
    if any(int(size) <= 0 for size in metadata["shape"]):
        raise GbtPreparationError("Prepared GBT shape must contain positive dimensions")
    return dict(metadata)


def prepare_gbt_cube(
    config: GbtPreparationConfig,
    *,
    spatial_regrid: Callable[[Path, str], tuple[Any, dict[str, Any]]],
    spectral_regrid: Callable[[Any, str], Any],
    unit_convert: Callable[[Any, str], Any],
    output_name: str,
) -> tuple[Path, dict[str, Any]]:
    """Run the preparation stages and save the prepared cube through an adapter.

    CASA/SpectralCube-specific operations are supplied as callables so this
    orchestration remains testable without importing CASA.
    """
    cube, metadata = spatial_regrid(config.input_path, config.target_geometry)
    cube = spectral_regrid(cube, config.spectral_axis)
    cube = unit_convert(cube, "Jy/beam")
    metadata = validate_prepared_cube({**metadata, "units": "Jy/beam"})
    config.output_directory.mkdir(parents=True, exist_ok=True)
    output_path = config.output_directory / output_name
    if not hasattr(cube, "write"):
        raise GbtPreparationError("Prepared cube adapter must provide a write() method")
    cube.write(output_path, overwrite=True)
    return output_path, {
        **metadata,
        "source": config.source,
        "line": config.line,
        "input_path": str(config.input_path),
        "output_path": str(output_path),
        "preserve_original": config.preserve_original,
        "input_selection_method": config.input_selection_method,
    }
