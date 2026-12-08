# ProPStarK imaging workflow

## Installation

Install the regular Python package and its test dependencies in the project
environment. CASA is required only for the imaging workflow and must be
installed separately. The current development target is CASA 6.7.6.14 with:

```text
casaconfig==1.5.0
casatools==6.7.6.14
casatasks==6.7.6.14
casalogger==1.0.24
```

Run CASA-dependent imaging in the CASA Python session. Archive, survey,
pointing, configuration, and validation utilities do not require CASA.

## Configuration

Configuration is YAML with layered settings:

```yaml
global:
  cell: 1arcsec
  weighting: natural
  parallel: true
  outframe: LSRK
  pipeline_root: data/vla_pipeline
  initial_rms: 0.003

sources:
  IC348-SE:
    imsize: [480, 480]
    vlsr: 8.5

lines:
  NH3 (1,1):
    channel_width: 0.2km/s
    velocity_range: [-20, 20]
    multiscale_scales: [0, 4, 12]

source_lines:
  IC348-SE:NH3 (1,1):
    line_free_channels: [0, 1, 2, 60, 61]
```

Use filesystem-safe identifiers in paths; preserve scientific labels in the
configuration and manifest.

## Inputs and outputs

The packaged `sb_list.csv` is used by default. Tests may supply an override.
Pipeline data are resolved under the configured pipeline root using the
`Archive File` value from `sb_list.csv`. The archive value is the filename
stem; the expected Measurement Set is `<Archive File>.ms` inside a directory
named `<Archive File>`. Generated products should be kept separate from original
pipeline and GBT data:

```text
data/
  vla_pipeline/<Archive File>/<Archive File>.ms
  gbt_original/<GAS region>/
  imaging/<source>/<line>/
    manifest.yaml
    logs/
    dirty/
    clean/
    masks/
    gbt_prepared/
    combination/
    fits/
```

If no VLA Measurement Set is found for a source-line, the batch workflow warns
and continues to the next line.

For GAS/GBT inputs, use only files matching
`<GAS region>_<line>_all_rebase3_trim.fits`. Moment-0, RMS, sigma, and
parameter-cube products are auxiliary products, not the combination cube.
An explicit source-line `input_cube` configuration override takes precedence
over this default lookup and is recorded in the manifest.

## Processing stages

1. Resolve source-line configuration and VLA inputs.
2. Estimate mosaic geometry from source settings or `.pst` pointings.
3. Run dirty, Hogbom, or multiscale mosaic imaging in CASA.
4. Estimate RMS from supplied line-free channels; use the configured initial
   RMS with a warning if those channels are unusable.
5. Generate and retain the CASA mask; export the mask, image, and residual to
   FITS.
6. Prepare GBT data by spatial/spectral regridding and unit conversion.
7. Run selected short-spacing method(s).
8. Record products, parameters, versions, warnings, and step fingerprints in
   the manifest.

Completed steps are reused only when their input/configuration fingerprint
matches. Changed inputs or configuration invalidate the affected step.

## Current limitations

- Real CASA imaging and short-spacing validation require calibrated VLA MS and
  GBT test cubes.
- M8 currently provides local batch execution; controlled parallelism and HPC
  scheduler integration remain future work.
- Cleaning thresholds and iteration limits remain data-dependent.
- Production short-spacing method selection awaits the six-case comparison.
