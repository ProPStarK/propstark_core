# propstark_core
![PyPI - License](https://img.shields.io/pypi/l/propstark_core?color=green)
![PyPI - Version](https://img.shields.io/pypi/v/propstark_core)
![Python Version from PEP 621 TOML](https://img.shields.io/python/required-version-toml?tomlFilePath=https%3A%2F%2Fraw.githubusercontent.com%2FProPStarK%2Fpropstark_core%2Fmain%2Fpyproject.toml)
[![codecov](https://codecov.io/github/ProPStarK/propstark_core/graph/badge.svg?token=OPBDN17G89)](https://codecov.io/github/ProPStarK/propstark_core)

Collection of analysis and display helpers for the ProPStarK program.

## Installation

Installation using pip:
```python
pip install propstark_core
```

From the repository root:

Install the package from a clone with:
```bash
python -m pip install .
```

## CASA requirement for imaging

Only the VLA/GBT imaging workflow requires a separate CASA 6.7 installation.
The archive, survey, pointing, plotting, and other regular-Python utilities do
not require CASA. CASA is not installed automatically by `propstark-core` because it is a large,
platform-specific scientific runtime and may be institution-managed on HPC
systems.

Install CASA 6.7 according to the
[CASA modular-package instructions](https://casadocs.readthedocs.io/en/stable/notebooks/introduction.html#Modular-Packages),
then install this package in the environment used for the surrounding Python
workflow. CASA-dependent imaging tasks must run inside the CASA Python session;
regular package utilities remain usable without CASA.

The project currently targets CASA 6.7. Verify the CASA version before running
imaging, especially on HPC systems or macOS hardware with platform-specific
constraints.

### Current minimal CASA components

The current development environment uses these CASA components:

```text
casaconfig==1.5.0
casatools==6.7.6.14
casatasks==6.7.6.14
casalogger==1.0.24
```

Keep the CASA installation limited to the components required by the imaging
workflow unless additional CASA functionality is needed.

## Pointing plots

`plot_pointings` plots VLA pointing footprints over a FITS integrated-intensity map.
Load the catalogue boxes and pass explicit paths to the map and catalogue:

```python
import astropy.units as u
import yaml

from propstark_core import plot_pointings

with open("data/catalogue_boxes.yml", encoding="utf-8") as catalogue_file:
    catalogue = yaml.safe_load(catalogue_file)

axes, pointings = plot_pointings(
    "data/B1_NH3_11_all_rebase3_mom0_QA_trim.fits",
    catalogue,
    "Barnard1",
    distance=301 * u.pc,
)
```

The complete worked example remains in [pointings/image_overlay.ipynb](pointings/image_overlay.ipynb), ready to be included in future Read the Docs documentation.

The scheduling-block list is included in installed distributions and can be read with `propstark_core.load_observations_csv()`.

## Imaging documentation

See [docs/imaging_workflow.md](docs/imaging_workflow.md) for the imaging
configuration, data layout, CASA workflow, manifests, reruns, and current
limitations. An example configuration is provided at
[docs/imaging_config.example.yaml](docs/imaging_config.example.yaml).

## Survey progress
Generate survey-progress figures with:
```python
import propstark_core.survey_statistics
propstark_core.survey_statistics.make_survey_statistics_figures(semester="26A")
```
This creates two PNG files: one for cumulative observed time and one for progress by source.

## Credits

Developed by Jaime E Pineda ([@jpinedaf](http://github.com/jpinedaf)) and Brian Svoboda ([@autocorr](http://github.com/autocorr)).

## Dependencies
---

- astropy (>=5.0)
- scipy (>=1.7)
- numpy (>=1.21)
- pyyaml
- matplotlib (>=3.4)
- radio-beam (>=0.3)
- mosaic_proposal_helper (>=0.5)
- scikit-image (>=0.9)
