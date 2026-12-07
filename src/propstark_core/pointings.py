"""Plot VLA pointing footprints over integrated intensity maps."""

from __future__ import annotations

from collections.abc import Mapping
from math import ceil, cos, radians
from pathlib import Path

import astropy.units as u
import matplotlib.pyplot as plt
import mosaic_proposal_helper as mph
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.units import Quantity
from astropy.visualization.wcsaxes import add_beam, add_scalebar
from astropy.wcs import WCS
from matplotlib.axes import Axes
from mosaic_proposal_helper import plotting


def estimate_imaging_geometry(
    pst_path: str | Path,
    *,
    cell_arcsec: float = 1.0,
    pointing_radius_arcsec: float = 53.113,
    margin_pixels: int = 20,
) -> dict[str, object]:
    """Return an initial phase center and image size from a PST file.

    The estimate uses the spherical mean of the pointing coordinates and a
    bounding footprint expanded by the nominal pointing radius and margin.
    Dimensions are rounded to numbers with prime factors only from 2, 3, 5.
    No files are modified.
    """
    pst_path = Path(pst_path)
    coordinates: list[SkyCoord] = []
    with pst_path.open(encoding="utf-8") as input_file:
        for raw_line in input_file:
            fields = [field.strip() for field in raw_line.split(";")]
            if len(fields) < 6:
                continue
            try:
                coordinates.append(
                    SkyCoord(fields[4], fields[5], unit=(u.hourangle, u.deg))
                )
            except ValueError:
                continue
    if not coordinates:
        raise ValueError(f"No valid pointings found in PST file: {pst_path}")

    vectors = np.array(
        [
            [
                np.cos(pointing.dec.radian) * np.cos(pointing.ra.radian),
                np.cos(pointing.dec.radian) * np.sin(pointing.ra.radian),
                np.sin(pointing.dec.radian),
            ]
            for pointing in coordinates
        ]
    ).mean(axis=0)
    phasecenter = SkyCoord(
        x=vectors[0], y=vectors[1], z=vectors[2],
        representation_type="cartesian", frame="icrs",
    )
    ras = np.array([pointing.ra.deg for pointing in coordinates])
    decs = np.array([pointing.dec.deg for pointing in coordinates])
    width = ceil(
        ((ras.max() - ras.min())
         * cos(radians(phasecenter.spherical.lat.deg))
         * 3600
         + 2 * pointing_radius_arcsec) / cell_arcsec
    ) + margin_pixels
    height = ceil(
        ((decs.max() - decs.min()) * 3600 + 2 * pointing_radius_arcsec)
        / cell_arcsec
    ) + margin_pixels

    def smooth_size(value: int) -> int:
        while True:
            remainder = value
            for prime in (2, 3, 5):
                while remainder % prime == 0:
                    remainder //= prime
            if remainder == 1:
                return value
            value += 1

    return {
        "phasecenter": phasecenter.spherical,
        "imsize": [smooth_size(width), smooth_size(height)],
        "cell": f"{cell_arcsec:g}arcsec",
        "source": str(pst_path),
        "status": "initial_estimate",
    }


def pst_to_ds9_fk5_regions(
    pst_path: str | Path,
    output_path: str | Path | None = None,
    radius_arcsec: float = 53.113,
    color: str = "cyan",
) -> Path:
    """Convert a semicolon-delimited PST file into DS9 FK5 circle regions.

    The PST file must provide the pointing name, RA, and Dec in columns 1, 5,
    and 6, respectively.
    """
    pst_path = Path(pst_path)
    output_path = (
        pst_path.with_suffix(".reg") if output_path is None else Path(output_path)
    )
    region_lines = [
        "# Region file format: DS9 version 4.1",
        (
            f"global color={color} dashlist=8 3 width=1 "
            'font="helvetica 10 normal" select=1 highlite=1 dash=0 fixed=0 '
            "edit=1 move=1 delete=1 include=1 source=1"
        ),
        "fk5",
    ]

    with pst_path.open(encoding="utf-8") as input_file:
        for raw_line in input_file:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue

            columns = [column.strip() for column in line.split(";")]
            if len(columns) < 6:
                continue

            name, right_ascension, declination = columns[0], columns[4], columns[5]
            if (
                (
                    right_ascension.lower().startswith("ra")
                    and declination.lower().startswith("dec")
                )
                or not right_ascension
                or not declination
            ):
                continue

            region_lines.append(
                f'circle({right_ascension},{declination},{radius_arcsec}") # text={{{name}}}'
            )

    if len(region_lines) == 3:
        raise ValueError(
            "No valid pointings found in PST file. "
            "Check that columns 5 and 6 contain RA/Dec strings."
        )

    output_path.write_text("\n".join(region_lines) + "\n", encoding="utf-8")
    return output_path


