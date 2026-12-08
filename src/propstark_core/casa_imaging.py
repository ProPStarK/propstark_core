"""Same-session CASA 6.7 imaging adapters.

This module intentionally does not import CASA. Callers running inside CASA
pass the imported ``tclean`` and ``exportfits`` task callables.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable


class CasaImagingError(RuntimeError):
    """Raised when CASA imaging arguments are invalid."""


def casa_version(casatools_module: Any) -> str:
    """Return the CASA version from an imported ``casatools`` module."""
    try:
        version = casatools_module.ctsys.version()
    except AttributeError as error:
        raise CasaImagingError("casatools module does not expose ctsys.version()") from error
    return ".".join(str(part) for part in version)


@dataclass(frozen=True)
class TcleanConfig:
    imsize: tuple[int, int]
    cell: str = "1arcsec"
    phasecenter: str = ""
    deconvolver: str = "hogbom"
    scales: tuple[int, ...] = (0, 4, 12)
    weighting: str = "natural"
    niter: int = 0
    threshold: str = "1 Jy"
    specmode: str = "cube"
    outframe: str = "LSRK"
    restfreq: str | None = None
    parallel: bool = True
    restoringbeam: str = "common"


def build_tclean_kwargs(config: TcleanConfig) -> dict[str, Any]:
    """Build validated CASA ``tclean`` keyword arguments."""
    if len(config.imsize) != 2 or any(size <= 0 for size in config.imsize):
        raise CasaImagingError("imsize must contain two positive pixel dimensions")
    if config.outframe != "LSRK":
        raise CasaImagingError("Imaging output frame must be LSRK")
    kwargs: dict[str, Any] = {
        "imsize": list(config.imsize),
        "cell": config.cell,
        "phasecenter": config.phasecenter,
        "gridder": "mosaic",
        "deconvolver": config.deconvolver,
        "scales": list(config.scales),
        "weighting": config.weighting,
        "niter": config.niter,
        "threshold": config.threshold,
        "specmode": config.specmode,
        "outframe": config.outframe,
        "parallel": config.parallel,
        "restoringbeam": config.restoringbeam,
    }
    if config.restfreq is not None:
        kwargs["restfreq"] = config.restfreq
    return kwargs


def run_tclean(
    tclean: Callable[..., Any],
    *,
    vis: str | Path | list[str | Path],
    imagename: str | Path,
    config: TcleanConfig,
    mask: str | Path | None = None,
) -> Any:
    """Run CASA ``tclean`` in the current CASA Python session."""
    kwargs = build_tclean_kwargs(config)
    kwargs["vis"] = [str(item) for item in vis] if isinstance(vis, list) else str(vis)
    kwargs["imagename"] = str(imagename)
    if mask is not None:
        kwargs["mask"] = str(mask)
    return tclean(**kwargs)


def export_image_products(
    exportfits: Callable[..., Any],
    *,
    imagename: str | Path,
    output_directory: str | Path,
) -> dict[str, Path]:
    """Export only the CASA image and residual products to FITS."""
    output_directory = Path(output_directory)
    stem = Path(imagename).name
    products = {
        "image": output_directory / f"{stem}.image.fits",
        "residual": output_directory / f"{stem}.residual.fits",
    }
    for product, output in products.items():
        exportfits(
            imagename=f"{imagename}.{product}",
            fitsimage=str(output),
            overwrite=True,
            dropstokes=True,
            dropdeg=True,
        )
    return products


def export_casa_mask(
    exportfits: Callable[..., Any], *, mask_image: str | Path, output_path: str | Path
) -> Path:
    """Export a retained CASA mask image to FITS."""
    output_path = Path(output_path)
    exportfits(imagename=str(mask_image), fitsimage=str(output_path), overwrite=True, dropstokes=True, dropdeg=True)
    return output_path
