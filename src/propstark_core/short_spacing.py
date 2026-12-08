"""Independent short-spacing combination strategies."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable


class ShortSpacingError(ValueError):
    """Raised when short-spacing inputs are incomplete or incompatible."""


@dataclass(frozen=True)
class CombinationInputs:
    interferometric_image: Path
    gbt_image: Path
    output: Path
    units: str
    beam: str


def validate_combination_inputs(inputs: CombinationInputs, *, method: str) -> None:
    """Validate method-independent combination metadata."""
    expected = "Jy/beam" if method in {"uvcombine", "feather"} else "Jy/pixel"
    if inputs.units != expected:
        raise ShortSpacingError(f"{method} requires GBT data in {expected}; received {inputs.units}")
    if not inputs.beam:
        raise ShortSpacingError("Short-spacing combination requires a GBT beam")


def run_uvcombine(combine: Callable[..., Any], *, inputs: CombinationInputs, **parameters: Any) -> Any:
    """Run the uvcombine feathering strategy through an injected callable."""
    validate_combination_inputs(inputs, method="uvcombine")
    return combine(interferometric=str(inputs.interferometric_image), single_dish=str(inputs.gbt_image), output=str(inputs.output), **parameters)


def run_model_feather(tclean: Callable[..., Any], feather: Callable[..., Any], *, vis: Path, model_image: Path, inputs: CombinationInputs, tclean_parameters: dict[str, Any], feather_parameters: dict[str, Any] | None = None) -> tuple[Any, Any]:
    """Run CASA model-image imaging followed by CASA feathering."""
    validate_combination_inputs(inputs, method="model-feather")
    model_result = tclean(vis=str(vis), startmodel=str(model_image), imagename=str(inputs.output), **tclean_parameters)
    feather_result = feather(imagename=str(inputs.output), highres=str(inputs.interferometric_image), lowres=str(inputs.gbt_image), **(feather_parameters or {}))
    return model_result, feather_result


def run_sdintimaging(sdintimaging: Callable[..., Any], *, vis: Path, inputs: CombinationInputs, parameters: dict[str, Any]) -> Any:
    """Run CASA 6.7 ``sdintimaging`` in the current CASA session."""
    validate_combination_inputs(inputs, method="sdintimaging")
    return sdintimaging(vis=str(vis), imagename=str(inputs.output), usedata="sdint", sdimage=str(inputs.gbt_image), **parameters)
