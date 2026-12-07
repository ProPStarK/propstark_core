from pathlib import Path

import numpy as np
import pytest

from propstark_core.gbt_preparation import (
    GbtPreparationConfig,
    GbtPreparationError,
    convert_brightness_unit,
    prepare_gbt_cube,
    validate_prepared_cube,
)


def test_validate_prepared_cube_requires_combination_metadata() -> None:
    with pytest.raises(GbtPreparationError, match="metadata missing"):
        validate_prepared_cube({"units": "Jy/beam"})


def test_convert_brightness_unit() -> None:
    assert convert_brightness_unit(2.0, "Jy", "mJy") == pytest.approx(2000.0)


def test_prepare_gbt_cube_runs_all_stages(tmp_path: Path) -> None:
    class Cube:
        def __init__(self):
            self.written = None

        def write(self, path, overwrite=False):
            self.written = (path, overwrite)

    cube = Cube()
    stages = []

    def spatial(path, geometry):
        stages.append(("spatial", path, geometry))
        return cube, {"beam": "single", "spectral_axis": "LSRK", "target_geometry": geometry, "shape": [4, 8, 8]}

    def spectral(value, axis):
        stages.append(("spectral", axis))
        return value

    def units(value, target):
        stages.append(("units", target))
        return value

    output, metadata = prepare_gbt_cube(
        GbtPreparationConfig("IC348-SE", "NH3 (1,1)", "mosaic.wcs", "LSRK", tmp_path, Path("input.fits")),
        spatial_regrid=spatial,
        spectral_regrid=spectral,
        unit_convert=units,
        output_name="prepared.fits",
    )
    assert output.name == "prepared.fits"
    assert metadata["units"] == "Jy/beam"
    assert len(stages) == 3
    assert cube.written[1] is True