def _pointings_on_image(
    pointings: list[SkyCoord],
    header: fits.Header,
    image: np.ndarray,
    threshold: float,
) -> list[SkyCoord]:
    wcs = WCS(header)
    selected = []
    height, width = image.shape[-2:]
    for pointing in pointings:
        x_coordinate, y_coordinate = wcs.world_to_pixel(pointing)
        x_index, y_index = int(x_coordinate), int(y_coordinate)
        if (
            0 <= x_index < width
            and 0 <= y_index < height
            and image[y_index, x_index] > threshold
        ):
            selected.append(pointing)
    return selected


def _plot_image(
    image_hdu: fits.PrimaryHDU,
    axes: Axes,
    cmap: str | object,
    wcs: WCS,
    distance: Quantity,
    label_color: str,
    vmin: float | None,
    vmax: float | None,
) -> None:
    axes.imshow(
        image_hdu.data,
        origin="lower",
        interpolation="none",
        cmap=cmap,
        transform=axes.get_transform(wcs),
        vmin=vmin,
        vmax=vmax,
    )
    length = (0.1 * u.pc / distance).to(u.deg, u.dimensionless_angles())
    add_scalebar(axes, length, label="0.1 pc", color=label_color, corner="bottom right")
    add_beam(
        axes,
        header=image_hdu.header,
        frame=False,
        pad=0.4,
        facecolor=label_color,
        corner="bottom left",
        edgecolor="black",
    )


def plot_pointings(
    image_path: str | Path,
    catalogue: Mapping[str, Mapping[str, str]],
    source_catalogue: str,
    distance: Quantity = 300 * u.pc,
    *,
    cmap: str | object = "inferno",
    label_color: str = "black",
    threshold: float = 1.0,
    vmin: float | None = None,
    vmax: float | None = None,
    linestyle: str = ":",
    primary_beam: Quantity | None = None,
) -> tuple[Axes, list[SkyCoord]]:
    """Plot valid VLA pointing footprints for a catalogue source.

    Parameters
    ----------
    image_path
        FITS integrated-intensity map to display.
    catalogue
        Mapping loaded from ``catalogue_boxes.yml``.
    source_catalogue
        Prefix selecting catalogue entries to plot.
    distance
        Source distance, used for the 0.1 pc scale bar.

    Returns
    -------
    axes, pointings
        WCS-aware axes and the pointings retained above ``threshold``.
    """
    image_path = Path(image_path)
    with fits.open(image_path) as hdul:
        image_hdu = hdul[0].copy()

    wcs = WCS(image_hdu.header)
    figure = plt.figure(figsize=(7, 7))
    axes = figure.add_subplot(111, projection=wcs)
    _plot_image(image_hdu, axes, cmap, wcs, distance, label_color, vmin, vmax)

    if primary_beam is None:
        primary_beam = plotting.pb_interferometer(23.723 * u.GHz, telescope="vla")

    retained_pointings = []
    for source_name, source in catalogue.items():
        if not source_name.startswith(source_catalogue):
            continue
        center = SkyCoord(source["RA0"], source["Dec0"], unit=(u.hourangle, u.deg))
        pointings = mph.compute_pointings(
            center.ra,
            center.dec,
            width=u.Quantity(source["width"]),
            height=u.Quantity(source["height"]),
            pb=primary_beam,
            pa=u.Quantity(source["PA"]),
        )
        for pointing in _pointings_on_image(
            pointings, image_hdu.header, image_hdu.data, threshold
        ):
            retained_pointings.append(pointing)
            plotting.plot_circle_wcs(
                axes,
                (pointing.ra, pointing.dec),
                primary_beam / 2,
                edgecolor="white",
                lw=0.5,
                alpha=1,
                ls=linestyle,
            )

    return axes, retained_pointings
